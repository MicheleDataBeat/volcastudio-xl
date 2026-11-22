"""LMX5, the DataBeat OS 1.1 pattern format, against golden vectors.

The vectors in tests/data/lmx5 come from an independent reference model of the
LMX5 specification (layout ER1) and contain synthetic patterns only. The same
files serve the firmware's own checks; agreement of both with the files is the
Python-firmware parity. The vectors number parts, steps, bars and parameters
from 0; the backend numbers parts and steps from 1.

Every vector check is a function that returns its mismatches, and every test runs
it twice: on the vectors (no mismatch) and on an altered copy (at least one), so a
check that cannot fail does not pass.
"""
import base64
import copy
import hashlib
import json
import sys
import tempfile
import unittest
from fractions import Fraction
from pathlib import Path

from volcastudio import grooves, pattern_format
from volcastudio.config import Config
from volcastudio.outie_model import predictability_summary
from volcastudio.pattern_conversion import convert_pattern
from volcastudio.pattern_format import (BAR_EXCLUDED, ECHO_OFF, HITS, LMX3_TO_LMX5_SPACING, LMX5_SPACING_NAMES,
                                        LMX5_SPACING_STEPS, LMX5_TO_LMX3_SPACING, PREDICTABILITY, P1_LIMIT, P2_LIMIT,
                                        bar_filter, echo_ratchet, edit_steps, effective_echo_ratchet, for_firmware,
                                        lmx5_issues, microtiming, motion_value, predictability, set_lmx5_motion,
                                        set_step_state, step_echo, step_hits, step_state, toggle_bar, validate_lmx5,
                                        validate_xl)
from volcastudio.pattern_transfer import pattern_targets
from volcastudio.patterns import (FILTER_BARS, FIRMWARE_FORMATS, FIRMWARE_LABELS, LMX5_PROFILE, LMX6_PROFILE,
                                  PATTERN_PROFILE, Pattern, archive_kind, bank_from_json, bank_to_json, blank_pattern,
                                  load_bank, save_bank)
from volcastudio.wmc.workspace import Workspace

# The LMX3 profile (DataBeat OS 1.0). These checks used PATTERN_PROFILE while it was LMX3; the public profile
# is now LMX6 (owner's decision for Studio 1.2), so the LMX3 checks name LMX3 explicitly and stay the same.
LMX3 = 'lumon-xl-internal'

DATA = Path(__file__).with_name('data') / 'lmx5'


def vectors(name):
    manifest = json.loads((DATA / 'MANIFEST.json').read_text())
    raw = (DATA / name).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == manifest[name], name
    return json.loads(raw)


def decode(text):
    return base64.b64decode(text)


def encode(data):
    return base64.b64encode(bytes(data)).decode('ascii')


def steps_of(mask):
    return [step + 1 for step in range(16) if mask >> step & 1]


def raises(function, *args):
    try:
        function(*args)
    except ValueError:
        return True
    return False


def musical_values(pattern):
    """Everything the sequencer plays, read with the backend's readers (spacing as a duration)."""
    values = []
    for part in range(1, 11):
        values.append((part, tuple(motion_value(pattern, part, step, param) for step in range(1, 17)
                                   for param in range(11)),
                       predictability(pattern, part), microtiming(pattern, part), bar_filter(pattern, part),
                       effective_echo_ratchet(pattern, part)))
    return values


def unchanged_remainder(source, result, allowed):
    return {i for i, (a, b) in enumerate(zip(source.data, result.data)) if a != b} - allowed


def conversion_offsets():
    allowed = set(range(0xa20, 0xa24)) | set(range(0xa26, 0xa30))
    for part in range(10):
        base = part * 256
        allowed.add(base + 0x3b)
        for step in range(16):
            for offset in (0x40, 0x60, 0xc0, 0xd0, 0xe0, 0xf0, 0x100):
                allowed.add(base + offset + step)
    return allowed


def check_decode(document):
    bad = []
    for case in document['cases']:
        pattern, expect = Pattern(None, decode(case['pattern'])), case['expect']
        name = case['name']
        issues = [(i['kind'], i['part'] + 1, i.get('step', -1) + 1) for i in expect['issues']]
        if [(i['kind'], i['part'], i.get('step', 0)) for i in lmx5_issues(pattern)] != issues:
            bad.append((name, 'issues'))
        if raises(validate_lmx5, pattern) != bool(issues):
            bad.append((name, 'validate'))
        for p in range(10):
            part = p + 1
            groups = {param: 'p1' for param in (0, 1, 5)} | {param: 'p2' for param in (6, 7, 8, 9)} | \
                     {param: 'g0' for param in (3, 4, 10)}
            for s in range(16):
                for param in range(11):
                    group = groups.get(param)
                    if group and not expect[f'{group}_valid'][p][s]:
                        if not raises(motion_value, pattern, part, s + 1, param):
                            bad.append((name, 'motion_not_refused', p, s, param))
                    elif motion_value(pattern, part, s + 1, param) != expect['motion'][p][s][param]:
                        bad.append((name, 'motion', p, s, param))
                states = [step_state(pattern, part, s + 1, kind) for kind in (PREDICTABILITY, ECHO_OFF, HITS, BAR_EXCLUDED)]
                if states != [expect['modes'][p][s], expect['e'][p][s], expect['r'][p][s], expect['bars'][p][s]]:
                    bad.append((name, 'states', p, s))
            if bar_filter(pattern, part) != tuple(not b for b in expect['bars'][p]):
                bad.append((name, 'bar_filter', p))
            if step_echo(pattern, part) != tuple(not e for e in expect['e'][p]):
                bad.append((name, 'step_echo', p))
            if step_hits(pattern, part) != tuple(expect['r'][p]):
                bad.append((name, 'step_hits', p))
            settings, want = echo_ratchet(pattern, part), expect['part_echo'][p]
            if (settings['echoes'], settings['spacing'], settings['spacing_name'], settings['spacing_steps'],
                    settings['hits']) != (want['count'], want['spacing'], want['spacing_name'],
                                          Fraction(want['spacing_steps']), want['ratchet_bits'] + 1):
                bad.append((name, 'echo_ratchet', p))
            effective = [(c, Fraction(sp), rt + 1) for c, sp, rt in expect['effective'][p]]
            if list(effective_echo_ratchet(pattern, part)) != effective:
                bad.append((name, 'effective', p))
            if list(microtiming(pattern, part)) != expect['micro'][p]:
                bad.append((name, 'micro', p))
            modes = expect['modes'][p]
            if any(m >= 24 for m in modes) != raises(predictability, pattern, part) or \
                    (max(modes) < 24 and list(predictability(pattern, part)) != modes):
                bad.append((name, 'predictability', p))
    return bad


def check_ops(document):
    bad = []
    for sequence in document['sequences']:
        current = Pattern(3, decode(sequence['start']))
        for index, op in enumerate(sequence['ops']):
            part = op['part'] + 1
            try:
                if op['op'] == 'set_motion':
                    new = set_lmx5_motion(current, part, op['step'] + 1, op['param'], op['raw'])
                elif op['op'] == 'set_state':
                    new = set_step_state(current, part, op['step'] + 1, op['kind'], op['value'])
                elif op['op'] == 'toggle_bar':
                    new = toggle_bar(current, part, op['bar'] + 1)
                else:
                    new = edit_steps(current, part, steps_of(op['mask']), op['kind'], op['delta'])
                refused = False
            except ValueError:
                new, refused = current, True
            changed = [i for i, (a, b) in enumerate(zip(current.data, new.data)) if a != b]
            if refused != op['refused'] or changed != op['changed'] or \
                    hashlib.sha256(new.data).hexdigest() != op['after_sha256'] or new.slot != 3:
                bad.append((sequence['name'], index, op['op']))
                break
            current = new
        if current.data != decode(sequence['final']):
            bad.append((sequence['name'], 'final'))
    return bad


def model_issues(issues):
    return [(i['kind'], i['part'] + 1, i['step'] + 1 if 'step' in i else None, i.get('param'), i.get('raw'))
            for i in issues]


def studio_issues(issues):
    return [(i['kind'], i['part'], i.get('step'), i.get('param'), i.get('raw')) for i in issues]


def check_to_lmx5(document):
    bad, allowed = [], conversion_offsets()
    for case in document['cases']:
        source = Pattern(4, decode(case['source']))
        result, issues = convert_pattern(source, LMX5_PROFILE)
        if case['output'] is None:
            if result is not source or studio_issues(issues) != model_issues(case['issues']):
                bad.append((case['name'], 'refusal'))
            continue
        if issues or result.data != decode(case['output']) or result.slot != 4:
            bad.append((case['name'], 'output'))
            continue
        if unchanged_remainder(source, result, allowed) or musical_values(source) != musical_values(result):
            bad.append((case['name'], 'behaviour'))
        if any(step_state(result, part, step, kind) for part in range(1, 11) for step in range(1, 17)
               for kind in (ECHO_OFF, HITS)):
            bad.append((case['name'], 'as_the_part'))
        back, issues = convert_pattern(result, LMX3)
        if issues or back.data != source.data:
            bad.append((case['name'], 'round_trip'))
    return bad


def check_to_lmx3(document):
    bad = []
    for case in document['cases']:
        source = Pattern(1, decode(case['source']))
        result, issues = convert_pattern(source, LMX3)
        if case['output'] is None:
            want = [(i['kind'], i['part'] + 1, i['step'] + 1 if 'step' in i else None) for i in case['issues']]
            if result is not source or [(i['kind'], i['part'], i.get('step')) for i in issues] != want:
                bad.append((case['name'], 'refusal'))
            continue
        if issues or result.data != decode(case['output']):
            bad.append((case['name'], 'output'))
            continue
        again, issues = convert_pattern(result, LMX5_PROFILE)
        if issues or again.data != source.data or musical_values(source) != musical_values(result):
            bad.append((case['name'], 'round_trip'))
    return bad


def check_natives(document):
    bad = []
    for case in document['cases']:
        source = Pattern(2, decode(case['source']))
        if source.firmware != 'pajen7':
            bad.append((case['name'], 'not_native'))
        if case['output'] is None:
            if not raises(grooves._initialized, source, LMX5_PROFILE) or not raises(for_firmware, source, LMX5_PROFILE):
                bad.append((case['name'], 'not_refused'))
            continue
        try:
            if grooves._initialized(source, LMX5_PROFILE).data != decode(case['output']):
                bad.append((case['name'], 'format'))
            if for_firmware(source, LMX5_PROFILE) is not source:
                bad.append((case['name'], 'transmitted_as_is'))
        except ValueError:
            bad.append((case['name'], 'refused'))
    return bad


def check_spacing(document):
    bad = []
    table = document['table']
    if [row['name'] for row in table] != list(LMX5_SPACING_NAMES) or \
            [Fraction(row['steps']) for row in table] != list(LMX5_SPACING_STEPS):
        bad.append('table')
    if {int(k): v for k, v in document['lmx3_to_lmx5'].items()} != LMX3_TO_LMX5_SPACING:
        bad.append('lmx3_to_lmx5')
    if {int(k): v for k, v in document['lmx5_to_lmx3'].items()} != LMX5_TO_LMX3_SPACING:
        bad.append('lmx5_to_lmx3')
    if [i for i in range(8) if i not in LMX3_TO_LMX5_SPACING] != document['lmx3_without_equivalent']:
        bad.append('without_equivalent')
    return bad


class LMX5ClassificationTests(unittest.TestCase):
    def test_marker_profile_archive_and_bank_round_trip(self):
        blank = blank_pattern(LMX5_PROFILE, 3)
        self.assertEqual(FIRMWARE_FORMATS[LMX5_PROFILE], b'LMX5')
        self.assertEqual((blank.firmware, blank.pattern_format, archive_kind([blank])), (LMX5_PROFILE, 'LMX5', 'lmx5'))
        self.assertEqual(FILTER_BARS[LMX5_PROFILE], 16)
        validate_lmx5(blank)
        validate_xl(blank)
        self.assertEqual((bar_filter(blank, 1), step_echo(blank, 10), step_hits(blank, 5)),
                         ((True,) * 16, (True,) * 16, (0,) * 16))
        self.assertEqual([motion_value(blank, 1, 1, param) for param in range(11)], [0] * 11)
        self.assertEqual(echo_ratchet(blank, 2), {'echoes': 0, 'spacing': 0, 'spacing_name': '1/32',
                                                  'spacing_steps': Fraction(1, 2), 'hits': 1})
        self.assertEqual(bank_from_json(bank_to_json([blank])), [blank])

    def test_public_offer_is_the_databeat_os_1_1_pattern_format(self):
        # Owner's decision for Studio 1.2: the only public profile is LMX6, never LMX5 or LMX3.
        self.assertEqual(FIRMWARE_LABELS, {LMX6_PROFILE: 'DataBeat OS 1.1 pattern format'})
        self.assertEqual(PATTERN_PROFILE, 'databeat-os-1.1-lmx6')

    def test_lmx4_is_not_a_pattern_format(self):
        raw = bytearray(blank_pattern(LMX5_PROFILE, 0).data)
        raw[0xa20:0xa24] = b'LMX4'
        lab = Pattern(0, bytes(raw))
        self.assertEqual((lab.firmware, archive_kind([lab])), ('unsupported', 'legacy'))
        with self.assertRaisesRegex(ValueError, 'LMX2, LMX3 or LMX5 is required'):
            validate_xl(lab)
        self.assertEqual(convert_pattern(lab, LMX5_PROFILE)[1][0]['kind'], 'unsupported_source')
        with self.assertRaisesRegex(ValueError, 'unsupported pattern format'):
            pattern_targets([lab], LMX5_PROFILE)

    def test_bank_saved_by_a_studio_without_lmx5_still_loads(self):
        blank = blank_pattern(LMX5_PROFILE, 0)
        record = json.loads(bank_to_json([blank]))
        record['patterns'][0]['firmware'] = 'unsupported'
        self.assertEqual(bank_from_json(json.dumps(record)), [blank])
        record['patterns'][0]['firmware'] = LMX3
        with self.assertRaisesRegex(ValueError, 'checksum/profile'):
            bank_from_json(json.dumps(record))

    def test_spacing_tables(self):
        document = vectors('spacing.json')
        self.assertEqual(check_spacing(document), [])
        self.assertEqual(LMX3_TO_LMX5_SPACING, {0: 0, 1: 2, 2: 4, 3: 5, 4: 6, 6: 7})
        wrong = copy.deepcopy(document)
        wrong['lmx3_to_lmx5']['3'] = 4
        self.assertNotEqual(check_spacing(wrong), [])


class LMX5VectorTests(unittest.TestCase):
    def test_decode_vectors(self):
        document = vectors('lmx5-decode.json')
        self.assertEqual(check_decode(document), [])
        self.assertIn('edges', [case['name'] for case in document['cases']])
        wrong = copy.deepcopy(document)
        wrong['cases'][3]['expect']['r'][4][7] ^= 1
        self.assertNotEqual(check_decode(wrong), [])

    def test_operation_vectors(self):
        document = vectors('lmx5-ops.json')
        self.assertEqual(check_ops(document), [])
        kinds = {(op['op'], op['refused']) for seq in document['sequences'] for op in seq['ops']}
        self.assertLessEqual({('set_motion', True), ('set_state', True), ('toggle_bar', True), ('edit_steps', False),
                              ('set_motion', False), ('set_state', False), ('toggle_bar', False)}, kinds)
        wrong = copy.deepcopy(document)
        ops = wrong['sequences'][1]['ops']
        index = next(i for i, op in enumerate(ops) if op['refused'])
        ops[index]['refused'] = False
        self.assertNotEqual(check_ops(wrong), [])

    def test_lmx3_to_lmx5_vectors_exact_or_refused_with_the_list(self):
        document = vectors('lmx3-to-lmx5.json')
        self.assertEqual(check_to_lmx5(document), [])
        refused = {case['name'] for case in document['cases'] if case['output'] is None}
        self.assertEqual(refused, {'refused-spacing-5', 'refused-spacing-7-with-echo-off',
                                   'refused-spacings-and-cells', 'refused-invalid-lmx3-triplet'})
        wrong = copy.deepcopy(document)
        case = next(c for c in wrong['cases'] if c['name'] == 'refused-spacings-and-cells')
        case['issues'].pop()
        self.assertNotEqual(check_to_lmx5(wrong), [])
        wrong = copy.deepcopy(document)
        output = bytearray(decode(wrong['cases'][0]['output']))
        output[5 * 256 + 0xf0 + 2] ^= 4
        wrong['cases'][0]['output'] = encode(output)
        self.assertNotEqual(check_to_lmx5(wrong), [])

    def test_lmx5_to_lmx3_vectors_and_refusals(self):
        document = vectors('lmx5-to-lmx3.json')
        self.assertEqual(check_to_lmx3(document), [])
        self.assertTrue(all(case['roundtrip_equals_lmx3_source'] for case in document['cases']
                            if 'roundtrip_equals_lmx3_source' in case))
        wrong = copy.deepcopy(document)
        case = next(c for c in wrong['cases'] if c['name'] == 'refused-combined')
        case['issues'] = case['issues'][1:]
        self.assertNotEqual(check_to_lmx3(wrong), [])

    def test_native_patterns_reach_the_firmware_format_through_the_groove_path(self):
        document = vectors('native-to-lmx5.json')
        self.assertEqual(check_natives(document), [])
        wrong = copy.deepcopy(document)
        output = bytearray(decode(wrong['cases'][0]['output']))
        output[7 * 256 + 0x100 + 9] ^= 1
        wrong['cases'][0]['output'] = encode(output)
        self.assertNotEqual(check_natives(wrong), [])
        wrong = copy.deepcopy(document)
        wrong['cases'][-1]['output'] = wrong['cases'][0]['output']
        self.assertNotEqual(check_natives(wrong), [])

    def test_backend_does_not_use_the_reference_model(self):
        root = Path(__file__).resolve().parents[1]
        sources = list((root / 'volcastudio').rglob('*.py')) + list((root / 'tools').glob('*.py'))
        self.assertGreater(len(sources), 20)
        for path in sources:
            text = path.read_text(encoding='utf-8')
            self.assertNotIn('lmx4_ref', text, path)
            self.assertNotIn('patgen', text, path)
        self.assertNotIn('lmx4_ref', sys.modules)


class LMX5EditingAndTransferTests(unittest.TestCase):
    def converted(self, case=0):
        return Pattern(5, decode(vectors('lmx3-to-lmx5.json')['cases'][case]['output']))

    def test_writers_refuse_and_keep_every_byte(self):
        pattern = self.converted()
        for function, args in ((set_lmx5_motion, (2, 3, 0, 5)), (set_lmx5_motion, (2, 3, 6, 9)),
                               (set_lmx5_motion, (2, 3, 8, 17)), (set_lmx5_motion, (2, 3, 9, 300)),
                               (set_step_state, (2, 3, HITS, 5)), (set_step_state, (2, 3, ECHO_OFF, 2)),
                               (set_step_state, (2, 3, PREDICTABILITY, 24)), (set_step_state, (2, 3, 7, 0)),
                               (toggle_bar, (2, 17)), (edit_steps, (2, [17], HITS, 1))):
            with self.assertRaises(ValueError, msg=(function.__name__, args)):
                function(pattern, *args)
        raw = bytearray(pattern.data)
        number = P1_LIMIT
        raw[2 * 256 + 0x40 + 3], raw[2 * 256 + 0x60 + 3], raw[2 * 256 + 0xc0 + 3] = number & 255, number >> 8 & 255, number >> 16
        closed = Pattern(5, bytes(raw))
        self.assertEqual([step_state(closed, 3, 4, kind) for kind in (ECHO_OFF, BAR_EXCLUDED)], [1, 1])
        for function, args in ((set_lmx5_motion, (3, 4, 1, 200)), (set_step_state, (3, 4, ECHO_OFF, 0)),
                               (toggle_bar, (3, 4))):
            with self.assertRaises(ValueError):
                function(closed, *args)
        self.assertIs(edit_steps(closed, 3, [4], ECHO_OFF, 1), closed)
        with self.assertRaisesRegex(ValueError, 'LMX5 is required'):
            set_step_state(blank_pattern(LMX3, 0), 1, 1, HITS, 2)
        with self.assertRaisesRegex(ValueError, 'Invalid LMX5'):
            validate_lmx5(closed)

    def test_writers_change_only_their_code(self):
        pattern = self.converted(1)
        edited = set_step_state(pattern, 4, 9, HITS, 3)
        edited = set_step_state(edited, 4, 9, ECHO_OFF, 1)
        edited = toggle_bar(edited, 4, 12)
        changed = {i for i, (a, b) in enumerate(zip(pattern.data, edited.data)) if a != b}
        p1 = {3 * 256 + o + s for o in (0x40, 0x60, 0xc0) for s in (8, 11)}
        p2 = {3 * 256 + o + 8 for o in (0xd0, 0xe0, 0xf0, 0x100)}
        self.assertTrue(changed)
        self.assertLessEqual(changed, p1 | p2)
        self.assertEqual(step_hits(edited, 4)[8], 3)
        self.assertFalse(step_echo(edited, 4)[8])
        self.assertNotEqual(bar_filter(edited, 4)[11], bar_filter(pattern, 4)[11])
        for step in range(1, 17):
            for param in range(11):
                self.assertEqual(motion_value(edited, 4, step, param), motion_value(pattern, 4, step, param))
        self.assertEqual(effective_echo_ratchet(edited, 4)[8][::2], (0, 3))
        self.assertEqual(edit_steps(edited, 4, [9], HITS, -9), set_step_state(edited, 4, 9, HITS, 0))
        self.assertEqual(edit_steps(edited, 4, [1, 2, 3], ECHO_OFF, 0), edited)

    def test_destination_profile_never_converts_implicitly(self):
        lmx3 = Pattern(0, decode(vectors('lmx3-to-lmx5.json')['cases'][0]['source']))
        with self.assertRaisesRegex(ValueError, 'LMX5 is required'):
            for_firmware(lmx3, LMX5_PROFILE)
        lmx5, _ = convert_pattern(lmx3, LMX5_PROFILE)
        self.assertIs(for_firmware(lmx5, LMX5_PROFILE), lmx5)
        self.assertEqual(pattern_targets([lmx5], LMX5_PROFILE), [(0, lmx5)])
        with self.assertRaisesRegex(ValueError, 'LMX3 is required'):
            for_firmware(lmx5, LMX3)
        with self.assertRaises(ValueError):
            pattern_targets([lmx5], LMX3)

    def test_lmx2_chains_through_lmx3(self):
        source = blank_pattern('lumon-xl', 6)
        raw = bytearray(source.data)
        raw[2 * 256 + 0x3b] = 0x05     # LMX2 bars 1 and 3 excluded, repeated every four bars
        source = Pattern(6, bytes(raw))
        lmx5, issues = convert_pattern(source, LMX5_PROFILE)
        self.assertEqual((issues, lmx5.pattern_format), ([], 'LMX5'))
        self.assertEqual(bar_filter(lmx5, 3), bar_filter(source, 3))
        back, issues = convert_pattern(lmx5, 'lumon-xl')
        self.assertEqual((issues, back.data), ([], source.data))

    def test_grooves_change_only_microtiming_bytes_of_lmx5(self):
        source = Pattern(5, decode(vectors('lmx5-decode.json')['cases'][3]['pattern']))
        catalog = grooves.load_catalog(firmware=LMX5_PROFILE)
        template = catalog.templates[0]
        patched = grooves.apply_pattern(source, {3: template.id}, catalog, firmware=LMX5_PROFILE)
        timing = {0xa30, 0xa31, 0x0c + 2 * 2, 0x0d + 2 * 2} | {2 * 256 + o for o in (0x26, 0x27, 0x38, 0x3a, 0x3c, 0x3d, 0x3e, 0x3f)}
        changed = {i for i, (a, b) in enumerate(zip(source.data, patched.data)) if a != b}
        self.assertTrue(changed)
        self.assertLessEqual(changed, timing)
        self.assertEqual(microtiming(patched, 3), template.microtiming)
        for part in range(1, 11):
            self.assertEqual((bar_filter(patched, part), step_echo(patched, part), step_hits(patched, part)),
                             (bar_filter(source, part), step_echo(source, part), step_hits(source, part)))
        lmx3 = Pattern(5, decode(vectors('lmx3-to-lmx5.json')['cases'][0]['source']))
        with self.assertRaisesRegex(ValueError, 'never convert formats'):
            grooves.apply_pattern(lmx3, {3: template.id}, catalog, firmware=LMX5_PROFILE)

    def test_saved_bank_keeps_lmx5_bytes(self):
        pattern = self.converted(2)
        with tempfile.TemporaryDirectory() as tmp:
            path = save_bank(Path(tmp) / 'lmx5.vspatterns', [pattern])
            self.assertEqual(load_bank(path), [pattern])


class LMX5InspectorTests(unittest.TestCase):
    def test_summaries_show_the_step_settings(self):
        pattern = Pattern(0, decode(vectors('lmx5-decode.json')['cases'][3]['pattern']))
        summary = predictability_summary(pattern)
        self.assertIn('Echo off on steps', summary)
        self.assertIn('own Ratchet hits', summary)
        self.assertIn('excluded in bars', summary)
        edges = Pattern(0, decode(vectors('lmx5-decode.json')['cases'][-1]['pattern']))
        self.assertIn('invalid LMX5', predictability_summary(edges))
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            config = Config(*(root / name for name in ('config', 'data', 'state', 'cache', 'packs', 'syro')))
            workspace = Workspace(config)
            workspace.set_bank([pattern, Pattern(1, edges.data)], 'vectors')
            rows = workspace.describe_bank()['patterns']
        part = rows[0]['parts'][3]
        self.assertEqual(part['bars'], ''.join('X' if b else '0' for b in bar_filter(pattern, 4)))
        self.assertEqual(part['echo_steps'], ''.join('X' if e else '0' for e in step_echo(pattern, 4)))
        self.assertEqual(part['hits_steps'], list(step_hits(pattern, 4)))
        self.assertEqual(part['echo_spacing'], echo_ratchet(pattern, 4)['spacing_name'])
        self.assertEqual(rows[0]['compatible_profiles'], [])
        self.assertIn('error', rows[1])


class PatchPatternFormatTests(unittest.TestCase):
    """tools/make_lumon_patch.py: the declared format must be the image's only compiled marker."""

    @staticmethod
    def tool():
        import importlib.util
        path = Path(__file__).resolve().parents[1] / 'tools/make_lumon_patch.py'
        spec = importlib.util.spec_from_file_location('patch_tool_under_test', path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module

    def image(self, *markers):
        raw = bytearray(0x20000)
        for index, marker in enumerate(markers):
            at = 0x109a0 + 0x400 + 8 * index
            raw[at:at + 4] = marker
        return bytes(raw)

    def test_declared_format_must_match_the_compiled_marker(self):
        tool = self.tool()
        self.assertEqual(tool.check_pattern_format(self.image(b'LMX5', b'LMX5'), 'LMX5')['LMX5'], 2)
        self.assertEqual(tool.check_pattern_format(self.image(b'LMX3'), 'LMX3')['LMX3'], 1)
        for image, declared in ((self.image(b'LMX5'), 'LMX3'), (self.image(b'LMX3'), 'LMX5'),
                                (self.image(b'LMX3', b'LMX5'), 'LMX5'), (self.image(b'LMX4'), 'LMX5'),
                                (self.image(b'LMX4'), 'LMX4X'), (self.image(), 'LMX5'), (self.image(b'LMX5'), None)):
            with self.assertRaises(ValueError, msg=(declared,)):
                tool.check_pattern_format(image, declared)
        outside = bytearray(self.image(b'LMX3'))
        outside[0x1d780:0x1d784] = b'LMX5'          # beyond the extension region (ends at 0x1d780): not compiled code
        self.assertEqual(tool.check_pattern_format(bytes(outside), 'LMX3')['LMX5'], 0)
        inside = bytearray(self.image(b'LMX3'))
        inside[0x1d77c:0x1d780] = b'LMX5'           # last word of the region since the second ROM bank: compiled code
        with self.assertRaises(ValueError):
            tool.check_pattern_format(bytes(inside), 'LMX3')


if __name__ == '__main__':
    unittest.main()

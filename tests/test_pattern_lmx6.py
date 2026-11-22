"""LMX6, the DataBeat OS 1.1 pattern format with Echo A/B per step, against golden vectors.

The vectors in tests/data/lmx6 come from an independent reference model of the
LMX6 specification and contain synthetic patterns only; the firmware checks the
same files. They number parts, steps, bars and parameters from 0; the backend
numbers parts and steps from 1. The six vector files are pinned here by their
SHA-256, independently of the generator fields of their MANIFEST.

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

from volcastudio import grooves
from volcastudio.config import Config
from volcastudio.outie_model import predictability_summary
from volcastudio.pattern_conversion import convert_pattern
from volcastudio.pattern_format import (BAR_EXCLUDED, ECHO, ECHO_KNOB, ECHO_NAMES, HITS, LMX6_P1_LIMIT,
                                        LMX6_P2_LIMIT, LMX6_SPACING_NAMES, LMX6_SPACING_STEPS, LMX5_SPACING_NAMES,
                                        PREDICTABILITY, bar_filter, echo_knob_position, echo_ratchet,
                                        effective_echo_ratchet, for_firmware, lmx6_edit_steps, lmx6_issues,
                                        lmx6_step_state, lmx6_toggle_bar, microtiming, motion_value, predictability,
                                        set_lmx6_motion, set_lmx6_step_state, step_echo, step_echo_states,
                                        step_hits, validate_lmx5, validate_lmx6, validate_xl)
from volcastudio.pattern_transfer import pattern_targets
from volcastudio.patterns import (FILTER_BARS, FIRMWARE_FORMATS, FIRMWARE_LABELS, LMX5_PROFILE, LMX6_PROFILE,
                                  PATTERN_PROFILE, Pattern, archive_kind, bank_from_json, bank_to_json,
                                  blank_pattern, load_bank, save_bank)
from volcastudio.wmc.workspace import Workspace

DATA = Path(__file__).with_name('data') / 'lmx6'
# The LMX3 profile (DataBeat OS 1.0). These checks used PATTERN_PROFILE while it was LMX3; the public profile
# is now LMX6 (owner's decision for Studio 1.2), so the LMX3 checks name LMX3 explicitly and stay the same.
LMX3 = 'lumon-xl-internal'
# The six vector files, byte for byte as generated for the firmware.
VECTOR_SHA256 = {
    'echo-and-spacing.json': '611d0ab6ad9aaf2d159b16cd96230c474a2883c0884c4aa6b3a89d8b19bff553',
    'lmx3-to-lmx6.json': '9545cc105b5f5d4bbc7fc337a1cbc2066804e0a8a4724f62b4f662961779e589',
    'lmx5-to-lmx6.json': 'e7ea3ae92fb49f302fb704bb29e7262441f460375b8b95be3c2a82c260be7bb1',
    'lmx6-decode.json': 'b20cde05b30ee0f19b65a13df604f4a96a980a8401141b40e4d196f4758b07cf',
    'lmx6-ops.json': 'b69b9c415aa3c4761a9968c5333206e43bc958ebcd34604549851a145b64332f',
    'native-to-lmx6.json': '4123386ca076cbf477bfeeeb99575ca31c10ac9cddabf3ed6be41e90f3137528',
}
# Issue kinds of the backend against the reference model's wording.
DECODE_KINDS = {'g0': 'invalid_lmx3_triplet', 'p1': 'invalid_p1_code', 'p2': 'invalid_p2_code'}
CONVERSION_KINDS = {0: 'invalid_lmx3_triplet', 1: 'invalid_p1_code', 2: 'invalid_p2_code'}


def vectors(name):
    raw = (DATA / name).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == VECTOR_SHA256[name], name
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
    return [(part, tuple(motion_value(pattern, part, step, param) for step in range(1, 17) for param in range(11)),
             predictability(pattern, part), microtiming(pattern, part), bar_filter(pattern, part),
             effective_echo_ratchet(pattern, part)) for part in range(1, 11)]


def changed_offsets(a, b):
    return {i for i, (x, y) in enumerate(zip(a, b)) if x != y}


def conversion_offsets():
    """Bytes an LMX5 -> LMX6 conversion may change: the marker, the P1/P2 codes and byte 0x3b."""
    allowed = set(range(0xa20, 0xa24))
    for part in range(10):
        base = part * 256
        allowed.add(base + 0x3b)
        for step in range(16):
            for offset in (0x40, 0x60, 0xc0, 0xd0, 0xe0, 0xf0, 0x100):
                allowed.add(base + offset + step)
    return allowed


def decode_issue(text):
    words = text.split()
    if words[0] == '0x3b':
        return ('spacing_b_high_bits', int(words[-1]) + 1, 0)
    return (DECODE_KINDS[words[1]], int(words[4]) + 1, int(words[6]) + 1)


def check_decode(document):
    bad = []
    groups = {param: 'p1' for param in (0, 1, 5)} | {param: 'p2' for param in (6, 7, 8, 9)} | \
             {param: 'g0' for param in (3, 4, 10)}
    for case in document['cases']:
        pattern, expect, name = Pattern(None, decode(case['pattern'])), case['expect'], case['name']
        issues = [decode_issue(text) for text in expect['issues']]
        if [(i['kind'], i['part'], i.get('step', 0)) for i in lmx6_issues(pattern)] != issues:
            bad.append((name, 'issues'))
        if raises(validate_lmx6, pattern) != bool(issues):
            bad.append((name, 'validate'))
        for p in range(10):
            part = p + 1
            for s in range(16):
                for param in range(11):
                    group = groups.get(param)
                    if group and not expect[f'{group}_valid'][p][s]:
                        if not raises(motion_value, pattern, part, s + 1, param):
                            bad.append((name, 'motion_not_refused', p, s, param))
                    elif motion_value(pattern, part, s + 1, param) != expect['motion'][p][s][param]:
                        bad.append((name, 'motion', p, s, param))
                states = [lmx6_step_state(pattern, part, s + 1, kind) for kind in (PREDICTABILITY, ECHO, HITS, BAR_EXCLUDED)]
                if states != [expect['modes'][p][s], expect['e'][p][s], expect['r'][p][s], expect['bars'][p][s]]:
                    bad.append((name, 'states', p, s))
            if [ECHO_NAMES[e] for e in step_echo_states(pattern, part)] != expect['echo_names'][p]:
                bad.append((name, 'echo_names', p))
            if bar_filter(pattern, part) != tuple(not b for b in expect['bars'][p]):
                bad.append((name, 'bar_filter', p))
            if step_echo(pattern, part) != tuple(e != 1 for e in expect['e'][p]):
                bad.append((name, 'step_echo', p))
            if step_hits(pattern, part) != tuple(expect['r'][p]):
                bad.append((name, 'step_hits', p))
            settings, want = echo_ratchet(pattern, part), expect['part_echo'][p]
            if (settings['echoes'], settings['spacing'], settings['spacing_steps'], settings['hits'],
                    settings['spacing_b'], settings['spacing_b_steps']) != \
                    (want['count'], want['spacing'], Fraction(want['spacing_steps']), want['ratchet_bits'] + 1,
                     want['spacing_b'], Fraction(want['spacing_b_steps'])):
                bad.append((name, 'echo_ratchet', p))
            effective = [(count, Fraction(steps), ratchet + 1) for count, steps, ratchet, _ in expect['effective'][p]]
            if list(effective_echo_ratchet(pattern, part)) != effective:
                bad.append((name, 'effective', p))
            on_b = [bool(on) for *_, on in expect['effective'][p]]
            if [e >= 2 for e in step_echo_states(pattern, part)] != on_b:
                bad.append((name, 'spacing_b_used', p))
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
                    new = set_lmx6_motion(current, part, op['step'] + 1, op['param'], op['raw'])
                elif op['op'] == 'set_state':
                    new = set_lmx6_step_state(current, part, op['step'] + 1, op['kind'], op['value'])
                elif op['op'] == 'toggle_bar':
                    new = lmx6_toggle_bar(current, part, op['bar'] + 1)
                else:
                    new = lmx6_edit_steps(current, part, steps_of(op['mask']), op['kind'], op['delta'])
                refused = False
            except ValueError:
                new, refused = current, True
            changed = sorted(changed_offsets(current.data, new.data))
            if refused != op['refused'] or changed != op['changed'] or \
                    hashlib.sha256(new.data).hexdigest() != op['after_sha256'] or new.slot != 3:
                bad.append((sequence['name'], index, op['op']))
                break
            current = new
        if current.data != decode(sequence['final']):
            bad.append((sequence['name'], 'final'))
    return bad


def model_conversion_issues(issues):
    out = []
    for item in issues:
        if item == 'not LMX5':
            out.append(('unsupported_source', None, None))
        elif item[0] == 'reserved 0x3b not zero':
            out.append(('reserved_0x3b', item[1] + 1, None))
        elif item[0] == 'invalid LMX5 code':
            out.append((CONVERSION_KINDS[item[3]], item[1] + 1, item[2] + 1))
        else:
            out.append(('spacing_without_equivalent', item[1] + 1, None))
    return out


def studio_conversion_issues(issues):
    return [(i['kind'], i.get('part'), i.get('step')) for i in issues]


def check_from_lmx5(document):
    bad, allowed = [], conversion_offsets()
    for case in document['cases']:
        source = Pattern(4, decode(case['source']))
        result, issues = convert_pattern(source, LMX6_PROFILE)
        if case['output'] is None:
            if result is not source or studio_conversion_issues(issues) != model_conversion_issues(case['issues']):
                bad.append((case['name'], 'refusal'))
            continue
        if issues or result.data != decode(case['output']) or result.slot != 4:
            bad.append((case['name'], 'output'))
            continue
        if changed_offsets(source.data, result.data) - allowed:
            bad.append((case['name'], 'other_bytes'))
        if musical_values(source) != musical_values(result):
            bad.append((case['name'], 'sound'))
        for part in range(1, 11):
            settings = echo_ratchet(result, part)
            if (settings['spacing_b'], settings['spacing_b_steps']) != (settings['spacing'], settings['spacing_steps']):
                bad.append((case['name'], 'b_equals_a', part))
            if any(e >= 2 for e in step_echo_states(result, part)):
                bad.append((case['name'], 'step_on_b', part))
    return bad


def check_from_lmx3(document):
    bad = []
    for case in document['cases']:
        source = Pattern(1, decode(case['source']))
        result, issues = convert_pattern(source, LMX6_PROFILE)
        if case['output'] is None:
            if result is not source or studio_conversion_issues(issues) != model_conversion_issues(case['issues']):
                bad.append((case['name'], 'refusal'))
            continue
        if issues or result.data != decode(case['output']) or musical_values(source) != musical_values(result):
            bad.append((case['name'], 'output'))
    return bad


def check_natives(document):
    bad = []
    for case in document['cases']:
        source = Pattern(2, decode(case['source']))
        if case['name'].startswith('refused-LMX'):
            # Another LMX format: never formatted, never taken as LMX6.
            if source.firmware == 'pajen7' or case['output'] is not None or \
                    not raises(for_firmware, source, LMX6_PROFILE) or not raises(pattern_targets, [source], LMX6_PROFILE):
                bad.append((case['name'], 'lmx_not_refused'))
            continue
        if source.firmware != 'pajen7':
            bad.append((case['name'], 'not_native'))
        if case['output'] is None:
            if not raises(grooves._initialized, source, LMX6_PROFILE) or not raises(for_firmware, source, LMX6_PROFILE):
                bad.append((case['name'], 'not_refused'))
            continue
        try:
            if grooves._initialized(source, LMX6_PROFILE).data != decode(case['output']):
                bad.append((case['name'], 'format'))
            if for_firmware(source, LMX6_PROFILE) is not source:
                bad.append((case['name'], 'transmitted_as_is'))
        except ValueError:
            bad.append((case['name'], 'refused'))
    return bad


def check_echo_and_spacing(document):
    bad = []
    if [state['name'] for state in document['echo']] != list(ECHO_NAMES):
        bad.append('names')
    if [state['knob_position'] for state in document['echo']] != [echo_knob_position(e) for e in range(7)]:
        bad.append('knob_position')
    if [ECHO_NAMES[e] for e in ECHO_KNOB] != document['knob_order']:
        bad.append('knob_order')
    if [Fraction(row['steps']) for row in document['table']] != list(LMX6_SPACING_STEPS) or \
            [(row['pad_a'], row['pad_b']) for row in document['table']] != [(i + 1, i + 9) for i in range(8)]:
        bad.append('table')
    blank = blank_pattern(LMX6_PROFILE, 0)
    default = document['default']
    for part in range(1, 11):
        settings = echo_ratchet(blank, part)
        if set(step_echo_states(blank, part)) != {default['e']} or \
                (settings['echoes'], settings['spacing'], settings['spacing_b']) != \
                (default['part_echoes'], default['spacing_a'], default['spacing_b']):
            bad.append(('default', part))
    return bad


class LMX6ClassificationTests(unittest.TestCase):
    def test_vector_files_are_the_pinned_ones(self):
        manifest = json.loads((DATA / 'MANIFEST.json').read_text())
        self.assertEqual({name: manifest[name] for name in VECTOR_SHA256}, VECTOR_SHA256)
        for name in VECTOR_SHA256:
            vectors(name)
        self.assertEqual(manifest['generator']['marker'], 'LMX6')

    def test_marker_profile_archive_and_bank_round_trip(self):
        blank = blank_pattern(LMX6_PROFILE, 3)
        self.assertEqual((LMX6_PROFILE, FIRMWARE_FORMATS[LMX6_PROFILE]), ('databeat-os-1.1-lmx6', b'LMX6'))
        self.assertEqual((blank.firmware, blank.pattern_format, archive_kind([blank])), (LMX6_PROFILE, 'LMX6', 'lmx6'))
        self.assertEqual(FILTER_BARS[LMX6_PROFILE], 16)
        validate_lmx6(blank)
        validate_xl(blank)
        self.assertEqual((bar_filter(blank, 1), step_echo_states(blank, 10), step_hits(blank, 5)),
                         ((True,) * 16, (0,) * 16, (0,) * 16))
        self.assertEqual([motion_value(blank, 1, 1, param) for param in range(11)], [0] * 11)
        self.assertEqual(echo_ratchet(blank, 2), {'echoes': 0, 'spacing': 0, 'spacing_name': '1/32',
                                                  'spacing_steps': Fraction(1, 2), 'hits': 1, 'spacing_b': 0,
                                                  'spacing_b_name': '1/32', 'spacing_b_steps': Fraction(1, 2)})
        self.assertEqual(bank_from_json(bank_to_json([blank])), [blank])
        mixed = [blank_pattern(LMX5_PROFILE, 0), blank]
        self.assertEqual(archive_kind(mixed), 'mixed')

    def test_public_offer_is_lmx6_and_the_lmx5_profile_is_unchanged(self):
        # Owner's decision for Studio 1.2: the only public profile is LMX6 (was LMX3, DataBeat OS 1.0).
        self.assertEqual(FIRMWARE_LABELS, {LMX6_PROFILE: 'DataBeat OS 1.1 pattern format'})
        self.assertEqual(PATTERN_PROFILE, LMX6_PROFILE)
        self.assertEqual((LMX5_PROFILE, FIRMWARE_FORMATS[LMX5_PROFILE], FILTER_BARS[LMX5_PROFILE]),
                         ('databeat-os-1.1', b'LMX5', 16))
        self.assertEqual(LMX6_SPACING_NAMES, LMX5_SPACING_NAMES)

    def test_bank_saved_by_a_studio_without_lmx6_still_loads(self):
        blank = blank_pattern(LMX6_PROFILE, 0)
        record = json.loads(bank_to_json([blank]))
        record['patterns'][0]['firmware'] = 'unsupported'
        self.assertEqual(bank_from_json(json.dumps(record)), [blank])
        for wrong in (LMX5_PROFILE, LMX3):
            record['patterns'][0]['firmware'] = wrong
            with self.assertRaisesRegex(ValueError, 'checksum/profile'):
                bank_from_json(json.dumps(record))

    def test_echo_states_knob_and_spacing_table(self):
        document = vectors('echo-and-spacing.json')
        self.assertEqual(check_echo_and_spacing(document), [])
        self.assertEqual(ECHO_KNOB, (1, 0, 2, 3, 4, 5, 6))
        wrong = copy.deepcopy(document)
        wrong['knob_order'][0], wrong['knob_order'][1] = wrong['knob_order'][1], wrong['knob_order'][0]
        self.assertNotEqual(check_echo_and_spacing(wrong), [])
        wrong = copy.deepcopy(document)
        wrong['default']['spacing_b'] = 1
        self.assertNotEqual(check_echo_and_spacing(wrong), [])


class LMX6VectorTests(unittest.TestCase):
    def test_decode_vectors(self):
        document = vectors('lmx6-decode.json')
        self.assertEqual(check_decode(document), [])
        self.assertIn('edges', [case['name'] for case in document['cases']])
        for field, part, step in (('e', 3, 7), ('r', 4, 7), ('bars', 0, 2)):
            wrong = copy.deepcopy(document)
            wrong['cases'][3]['expect'][field][part][step] ^= 1
            self.assertNotEqual(check_decode(wrong), [], field)
        wrong = copy.deepcopy(document)
        wrong['cases'][4]['expect']['part_echo'][2]['spacing_b'] ^= 1
        self.assertNotEqual(check_decode(wrong), [])

    def test_operation_vectors(self):
        document = vectors('lmx6-ops.json')
        self.assertEqual(check_ops(document), [])
        kinds = {(op['op'], op['refused']) for seq in document['sequences'] for op in seq['ops']}
        self.assertLessEqual({('set_motion', True), ('set_state', True), ('toggle_bar', True), ('edit_steps', False),
                              ('set_motion', False), ('set_state', False), ('toggle_bar', False)}, kinds)
        self.assertEqual(sum(len(seq['ops']) for seq in document['sequences']), 617)
        self.assertEqual(sum(op['refused'] for seq in document['sequences'] for op in seq['ops']), 129)
        wrong = copy.deepcopy(document)
        ops = wrong['sequences'][1]['ops']
        index = next(i for i, op in enumerate(ops) if op['refused'])
        ops[index]['refused'] = False
        self.assertNotEqual(check_ops(wrong), [])
        wrong = copy.deepcopy(document)
        echo_move = next(op for op in wrong['sequences'][1]['ops'] if op['op'] == 'edit_steps' and op['kind'] == 1
                         and op['changed'])
        echo_move['delta'] = -echo_move['delta']
        self.assertNotEqual(check_ops(wrong), [])

    def test_lmx5_to_lmx6_sounds_the_same_with_b_equal_to_a_or_is_refused_with_the_list(self):
        document = vectors('lmx5-to-lmx6.json')
        self.assertTrue(document['b_equals_a'])
        self.assertEqual(check_from_lmx5(document), [])
        refused = {case['name'] for case in document['cases'] if case['output'] is None}
        self.assertEqual(refused, {'refused-invalid-p1', 'refused-invalid-p2', 'refused-invalid-g0',
                                   'refused-reserved-0x3b', 'refused-not-lmx5'})
        wrong = copy.deepcopy(document)
        case = next(c for c in wrong['cases'] if c['name'] == 'refused-reserved-0x3b')
        case['issues'] = []
        self.assertNotEqual(check_from_lmx5(wrong), [])
        wrong = copy.deepcopy(document)
        output = bytearray(decode(wrong['cases'][4]['output']))
        output[6 * 256 + 0x3b] ^= 1                       # spacing B one pad away from spacing A
        wrong['cases'][4]['output'] = encode(output)
        self.assertNotEqual(check_from_lmx5(wrong), [])

    def test_lmx3_to_lmx6_through_lmx5(self):
        document = vectors('lmx3-to-lmx6.json')
        self.assertEqual((document['via'], document['b_equals_a']), ('LMX5', True))
        self.assertEqual(check_from_lmx3(document), [])
        wrong = copy.deepcopy(document)
        output = bytearray(decode(wrong['cases'][0]['output']))
        output[2 * 256 + 0xd0 + 5] ^= 2
        wrong['cases'][0]['output'] = encode(output)
        self.assertNotEqual(check_from_lmx3(wrong), [])
        wrong = copy.deepcopy(document)
        wrong['cases'][-1]['issues'][0][1] = 3
        self.assertNotEqual(check_from_lmx3(wrong), [])

    def test_native_patterns_reach_the_firmware_format_through_the_groove_path(self):
        document = vectors('native-to-lmx6.json')
        self.assertEqual(check_natives(document), [])
        self.assertEqual(sum(case['output'] is None for case in document['cases']), 11)
        wrong = copy.deepcopy(document)
        output = bytearray(decode(wrong['cases'][0]['output']))
        output[7 * 256 + 0x100 + 9] ^= 1
        wrong['cases'][0]['output'] = encode(output)
        self.assertNotEqual(check_natives(wrong), [])
        wrong = copy.deepcopy(document)
        wrong['cases'][3]['output'] = wrong['cases'][0]['output']
        self.assertNotEqual(check_natives(wrong), [])

    def test_backend_does_not_use_the_reference_model(self):
        root = Path(__file__).resolve().parents[1]
        sources = list((root / 'volcastudio').rglob('*.py')) + list((root / 'tools').glob('*.py'))
        self.assertGreater(len(sources), 20)
        for path in sources:
            text = path.read_text(encoding='utf-8')
            for name in ('lmx6_model', 'lmx5_model', 'lmx_patterns', 'make_lmx6_vectors'):
                self.assertNotIn(name, text, path)
        self.assertNotIn('lmx6_model', sys.modules)


class LMX6EditingAndTransferTests(unittest.TestCase):
    def converted(self, case=0):
        return Pattern(5, decode(vectors('lmx5-to-lmx6.json')['cases'][case]['output']))

    def test_writers_refuse_and_keep_every_byte(self):
        pattern = self.converted()
        for function, args in ((set_lmx6_motion, (2, 3, 0, 5)), (set_lmx6_motion, (2, 3, 6, 9)),
                               (set_lmx6_motion, (2, 3, 8, 17)), (set_lmx6_motion, (2, 3, 9, 300)),
                               (set_lmx6_step_state, (2, 3, HITS, 5)), (set_lmx6_step_state, (2, 3, ECHO, 7)),
                               (set_lmx6_step_state, (2, 3, BAR_EXCLUDED, 2)),
                               (set_lmx6_step_state, (2, 3, PREDICTABILITY, 24)), (set_lmx6_step_state, (2, 3, 7, 0)),
                               (lmx6_toggle_bar, (2, 17)), (lmx6_edit_steps, (2, [17], HITS, 1))):
            with self.assertRaises(ValueError, msg=(function.__name__, args)):
                function(pattern, *args)
        raw = bytearray(pattern.data)
        number = LMX6_P1_LIMIT
        raw[2 * 256 + 0x40 + 3], raw[2 * 256 + 0x60 + 3], raw[2 * 256 + 0xc0 + 3] = number & 255, number >> 8 & 255, number >> 16
        number = LMX6_P2_LIMIT
        for index, offset in enumerate((0xd0, 0xe0, 0xf0, 0x100)):
            raw[2 * 256 + offset + 4] = number >> (8 * index) & 255
        closed = Pattern(5, bytes(raw))
        self.assertEqual([lmx6_step_state(closed, 3, 4, ECHO), lmx6_step_state(closed, 3, 5, HITS),
                          lmx6_step_state(closed, 3, 5, BAR_EXCLUDED)], [1, 1, 1])
        for function, args in ((set_lmx6_motion, (3, 4, 1, 200)), (set_lmx6_step_state, (3, 4, ECHO, 0)),
                               (set_lmx6_motion, (3, 5, 6, 3)), (lmx6_toggle_bar, (3, 5))):
            with self.assertRaises(ValueError):
                function(closed, *args)
        self.assertIs(lmx6_edit_steps(closed, 3, [4], ECHO, 1), closed)
        with self.assertRaisesRegex(ValueError, 'LMX6 is required'):
            set_lmx6_step_state(blank_pattern(LMX5_PROFILE, 0), 1, 1, HITS, 2)
        with self.assertRaisesRegex(ValueError, 'Invalid LMX6'):
            validate_lmx6(closed)

    def test_writers_change_only_their_code_and_the_echo_moves_in_knob_order(self):
        pattern = self.converted(1)
        edited = set_lmx6_step_state(pattern, 4, 9, HITS, 3)
        edited = set_lmx6_step_state(edited, 4, 9, ECHO, 5)
        edited = lmx6_toggle_bar(edited, 4, 12)
        changed = changed_offsets(pattern.data, edited.data)
        p1 = {3 * 256 + o + 8 for o in (0x40, 0x60, 0xc0)}
        p2 = {3 * 256 + o + s for o in (0xd0, 0xe0, 0xf0, 0x100) for s in (8, 11)}
        self.assertTrue(changed)
        self.assertLessEqual(changed, p1 | p2)
        self.assertEqual((step_hits(edited, 4)[8], ECHO_NAMES[step_echo_states(edited, 4)[8]]), (3, 'b.03'))
        self.assertNotEqual(bar_filter(edited, 4)[11], bar_filter(pattern, 4)[11])
        for step in range(1, 17):
            for param in range(11):
                self.assertEqual(motion_value(edited, 4, step, param), motion_value(pattern, 4, step, param))
        settings = echo_ratchet(edited, 4)
        self.assertEqual(effective_echo_ratchet(edited, 4)[8], (3, settings['spacing_b_steps'], 3))
        # One held step from A.--: left to OFF and stop; right through b.-- … b.04 and stop.
        start = set_lmx6_step_state(pattern, 2, 5, ECHO, 0)
        walk = [ECHO_NAMES[lmx6_step_state(lmx6_edit_steps(start, 2, [5], ECHO, delta), 2, 5, ECHO)]
                for delta in range(-3, 8)]
        self.assertEqual(walk, ['OFF', 'OFF', 'OFF', 'A.--', 'b.--', 'b.01', 'b.02', 'b.03', 'b.04', 'b.04', 'b.04'])
        two = lmx6_edit_steps(set_lmx6_step_state(start, 2, 6, ECHO, 3), 2, [5, 6], ECHO, 1)
        self.assertEqual([ECHO_NAMES[lmx6_step_state(two, 2, s, ECHO)] for s in (5, 6)], ['b.--', 'b.02'])
        self.assertEqual(lmx6_edit_steps(edited, 4, [1, 2, 3], ECHO, 0), edited)

    def test_a_step_on_spacing_b_sounds_the_same_while_b_equals_a(self):
        pattern = self.converted(4)                       # every spacing A index over the parts
        for part in range(1, 11):
            moved = pattern
            for step in range(1, 17):
                if lmx6_step_state(moved, part, step, ECHO) == 0:
                    moved = set_lmx6_step_state(moved, part, step, ECHO, 2)
            self.assertEqual(effective_echo_ratchet(moved, part), effective_echo_ratchet(pattern, part))
            raw = bytearray(moved.data)
            raw[(part - 1) * 256 + 0x3b] = (raw[(part - 1) * 256 + 0x3b] + 1) & 7
            other = Pattern(5, bytes(raw))
            if echo_ratchet(pattern, part)['echoes'] and 2 in step_echo_states(moved, part):
                self.assertNotEqual(effective_echo_ratchet(other, part), effective_echo_ratchet(pattern, part))

    def test_destination_profile_never_converts_implicitly(self):
        lmx5 = Pattern(0, decode(vectors('lmx5-to-lmx6.json')['cases'][0]['source']))
        with self.assertRaisesRegex(ValueError, 'LMX6 is required'):
            for_firmware(lmx5, LMX6_PROFILE)
        with self.assertRaises(ValueError):
            pattern_targets([lmx5], LMX6_PROFILE)
        lmx6, _ = convert_pattern(lmx5, LMX6_PROFILE)
        self.assertIs(for_firmware(lmx6, LMX6_PROFILE), lmx6)
        self.assertEqual(pattern_targets([lmx6], LMX6_PROFILE), [(0, lmx6)])
        with self.assertRaisesRegex(ValueError, 'LMX5 is required'):
            for_firmware(lmx6, LMX5_PROFILE)
        with self.assertRaises(ValueError):
            pattern_targets([lmx6], LMX5_PROFILE)
        self.assertIs(for_firmware(lmx5, LMX5_PROFILE), lmx5)

    def test_no_conversion_from_lmx6(self):
        lmx6 = self.converted(2)
        for target in (LMX5_PROFILE, LMX3, 'lumon-xl'):
            result, issues = convert_pattern(lmx6, target)
            self.assertIs(result, lmx6)
            self.assertEqual([issue['kind'] for issue in issues], ['no_conversion_from_lmx6'])
            self.assertIn('LMX6 cannot be converted', issues[0]['message'])
        self.assertEqual(convert_pattern(lmx6, LMX6_PROFILE), (lmx6, []))
        raw = bytearray(lmx6.data)
        raw[0x3b] = 0x08
        broken = Pattern(5, bytes(raw))
        self.assertEqual([issue['kind'] for issue in convert_pattern(broken, LMX6_PROFILE)[1]], ['invalid_source'])

    def test_lmx2_chains_through_lmx3_and_lmx5(self):
        source = blank_pattern('lumon-xl', 6)
        raw = bytearray(source.data)
        raw[2 * 256 + 0x3b] = 0x05     # LMX2 bars 1 and 3 excluded, repeated every four bars
        raw[0xa26 + 2] = 2 | 1 << 3    # two echoes at 1/16 (LMX3 index 1)
        source = Pattern(6, bytes(raw))
        lmx6, issues = convert_pattern(source, LMX6_PROFILE)
        self.assertEqual((issues, lmx6.pattern_format), ([], 'LMX6'))
        self.assertEqual(bar_filter(lmx6, 3), bar_filter(source, 3))
        settings = echo_ratchet(lmx6, 3)
        self.assertEqual((settings['echoes'], settings['spacing_name'], settings['spacing_b_name']), (2, '1/16', '1/16'))

    def test_grooves_change_only_microtiming_bytes_of_lmx6(self):
        source = Pattern(5, decode(vectors('lmx6-decode.json')['cases'][3]['pattern']))
        catalog = grooves.load_catalog(firmware=LMX6_PROFILE)
        template = catalog.templates[0]
        patched = grooves.apply_pattern(source, {3: template.id}, catalog, firmware=LMX6_PROFILE)
        timing = {0xa30, 0xa31, 0x0c + 2 * 2, 0x0d + 2 * 2} | {2 * 256 + o for o in (0x26, 0x27, 0x38, 0x3a, 0x3c, 0x3d, 0x3e, 0x3f)}
        changed = changed_offsets(source.data, patched.data)
        self.assertTrue(changed)
        self.assertLessEqual(changed, timing)
        self.assertEqual(microtiming(patched, 3), template.microtiming)
        for part in range(1, 11):
            self.assertEqual((bar_filter(patched, part), step_echo_states(patched, part), step_hits(patched, part),
                              echo_ratchet(patched, part)),
                             (bar_filter(source, part), step_echo_states(source, part), step_hits(source, part),
                              echo_ratchet(source, part)))
        lmx5 = Pattern(5, decode(vectors('lmx5-to-lmx6.json')['cases'][0]['source']))
        with self.assertRaisesRegex(ValueError, 'never convert formats'):
            grooves.apply_pattern(lmx5, {3: template.id}, catalog, firmware=LMX6_PROFILE)

    def test_saved_bank_keeps_lmx6_bytes(self):
        pattern = self.converted(3)
        with tempfile.TemporaryDirectory() as tmp:
            path = save_bank(Path(tmp) / 'lmx6.vspatterns', [pattern, blank_pattern(LMX5_PROFILE, 1)])
            self.assertEqual(load_bank(path), [pattern, blank_pattern(LMX5_PROFILE, 1)])


class LMX6InspectorTests(unittest.TestCase):
    def test_summary_shows_the_panel_word_of_every_step_and_both_spacings(self):
        pattern = Pattern(0, decode(vectors('lmx6-decode.json')['cases'][3]['pattern']))
        summary = predictability_summary(pattern)
        for part in range(1, 11):
            settings = echo_ratchet(pattern, part)
            words = ' '.join(ECHO_NAMES[e] for e in step_echo_states(pattern, part))
            self.assertIn(f'part {part}: Echo {settings["echoes"]} · A {settings["spacing_name"]} · '
                          f'B {settings["spacing_b_name"]} · Ratchet {settings["hits"]}; steps {words}', summary)
        edges = Pattern(0, decode(vectors('lmx6-decode.json')['cases'][-1]['pattern']))
        self.assertIn('invalid LMX6', predictability_summary(edges))
        blank = predictability_summary(blank_pattern(LMX6_PROFILE, 0))
        self.assertIn('part 10: Echo 0 · A 1/32 · B 1/32 · Ratchet 1; steps ' + ' '.join(['A.--'] * 16), blank)
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            config = Config(*(root / name for name in ('config', 'data', 'state', 'cache', 'packs', 'syro')))
            workspace = Workspace(config)
            workspace.set_bank([pattern, Pattern(1, edges.data)], 'vectors')
            rows = workspace.describe_bank()['patterns']
        part = rows[0]['parts'][3]
        self.assertEqual(part['bars'], ''.join('X' if b else '0' for b in bar_filter(pattern, 4)))
        self.assertEqual(part['echo_states'], [ECHO_NAMES[e] for e in step_echo_states(pattern, 4)])
        self.assertEqual(part['hits_steps'], list(step_hits(pattern, 4)))
        self.assertEqual((part['echo_spacing'], part['echo_spacing_b']),
                         (echo_ratchet(pattern, 4)['spacing_name'], echo_ratchet(pattern, 4)['spacing_b_name']))
        # LMX6 is now the public profile (owner's decision): an LMX6 memory is restorable (was []).
        self.assertEqual(rows[0]['compatible_profiles'], [LMX6_PROFILE])
        self.assertIn('error', rows[1])


class PatchPatternFormatLMX6Tests(unittest.TestCase):
    """tools/make_lumon_patch.py: LMX6 is counted and declarable; it never passes as LMX5, nor LMX5 as LMX6."""

    @staticmethod
    def tool():
        import importlib.util
        path = Path(__file__).resolve().parents[1] / 'tools/make_lumon_patch.py'
        spec = importlib.util.spec_from_file_location('patch_tool_lmx6_under_test', path)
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
        self.assertIn('LMX6', tool.PATTERN_MARKERS)
        self.assertEqual(tool.check_pattern_format(self.image(b'LMX6', b'LMX6', b'LMX6'), 'LMX6_EXPERIMENTAL')['LMX6'], 3)
        self.assertEqual(tool.check_pattern_format(self.image(b'LMX5'), 'LMX5_EXPERIMENTAL')['LMX6'], 0)
        for image, declared in ((self.image(b'LMX6'), 'LMX5'), (self.image(b'LMX5'), 'LMX6'),
                                (self.image(b'LMX5', b'LMX6'), 'LMX6'), (self.image(b'LMX6', b'LMX3'), 'LMX6'),
                                (self.image(), 'LMX6'), (self.image(b'LMX6'), 'LMX4')):
            with self.assertRaises(ValueError, msg=(declared,)):
                tool.check_pattern_format(image, declared)


if __name__ == '__main__':
    unittest.main()

"""Bank conversion to the DataBeat OS 1.1 pattern format (LMX6) and the LMX6 public profile.

Expected bytes come from the golden vectors in tests/data/lmx5 and tests/data/lmx6
(pinned by SHA-256 in test_pattern_lmx5/test_pattern_lmx6), or from the format
contracts in pattern_format's docstring applied to those vectors by hand (Echo
spacing A in bits 3–5 of byte 0xa26+part, spacing B in bits 0–2 of byte 0x3b of
an LMX6 part). Problems that must be listed are put into the patterns here, at
known places, from the same contracts. Synthetic patterns only; no Korg bytes.
"""
import copy
import importlib.util
import inspect
import io
import re
import tempfile
import unittest
import zipfile
from pathlib import Path

from test_pattern_lmx5 import vectors as vectors5
from test_pattern_lmx6 import decode, model_conversion_issues, studio_conversion_issues, vectors as vectors6
from volcastudio import lumon_build, updater_codec
from volcastudio.config import Config
from volcastudio.grooves import GROOVE_FORMATS, load_catalog
from volcastudio.pattern_conversion import convert_pattern
from volcastudio.pattern_format import (LMX3_SPACING_NAMES, LMX6_P1_LIMIT, LMX6_SPACING_NAMES, P2_LIMIT, convert_native,
                                        echo_ratchet, validate_lmx6)
from volcastudio.pattern_transfer import pattern_targets
from volcastudio.patterns import (FILTER_BARS, FIRMWARE_LABELS, LMX5_PROFILE, LMX6_PROFILE, PATTERN_PROFILE, Pattern,
                                  blank_pattern, load_bank, save_bank)
from volcastudio.wmc import workspace as browser_workspace
from volcastudio.wmc.workspace import Workspace

try:
    from volcastudio import bank_conversion
except ImportError:      # the untouched base has no bank conversion: every test below fails on an assertion
    bank_conversion = None

ROOT = Path(__file__).resolve().parents[1]
WEB = Path(browser_workspace.__file__).with_name('web')   # the Browser App page
LMX3 = 'lumon-xl-internal'
OPTIONS = ('1/32', '1/16t', '1/16', '1/8t', '1/8', '1/8.', '1/4', '1/2')   # the LMX6 table, pads 1–8


def native_case(name):
    case = next(c for c in vectors6('native-to-lmx6.json')['cases'] if c['name'] == name)
    return decode(case['source']), (decode(case['output']) if case['output'] else None)


def case_of(document, name):
    return next(c for c in document['cases'] if c['name'] == name)


def with_spacing(data, part, index):
    """Bits 3–5 of byte 0xa26+part (1–10) set to ``index``; every other bit kept."""
    raw = bytearray(data)
    raw[0xa26 + part - 1] = (raw[0xa26 + part - 1] & 0xc7) | (index << 3)
    return bytes(raw)


def with_lmx6_spacing(data, part, index):
    """LMX6 spacing A and B of a part both set to ``index`` (contract: B in bits 0–2 of 0x3b)."""
    raw = bytearray(with_spacing(data, part, index))
    raw[(part - 1) * 256 + 0x3b] = (raw[(part - 1) * 256 + 0x3b] & 0xf8) | index
    return bytes(raw)


def poke(data, *writes):
    raw = bytearray(data)
    for offset, value in writes:
        raw[offset] = value
    return bytes(raw)


def cell(part, step, row):
    """Offset of a motion row cell (part and step from 1)."""
    return (part - 1) * 256 + 0x40 + 16 * row + step - 1


def bad_native():
    """native-6500 with four cells that DataBeat OS 1.1 cannot format, in four different row groups."""
    source, _ = native_case('native-6500')
    data = poke(source, (cell(1, 2, 6), 5), (cell(1, 2, 0), 100), (cell(4, 16, 9), 9), (cell(10, 1, 12), 17))
    expected = [('noncanonical_motion', 1, 2, 3, 5), ('noncanonical_motion', 1, 2, 0, 100),
                ('unrepresentable_p2_cell', 4, 16, 6, 9), ('unrepresentable_p2_cell', 10, 1, 9, 17)]
    return data, expected


def issue_rows(issues, *keys):
    return [tuple(issue.get(key) for key in keys) for issue in issues]


class BankCase(unittest.TestCase):
    def setUp(self):
        self.assertIsNotNone(bank_conversion, 'volcastudio.bank_conversion does not exist')


class SourcesAndLabelsTests(BankCase):
    def test_target_kinds_and_user_labels(self):
        self.assertEqual(bank_conversion.TARGET, 'databeat-os-1.1-lmx6')
        korg, _ = native_case('native-6500')
        lab = bytearray(blank_pattern(LMX5_PROFILE, 6).data)
        lab[0xa20:0xa24] = b'LMX4'
        patterns = {'korg': Pattern(0, korg), 'lmx2': blank_pattern('lumon-xl', 1), 'lmx3': blank_pattern(LMX3, 2),
                    'lmx5': blank_pattern(LMX5_PROFILE, 3), 'lmx6': blank_pattern(LMX6_PROFILE, 4),
                    'empty': Pattern(5, b'\xff' * 0xa40), 'unsupported': Pattern(6, bytes(lab))}
        for kind, pattern in patterns.items():
            self.assertEqual(bank_conversion.source_kind(pattern), kind)
        for marker in (b'LUM1', b'LMX1'):
            self.assertEqual(bank_conversion.source_kind(Pattern(7, poke(korg, *zip(range(0xa20, 0xa24), marker)))),
                             'unsupported')
        labels = bank_conversion.SOURCE_LABELS
        self.assertEqual(set(labels), set(patterns))
        self.assertEqual(labels['lmx2'], 'earlier XL firmware (LMX2)')
        spec = importlib.util.spec_from_file_location('name_check_labels', ROOT / 'tools/check_product_name.py')
        names = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(names)
        for label in labels.values():
            self.assertTrue(label and label.strip() == label)
            self.assertIsNone(names.NAMES.search(label), label)      # no internal or edition name
            self.assertEqual(list(names.violations(label, set())), [], label)


class ConversionAgainstVectorsTests(BankCase):
    def test_korg_patterns_become_what_the_firmware_formats(self):
        names = ('native-6500', 'native-6501', 'native-low-eg-slice-values')
        bank = [Pattern(slot, native_case(name)[0]) for slot, name in enumerate(names)]
        bank.append(Pattern(None, native_case(names[0])[0]))
        plans = bank_conversion.plan(bank)
        self.assertEqual([(p.slot, p.source, p.status, p.issues, p.choices) for p in plans],
                         [(p.slot, 'korg', 'ready', (), ()) for p in bank])
        result = bank_conversion.convert(bank)
        expected = [native_case(name)[1] for name in names] + [native_case(names[0])[1]]
        self.assertEqual([(p.slot, p.data) for p in result.patterns],
                         [(p.slot, data) for p, data in zip(bank, expected)])
        self.assertEqual([(r.slot, r.source, r.status, r.issues) for r in result.results],
                         [(p.slot, 'korg', 'converted', ()) for p in bank])

    def test_lmx2_reaches_the_same_lmx6_as_the_korg_vectors(self):
        names = ('native-6500', 'native-6501', 'native-low-eg-slice-values')
        bank = [convert_native(Pattern(slot, native_case(name)[0])) for slot, name in enumerate(names)]
        self.assertEqual({bank_conversion.source_kind(p) for p in bank}, {'lmx2'})
        result = bank_conversion.convert(bank)
        self.assertEqual([p.data for p in result.patterns], [native_case(name)[1] for name in names])
        self.assertEqual({r.status for r in result.results}, {'converted'})

    def test_lmx3_vectors(self):
        document = vectors6('lmx3-to-lmx6.json')
        bank = [Pattern(slot, decode(case['source'])) for slot, case in enumerate(document['cases'])]
        result = bank_conversion.convert(bank)
        for slot, case in enumerate(document['cases']):
            if case['output'] is not None:
                self.assertEqual(result.patterns[slot].data, decode(case['output']), case['name'])
                self.assertEqual(result.results[slot].status, 'converted')
        # refused-spacing-5: the only problem is part 3's dotted 1/4, so it waits for a choice.
        refused = case_of(document, 'refused-spacing-5')
        slot = document['cases'].index(refused)
        plan = bank_conversion.plan(bank)[slot]
        self.assertEqual(plan.status, 'needs_choice')
        self.assertEqual(studio_conversion_issues(plan.issues), model_conversion_issues(refused['issues']))
        self.assertEqual(plan.choices, (bank_conversion.SpacingChoice(slot, 3, '1/4.', OPTIONS),))
        self.assertIs(result.patterns[slot], bank[slot])
        self.assertEqual(result.results[slot].status, 'skipped_needs_choice')

    def test_lmx5_vectors_convert_or_are_refused_with_the_model_issues(self):
        document = vectors6('lmx5-to-lmx6.json')
        cases = [case for case in document['cases'] if case['name'] != 'refused-not-lmx5']
        bank = [Pattern(slot, decode(case['source'])) for slot, case in enumerate(cases)]
        plans = bank_conversion.plan(bank)
        result = bank_conversion.convert(bank)
        for slot, case in enumerate(cases):
            if case['output'] is None:
                self.assertEqual((plans[slot].status, result.results[slot].status), ('refused', 'refused'))
                self.assertEqual(studio_conversion_issues(result.results[slot].issues),
                                 model_conversion_issues(case['issues']), case['name'])
                self.assertIs(result.patterns[slot], bank[slot])
            else:
                self.assertEqual((plans[slot].status, result.patterns[slot].data), ('ready', decode(case['output'])))


class MixedBankTests(BankCase):
    def bank(self):
        lmx3 = vectors6('lmx3-to-lmx6.json')
        lmx5 = vectors6('lmx5-to-lmx6.json')
        lab = bytearray(blank_pattern(LMX5_PROFILE, 6).data)
        lab[0xa20:0xa24] = b'LMX4'
        lum = bytearray(native_case('native-6500')[0])
        lum[0xa20:0xa24] = b'LUM1'
        return [
            Pattern(0, native_case('native-6500')[0]),
            convert_native(Pattern(1, native_case('native-6501')[0])),
            Pattern(2, decode(lmx3['cases'][0]['source'])),
            Pattern(None, native_case('native-low-eg-slice-values')[0]),
            Pattern(3, decode(lmx5['cases'][0]['source'])),
            Pattern(4, decode(lmx5['cases'][1]['output'])),
            Pattern(5, b'\xff' * 0xa40),
            Pattern(6, bytes(lab)),
            Pattern(7, decode(case_of(lmx3, 'refused-spacing-5')['source'])),
            Pattern(8, native_case('native-noncanonical-row0')[0]),
            Pattern(9, bytes(lum)),
        ], [native_case('native-6500')[1], native_case('native-6501')[1], decode(lmx3['cases'][0]['output']),
            native_case('native-low-eg-slice-values')[1], decode(lmx5['cases'][0]['output'])]

    def test_every_memory_converted_kept_or_listed_in_order(self):
        bank, converted = self.bank()
        before = list(bank)
        datas = [p.data for p in bank]
        plans = bank_conversion.plan(bank)
        self.assertEqual([(p.slot, p.source, p.status) for p in plans], [
            (0, 'korg', 'ready'), (1, 'lmx2', 'ready'), (2, 'lmx3', 'ready'), (None, 'korg', 'ready'),
            (3, 'lmx5', 'ready'), (4, 'lmx6', 'already_latest'), (5, 'empty', 'empty'),
            (6, 'unsupported', 'refused'), (7, 'lmx3', 'needs_choice'), (8, 'korg', 'refused'),
            (9, 'unsupported', 'refused')])
        result = bank_conversion.convert(bank)
        self.assertEqual([(r.slot, r.source, r.status) for r in result.results], [
            (0, 'korg', 'converted'), (1, 'lmx2', 'converted'), (2, 'lmx3', 'converted'), (None, 'korg', 'converted'),
            (3, 'lmx5', 'converted'), (4, 'lmx6', 'unchanged'), (5, 'empty', 'unchanged'),
            (6, 'unsupported', 'refused'), (7, 'lmx3', 'skipped_needs_choice'), (8, 'korg', 'refused'),
            (9, 'unsupported', 'refused')])
        self.assertIsNot(result.patterns, bank)
        self.assertEqual([p.slot for p in result.patterns], [p.slot for p in bank])
        self.assertEqual([p.data for p in result.patterns[:5]], converted)
        for index in range(5, 11):
            self.assertIs(result.patterns[index], bank[index])          # untouched: the very same bytes
        for pattern in result.patterns[:5]:
            validate_lmx6(pattern)
            self.assertEqual(pattern.firmware, LMX6_PROFILE)
        self.assertEqual(bank, before)                                  # input list and patterns not mutated
        self.assertEqual([p.data for p in bank], datas)
        self.assertTrue(all(a is b for a, b in zip(bank, before)))
        self.assertEqual(bank_conversion.plan(bank), plans)              # pure: same answer again
        for index in (7, 9, 10):
            self.assertTrue(result.results[index].issues)
        self.assertEqual([i['kind'] for i in result.results[7].issues], ['unsupported_source'])
        self.assertEqual([i['kind'] for i in result.results[10].issues], ['unsupported_source'])
        self.assertEqual([i['part'] for i in result.results[8].issues], [3])
        with tempfile.TemporaryDirectory() as tmp:
            saved = save_bank(Path(tmp) / 'converted.vspatterns', result.patterns)
            self.assertEqual(load_bank(saved), result.patterns)

    def test_choices_are_not_mutated_and_nothing_is_applied_twice(self):
        bank, _ = self.bank()
        choices = {(7, 3): '1/2'}
        kept = copy.deepcopy(choices)
        first = bank_conversion.convert(bank, choices)
        second = bank_conversion.convert(bank, choices)
        self.assertEqual(choices, kept)
        self.assertEqual(first, second)
        self.assertEqual(first.results[8].status, 'converted')

    def test_a_bank_must_be_a_list_of_patterns_with_unique_slots(self):
        for wrong in ([], [blank_pattern(LMX3, 1), blank_pattern(LMX3, 1)], [b'PTST']):
            with self.assertRaises(ValueError):
                bank_conversion.plan(wrong)
            with self.assertRaises(ValueError):
                bank_conversion.convert(wrong)


class EveryProblemListedTests(BankCase):
    def assert_refused(self, pattern, expected, keys=('kind', 'part', 'step')):
        plan, = bank_conversion.plan([pattern])
        result = bank_conversion.convert([pattern])
        self.assertEqual((plan.status, plan.choices), ('refused', ()))
        self.assertEqual(issue_rows(plan.issues, *keys), expected)
        self.assertEqual(result.results[0].issues, plan.issues)
        self.assertEqual(result.results[0].status, 'refused')
        self.assertIs(result.patterns[0], pattern)
        location = 'Current snapshot' if pattern.slot is None else f'Memory {pattern.slot + 1}'
        for issue in plan.issues:
            self.assertEqual(issue['slot'], pattern.slot)
            self.assertTrue(issue['message'].startswith(location + ': '), issue['message'])

    def test_korg_pattern_lists_every_cell(self):
        data, expected = bad_native()
        self.assert_refused(Pattern(4, data), expected, ('kind', 'part', 'step', 'param', 'raw'))

    def test_lmx3_spacings_and_cells_are_all_listed_and_no_choice_is_offered(self):
        case = case_of(vectors5('lmx3-to-lmx5.json'), 'refused-spacings-and-cells')
        expected = [(i['kind'], i['part'] + 1, i['step'] + 1 if 'step' in i else None) for i in case['issues']]
        self.assertIn('spacing_without_equivalent', {row[0] for row in expected})
        self.assert_refused(Pattern(None, decode(case['source'])), expected)

    def test_lmx2_problems_of_every_step_of_the_chain(self):
        lmx2 = convert_native(Pattern(2, native_case('native-6500')[0])).data
        # Reserved bar bits in parts 2 and 7, dotted 1/4 in part 4, a level cell 5 in part 9 step 5.
        data = poke(lmx2, (1 * 256 + 0x3b, 0x31), (6 * 256 + 0x3b, 0x80), (0xa26 + 3, 2 | 5 << 3),
                    (cell(9, 5, 0), 5))
        self.assert_refused(Pattern(2, data), [('reserved_bar_bits', 2, None), ('reserved_bar_bits', 7, None),
                                               ('spacing_without_equivalent', 4, None), ('noncanonical_motion', 9, 5)])
        # Two packed motion codes above 129^3 - 1, reserved bar bits in part 5, one bar in part 6.
        raw = bytearray(lmx2)
        for part, step in ((1, 1), (10, 16)):
            base = (part - 1) * 256
            raw[base + 0xa0 + step - 1] = raw[base + 0xb0 + step - 1] = 0xff
            raw[base + 0x110 + step - 1] |= 0x3f
        data = poke(bytes(raw), (4 * 256 + 0x3b, 0x10), (0xa26 + 5, 7 << 3))
        self.assert_refused(Pattern(2, data), [('invalid_lmx2_motion', 1, 1), ('invalid_lmx2_motion', 10, 16),
                                               ('reserved_bar_bits', 5, None), ('spacing_without_equivalent', 6, None)])

    def test_lmx5_problems_are_all_listed(self):
        source = decode(vectors6('lmx5-to-lmx6.json')['cases'][0]['source'])
        writes = [(1 * 256 + 0x3b, 1), (4 * 256 + 0x3b, 3)]
        writes += [(6 * 256 + offset + 10, 0xff) for offset in (0xd0, 0xe0, 0xf0, 0x100)]   # P2 >= 5 * 394618225
        self.assertGreaterEqual(0xffffffff, P2_LIMIT)
        self.assert_refused(Pattern(3, poke(source, *writes)), [('reserved_0x3b', 2, None), ('reserved_0x3b', 5, None),
                                                               ('invalid_p2_code', 7, 11)])

    def test_damaged_lmx6_is_listed_and_kept(self):
        data = native_case('native-6500')[1]
        number = LMX6_P1_LIMIT                       # first invalid P1 code, part 3 step 4
        base = 2 * 256
        data = poke(data, (base + 0x40 + 3, number & 255), (base + 0x60 + 3, number >> 8 & 255),
                    (base + 0xc0 + 3, number >> 16), (7 * 256 + 0x3b, 0x08))
        self.assert_refused(Pattern(5, data), [('invalid_p1_code', 3, 4), ('spacing_b_high_bits', 8, None)])

    def test_unsupported_formats_are_kept(self):
        for marker in (b'LUM1', b'LMX1', b'LMX4', b'LMX9'):
            data = poke(blank_pattern(LMX3, 0).data, *zip(range(0xa20, 0xa24), marker))
            self.assert_refused(Pattern(0, data), [('unsupported_source', None, None)])


# What a user must never read in a problem (regia's addendum, round 2): the internal format names (LMX2…LMX6, LUM…),
# byte offsets and bit/byte/code/cell jargon of the format contracts.
INTERNAL_WORDS = re.compile(r'LMX\d|LUM\d|lu' + r'mon|0x[0-9a-f]+|\bbits?\b|\bbytes?\b|\bcodes?\b|\bcells?\b|\bP[12]\b|'
                            r'\brow\b|\bwindow\b|\btable\b', re.I)


def problem_bank():
    """One memory for every problem the conversion to DataBeat OS 1.1 can list (the builders of EveryProblemListedTests)."""
    native, _ = bad_native()
    lmx3 = case_of(vectors5('lmx3-to-lmx5.json'), 'refused-spacings-and-cells')
    lmx2 = convert_native(Pattern(2, native_case('native-6500')[0])).data
    lmx2_a = poke(lmx2, (1 * 256 + 0x3b, 0x31), (0xa26 + 3, 2 | 5 << 3), (cell(9, 5, 0), 5))
    raw = bytearray(lmx2)
    for part, step in ((1, 1), (10, 16)):
        base = (part - 1) * 256
        raw[base + 0xa0 + step - 1] = raw[base + 0xb0 + step - 1] = 0xff
        raw[base + 0x110 + step - 1] |= 0x3f
    lmx5 = decode(vectors6('lmx5-to-lmx6.json')['cases'][0]['source'])
    lmx5 = poke(lmx5, (1 * 256 + 0x3b, 1), *[(6 * 256 + offset + 10, 0xff) for offset in (0xd0, 0xe0, 0xf0, 0x100)])
    lmx6, number, base = native_case('native-6500')[1], LMX6_P1_LIMIT, 2 * 256
    lmx6 = poke(lmx6, (base + 0x40 + 3, number & 255), (base + 0x60 + 3, number >> 8 & 255),
                (base + 0xc0 + 3, number >> 16), (7 * 256 + 0x3b, 0x08))
    lmx4 = poke(blank_pattern(LMX3, 0).data, *zip(range(0xa20, 0xa24), b'LMX4'))
    lum1 = poke(blank_pattern(LMX3, 0).data, *zip(range(0xa20, 0xa24), b'LUM1'))
    choice = with_spacing(with_spacing(blank_pattern(LMX3, 3).data, 3, 5), 7, 7)   # 1/4. and one bar only
    return [Pattern(0, native), Pattern(None, decode(lmx3['source'])), Pattern(2, lmx2_a), Pattern(1, bytes(raw)),
            Pattern(4, lmx5), Pattern(5, lmx6), Pattern(6, lmx4), Pattern(7, lum1), Pattern(3, choice)]


class UserWordsTests(BankCase):
    """Regia's addendum (round 2): every problem is worded once, in the backend, for the user of both apps."""

    def test_every_issue_has_plain_words_and_the_memory_only_in_the_message(self):
        plans = bank_conversion.plan(problem_bank())
        self.assertEqual([item.status for item in plans], ['refused'] * 8 + ['needs_choice'])
        kinds = set()
        for item in plans:
            self.assertTrue(item.issues, item)
            location = 'Current snapshot' if item.slot is None else f'Memory {item.slot + 1}'
            for issue in item.issues:
                kinds.add(issue['kind'])
                text = issue.get('text')
                self.assertIsInstance(text, str, issue)
                self.assertIsNone(INTERNAL_WORDS.search(text), text)
                self.assertNotIn('Memory', text)
                self.assertNotIn('snapshot', text)
                self.assertTrue(text[0].isupper() and text.endswith('.'), text)
                # The message is the same words after the memory (for lists that mix memories).
                self.assertEqual(issue['message'], f'{location}: {text[0].lower()}{text[1:]}')
        self.assertEqual(kinds, {'noncanonical_motion', 'unrepresentable_p2_cell', 'spacing_without_equivalent',
                                 'reserved_bar_bits', 'invalid_lmx2_motion', 'reserved_0x3b', 'invalid_p2_code',
                                 'invalid_p1_code', 'spacing_b_high_bits', 'unsupported_source'})
        result = bank_conversion.convert(problem_bank())
        self.assertEqual([r.issues for r in result.results][:8], [item.issues for item in plans][:8])

    def test_the_spacing_problem_reads_the_same_as_in_the_desktop_app_of_round_1(self):
        item = bank_conversion.plan([problem_bank()[-1]])[0]
        self.assertEqual([issue.get('text') for issue in item.issues],
                         ['Part 3: Echo spacing 1/4. has no equivalent in DataBeat OS 1.1.',
                          'Part 7: Echo spacing 1 bar has no equivalent in DataBeat OS 1.1.'])
        self.assertEqual(item.issues[0]['message'], 'Memory 4: part 3: Echo spacing 1/4. has no equivalent in DataBeat OS 1.1.')
        # Steps are named with their part; problems of the whole memory have no part.
        texts = {}
        for item in bank_conversion.plan(problem_bank()):
            for issue in item.issues:
                texts.setdefault(issue['kind'], issue['text'])      # the first of each kind
        self.assertTrue(texts['invalid_lmx2_motion'].startswith('Part 1, step 1: '), texts['invalid_lmx2_motion'])
        self.assertTrue(texts['reserved_bar_bits'].startswith('Part 2: '), texts['reserved_bar_bits'])
        self.assertFalse(texts['unsupported_source'].startswith('Part'), texts['unsupported_source'])

    def test_factory_refusals_use_the_same_words(self):
        korg_wav, patch = lumon_build.synthetic_case()           # both factory windows erased
        with lumon_build.override(patch):
            with self.assertRaises(bank_conversion.FactoryBankError) as caught:
                bank_conversion.factory_bank(korg_wav)
        for slot, issue in enumerate(caught.exception.issues):
            self.assertIsNone(INTERNAL_WORDS.search(issue.get('text', 'missing text 0x0')), issue)
            self.assertEqual(issue['message'], f'Memory {slot + 1}: {issue["text"][0].lower()}{issue["text"][1:]}')
            self.assertIn(issue['message'], str(caught.exception))


class SpacingChoiceTests(BankCase):
    """Owner's decision S1: dotted 1/4 and one bar wait for an explicit LMX6 spacing per part, never a default."""

    def source(self):
        case = vectors6('lmx3-to-lmx6.json')['cases'][0]
        data = decode(case['source'])
        return with_spacing(with_spacing(data, 2, 5), 9, 7)      # part 2 dotted 1/4, part 9 one bar

    def expected(self, choice2, choice9):
        """The chain on the same pattern with an equivalent spacing, then the chosen pads written as A and B."""
        data = decode(vectors6('lmx3-to-lmx6.json')['cases'][0]['source'])
        equivalent, issues = convert_pattern(Pattern(3, with_spacing(with_spacing(data, 2, 0), 9, 0)), LMX6_PROFILE)
        self.assertEqual(issues, [])
        out = with_lmx6_spacing(equivalent.data, 2, OPTIONS.index(choice2))
        return with_lmx6_spacing(out, 9, OPTIONS.index(choice9))

    def test_plan_lists_each_part_with_every_option_and_no_default(self):
        pattern = Pattern(3, self.source())
        plan, = bank_conversion.plan([pattern])
        self.assertEqual((plan.source, plan.status), ('lmx3', 'needs_choice'))
        self.assertEqual(plan.choices, (bank_conversion.SpacingChoice(3, 2, '1/4.', OPTIONS),
                                        bank_conversion.SpacingChoice(3, 9, '1 bar', OPTIONS)))
        self.assertEqual(LMX6_SPACING_NAMES, OPTIONS)
        self.assertEqual(issue_rows(plan.issues, 'kind', 'part', 'spacing'),
                         [('spacing_without_equivalent', 2, 5), ('spacing_without_equivalent', 9, 7)])
        self.assertEqual((LMX3_SPACING_NAMES[5], LMX3_SPACING_NAMES[7]), ('1/4.', '1 bar'))
        fields = set(bank_conversion.SpacingChoice.__dataclass_fields__)
        self.assertEqual(fields, {'slot', 'part', 'current', 'options'})

    def test_without_a_choice_for_every_part_the_memory_stays_byte_identical(self):
        pattern = Pattern(3, self.source())
        other = Pattern(4, native_case('native-6500')[0])
        for choices in (None, {}, {(3, 2): '1/4'}, {(3, 9): '1/2'}):
            result = bank_conversion.convert([pattern, other], choices)
            self.assertIs(result.patterns[0], pattern, choices)
            self.assertEqual(result.results[0].status, 'skipped_needs_choice')
            missing = {2, 9} - {part for _, part in (choices or {})}
            self.assertEqual({issue['part'] for issue in result.results[0].issues}, missing)
            self.assertEqual(result.patterns[1].data, native_case('native-6500')[1])

    def test_the_chosen_spacing_is_applied_and_nothing_else(self):
        pattern = Pattern(3, self.source())
        result = bank_conversion.convert([pattern], {(3, 2): '1/4', (3, 9): '1/16t'})
        self.assertEqual(result.results[0], bank_conversion.MemoryResult(3, 'lmx3', 'converted', ()))
        converted = result.patterns[0]
        self.assertEqual((converted.slot, converted.data), (3, self.expected('1/4', '1/16t')))
        for part, name in ((2, '1/4'), (9, '1/16t')):
            settings = echo_ratchet(converted, part)
            self.assertEqual((settings['spacing_name'], settings['spacing_b_name']), (name, name))
        for name in OPTIONS:                       # every option, part 9; part 2 fixed
            result = bank_conversion.convert([pattern], {(3, 2): '1/2', (3, 9): name})
            self.assertEqual(result.patterns[0].data, self.expected('1/2', name), name)
        # A choice that an LMX3 spacing also has gives what that LMX3 spacing gives through the vetted chain.
        data = decode(vectors6('lmx3-to-lmx6.json')['cases'][0]['source'])
        for name in ('1/32', '1/16', '1/8', '1/8.', '1/4', '1/2'):
            old = LMX3_SPACING_NAMES.index(name)
            plain, issues = convert_pattern(Pattern(3, with_spacing(with_spacing(data, 2, old), 9, old)), LMX6_PROFILE)
            self.assertEqual(issues, [])
            chosen = bank_conversion.convert([pattern], {(3, 2): name, (3, 9): name}).patterns[0]
            self.assertEqual(chosen.data, plain.data, name)

    def test_lmx2_and_the_current_snapshot_choose_the_same_way(self):
        source, golden = native_case('native-6501')
        lmx2 = convert_native(Pattern(None, source))
        pattern = Pattern(None, with_spacing(poke(lmx2.data, (0xa26, 3)), 1, 7))   # three echoes, one bar
        plan, = bank_conversion.plan([pattern])
        self.assertEqual((plan.source, plan.status, plan.choices),
                         ('lmx2', 'needs_choice', (bank_conversion.SpacingChoice(None, 1, '1 bar', OPTIONS),)))
        result = bank_conversion.convert([pattern], {(None, 1): '1/2'})
        self.assertEqual(result.patterns[0].data, with_lmx6_spacing(poke(golden, (0xa26, 3)), 1, 7))
        self.assertEqual(result.results[0].status, 'converted')

    def test_choices_that_are_not_asked_or_not_offered_are_refused(self):
        pattern = Pattern(3, self.source())
        refused = Pattern(5, bad_native()[0])
        bank = [pattern, refused, Pattern(None, native_case('native-6500')[0])]
        for choices in ({(3, 2): '1/4.'}, {(3, 9): '1 bar'}, {(3, 2): ''}, {(3, 2): 6}, {(3, 3): '1/4'},
                        {(2, 2): '1/4'}, {(5, 1): '1/4'}, {(None, 2): '1/4'}, {(3, 2): '1/4', (3, 9): None},
                        [((3, 2), '1/4')]):
            with self.assertRaises(ValueError, msg=choices):
                bank_conversion.convert(bank, choices)
        self.assertEqual(pattern.data, self.source())


class FactoryBankTests(BankCase):
    """Owner's decision S2, on the synthetic updater only (lumon_build.synthetic_case)."""
    GOOD = ('native-6500', 'native-6501', 'native-low-eg-slice-values')

    def sources(self):
        return [native_case(self.GOOD[slot % 3])[0] for slot in range(10)]

    def test_factory_window_and_extension_window_each_pinned_to_their_own_source(self):
        # Two windows that used to end together, each pinned to where it comes from.
        # Factory window: the decoded Korg 1.42 image keeps its ten factory patterns, 0xa40 bytes each, one after the
        # other from 0x109a0. Extension window (tools/make_lumon_patch.py EXTENSION): the region DataBeat OS's own
        # code may occupy; it starts at the same offset and, since the second ROM bank of 14 November 2026, ends at
        # 0x1d780, beyond the factory window.
        spec = importlib.util.spec_from_file_location('patch_tool_factory', ROOT / 'tools/make_lumon_patch.py')
        tool = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(tool)
        self.assertEqual(tuple(getattr(lumon_build, name, None) for name in
                               ('FACTORY_PATTERNS_OFFSET', 'FACTORY_PATTERN_COUNT', 'FACTORY_PATTERN_SIZE')),
                         (0x109a0, 10, 0xa40))
        self.assertEqual(tool.EXTENSION, (0x109a0, 0x1d780))

    def test_rebuilt_from_the_updater_as_bytes_wav_path_or_zip(self):
        sources = self.sources()
        korg_wav, patch = lumon_build.synthetic_case(factory_patterns=sources)
        image = updater_codec.decode(korg_wav).binary()
        self.assertEqual([image[0x109a0 + k * 0xa40:0x109a0 + (k + 1) * 0xa40] for k in range(10)], sources)
        expected = [Pattern(slot, native_case(self.GOOD[slot % 3])[1]) for slot in range(10)]
        with tempfile.TemporaryDirectory() as tmp, lumon_build.override(patch):
            wav = Path(tmp) / 'synthetic.wav'
            wav.write_bytes(korg_wav)
            archive = Path(tmp) / 'synthetic.zip'
            with zipfile.ZipFile(archive, 'w') as out:
                out.writestr('synthetic/synthetic.wav', korg_wav)
            for given in (korg_wav, bytearray(korg_wav), wav, str(wav), archive, archive.read_bytes()):
                bank = bank_conversion.factory_bank(given)
                self.assertEqual(bank, expected, type(given))
                self.assertEqual({p.firmware for p in bank}, {LMX6_PROFILE})
            self.assertEqual(load_bank(save_bank(Path(tmp) / 'factory.vspatterns', bank)), expected)
            self.assertEqual(pattern_targets(bank, PATTERN_PROFILE), [(p.slot, p) for p in bank])

    def test_any_pattern_that_cannot_be_rebuilt_exactly_refuses_the_bank_with_every_problem(self):
        sources = self.sources()
        data, cells = bad_native()
        sources[3] = sources[7] = data
        korg_wav, patch = lumon_build.synthetic_case(factory_patterns=sources)
        with lumon_build.override(patch):
            with self.assertRaises(ValueError) as caught:
                bank_conversion.factory_bank(korg_wav)
        self.assertIsInstance(caught.exception, bank_conversion.FactoryBankError)
        self.assertEqual(issue_rows(caught.exception.issues, 'slot', 'kind', 'part', 'step'),
                         [(slot, kind, part, step) for slot in (3, 7) for kind, part, step, *_ in cells])

    def test_an_updater_without_factory_patterns_or_another_updater_is_refused(self):
        korg_wav, patch = lumon_build.synthetic_case()           # factory window erased (0xff)
        with lumon_build.override(patch):
            with self.assertRaises(bank_conversion.FactoryBankError) as caught:
                bank_conversion.factory_bank(korg_wav)
            self.assertEqual(issue_rows(caught.exception.issues, 'slot', 'kind'),
                             [(slot, 'not_a_factory_pattern') for slot in range(10)])
            other = updater_codec.synthetic_updater(bytes(updater_codec.IMAGE_SIZE))
            for wrong in (other, b'not an updater', io.BytesIO(korg_wav)):
                with self.assertRaises(ValueError):
                    bank_conversion.factory_bank(wrong)


# Facts measured by the regia on the real Korg 1.42 updater (lane C1, round 2 prompt): the decoded image holds two sets
# of ten original Korg patterns of 0xa40 bytes; set 1 from 0x109a0, set 2 from 0x17120. Set 2 does not follow set 1
# directly: set 1 ends at 0x109a0 + 10 * 0xa40 = 0x17020.
SET_1, SET_2, SET_1_END = 0x109a0, 0x17120, 0x17020
# Set 2 of the synthetic image uses the three good Korg vectors in another order than set 1 (GOOD[k % 3]), so that
# every memory of set 2 differs from the same memory of set 1 and the order 1–10 is not a rotation of set 1.
SET_2_ORDER = (2, 2, 0, 1, 0, 1, 1, 2, 0, 2)


class FactorySetTests(BankCase):
    """Second Korg factory set (Michele's decision of 22 Nov 2026, round 2), on the synthetic updater only."""
    GOOD = FactoryBankTests.GOOD

    def setUp(self):
        super().setUp()
        self.assertIn('factory_set', inspect.signature(bank_conversion.factory_bank).parameters,
                      'factory_bank cannot rebuild set 2')
        self.assertIn('factory_set_2', inspect.signature(lumon_build.synthetic_case).parameters,
                      'the synthetic image has no set 2')

    def set_1(self):
        return [native_case(self.GOOD[k % 3]) for k in range(10)]

    def set_2(self):
        return [native_case(self.GOOD[SET_2_ORDER[k]]) for k in range(10)]

    @staticmethod
    def expected(cases):
        return [Pattern(slot, output) for slot, (_, output) in enumerate(cases)]

    def test_the_two_sets_where_the_korg_image_holds_them(self):
        self.assertEqual(getattr(lumon_build, 'FACTORY_SETS', None), {1: SET_1, 2: SET_2})
        self.assertEqual(getattr(lumon_build, 'FACTORY_PATTERNS_OFFSET', None), SET_1)   # unchanged: set 1
        self.assertEqual(getattr(lumon_build, 'FACTORY_SET_2_OFFSET', None), SET_2)
        self.assertEqual(SET_1 + 10 * 0xa40, SET_1_END)
        self.assertEqual(bank_conversion.FACTORY_SET_LABELS,
                         {1: 'Korg factory patterns, set 1', 2: 'Korg factory patterns, set 2'})

    def test_set_2_is_rebuilt_in_memory_order_and_set_1_is_unchanged(self):
        one, two = self.set_1(), self.set_2()
        self.assertTrue(all(a[0] != b[0] and a[1] != b[1] for a, b in zip(one, two)), 'the sets must differ')
        korg_wav, patch = lumon_build.synthetic_case(factory_patterns=[c[0] for c in one],
                                                     factory_set_2=[c[0] for c in two])
        image = updater_codec.decode(korg_wav).binary()
        self.assertEqual([image[SET_1 + k * 0xa40:SET_1 + (k + 1) * 0xa40] for k in range(10)], [c[0] for c in one])
        self.assertEqual([image[SET_2 + k * 0xa40:SET_2 + (k + 1) * 0xa40] for k in range(10)], [c[0] for c in two])
        # A reader that took set 2 right after set 1 finds no Korg pattern there: a wrong offset cannot pass.
        self.assertEqual(image[SET_1_END:SET_2], b'\xff' * 0x100)
        self.assertEqual({Pattern(k, image[SET_1_END + k * 0xa40:SET_1_END + (k + 1) * 0xa40]).firmware
                          for k in range(10)}, {'opaque'})
        with tempfile.TemporaryDirectory() as tmp, lumon_build.override(patch):
            wav = Path(tmp) / 'synthetic.wav'
            wav.write_bytes(korg_wav)
            archive = io.BytesIO()
            with zipfile.ZipFile(archive, 'w') as out:
                out.writestr('synthetic/synthetic.wav', korg_wav)
            for given in (korg_wav, wav, str(wav), archive.getvalue()):
                second = bank_conversion.factory_bank(given, factory_set=2)
                self.assertEqual(second, self.expected(two), type(given))
                self.assertEqual({p.firmware for p in second}, {LMX6_PROFILE})
                self.assertEqual(bank_conversion.factory_bank(given, factory_set=1), self.expected(one), type(given))
            self.assertEqual(bank_conversion.factory_bank(korg_wav), self.expected(one))   # the one-argument call
            self.assertEqual(load_bank(save_bank(Path(tmp) / 'set-2.vspatterns', second)), self.expected(two))

    def test_each_set_is_all_or_nothing_on_its_own(self):
        data, cells = bad_native()
        one, two = [c[0] for c in self.set_1()], [c[0] for c in self.set_2()]
        two[4] = data                                                   # memory 5 of set 2
        korg_wav, patch = lumon_build.synthetic_case(factory_patterns=one, factory_set_2=two)
        with lumon_build.override(patch):
            with self.assertRaises(bank_conversion.FactoryBankError) as caught:
                bank_conversion.factory_bank(korg_wav, factory_set=2)
            self.assertEqual(issue_rows(caught.exception.issues, 'slot', 'kind', 'part', 'step'),
                             [(4, kind, part, step) for kind, part, step, *_ in cells])
            self.assertTrue(all(issue['message'].startswith('Memory 5:') for issue in caught.exception.issues))
            self.assertIn('set 2', str(caught.exception))
            self.assertEqual(bank_conversion.factory_bank(korg_wav, factory_set=1), self.expected(self.set_1()))
        one, two = [c[0] for c in self.set_1()], [c[0] for c in self.set_2()]
        one[0] = data                                                   # memory 1 of set 1
        korg_wav, patch = lumon_build.synthetic_case(seed=9, factory_patterns=one, factory_set_2=two)
        with lumon_build.override(patch):
            with self.assertRaises(bank_conversion.FactoryBankError) as caught:
                bank_conversion.factory_bank(korg_wav, factory_set=1)
            self.assertEqual(issue_rows(caught.exception.issues, 'slot', 'kind', 'part', 'step'),
                             [(0, kind, part, step) for kind, part, step, *_ in cells])
            self.assertIn('set 1', str(caught.exception))
            self.assertEqual(bank_conversion.factory_bank(korg_wav, factory_set=2), self.expected(self.set_2()))

    def test_an_erased_set_2_is_refused_whole(self):
        korg_wav, patch = lumon_build.synthetic_case(factory_patterns=[c[0] for c in self.set_1()])
        with lumon_build.override(patch):
            with self.assertRaises(bank_conversion.FactoryBankError) as caught:
                bank_conversion.factory_bank(korg_wav, factory_set=2)
            self.assertEqual(issue_rows(caught.exception.issues, 'slot', 'kind'),
                             [(slot, 'not_a_factory_pattern') for slot in range(10)])
            self.assertEqual(bank_conversion.factory_bank(korg_wav, factory_set=1), self.expected(self.set_1()))

    def test_the_set_is_1_or_2_and_is_checked_before_the_updater(self):
        korg_wav, patch = lumon_build.synthetic_case(factory_patterns=[c[0] for c in self.set_1()],
                                                     factory_set_2=[c[0] for c in self.set_2()])
        with lumon_build.override(patch):
            for wrong in (None, 0, 3, True, '2', 2.0):
                for updater in (korg_wav, b'not an updater'):
                    with self.subTest(factory_set=wrong, updater=len(updater)):
                        with self.assertRaisesRegex(ValueError, 'Choose set 1 or set 2 of the Korg factory patterns'):
                            bank_conversion.factory_bank(updater, factory_set=wrong)
        with self.assertRaises(ValueError):
            lumon_build.synthetic_case(factory_set_2=[c[0] for c in self.set_2()][:9])


class PublicProfileTests(unittest.TestCase):
    """PIANO-STUDIO W2: Studio 1.2 offers only the DataBeat OS 1.1 pattern format (LMX6)."""

    def test_the_only_public_profile_is_lmx6(self):
        self.assertEqual(PATTERN_PROFILE, LMX6_PROFILE)
        self.assertEqual(FIRMWARE_LABELS, {LMX6_PROFILE: 'DataBeat OS 1.1 pattern format'})
        self.assertEqual((FILTER_BARS[LMX6_PROFILE], FILTER_BARS[LMX3], FILTER_BARS['lumon-xl']), (16, 8, 4))
        self.assertIn(LMX3, GROOVE_FORMATS)                     # LMX3 grooves stay possible in the backend
        self.assertEqual(load_catalog(firmware=PATTERN_PROFILE).firmware, LMX6_PROFILE)

    def test_reset_is_a_valid_neutral_lmx6_bank(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            workspace = Workspace(Config(*(root / name for name in ('config', 'data', 'state', 'cache', 'packs', 'syro'))))
            bank = workspace.reset_bank('1,3')
            self.assertEqual([(p['slot'], p['firmware']) for p in bank['patterns']], [(0, LMX6_PROFILE), (2, LMX6_PROFILE)])
            self.assertEqual(workspace.bank, [blank_pattern(LMX6_PROFILE, 0), blank_pattern(LMX6_PROFILE, 2)])
            for pattern in workspace.bank:
                validate_lmx6(pattern)
            with self.assertRaisesRegex(ValueError, 'DataBeat OS 1.1 pattern format'):
                workspace.pattern_profile(LMX3)
            self.assertEqual(workspace.pattern_profile(LMX6_PROFILE), LMX6_PROFILE)

    def test_lmx3_banks_open_and_convert_but_are_not_restored(self):
        source = vectors6('lmx3-to-lmx6.json')['cases'][0]
        lmx3 = Pattern(2, decode(source['source']))
        with tempfile.TemporaryDirectory() as tmp:
            opened = load_bank(save_bank(Path(tmp) / 'lmx3.vspatterns', [lmx3]))
        self.assertEqual(opened, [lmx3])
        with self.assertRaises(ValueError):
            pattern_targets(opened, PATTERN_PROFILE)
        self.assertIsNotNone(bank_conversion, 'volcastudio.bank_conversion does not exist')
        converted = bank_conversion.convert(opened).patterns
        self.assertEqual(converted[0].data, decode(source['output']))
        self.assertEqual(pattern_targets(converted, PATTERN_PROFILE), [(2, converted[0])])
        native = Pattern(4, native_case('native-6500')[0])        # the firmware formats it at first use
        self.assertEqual(pattern_targets([native], PATTERN_PROFILE), [(4, native)])

    def test_browser_selector_offers_only_the_lmx6_profile(self):
        html = (WEB / 'index.html').read_text(encoding='utf-8')
        start = html.index('<select id="pattern-firmware"')
        select = html[start:html.index('</select>', start)]
        self.assertEqual(select.count('<option'), 1)
        self.assertIn('<option value="databeat-os-1.1-lmx6">DataBeat OS 1.1 pattern format</option>', select)
        scripts = sorted(WEB.glob('*.js'))
        self.assertTrue(scripts)
        for script in scripts:
            self.assertNotIn('DataBeat OS 1.0 pattern format', script.read_text(encoding='utf-8'), script.name)
        self.assertNotIn('lumon-xl-internal', html)


if __name__ == '__main__':
    unittest.main()

"""Browser App: conversion to the DataBeat OS 1.1 pattern format through the real HTTP helper.

The helper must only present and apply ``volcastudio.bank_conversion``: the review is
``plan()`` row by row, a spacing exists only when the user chose one of the offered
options, the new bank file holds exactly ``convert()``'s patterns, nothing is ever
overwritten, and the Korg factory patterns come from ``factory_bank()`` fed with the
user's own updater.

``ContractTests`` replace the backend's functions with a small fake that follows the
contract in shared/API.md, so the Browser App layer is tested whatever the backend's
state. ``RealBackendTests`` run the real module on a mixed bank built from the
existing LMX6 vectors (tests/data/lmx6), whose expected outputs are the oracle.
Temporary storage and bench devices only: nothing is played and no MIDI is sent.
"""
import base64
import html.parser
import importlib.util
import json
import os
import re
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from volcastudio.patterns import (LMX3_PROFILE, LMX6_PROFILE, PATTERN_SIZE, Pattern, bank_to_json, blank_pattern,
                                  load_bank)
from volcastudio.wmc.verify import Client, start

ROOT = Path(__file__).resolve().parents[1]
VECTORS = ROOT / 'tests/data/lmx6'
WEB = ROOT / 'volcastudio/wmc/web'
# The firmware's retired internal name, built from parts; user-facing words must not contain it.
RETIRED = re.compile('lu' + 'mon', re.I)


def backend():
    """The shared backend module, or None on a tree that has none."""
    try:
        from volcastudio import bank_conversion
    except ImportError:
        return None
    return bank_conversion


def with_marker(pattern, marker):
    raw = bytearray(pattern.data)
    raw[0xa20:0xa24] = marker
    return Pattern(pattern.slot, bytes(raw))


def with_spacing(pattern, part, index):
    """Echo spacing index of one part in the LMX3 layout (bits 3–5 of byte 0xa26 + part − 1)."""
    raw = bytearray(pattern.data)
    raw[0xa26 + part - 1] = (raw[0xa26 + part - 1] & 0xc7) | (index << 3)
    return Pattern(pattern.slot, bytes(raw))


def mixed_bank():
    """Every kind of memory the review must show, in one bank."""
    return [with_marker(blank_pattern('lumon-xl', 0), b'\0\0\0\0'),            # native Korg
            blank_pattern(LMX3_PROFILE, 1),                                    # DataBeat OS 1.0
            with_spacing(with_spacing(blank_pattern(LMX3_PROFILE, 2), 3, 5), 7, 7),   # 1/4. and 1 bar
            blank_pattern(LMX6_PROFILE, 3),                                    # already DataBeat OS 1.1
            Pattern(4, bytes(PATTERN_SIZE)),                                   # never written
            with_marker(blank_pattern('lumon-xl', 5), b'LMX4'),                # never released
            blank_pattern('lumon-xl', None)]                                   # earlier XL firmware


class FakeBackend:
    """``plan``/``convert``/``factory_bank`` shaped exactly as in shared/API.md."""

    OPTIONS = ('1/8', '1/4', '1/2')

    def __init__(self, module):
        self.module = module
        self.plan_calls, self.convert_calls, self.factory_calls = [], [], []
        self.statuses = {0: ('korg', 'ready'), 1: ('lmx3', 'ready'), 2: ('lmx3', 'needs_choice'),
                         3: ('lmx6', 'already_latest'), 4: ('empty', 'empty'), 5: ('unsupported', 'refused'),
                         None: ('lmx2', 'ready')}
        self.factory_result = [blank_pattern(LMX6_PROFILE, slot) for slot in range(10)]

    def labels(self):
        return {'korg': 'Korg volca sample', 'lmx2': 'earlier XL firmware (LMX2)', 'lmx3': 'DataBeat OS 1.0',
                'lmx5': 'DataBeat OS 1.1 (first format)', 'lmx6': 'DataBeat OS 1.1', 'empty': 'Empty memory',
                'unsupported': 'Unknown format'}

    def plan_for(self, pattern):
        m = self.module
        source, status = self.statuses[pattern.slot]
        issues, choices = (), ()
        if status == 'needs_choice':
            choices = (m.SpacingChoice(pattern.slot, 3, '1/4.', self.OPTIONS),
                       m.SpacingChoice(pattern.slot, 7, '1 bar', self.OPTIONS))
            issues = ({'kind': 'spacing_needs_choice', 'message': 'Memory 3: part 3 uses 1/4.', 'part': 3},
                      {'kind': 'spacing_needs_choice', 'message': 'Memory 3: part 7 uses 1 bar', 'part': 7})
        if status == 'refused':
            issues = ({'kind': 'unsupported_source', 'message': 'Memory 6: LMX4 is kept unchanged'},)
        return m.MemoryPlan(pattern.slot, source, status, issues, choices)

    def plan(self, patterns):
        patterns = list(patterns)
        self.plan_calls.append([p.data for p in patterns])
        return [self.plan_for(p) for p in patterns]

    @staticmethod
    def converted(pattern, tag=b''):
        """A recognisable output: an LMX6 blank for that memory, plus the chosen spacings."""
        raw = bytearray(blank_pattern(LMX6_PROFILE, pattern.slot).data)
        raw[0x100:0x100 + len(tag)] = tag
        return Pattern(pattern.slot, bytes(raw))

    def convert(self, patterns, choices=None):
        m = self.module
        patterns = list(patterns)
        self.convert_calls.append(dict(choices or {}))
        output, results = [], []
        for pattern in patterns:
            item = self.plan_for(pattern)
            status, issues = item.status, item.issues
            if item.status == 'ready':
                new, status = self.converted(pattern), 'converted'
            elif item.status == 'needs_choice':
                keys = [(c.slot, c.part) for c in item.choices]
                if all(key in (choices or {}) for key in keys):
                    tag = '|'.join(choices[key] for key in keys).encode()
                    new, status = self.converted(pattern, tag), 'converted'
                else:
                    new, status = pattern, 'skipped_needs_choice'
            elif item.status == 'refused':
                new = pattern
            else:
                new, status = pattern, 'unchanged'
            output.append(new)
            results.append(m.MemoryResult(pattern.slot, item.source, status, issues))
        return m.BankResult(output, results)

    def factory_bank(self, korg_updater, *, factory_set=None):
        # Records the set the app passed (None = the app relied on the backend's default instead of the user's set).
        data = korg_updater if isinstance(korg_updater, bytes) else Path(korg_updater).read_bytes()
        self.factory_calls.append((data, factory_set))
        return list(self.factory_result)

    def install(self, test):
        if self.module is None:
            return  # a tree without the backend has no conversion routes either
        for name, value in (('plan', self.plan), ('convert', self.convert), ('factory_bank', self.factory_bank),
                            ('SOURCE_LABELS', self.labels())):
            test.enterContext(patch.object(self.module, name, value))


class HelperCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name).resolve()
        self.helper, self.server, self.bench, self.client = start(self.root)
        self.patterns_dir = self.helper.config.patterns

    def tearDown(self):
        try:
            self.server.shutdown()
            self.server.server_close()
            self.assertEqual(self.bench.streams, [], 'Conversion played audio')
            self.assertEqual(self.bench.midi, [], 'Conversion sent MIDI')
        finally:
            self.bench.uninstall()
            self.tmp.cleanup()

    def call(self, method, path, body=None, headers=None):
        status, data, _ = self.client.request(method, path, body, headers=headers, raw=True)
        return status, (json.loads(data) if data else None)

    def ok(self, method, path, body=None, headers=None):
        status, value = self.call(method, path, body, headers)
        self.assertEqual(status, 200, value)
        return value

    def refused(self, method, path, body=None, text=None, status=400, headers=None):
        actual, value = self.call(method, path, body, headers)
        self.assertEqual(actual, status, value)
        if text is not None:
            self.assertIn(text.casefold(), value['error'].casefold())
        return value

    def bank_files(self):
        return {p.name: p.read_bytes() for p in self.patterns_dir.glob('*.vspatterns')} if self.patterns_dir.is_dir() else {}

    def save_source(self, patterns, name='source'):
        """The original bank as a saved Studio file, opened in the helper."""
        path = self.patterns_dir / f'{name}.vspatterns'
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(bank_to_json(patterns))
        self.ok('POST', '/api/patterns/open', {'path': str(path)})
        return path


class ContractTests(HelperCase):
    def setUp(self):
        super().setUp()
        self.fake = FakeBackend(backend())
        self.fake.install(self)
        self.bank = mixed_bank()

    def review(self):
        return self.ok('POST', '/api/patterns/conversion-preview', {})

    def test_review_lists_every_memory_with_source_and_status_from_plan(self):
        self.ok('PUT', '/api/patterns/upload', bank_to_json(self.bank).encode(), headers={'X-WMC-Name': 'mixed.vspatterns'})
        review = self.review()
        self.assertEqual(self.fake.plan_calls, [[p.data for p in self.bank]])
        expected = self.fake.plan(self.bank)
        labels = self.fake.labels()
        self.assertEqual(review['target'], LMX6_PROFILE)
        self.assertEqual(review['target_label'], 'DataBeat OS 1.1 pattern format')
        self.assertEqual(len(review['memories']), len(self.bank))
        for row, item, pattern in zip(review['memories'], expected, self.bank):
            with self.subTest(slot=item.slot):
                self.assertEqual((row['slot'], row['source'], row['status']), (item.slot, item.source, item.status))
                self.assertEqual(row['source_label'], labels[item.source])
                self.assertEqual(row['memory'], 'Current snapshot' if item.slot is None else f'Memory {item.slot + 1}')
                self.assertEqual(row['issues'], [dict(issue) for issue in item.issues])
                self.assertEqual(row['sha256'], pattern.sha256)
                self.assertEqual(row['choices'], [{'slot': c.slot, 'part': c.part, 'current': c.current,
                                                   'options': list(c.options)} for c in item.choices])
                self.assertTrue(row['status_label'])
        self.assertEqual(review['counts'], {'ready': 3, 'needs_choice': 1, 'already_latest': 1, 'empty': 1, 'refused': 1})
        self.assertEqual([p['sha256'] for p in self.client.get('/api/patterns')['bank']['patterns']],
                         [p.sha256 for p in self.bank])
        self.assertEqual(self.bank_files(), {}, 'A review must not write anything')

    def test_no_spacing_is_set_without_a_user_choice(self):
        source = self.save_source(self.bank)
        review = self.review()
        for row in review['memories']:
            for choice in row['choices']:
                # The page receives the offered options only: no value, default or preselection.
                self.assertEqual(set(choice), {'slot', 'part', 'current', 'options'})
        result = self.ok('POST', '/api/patterns/convert', {'name': 'no-choice', 'fingerprint': review['fingerprint']})
        self.assertEqual(self.fake.convert_calls, [{}])
        saved = load_bank(self.patterns_dir / 'no-choice.vspatterns')
        self.assertEqual(saved[2], self.bank[2], 'A memory waiting for a spacing must stay byte-identical')
        statuses = {row['slot']: row['status'] for row in result['results']}
        self.assertEqual(statuses[2], 'skipped_needs_choice')
        self.assertEqual(result['counts'], {'converted': 3, 'skipped_needs_choice': 1, 'unchanged': 2, 'refused': 1})
        self.assertEqual(source.read_text(), bank_to_json(self.bank))

    def test_convert_writes_a_new_bank_holding_exactly_the_converted_patterns(self):
        source = self.save_source(self.bank)
        original = source.read_bytes()
        review = self.review()
        choices = [{'slot': 2, 'part': 7, 'spacing': '1/2'}, {'slot': 2, 'part': 3, 'spacing': '1/8'}]
        result = self.ok('POST', '/api/patterns/convert', {'name': 'converted', 'fingerprint': review['fingerprint'],
                                                           'choices': choices})
        self.assertEqual(self.fake.convert_calls, [{(2, 7): '1/2', (2, 3): '1/8'}])
        expected = self.fake.convert(self.bank, {(2, 3): '1/8', (2, 7): '1/2'})
        written = self.patterns_dir / 'converted.vspatterns'
        self.assertTrue(result['written'])
        self.assertEqual(result['path'], str(written))
        self.assertEqual(written.read_text(), bank_to_json(expected.patterns))
        self.assertEqual(load_bank(written), expected.patterns)
        self.assertEqual(source.read_bytes(), original, 'The original bank file must never change')
        self.assertEqual([(r['slot'], r['status']) for r in result['results']],
                         [(r.slot, r.status) for r in expected.results])
        self.assertEqual([r['sha256_after'] for r in result['results']], [p.sha256 for p in expected.patterns])
        self.assertEqual(result['counts'], {'converted': 4, 'unchanged': 2, 'refused': 1})
        refused = next(r for r in result['results'] if r['status'] == 'refused')
        self.assertEqual(refused['issues'], [{'kind': 'unsupported_source', 'message': 'Memory 6: LMX4 is kept unchanged'}])
        opened = self.client.get('/api/patterns')['bank']
        self.assertEqual(opened['path'], str(written))
        self.assertEqual([p['sha256'] for p in opened['patterns']], [p.sha256 for p in expected.patterns])

    def test_convert_never_overwrites_a_bank(self):
        source = self.save_source(self.bank)
        other = self.patterns_dir / 'taken.vspatterns'
        other.write_bytes(b'{"keep": "me"}')
        before = self.bank_files()
        review = self.review()
        for name in ('taken', 'taken.vspatterns', 'source'):
            with self.subTest(name=name):
                self.refused('POST', '/api/patterns/convert', {'name': name, 'fingerprint': review['fingerprint']},
                             'already exists')
        self.refused('POST', '/api/patterns/convert', {'name': '../escape', 'fingerprint': review['fingerprint']})
        self.assertEqual(self.bank_files(), before)
        self.assertEqual(self.fake.convert_calls, [])
        self.assertEqual(source.read_text(), bank_to_json(self.bank))
        self.ok('POST', '/api/patterns/convert', {'name': 'fresh', 'fingerprint': review['fingerprint']})
        # The bank that was just written is now the loaded one; converting it again under its own name is refused.
        again = self.review()
        self.refused('POST', '/api/patterns/convert', {'name': 'fresh', 'fingerprint': again['fingerprint']}, 'already exists')
        self.assertEqual(set(self.bank_files()), set(before) | {'fresh.vspatterns'})

    def test_choices_that_were_not_offered_and_stale_reviews_are_refused(self):
        self.save_source(self.bank)
        review = self.review()
        fingerprint = review['fingerprint']
        for choices, text in (([{'slot': 2, 'part': 3, 'spacing': '1/4.'}], 'offered'),
                              ([{'slot': 2, 'part': 3, 'spacing': ''}], 'offered'),
                              ([{'slot': 2, 'part': 4, 'spacing': '1/8'}], 'no spacing'),
                              ([{'slot': 0, 'part': 3, 'spacing': '1/8'}], 'no spacing'),
                              ([{'slot': None, 'part': 3, 'spacing': '1/8'}], 'no spacing'),
                              ([{'slot': 2, 'part': 3, 'spacing': '1/8'}, {'slot': 2, 'part': 3, 'spacing': '1/8'}], 'twice'),
                              ([{'slot': '2', 'part': 3, 'spacing': '1/8'}], 'invalid'),
                              ([{'slot': True, 'part': 3, 'spacing': '1/8'}], 'invalid'),
                              ([{'slot': 2, 'part': 3, 'spacing': '1/8', 'default': True}], 'invalid'),
                              ({'2:3': '1/8'}, 'invalid')):
            with self.subTest(choices=choices):
                self.refused('POST', '/api/patterns/convert', {'name': 'refused', 'fingerprint': fingerprint,
                                                               'choices': choices}, text)
        self.refused('POST', '/api/patterns/convert', {'name': 'refused'}, 'review')
        other = [blank_pattern(LMX3_PROFILE, 1)]
        self.ok('PUT', '/api/patterns/upload', bank_to_json(other).encode(), headers={'X-WMC-Name': 'other.vspatterns'})
        self.refused('POST', '/api/patterns/convert', {'name': 'refused', 'fingerprint': fingerprint}, 'changed since the review')
        self.assertEqual(self.fake.convert_calls, [])
        self.assertFalse((self.patterns_dir / 'refused.vspatterns').exists())

    def test_nothing_converted_writes_no_file(self):
        bank = [blank_pattern(LMX6_PROFILE, 3), Pattern(4, bytes(PATTERN_SIZE))]
        self.save_source(bank)
        review = self.review()
        self.assertEqual([row['status'] for row in review['memories']], ['already_latest', 'empty'])
        result = self.ok('POST', '/api/patterns/convert', {'name': 'nothing', 'fingerprint': review['fingerprint']})
        self.assertFalse(result['written'])
        self.assertIsNone(result['path'])
        self.assertEqual(result['counts'], {'unchanged': 2})
        self.assertFalse((self.patterns_dir / 'nothing.vspatterns').exists())

    def test_a_result_that_breaks_the_contract_is_never_saved(self):
        self.save_source(self.bank)
        review = self.review()
        honest = self.fake.convert

        def changes_an_unconverted_memory(patterns, choices=None):
            result = honest(patterns, choices)
            result.patterns[3] = self.fake.converted(result.patterns[3], b'X')   # 'unchanged', yet changed
            return result
        with patch.object(self.fake.module, 'convert', changes_an_unconverted_memory):
            self.refused('POST', '/api/patterns/convert', {'name': 'broken', 'fingerprint': review['fingerprint']},
                         'nothing was saved')

        def drops_a_memory(patterns, choices=None):
            result = honest(patterns, choices)
            return type(result)(result.patterns[:-1], result.results[:-1])
        with patch.object(self.fake.module, 'convert', drops_a_memory):
            self.refused('POST', '/api/patterns/convert', {'name': 'broken', 'fingerprint': review['fingerprint']},
                         'nothing was saved')
        self.assertFalse((self.patterns_dir / 'broken.vspatterns').exists())

    def test_review_and_convert_need_a_bank_and_the_session(self):
        self.refused('POST', '/api/patterns/conversion-preview', {}, 'open a bank')
        self.refused('POST', '/api/patterns/convert', {'name': 'x', 'fingerprint': ''}, 'open a bank')
        foreign = Client(self.client.port, self.client.token, origin='https://unrelated.example')
        for path, body in (('/api/patterns/conversion-preview', {}), ('/api/patterns/convert', {'name': 'x'}),
                           ('/api/patterns/factory', {'name': 'x'})):
            with self.subTest(path=path):
                self.assertEqual(self.client.request('POST', path, body, token=False, raw=True)[0], 401)
                self.assertEqual(foreign.request('POST', path, body, raw=True)[0], 403)
        self.assertEqual(self.fake.plan_calls + self.fake.convert_calls + self.fake.factory_calls, [])

    def test_korg_factory_patterns_from_the_users_updater_go_to_a_new_bank(self):
        from volcastudio import lumon_build
        self.refused('POST', '/api/patterns/factory', {'name': 'factory', 'factory_set': 1}, 'korg')
        korg_wav, synthetic = lumon_build.synthetic_case()
        with lumon_build.override(synthetic):
            self.ok('PUT', '/api/firmware/korg', korg_wav, headers={'X-WMC-Name': 'synthetic.wav'})
            result = self.ok('POST', '/api/patterns/factory', {'name': 'factory', 'factory_set': 1})
        self.assertEqual(self.fake.factory_calls, [(korg_wav, 1)])
        written = self.patterns_dir / 'factory.vspatterns'
        self.assertEqual(result['path'], str(written))
        self.assertEqual(written.read_text(), bank_to_json(self.fake.factory_result))
        self.assertEqual(result['memories'], 10)
        self.assertEqual(self.client.get('/api/patterns')['bank']['path'], str(written))
        self.refused('POST', '/api/patterns/factory', {'name': 'factory', 'factory_set': 1}, 'already exists')
        self.refused('PUT', '/api/patterns/factory?bank=factory&factory_set=1', b'updater bytes',
                     headers={'X-WMC-Name': 'updater.zip'}, text='already exists')
        uploaded = self.ok('PUT', '/api/patterns/factory?bank=factory-upload&factory_set=1', b'updater bytes',
                           headers={'X-WMC-Name': 'volcasample_updater_1_42.zip'})
        self.assertEqual(self.fake.factory_calls, [(korg_wav, 1), (b'updater bytes', 1)])
        self.assertEqual((self.patterns_dir / 'factory-upload.vspatterns').read_text(), bank_to_json(self.fake.factory_result))
        self.assertEqual(uploaded['name'], 'factory-upload.vspatterns')
        self.assertEqual(written.read_text(), bank_to_json(self.fake.factory_result))


    def test_the_factory_set_is_never_chosen_for_the_user(self):
        # Round 2: two sets of Korg factory patterns. The page offers a free name for each set and no preselected set;
        # the helper refuses a rebuild without the user's set before anything is read or written.
        from volcastudio import lumon_build
        listing = self.client.get('/api/patterns')
        self.assertEqual(listing.get('factory_names'), {'1': 'korg-factory-set-1-databeat-os-1.1',
                                                        '2': 'korg-factory-set-2-databeat-os-1.1'})
        self.assertNotIn('factory_name', listing)                         # no single, preselected name
        korg_wav, synthetic = lumon_build.synthetic_case()
        with lumon_build.override(synthetic):
            self.ok('PUT', '/api/firmware/korg', korg_wav, headers={'X-WMC-Name': 'synthetic.wav'})
            before = self.bank_files()
            for body in ({'name': 'factory'}, {'name': 'factory', 'factory_set': None}, {'name': 'factory', 'factory_set': 0},
                         {'name': 'factory', 'factory_set': 3}, {'name': 'factory', 'factory_set': True},
                         {'name': 'factory', 'factory_set': 'two'}, {'name': 'factory', 'factory_set': [1]}):
                with self.subTest(body=body):
                    self.refused('POST', '/api/patterns/factory', body, 'Choose set 1 or set 2')
            for query in ('', '&factory_set=', '&factory_set=0', '&factory_set=3', '&factory_set=one'):
                with self.subTest(query=query):
                    self.refused('PUT', f'/api/patterns/factory?bank=factory{query}', b'updater bytes',
                                 headers={'X-WMC-Name': 'updater.zip'}, text='Choose set 1 or set 2')
            self.assertEqual(self.fake.factory_calls, [])
            self.assertEqual(self.bank_files(), before)
            second = self.ok('POST', '/api/patterns/factory', {'name': 'korg-factory-set-2-databeat-os-1.1', 'factory_set': 2})
            first = self.ok('PUT', '/api/patterns/factory?bank=from-file&factory_set=1', b'updater bytes',
                            headers={'X-WMC-Name': 'volcasample_updater_1_42.zip'})
        self.assertEqual(self.fake.factory_calls, [(korg_wav, 2), (b'updater bytes', 1)])
        self.assertEqual((second['factory_set'], second['set_label'], second['name']),
                         (2, 'Korg factory patterns, set 2', 'korg-factory-set-2-databeat-os-1.1.vspatterns'))
        self.assertEqual((first['factory_set'], first['set_label']), (1, 'Korg factory patterns, set 1'))
        for name in ('korg-factory-set-2-databeat-os-1.1.vspatterns', 'from-file.vspatterns'):
            self.assertEqual((self.patterns_dir / name).read_text(), bank_to_json(self.fake.factory_result))
        # Set 2's suggestion is taken now: the next free name; set 1's is unchanged.
        self.assertEqual(self.client.get('/api/patterns')['factory_names'],
                         {'1': 'korg-factory-set-1-databeat-os-1.1', '2': 'korg-factory-set-2-databeat-os-1.1-2'})


def vector(name):
    for file in ('native-to-lmx6.json', 'lmx3-to-lmx6.json', 'lmx5-to-lmx6.json'):
        for case in json.loads((VECTORS / file).read_text())['cases']:
            if case['name'] == name:
                output = base64.b64decode(case['output']) if case.get('output') else None
                return base64.b64decode(case['source']), output, case.get('issues')
    raise KeyError(name)


class RealBackendTests(HelperCase):
    """The real shared module on a bank made of vector sources; vector outputs are the oracle."""

    def setUp(self):
        module = backend()
        if module is not None and getattr(module, 'STUB', False):
            self.skipTest('The shared bank_conversion module is still a stub in this tree')
        super().setUp()

    def test_mixed_bank_review_and_conversion_match_the_vectors(self):
        native, native_out, _ = vector('native-6500')
        lmx3, lmx3_out, _ = vector('tags-equivalent-6400')
        spacing, _, spacing_issues = vector('refused-spacing-5')
        lmx5, lmx5_out, _ = vector('tags-equivalent-6300')
        bad_native, _, _ = vector('native-noncanonical-row0')
        # The vector lists the part 0-based; its bytes say which part (1-based) uses spacing 5 = 1/4.
        self.assertEqual(spacing_issues, [['spacing without equivalent', 2, 5]])
        dotted = [part for part in range(1, 11) if (spacing[0xa26 + part - 1] >> 3) & 7 == 5]
        self.assertEqual(dotted, [3])
        bank = [Pattern(0, native), Pattern(1, lmx3), Pattern(2, spacing), Pattern(3, lmx5_out),
                Pattern(4, bytes(PATTERN_SIZE)), Pattern(5, bad_native), Pattern(None, lmx5)]
        source = self.save_source(bank)
        review = self.ok('POST', '/api/patterns/conversion-preview', {})
        rows = review['memories']
        self.assertEqual([(r['slot'], r['source'], r['status']) for r in rows],
                         [(0, 'korg', 'ready'), (1, 'lmx3', 'ready'), (2, 'lmx3', 'needs_choice'),
                          (3, 'lmx6', 'already_latest'), (4, 'empty', 'empty'), (5, 'korg', 'refused'),
                          (None, 'lmx5', 'ready')])
        choice = rows[2]['choices']
        self.assertEqual([(c['slot'], c['part'], c['current']) for c in choice], [(2, 3, '1/4.')])
        from volcastudio.pattern_format import LMX6_SPACING_NAMES
        self.assertEqual(choice[0]['options'], list(LMX6_SPACING_NAMES))   # every LMX6 spacing, table order
        self.assertTrue(rows[5]['issues'], 'A refused memory lists its problems')
        from volcastudio import bank_conversion
        plan = bank_conversion.plan(bank)
        self.assertEqual([r['issues'] for r in rows], [[dict(i) for i in item.issues] for item in plan])
        for row in rows:
            self.assertIsNone(RETIRED.search(json.dumps(row)), row)

        # Without a choice: the memory waiting for a spacing stays byte-identical.
        first = self.ok('POST', '/api/patterns/convert', {'name': 'first', 'fingerprint': review['fingerprint']})
        expected = bank_conversion.convert(bank, {})
        saved = (self.patterns_dir / 'first.vspatterns')
        self.assertEqual(saved.read_text(), bank_to_json(expected.patterns))
        patterns = load_bank(saved)
        self.assertEqual([p.data for p in patterns], [native_out, lmx3_out, spacing, lmx5_out, bytes(PATTERN_SIZE),
                                                      bad_native, lmx5_out])
        self.assertEqual([r['status'] for r in first['results']],
                         ['converted', 'converted', 'skipped_needs_choice', 'unchanged', 'unchanged', 'refused', 'converted'])
        self.assertEqual(first['results'][2]['issues'], rows[2]['issues'], 'The skipped memory says why')
        self.assertEqual(source.read_text(), bank_to_json(bank))

        # With the user's choice the memory converts, exactly as convert() does it.
        self.ok('POST', '/api/patterns/open', {'path': str(source)})
        review = self.ok('POST', '/api/patterns/conversion-preview', {})
        option = review['memories'][2]['choices'][0]['options'][-1]
        second = self.ok('POST', '/api/patterns/convert', {'name': 'second', 'fingerprint': review['fingerprint'],
                                                           'choices': [{'slot': 2, 'part': 3, 'spacing': option}]})
        expected = bank_conversion.convert(bank, {(2, 3): option})
        self.assertEqual((self.patterns_dir / 'second.vspatterns').read_text(), bank_to_json(expected.patterns))
        self.assertEqual(second['results'][2]['status'], 'converted')
        self.assertEqual(load_bank(self.patterns_dir / 'second.vspatterns')[2].firmware, LMX6_PROFILE)


    def test_the_review_shows_the_backends_words_without_format_names_or_the_memory(self):
        # Regia's addendum (round 2), defect 3: "Memory 4: part 3: Echo spacing 1/4. has no equivalent in the LMX5
        # spacing table" in Memory 4's own row. The words come from the shared backend, the same for both apps.
        spacing, _, _ = vector('refused-spacing-5')                       # part 3 on dotted 1/4 (LMX3)
        bad_native, _, _ = vector('native-noncanonical-row0')
        lmx4 = with_marker(blank_pattern('lumon-xl', 5), b'LMX4')
        bank = [Pattern(3, spacing), Pattern(4, bad_native), lmx4]
        self.save_source(bank)
        rows = self.ok('POST', '/api/patterns/conversion-preview', {})['memories']
        texts = [[issue.get('text') for issue in row['issues']] for row in rows]
        self.assertEqual(texts[0], ['Part 3: Echo spacing 1/4. has no equivalent in DataBeat OS 1.1.'])
        internal = re.compile(r'LMX\d|LUM\d|0x[0-9a-f]+|\bbits?\b|\bbytes?\b|\bcodes?\b|\bcells?\b|\btable\b|\bwindow\b',
                              re.I)
        for row, row_texts in zip(rows, texts):
            self.assertTrue(row_texts, row)
            for text in row_texts:
                self.assertIsInstance(text, str, row)
                self.assertIsNone(internal.search(text), text)
                self.assertNotIn(row['memory'], text)
        from volcastudio import bank_conversion
        self.assertEqual(texts, [[issue['text'] for issue in item.issues] for item in bank_conversion.plan(bank)])

    def test_korg_factory_patterns_rebuilt_from_a_synthetic_updater_match_the_vectors(self):
        status, value = self.call('POST', '/api/patterns/factory', {'name': 'factory'})
        self.assertEqual(status, 400, value)            # no Korg updater added yet
        self.assertIn('korg', value['error'].casefold())
        from volcastudio import lumon_build
        names = ('native-6500', 'native-6501', 'native-low-eg-slice-values')
        cases = [vector(names[slot % 3]) for slot in range(10)]
        korg_wav, synthetic = lumon_build.synthetic_case(factory_patterns=[source for source, _, _ in cases])
        expected = [Pattern(slot, output) for slot, (_, output, _) in enumerate(cases)]
        with lumon_build.override(synthetic):
            self.ok('PUT', '/api/firmware/korg', korg_wav, headers={'X-WMC-Name': 'synthetic.wav'})
            archived = self.ok('POST', '/api/patterns/factory', {'name': 'factory', 'factory_set': 1})
            uploaded = self.ok('PUT', '/api/patterns/factory?bank=factory-upload&factory_set=1', korg_wav,
                               headers={'X-WMC-Name': 'synthetic.wav'})
            self.refused('POST', '/api/patterns/factory', {'name': 'factory', 'factory_set': 1}, 'already exists')
        for result in (archived, uploaded):
            path = Path(result['path'])
            self.assertEqual(path.read_text(), bank_to_json(expected))
            self.assertEqual(result['memories'], 10)
        self.assertEqual(self.client.get('/api/patterns')['bank']['path'], uploaded['path'])

        # One pattern that cannot be converted exactly: every problem is reported and no bank is written.
        bad, _, _ = vector('native-noncanonical-row0')
        sources = [source for source, _, _ in cases]
        sources[4] = bad
        korg_wav, synthetic = lumon_build.synthetic_case(seed=8, factory_patterns=sources)
        with lumon_build.override(synthetic):
            value = self.refused('PUT', '/api/patterns/factory?bank=factory-bad&factory_set=1', korg_wav,
                                 headers={'X-WMC-Name': 'synthetic.wav'}, text='Memory 5')
        self.assertIn('could not all be rebuilt exactly', value['error'])
        self.assertFalse((self.patterns_dir / 'factory-bad.vspatterns').exists())


    def test_both_factory_sets_through_the_http_api_match_the_vectors(self):
        # Set 1 from 0x109a0 and set 2 from 0x17120 of the synthetic image (lumon_build.synthetic_case): the three good
        # Korg vectors in two different orders, so that each memory of set 2 differs from the same memory of set 1.
        import inspect
        from volcastudio import lumon_build
        self.assertIn('factory_set_2', inspect.signature(lumon_build.synthetic_case).parameters,
                      'the synthetic image has no set 2')
        names = ('native-6500', 'native-6501', 'native-low-eg-slice-values')
        one = [vector(names[k % 3]) for k in range(10)]
        two = [vector(names[(2, 2, 0, 1, 0, 1, 1, 2, 0, 2)[k]]) for k in range(10)]
        korg_wav, synthetic = lumon_build.synthetic_case(factory_patterns=[c[0] for c in one],
                                                         factory_set_2=[c[0] for c in two])
        expected = {1: [Pattern(k, c[1]) for k, c in enumerate(one)], 2: [Pattern(k, c[1]) for k, c in enumerate(two)]}
        self.assertTrue(all(a != b for a, b in zip(expected[1], expected[2])))
        with lumon_build.override(synthetic):
            self.ok('PUT', '/api/firmware/korg', korg_wav, headers={'X-WMC-Name': 'synthetic.wav'})
            self.refused('POST', '/api/patterns/factory', {'name': 'no-set'}, 'Choose set 1 or set 2')
            archived = self.ok('POST', '/api/patterns/factory', {'name': 'set-2-archived', 'factory_set': 2})
            uploaded = self.ok('PUT', '/api/patterns/factory?bank=set-2-upload&factory_set=2', korg_wav,
                               headers={'X-WMC-Name': 'synthetic.wav'})
            first = self.ok('POST', '/api/patterns/factory', {'name': 'set-1-archived', 'factory_set': 1})
        self.assertFalse((self.patterns_dir / 'no-set.vspatterns').exists())
        for result, number in ((archived, 2), (uploaded, 2), (first, 1)):
            self.assertEqual(load_bank(Path(result['path'])), expected[number], result['name'])
            self.assertEqual((result['memories'], result['factory_set']), (10, number))
        # One pattern of set 2 that cannot be converted exactly: set 2 is refused whole, set 1 still rebuilds.
        bad, _, _ = vector('native-noncanonical-row0')
        sources = [c[0] for c in two]
        sources[6] = bad
        korg_wav, synthetic = lumon_build.synthetic_case(seed=8, factory_patterns=[c[0] for c in one],
                                                         factory_set_2=sources)
        with lumon_build.override(synthetic):
            value = self.refused('PUT', '/api/patterns/factory?bank=set-2-bad&factory_set=2', korg_wav,
                                 headers={'X-WMC-Name': 'synthetic.wav'}, text='Memory 7')
            self.assertIn('set 2, could not all be rebuilt exactly', value['error'])
            again = self.ok('PUT', '/api/patterns/factory?bank=set-1-again&factory_set=1', korg_wav,
                            headers={'X-WMC-Name': 'synthetic.wav'})
        self.assertFalse((self.patterns_dir / 'set-2-bad.vspatterns').exists())
        self.assertEqual(load_bank(Path(again['path'])), expected[1])


class _Controls(html.parser.HTMLParser):
    """The attributes of every element with an id, and the options of every select, from index.html."""

    def __init__(self):
        super().__init__()
        self.by_id, self.options, self._select = {}, {}, None

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if 'id' in attrs:
            self.by_id.setdefault(attrs['id'], []).append((tag, attrs))
        if tag == 'select':
            self._select = attrs.get('id')
            self.options[self._select] = []
        elif tag == 'option' and self._select is not None:
            self.options[self._select].append([attrs, ''])

    def handle_data(self, data):
        if self._select is not None and self.options[self._select]:
            self.options[self._select][-1][1] += data

    def handle_endtag(self, tag):
        if tag == 'select':
            self._select = None


def page_controls():
    parser = _Controls()
    parser.feed((WEB / 'index.html').read_text(encoding='utf-8'))
    return parser


# A minimal stand-in for the page around the factory controls of wmc.js: four elements, the helper calls and the
# dialog, all recorded. The page code runs as written, except that `async`/`await` are removed (Qt's JavaScript engine
# has no async functions; every fake here answers at once, so the order of the calls is the same).
FAKE_PAGE = r"""
var calls = { notify: [], post: [], api: [], minute: [], loadBanks: 0, setWrites: [] };
var user = false;     // true while the test acts as the user
var elements = {};
function El(id) { this.id = id; this.disabled = false; this.attrs = {}; this.handlers = {}; this.files = []; this._value = ''; }
Object.defineProperty(El.prototype, 'value', {
  get: function () { return this._value; },
  set: function (v) { if (this.id === '#factory-set' && !user) calls.setWrites.push(String(v)); this._value = String(v); } });
El.prototype.addEventListener = function (type, fn) { (this.handlers[type] = this.handlers[type] || []).push(fn); };
El.prototype.setAttribute = function (key, value) { this.attrs[key] = String(value); };
El.prototype.focus = function () {};
function fire(id, type, files) {
  var el = elements[id];
  var event = { target: el, defaultPrevented: false };
  event.preventDefault = function () { event.defaultPrevented = true; };
  if (files) el.files = files;
  (el.handlers[type] || []).forEach(function (fn) { fn(event); });
  return event;
}
function act(id, value) { user = true; elements[id].value = value; user = false; }
INITIAL.forEach(function (item) {
  var el = new El(item.id); el.disabled = item.disabled; el.attrs = item.attrs; el._value = item.value; elements[item.id] = el; });
function $(selector) { if (!(selector in elements)) throw new Error('unexpected element ' + selector); return elements[selector]; }
var q = encodeURIComponent;
function notify(title, text) { calls.notify.push(title + ' | ' + text); }
function attempt(fn) { return fn(); }
function reply(name, set) { return { bank: null, name: name + '.vspatterns', memories: 10, set_label: 'Korg factory patterns, set ' + set }; }
function post(path, body) { calls.post.push([path, body]); return reply(body.name, body.factory_set); }
function api(method, path, body, options) { calls.api.push([method, path, body.name]); return reply('upload', 0); }
function showBank(bank) {}
function minute(text) { calls.minute.push(text); }
function loadBanks() { calls.loadBanks += 1; }
"""


@unittest.skipUnless(importlib.util.find_spec('PySide6'), "Qt's JavaScript engine (PySide6) is required")
class ReviewPageTests(unittest.TestCase):
    """The review table's list of problems in wmc.js, run in Qt's JavaScript engine with a recording h()."""

    def test_each_problem_is_shown_with_the_backends_words_for_its_own_row(self):
        os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
        from PySide6.QtWidgets import QApplication
        from PySide6.QtQml import QJSEngine
        self.app = QApplication.instance() or QApplication([])
        script = (WEB / 'wmc.js').read_text(encoding='utf-8')
        found = re.findall(r'^  const issueList = .*;$', script, re.M)
        self.assertEqual(len(found), 1, 'wmc.js has no issueList')
        issues = [{'slot': 3, 'kind': 'spacing_without_equivalent', 'part': 3,
                   'message': 'Memory 4: part 3: Echo spacing 1/4. has no equivalent in DataBeat OS 1.1.',
                   'text': 'Part 3: Echo spacing 1/4. has no equivalent in DataBeat OS 1.1.'}]
        engine = QJSEngine()
        result = engine.evaluate('(function () { function h(tag, attrs, ...children) { return { tag: tag, children: children }; }\n'
                                 + found[0] + '\nreturn JSON.stringify(issueList(%s)); })()' % json.dumps(issues))
        self.assertFalse(result.isError(), result.toString())
        shown = json.loads(result.toString())
        self.assertEqual(shown, {'tag': 'ul', 'children': [{'tag': 'li', 'children': [issues[0]['text']]}]})


@unittest.skipUnless(importlib.util.find_spec('PySide6'), "Qt's JavaScript engine (PySide6) is required")
class FactoryPageTests(unittest.TestCase):
    """The page's factory controls: index.html as written, and wmc.js's factory code run against a fake page."""
    NAMES = {'1': 'korg-factory-set-1-databeat-os-1.1', '2': 'korg-factory-set-2-databeat-os-1.1'}

    def test_the_page_offers_both_sets_with_none_selected_and_the_rebuild_disabled(self):
        controls = page_controls()
        self.assertEqual(len(controls.by_id.get('factory-set', [])), 1, 'the page has no factory set selector')
        options = controls.options['factory-set']
        self.assertEqual([(attrs.get('value'), text) for attrs, text in options],
                         [('', 'Choose a set…'), ('1', 'Set 1'), ('2', 'Set 2')])
        self.assertFalse([attrs for attrs, _ in options if 'selected' in attrs], 'a set is preselected')
        (tag, archive), = controls.by_id['factory-archive']
        self.assertIn('disabled', archive)
        (tag, upload), = controls.by_id['factory-upload']
        self.assertEqual(upload.get('aria-disabled'), 'true')
        script = (WEB / 'wmc.js').read_text(encoding='utf-8')
        listing = script[script.index('async function loadBanks()'):script.index('function showBank(')]
        self.assertIn("factory_names: factoryNames } = await get('/api/patterns')", listing)
        self.assertIn('factory.names = factoryNames || {};\n    factorySetChanged();', listing)

    def run_page(self, steps):
        """wmc.js's factory code on the fake page, then ``steps`` (JavaScript); returns their JSON result."""
        os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
        from PySide6.QtWidgets import QApplication
        from PySide6.QtQml import QJSEngine
        self.app = QApplication.instance() or QApplication([])
        script = (WEB / 'wmc.js').read_text(encoding='utf-8')
        state = re.findall(r'^  const factory = .*;$', script, re.M)
        start = script.find('  function factorySet() {')
        end = script.find('  // ------------------------------------------------------------------ movement (grooves)')
        self.assertEqual(len(state), 1, 'wmc.js keeps no factory set state')
        self.assertTrue(0 < start < end, 'wmc.js has no factory set wiring')
        code = state[0] + '\n' + script[start:end]
        code = re.sub(r'\basync\s+(?=function\b|\(|[A-Za-z_$][\w$]*\s*=>)', '', code)
        code = re.sub(r'\bawait\s+', '', code)
        controls = page_controls()
        initial = []
        for element in ('factory-set', 'factory-name', 'factory-archive', 'factory-upload'):
            (tag, attrs), = controls.by_id[element]
            initial.append({'id': '#' + element, 'disabled': 'disabled' in attrs, 'value': attrs.get('value', ''),
                            'attrs': {k: v for k, v in attrs.items() if k.startswith('aria-')}})
        engine = QJSEngine()
        result = engine.evaluate('(function () {\nvar INITIAL = %s;\n%s\n%s\nreturn JSON.stringify((function () {\n%s\n})());\n})()'
                                 % (json.dumps(initial), FAKE_PAGE, code, steps))
        self.assertFalse(result.isError(), result.toString() + ' line ' + str(result.property('lineNumber').toInt()))
        return json.loads(result.toString())

    def test_without_a_chosen_set_nothing_is_rebuilt_and_the_page_says_why(self):
        out = self.run_page("""
          factory.names = NAMES; factorySetChanged();                  // what loadBanks does with the listing
          var r = { set: $('#factory-set').value, archiveDisabled: $('#factory-archive').disabled,
                    uploadAria: $('#factory-upload').attrs['aria-disabled'], name: $('#factory-name').value };
          fire('#factory-archive', 'click');                           // only reachable by script: it is disabled
          r.uploadClick = fire('#factory-upload', 'click').defaultPrevented;
          fire('#factory-upload', 'change', [{ name: 'volcasample_updater_1_42.zip' }]);
          r.calls = calls;
          return r;
        """.replace('NAMES', json.dumps(self.NAMES)))
        self.assertEqual((out['set'], out['archiveDisabled'], out['uploadAria'], out['name']), ('', True, 'true', ''))
        self.assertTrue(out['uploadClick'], 'the file chooser opens without a set')
        calls = out['calls']
        self.assertEqual((calls['post'], calls['api'], calls['setWrites']), ([], [], []))
        self.assertEqual(len(calls['notify']), 3)
        self.assertTrue(all(text.startswith('Choose a set first | ') and 'set 1 or set 2' in text
                            for text in calls['notify']), calls['notify'])

    def test_each_chosen_set_is_sent_and_names_follow_the_set_without_losing_the_users_name(self):
        out = self.run_page("""
          factory.names = NAMES; factorySetChanged();
          var r = {};
          act('#factory-set', '2'); fire('#factory-set', 'change');
          r.afterTwo = [$('#factory-archive').disabled, $('#factory-upload').attrs['aria-disabled'], $('#factory-name').value];
          fire('#factory-archive', 'click');
          r.afterRebuild = [$('#factory-name').value, calls.loadBanks, calls.minute.slice()];
          factory.names = NEXT; factorySetChanged();                   // the listing after the rebuild
          r.nextTwo = $('#factory-name').value;
          act('#factory-set', '1'); fire('#factory-set', 'change');
          r.one = $('#factory-name').value;
          act('#factory-name', 'my-bank');
          act('#factory-set', '2'); fire('#factory-set', 'change');
          r.kept = $('#factory-name').value;
          act('#factory-set', ''); fire('#factory-set', 'change');
          r.cleared = [$('#factory-archive').disabled, $('#factory-upload').attrs['aria-disabled'], $('#factory-name').value];
          act('#factory-set', '2'); fire('#factory-set', 'change');
          r.uploadClick = fire('#factory-upload', 'click').defaultPrevented;
          fire('#factory-upload', 'change', [{ name: 'volcasample_updater_1_42.zip' }]);
          r.afterUpload = $('#factory-name').value;
          r.calls = calls;
          return r;
        """.replace('NEXT', json.dumps(dict(self.NAMES, **{'2': self.NAMES['2'] + '-2'})))
           .replace('NAMES', json.dumps(self.NAMES)))
        self.assertEqual(out['afterTwo'], [False, 'false', self.NAMES['2']])
        calls = out['calls']
        self.assertEqual(calls['post'][0], ['/api/patterns/factory', {'name': self.NAMES['2'], 'factory_set': 2}])
        self.assertEqual(out['afterRebuild'], ['', 1, [f'Korg factory patterns, set 2 rebuilt as {self.NAMES["2"]}.vspatterns: '
                                                       '10 memories in the DataBeat OS 1.1 pattern format.']])
        self.assertEqual(out['nextTwo'], self.NAMES['2'] + '-2')
        self.assertEqual(out['one'], self.NAMES['1'])
        self.assertEqual(out['kept'], 'my-bank')
        self.assertFalse(out['uploadClick'])
        self.assertEqual(calls['api'], [['PUT', '/api/patterns/factory?bank=my-bank&factory_set=2',
                                         'volcasample_updater_1_42.zip']])
        self.assertEqual(out['cleared'], [True, 'true', 'my-bank'])
        self.assertEqual(out['afterUpload'], '')                       # cleared for the listing's next suggestion
        self.assertEqual((len(calls['post']), calls['notify'], calls['setWrites']), (1, [], []))


if __name__ == '__main__':
    unittest.main()

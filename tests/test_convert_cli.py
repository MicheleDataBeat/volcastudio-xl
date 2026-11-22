"""python -m volcastudio.convert: exit codes, listed problems, explicit spacing choices, never overwriting OUT_BANK.

Run as a separate process from the source checkout, as a user would. Expected
bytes come from the golden vectors (see test_bank_conversion).
"""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from test_bank_conversion import bad_native, native_case, with_lmx6_spacing, with_spacing
from test_pattern_lmx6 import decode, vectors as vectors6
from volcastudio.pattern_format import convert_native
from volcastudio.patterns import Pattern, bank_to_json, encode_sysex, load_bank, save_bank

ROOT = Path(__file__).resolve().parents[1]


def run(*args):
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE='1')
    env.pop('PYTHONPATH', None)
    done = subprocess.run([sys.executable, '-B', '-m', 'volcastudio.convert', *map(str, args)], cwd=ROOT, env=env,
                          capture_output=True, text=True, timeout=120)
    return done.returncode, done.stdout, done.stderr


def snapshot(folder):
    return {path.name: path.read_bytes() for path in sorted(Path(folder).iterdir())}


class ConvertCommandTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory(prefix='convert-cli-')
        self.addCleanup(folder.cleanup)
        self.tmp = Path(folder.name)
        lmx3 = vectors6('lmx3-to-lmx6.json')['cases'][0]
        self.convertible = [Pattern(0, native_case('native-6500')[0]),
                            convert_native(Pattern(1, native_case('native-6501')[0])),
                            Pattern(2, decode(lmx3['source'])),
                            Pattern(3, b'\xff' * 0xa40),
                            Pattern(None, native_case('native-low-eg-slice-values')[0])]
        self.expected = [native_case('native-6500')[1], native_case('native-6501')[1], decode(lmx3['output']),
                         b'\xff' * 0xa40, native_case('native-low-eg-slice-values')[1]]
        # Memory 5 waits for a choice (part 2 dotted 1/4); memory 6 cannot be converted (four cells listed).
        self.waiting = Pattern(4, with_spacing(decode(lmx3['source']), 2, 5))
        self.refused = Pattern(5, bad_native()[0])

    def bank(self, name, patterns):
        path = self.tmp / name
        path.write_text(bank_to_json(patterns))
        return path

    def test_everything_converted_exit_0_and_input_untouched(self):
        source = self.bank('in.vspatterns', self.convertible)
        before = source.read_bytes()
        code, out, err = run(source, self.tmp / 'out.vspatterns')
        self.assertEqual((code, err), (0, ''))
        self.assertEqual(source.read_bytes(), before)
        result = load_bank(self.tmp / 'out.vspatterns')
        self.assertEqual([(p.slot, p.data) for p in result],
                         [(p.slot, data) for p, data in zip(self.convertible, self.expected)])
        self.assertIn('Memory 1 (original Korg pattern): converted', out)
        self.assertIn('Memory 2 (earlier XL firmware (LMX2)): converted', out)
        self.assertIn('Current snapshot (original Korg pattern): converted', out)

    def test_refused_and_waiting_memories_are_listed_kept_and_exit_1(self):
        source = self.bank('in.vspatterns', self.convertible + [self.waiting, self.refused])
        code, out, err = run(source, self.tmp / 'out.vspatterns')
        self.assertEqual((code, err), (1, ''))
        result = load_bank(self.tmp / 'out.vspatterns')
        self.assertEqual(result[5], self.waiting)
        self.assertEqual(result[6], self.refused)
        self.assertEqual([p.data for p in result[:5]], self.expected)
        self.assertIn('Memory 5 (DataBeat OS 1.0 (LMX3)): kept: waiting for a spacing choice', out)
        self.assertIn('choose with --choice 5:2=SPACING, SPACING one of: 1/32 1/16t 1/16 1/8t 1/8 1/8. 1/4 1/2 '
                      '(now 1/4.)', out)
        self.assertIn('Memory 6 (original Korg pattern): kept: cannot be converted', out)
        # Every problem with its part, step and recorded value, in the shared backend's words for the user (regia's
        # addendum, round 2: no format jargon such as "cell"; the parameter index is not a word users know).
        for part, step, param, raw in ((1, 2, 3, 5), (1, 2, 0, 100), (4, 16, 6, 9), (10, 1, 9, 17)):
            self.assertIn(f'  - Memory 6: part {part}, step {step}: a recorded knob motion holds the value {raw}, which '
                          'DataBeat OS 1.1 cannot store.\n', out)
        self.assertIn('  - Memory 5: part 2: Echo spacing 1/4. has no equivalent in DataBeat OS 1.1.\n', out)
        self.assertNotRegex(out, r'LMX5|\bcell\b|spacing table')

    def test_an_explicit_choice_converts_and_nothing_else_changes(self):
        source = self.bank('in.vspatterns', [self.waiting])
        code, out, err = run(source, self.tmp / 'waiting.vspatterns')       # no choice: exit 1, nothing converts
        self.assertEqual((code, err), (1, ''))
        self.assertFalse((self.tmp / 'waiting.vspatterns').exists())       # so nothing is written, as in the apps
        self.assertIn('kept: waiting for a spacing choice', out)
        code, out, err = run(source, self.tmp / 'out.vspatterns', '--choice', '5:2=1/16t')
        self.assertEqual((code, err), (0, ''))
        lmx3 = decode(vectors6('lmx3-to-lmx6.json')['cases'][0]['output'])
        self.assertEqual(load_bank(self.tmp / 'out.vspatterns')[0].data, with_lmx6_spacing(lmx3, 2, 1))
        snapshot_bank = self.bank('current.vspatterns', [Pattern(None, self.waiting.data)])
        code, out, err = run(snapshot_bank, self.tmp / 'current-out.vspatterns', '--choice', 'current:2=1/2')
        self.assertEqual((code, err), (0, ''))
        self.assertEqual(load_bank(self.tmp / 'current-out.vspatterns')[0].data, with_lmx6_spacing(lmx3, 2, 7))

    def test_nothing_converted_writes_nothing_and_says_so(self):
        # As in both apps (finishing lane, item 2): when no memory converts, OUT_BANK is not written. The exit
        # status stays: 0 when every memory is already in the format or empty, 1 when something waits or is refused.
        latest = Pattern(0, decode(vectors6('lmx5-to-lmx6.json')['cases'][0]['output']))
        for patterns, status in (([latest, Pattern(1, b'\xff' * 0xa40)], 0), ([self.waiting, self.refused], 1),
                                 ([latest, self.refused], 1)):
            source = self.bank('in.vspatterns', patterns)
            before = snapshot(self.tmp)
            code, out, err = run(source, self.tmp / 'out.vspatterns')
            self.assertEqual((code, err), (status, ''), out)
            self.assertEqual(snapshot(self.tmp), before)
            self.assertIn(f'No memory was converted, so {self.tmp / "out.vspatterns"} was not written.', out)
            self.assertNotIn('Saved', out)
            source.unlink()
        # One converted memory is enough for the new bank, with the others kept byte for byte.
        source = self.bank('in.vspatterns', [latest, self.refused, Pattern(2, self.convertible[0].data)])
        code, out, err = run(source, self.tmp / 'out.vspatterns')
        self.assertEqual((code, err), (1, ''))
        self.assertEqual([p.data for p in load_bank(self.tmp / 'out.vspatterns')],
                         [latest.data, self.refused.data, self.expected[0]])
        self.assertIn(f'Saved {self.tmp / "out.vspatterns"}', out)

    def test_dry_run_writes_nothing(self):
        source = self.bank('in.vspatterns', self.convertible + [self.refused])
        self.assertEqual(run(source, self.tmp / 'out.vspatterns', '--dry-run')[0], 1)
        self.assertFalse((self.tmp / 'out.vspatterns').exists())
        source = self.bank('ok.vspatterns', self.convertible)
        before = snapshot(self.tmp)
        code, out, _ = run(source, self.tmp / 'out.vspatterns', '--dry-run')
        self.assertEqual(code, 0)
        self.assertIn('Dry run: nothing written.', out)
        self.assertEqual(snapshot(self.tmp), before)

    def test_an_existing_out_bank_is_never_overwritten(self):
        source = self.bank('in.vspatterns', self.convertible)
        target = self.tmp / 'out.vspatterns'
        target.write_bytes(b'mine')
        before = snapshot(self.tmp)
        for extra in ((), ('--dry-run',)):
            code, out, err = run(source, target, *extra)
            self.assertEqual((code, out), (2, ''))
            self.assertIn('already exists', err)
            self.assertEqual(snapshot(self.tmp), before)
        self.assertEqual(run(source, source)[0], 2)
        self.assertEqual(snapshot(self.tmp), before)

    def test_usage_errors_exit_2_and_write_nothing(self):
        source = self.bank('in.vspatterns', self.convertible + [self.waiting])
        (self.tmp / 'broken.vspatterns').write_text('{"format": "something else"}')
        before = snapshot(self.tmp)
        out_bank = self.tmp / 'out.vspatterns'
        for args in ((source,), (), (source, out_bank, '--choice', '5-2=1/4'), (source, out_bank, '--choice', '11:2=1/4'),
                     (source, out_bank, '--choice', '5:0=1/4'), (source, out_bank, '--choice', '5:2'),
                     (source, out_bank, '--choice', '5:2=1/4.'), (source, out_bank, '--choice', '5:3=1/4'),
                     (source, out_bank, '--choice', '1:2=1/4'),
                     (source, out_bank, '--choice', '5:2=1/4', '--choice', '5:2=1/2'),
                     (self.tmp / 'missing.vspatterns', out_bank), (self.tmp / 'broken.vspatterns', out_bank),
                     (source, out_bank, '--unknown')):
            code, out, err = run(*args)
            self.assertEqual(code, 2, (args, out, err))
            self.assertTrue(err, args)
            self.assertEqual(snapshot(self.tmp), before, args)

    def test_sysex_input_and_json_output(self):
        source = self.tmp / 'in.syx'
        source.write_bytes(encode_sysex(self.convertible[-1]))
        code, _, err = run(source, self.tmp / 'out.vspatterns')
        self.assertEqual((code, err), (0, ''))
        self.assertEqual(load_bank(self.tmp / 'out.vspatterns'), [Pattern(None, self.expected[-1])])
        self.assertEqual(json.loads((self.tmp / 'out.vspatterns').read_text())['format'], 'volcastudio-pattern-bank')


if __name__ == '__main__':
    unittest.main()

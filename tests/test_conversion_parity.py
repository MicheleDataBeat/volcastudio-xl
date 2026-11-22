"""The Desktop App and the Browser App convert and rebuild in the same way.

Both apps only present volcastudio.bank_conversion; this file pins the behaviour around it that they must share:
the same bytes in the new bank, no file when no memory converts, the same suggested name for a new bank (a free
one, never an existing file), and the Korg factory patterns (set 1 or set 2, as the user chooses) rebuilt from the
updater the user already added in Firmware. Synthetic data only: the golden vectors (tests/data/lmx6) and the synthetic Korg updater of
lumon_build.synthetic_case; nothing is sent.
"""
import os
os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
os.environ['QT_QPA_PLATFORMTHEME'] = 'none'
import importlib.util
import inspect
import tempfile
import time
import unittest
from pathlib import Path

from test_pattern_lmx6 import decode, vectors
from volcastudio import bank_conversion, lumon_build
from volcastudio.config import Config
from volcastudio.firmware import add_korg_updater
from volcastudio.patterns import LMX6_PROFILE, Pattern, bank_to_json, blank_pattern, load_bank, save_bank
from volcastudio.wmc.workspace import Workspace

QT = importlib.util.find_spec('PySide6') is not None


def golden(name):
    case = next(c for c in vectors('native-to-lmx6.json')['cases'] if c['name'] == name)
    return decode(case['source']), decode(case['output'])


@unittest.skipUnless(QT, 'Native Qt is required for the Desktop App')
class ConversionParityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from PySide6.QtWidgets import QApplication
        cls.app = QApplication.instance() or QApplication([])

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        root = Path(self.tmp.name)
        self.config = Config(*(root / name for name in ('config', 'data', 'state', 'cache', 'packs', 'syro')))
        self.config.patterns.mkdir(parents=True, exist_ok=True)
        self.browser = Workspace(self.config)

    def desktop(self, patterns=None, path=None):
        from volcastudio.desktop_conversion import ConversionDialog
        dialog = ConversionDialog(self.config, patterns, path)
        self.addCleanup(dialog.close)
        return dialog

    def open_in_browser(self, path):
        self.browser.set_bank(load_bank(path), path.name, path)

    def wait(self, dialog):
        deadline = time.monotonic() + 30
        while dialog.job is not None and time.monotonic() < deadline:
            self.app.processEvents()
            time.sleep(0.01)
        self.app.processEvents()
        self.assertIsNone(dialog.job)

    def test_both_apps_offer_the_same_free_name_for_the_new_bank(self):
        source = save_bank(self.config.patterns / 'tuesday.vspatterns', [Pattern(0, golden('native-6500')[0])])
        offered = {}
        dialog = self.desktop(load_bank(source), source)
        dialog.ask_destination = lambda title, name: offered.setdefault('desktop', name) and None
        for round_ in range(2):
            offered.clear()
            self.open_in_browser(source)
            browser = self.browser.conversion_preview()['suggested_name'] + '.vspatterns'
            dialog.convert()
            self.assertEqual(offered['desktop'], browser)
            self.assertEqual(browser, ['tuesday-databeat-os-1.1.vspatterns', 'tuesday-databeat-os-1.1-2.vspatterns'][round_])
            self.assertFalse((self.config.patterns / browser).exists())
            (self.config.patterns / browser).write_text('an existing bank is never offered')
        # Korg factory patterns: the same free name too, one per set (round 2: the name says the set).
        dialog.ask_updater = lambda: ''
        names = []
        self.assertTrue(hasattr(dialog, 'factory_set'), 'the Desktop App offers no choice of factory set')
        for number in (1, 2):
            dialog.factory_set.setCurrentIndex(dialog.factory_set.findData(number))
            for round_ in range(2):
                browser = self.browser.factory_name(number) + '.vspatterns'
                self.assertEqual(self.browser.factory_names()[str(number)] + '.vspatterns', browser)
                dialog.ask_destination = lambda title, name: names.append(name) and None
                dialog.ask_updater = lambda: 'updater.zip'
                dialog.rebuild_factory()
                self.assertEqual(names[-1], browser)
                self.assertEqual(browser, [f'korg-factory-set-{number}-databeat-os-1.1.vspatterns',
                                           f'korg-factory-set-{number}-databeat-os-1.1-2.vspatterns'][round_])
                (self.config.patterns / browser).write_text('an existing bank is never offered')

    def test_both_apps_write_the_same_bank_or_nothing_when_nothing_converts(self):
        source_data, output = golden('native-6501')
        bank = [Pattern(0, source_data), Pattern(1, b'\xff' * 0xa40), blank_pattern(LMX6_PROFILE, 2)]
        path = save_bank(self.config.patterns / 'mixed.vspatterns', bank)
        self.open_in_browser(path)
        review = self.browser.conversion_preview()
        browser = self.browser.convert_bank({'name': 'from-browser', 'fingerprint': review['fingerprint']})
        dialog = self.desktop(load_bank(path), path)
        dialog.ask_destination = lambda title, name: str(self.config.patterns / 'from-desktop.vspatterns')
        dialog.convert()
        expected = bank_to_json(bank_conversion.convert(bank).patterns)
        self.assertTrue(browser['written'])
        self.assertEqual((self.config.patterns / 'from-browser.vspatterns').read_text(), expected)
        self.assertEqual((self.config.patterns / 'from-desktop.vspatterns').read_text(), expected)
        self.assertEqual(load_bank(self.config.patterns / 'from-desktop.vspatterns')[0].data, output)
        # Nothing converts: already DataBeat OS 1.1 and empty memories. Neither app writes a file.
        nothing = save_bank(self.config.patterns / 'nothing.vspatterns', bank[1:])
        before = sorted(p.name for p in self.config.patterns.iterdir())
        self.open_in_browser(nothing)
        result = self.browser.convert_bank({'name': 'nothing-browser',
                                            'fingerprint': self.browser.conversion_preview()['fingerprint']})
        self.assertFalse(result['written'])
        dialog = self.desktop(load_bank(nothing), nothing)
        dialog.ask_destination = lambda title, name: str(self.config.patterns / 'nothing-desktop.vspatterns')
        self.assertFalse(dialog.convert_button.isEnabled())
        self.assertIsNone(dialog.convert())
        self.assertEqual(sorted(p.name for p in self.config.patterns.iterdir()), before)

    def test_both_apps_show_the_same_words_for_every_problem(self):
        # Regia's addendum (round 2), defect 3: the user wording comes once from the shared backend; each app shows it
        # in the memory's own row, without the memory's name and without format names.
        spacing = next(c for c in vectors('lmx3-to-lmx6.json')['cases'] if c['name'] == 'refused-spacing-5')
        lmx4 = bytearray(blank_pattern(LMX6_PROFILE, 6).data)
        lmx4[0xa20:0xa24] = b'LMX4'
        bank = [Pattern(3, decode(spacing['source'])), Pattern(4, golden('native-6500')[0][:0x40 + 1] + bytes([5])
                                                               + golden('native-6500')[0][0x40 + 2:]),
                Pattern(6, bytes(lmx4))]
        path = save_bank(self.config.patterns / 'problems.vspatterns', bank)
        self.open_in_browser(path)
        browser = {row['memory']: [issue.get('text') for issue in row['issues']]
                   for row in self.browser.conversion_preview()['memories']}
        dialog = self.desktop(load_bank(path), path)
        table = dialog.table
        desktop = {table.item(r, 0).text(): table.item(r, 3).text() for r in range(table.rowCount())}
        self.assertEqual(set(browser), {'Memory 4', 'Memory 5', 'Memory 7'})
        self.assertEqual(browser['Memory 4'], ['Part 3: Echo spacing 1/4. has no equivalent in DataBeat OS 1.1.'])
        self.assertTrue(desktop['Memory 4'].startswith(browser['Memory 4'][0] + ' '), desktop['Memory 4'])
        for name in ('Memory 5', 'Memory 7'):                       # refused: exactly the same lines
            self.assertTrue(browser[name] and all(browser[name]), browser[name])
            self.assertEqual(desktop[name], '\n'.join(browser[name]))
            self.assertNotIn(name, desktop[name])

    def test_both_apps_rebuild_the_factory_patterns_from_the_updater_added_in_firmware(self):
        sources = [golden(name)[0] for name in ('native-6500', 'native-6501', 'native-low-eg-slice-values')]
        outputs = [golden(name)[1] for name in ('native-6500', 'native-6501', 'native-low-eg-slice-values')]
        # Set 2 of the synthetic image: the same three vectors in another order (each memory differs from set 1's).
        order = {1: [k % 3 for k in range(10)], 2: [2, 2, 0, 1, 0, 1, 1, 2, 0, 2]}
        self.assertIn('factory_set_2', inspect.signature(lumon_build.synthetic_case).parameters,
                      'the synthetic image has no set 2')
        korg_wav, patch = lumon_build.synthetic_case(factory_patterns=[sources[i] for i in order[1]],
                                                     factory_set_2=[sources[i] for i in order[2]])
        updater = Path(self.tmp.name) / 'synthetic.wav'
        updater.write_bytes(korg_wav)
        expected = {number: [Pattern(k, outputs[i]) for k, i in enumerate(order[number])] for number in (1, 2)}
        with lumon_build.override(patch):
            add_korg_updater(updater, self.config, patch)        # "Add Korg 1.42 updater" in Firmware
            updater.unlink()                                       # only the copy kept in Firmware remains
            dialog = self.desktop()
            dialog.ask_updater = lambda: self.fail('the Desktop App asked for a file although one was added')
            dialog.ask_destination = lambda title, name: self.fail('the Desktop App went on without a set')
            with self.assertRaisesRegex(ValueError, 'Choose set 1 or set 2'):
                self.browser.factory_patterns('factory-browser-no-set')
            with self.assertRaisesRegex(ValueError, 'Choose set 1 or set 2'):
                dialog.rebuild_factory()
            for number in (1, 2):
                browser = self.browser.factory_patterns(f'factory-browser-{number}', number)
                self.assertEqual((browser['memories'], browser['factory_set']), (10, number))
                dialog.factory_set.setCurrentIndex(dialog.factory_set.findData(number))
                dialog.ask_destination = lambda title, name: str(self.config.patterns / f'factory-desktop-{number}.vspatterns')
                dialog.rebuild_factory()
                self.wait(dialog)
        for number in (1, 2):
            self.assertEqual(load_bank(self.config.patterns / f'factory-browser-{number}.vspatterns'), expected[number])
            self.assertEqual(load_bank(self.config.patterns / f'factory-desktop-{number}.vspatterns'), expected[number])
        self.assertFalse((self.config.patterns / 'factory-browser-no-set.vspatterns').exists())


if __name__ == '__main__':
    unittest.main()

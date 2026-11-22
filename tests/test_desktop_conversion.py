"""Desktop App conversion window: plan shown per memory, explicit spacing choices, new file only.

The synthetic mixed bank is made of the existing golden vectors (tests/data/lmx6) plus hand-made payloads.
Expected source kinds and statuses come from the conversion contract (shared API.md) and decision S1;
converted memories are checked against the golden outputs, and the saved file against convert()'s output.
No device is opened, nothing is sent.
"""
import os
os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
os.environ['QT_QPA_PLATFORMTHEME'] = 'none'
import importlib.util
import tempfile
import time
import unittest
from pathlib import Path
from unittest.mock import patch

from volcastudio.patterns import LMX6_PROFILE, Pattern, bank_to_json, blank_pattern, load_bank, save_bank
from test_pattern_lmx6 import decode, vectors

QT_AVAILABLE = importlib.util.find_spec('PySide6') is not None
CONVERT = 'Convert to DataBeat OS 1.1…'


def with_spacing(pattern, part, index):
    """Echo spacing of a part (1–10), LMX2/LMX3 table index 0–7, in bits 3–5 of byte 0xa26 + part - 1."""
    raw = bytearray(pattern.data)
    raw[0xa26 + part - 1] = (raw[0xa26 + part - 1] & 0xc7) | (index << 3)
    return Pattern(pattern.slot, bytes(raw))


def mixed_bank():
    """(bank, expected) — expected[slot] = (source kind, plan status, golden LMX6 output or None)."""
    native, lmx3, lmx5 = (vectors(name)['cases'] for name in
                          ('native-to-lmx6.json', 'lmx3-to-lmx6.json', 'lmx5-to-lmx6.json'))
    lum1 = bytearray(blank_pattern('lumon-xl', 6).data)
    lum1[0xa20:0xa24] = b'LUM1'
    entries = [
        (0, decode(lmx5[0]['output']), 'lmx6', 'already_latest', None),
        (1, decode(lmx3[0]['source']), 'lmx3', 'ready', decode(lmx3[0]['output'])),
        (2, decode(lmx3[3]['source']), 'lmx3', 'needs_choice', None),   # part 3 on 1/4. (S1; vector parts are 0-based)
        (3, decode(native[0]['source']), 'korg', 'ready', decode(native[0]['output'])),
        (4, decode(native[7]['source']), 'korg', 'refused', None),       # unrepresentable row 9 cell
        (5, b'\xff' * 0xa40, 'empty', 'empty', None),
        (6, bytes(lum1), 'unsupported', 'refused', None),
        (7, with_spacing(blank_pattern('lumon-xl', 7), 9, 7).data, 'lmx2', 'needs_choice', None),  # part 9 on 1 bar
        (8, decode(lmx5[1]['source']), 'lmx5', 'ready', decode(lmx5[1]['output'])),
        (9, decode(lmx3[1]['source']), 'lmx3', 'ready', decode(lmx3[1]['output'])),
        (None, decode(native[1]['source']), 'korg', 'ready', decode(native[1]['output'])),
    ]
    bank = [Pattern(slot, data) for slot, data, *_ in entries]
    expected = {slot: (kind, status, output) for slot, _, kind, status, output in entries}
    return bank, expected


# Parts waiting for a spacing choice in mixed_bank(), with the old spacing name (LMX3 table).
CHOICES = {(2, 3): '1/4.', (7, 9): '1 bar'}


class ConversionSummaryTests(unittest.TestCase):
    """The words of the summary, from the backend's plan and results (no Qt)."""

    def test_every_memory_is_reported_in_its_group_with_the_reasons(self):
        from volcastudio import outie_model as model
        self.assertTrue(hasattr(model, 'conversion_summary'), 'no conversion summary in the Desktop App model')
        from volcastudio import bank_conversion
        bank, expected = mixed_bank()
        plans = bank_conversion.plan(bank)
        self.assertEqual([(p.slot, p.source, p.status) for p in plans],
                         [(slot, kind, status) for slot, (kind, status, _) in expected.items()])
        self.assertEqual({(c.slot, c.part): c.current for p in plans for c in p.choices if p.status == 'needs_choice'},
                         CHOICES)
        result = bank_conversion.convert(bank, {(2, 3): '1/4'})
        lines = model.conversion_summary(plans, result.results, Path('new.vspatterns')).splitlines()
        self.assertEqual(lines[0], 'Converted: 6 — Memory 2, Memory 3, Memory 4, Memory 9, Memory 10, Current snapshot')
        self.assertEqual(lines[1], 'Unchanged: 2 — Memory 1 (already DataBeat OS 1.1), Memory 6 (empty)')
        self.assertEqual(lines[2], 'Waiting for a choice: 1 — Memory 8 (part 9: 1 bar)')
        self.assertEqual(lines[3], 'Refused: 2 — Memory 5, Memory 7')
        reasons = [line.strip() for line in lines[4:-2]]
        refused = [r for r in result.results if r.status == 'refused']
        self.assertEqual(reasons, [issue['message'] for r in refused for issue in r.issues])
        self.assertTrue(any('Memory 5' in reason for reason in reasons))
        self.assertTrue(any('Memory 7' in reason for reason in reasons))
        self.assertEqual(lines[-2], 'Memories waiting for a choice or refused stay exactly as they were.')
        self.assertEqual(lines[-1], 'Saved as a new bank: new.vspatterns. The original file is unchanged.')

    def test_save_new_bank_never_replaces_a_file(self):
        from volcastudio import outie_model as model
        self.assertTrue(hasattr(model, 'save_new_bank'), 'no new-file-only bank save in the Desktop App model')
        bank = [blank_pattern(LMX6_PROFILE, 0)]
        with tempfile.TemporaryDirectory() as tmp:
            existing = Path(tmp) / 'existing.vspatterns'
            existing.write_bytes(b'keep me')
            with self.assertRaises(FileExistsError):
                model.save_new_bank(existing, bank)
            self.assertEqual(existing.read_bytes(), b'keep me')
            link = Path(tmp) / 'dangling.vspatterns'
            link.symlink_to(Path(tmp) / 'nowhere')
            with self.assertRaises(FileExistsError):
                model.save_new_bank(link, bank)
            self.assertFalse((Path(tmp) / 'nowhere').exists())
            fresh = model.save_new_bank(Path(tmp) / 'fresh.vspatterns', bank)
            self.assertEqual(fresh.read_text(), bank_to_json(bank))


@unittest.skipUnless(QT_AVAILABLE, 'Optional Desktop App dependencies are not installed')
class ConversionWindowTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from PySide6.QtWidgets import QApplication
        cls.app = QApplication.instance() or QApplication([])

    def setUp(self):
        from volcastudio.config import Config
        from volcastudio.outie import Studio
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        p = Path(self.tmp.name)
        self.config = Config(p/'config', p/'data', p/'state', p/'cache', p/'packs', p/'syro')
        self.window = Studio(self.config, discover_devices=False)
        self.addCleanup(self.window.close)
        self.bank, self.expected = mixed_bank()
        self.bank_path = save_bank(p / 'backup.vspatterns', self.bank)
        self.original = self.bank_path.read_bytes()
        self.window.set_bank(load_bank(self.bank_path), self.bank_path)

    def conversion_button(self):
        from PySide6.QtWidgets import QPushButton
        page = self.window.tabs.widget(1)
        buttons = {b.text(): b for b in page.findChildren(QPushButton)}
        self.assertIn(CONVERT, buttons, 'the Patterns section has no conversion button')
        return buttons[CONVERT]

    def open_dialog(self):
        """Press the conversion button of the Patterns section and return the window it opens."""
        self.conversion_button().click()
        self.app.processEvents()
        dialog = getattr(self.window, 'conversion_dialog', None)
        self.assertIsNotNone(dialog)
        self.addCleanup(dialog.close)
        self.assertTrue(dialog.isVisible())
        return dialog

    def rows(self, dialog):
        table = dialog.table
        return [tuple(table.item(row, column).text() for column in range(table.columnCount()))
                for row in range(table.rowCount())]

    def convert_to(self, dialog, destination):
        dialog.ask_destination = lambda title, name: str(destination)
        dialog.convert_button.click()
        self.app.processEvents()

    def test_the_window_lists_every_memory_with_its_source_and_status(self):
        dialog = self.open_dialog()
        from volcastudio import bank_conversion
        from volcastudio.outie_model import PLAN_WORDS
        rows = self.rows(dialog)
        names = [f'Memory {slot + 1}' if slot is not None else 'Current snapshot' for slot in self.expected]
        self.assertEqual([row[:3] for row in rows],
                         [(name, bank_conversion.SOURCE_LABELS[kind], PLAN_WORDS[status])
                          for name, (kind, status, _) in zip(names, self.expected.values())])
        self.assertEqual(len(set(PLAN_WORDS.values())), 5)
        details = {row[0]: row[3] for row in rows}
        # Every refusal carries its reasons; every waiting part names the part and its old spacing.
        plans = {p.slot: p for p in bank_conversion.plan(self.bank)}
        report = dialog.summary.toPlainText()   # the full reasons, also where the column is too narrow
        for slot in (4, 6):
            self.assertTrue(plans[slot].issues)
            for issue in plans[slot].issues:
                # Regia's addendum (round 2): the backend's words for the user, without the memory in its own row.
                self.assertIn('text', issue, 'the backend gives no words for the user')
                self.assertIn(issue['text'], details[f'Memory {slot + 1}'])
                self.assertIn(issue['text'], report)
            self.assertNotIn(f'Memory {slot + 1}', details[f'Memory {slot + 1}'])
        self.assertIn('Memory 3 — Waiting for your spacing choice:', report)
        self.assertIn('Memory 8 — Waiting for your spacing choice:', report)
        self.assertIn('Part 3', details['Memory 3'])
        self.assertIn('1/4.', details['Memory 3'])
        self.assertIn('Part 9', details['Memory 8'])
        self.assertIn('1 bar', details['Memory 8'])
        self.assertIn(str(self.bank_path), dialog.source.text())

    def test_no_selector_has_a_value_until_the_user_picks_one(self):
        from PySide6.QtWidgets import QComboBox
        dialog = self.open_dialog()
        from volcastudio import bank_conversion
        selectors = dialog.choices_box.findChildren(QComboBox)
        self.assertEqual(len(selectors), len(CHOICES))
        self.assertEqual(set(dialog.combos), set(CHOICES))
        offered = {(c.slot, c.part): c.options for p in bank_conversion.plan(self.bank) for c in p.choices}
        for key, combo in dialog.combos.items():
            self.assertEqual(combo.currentIndex(), -1, key)
            self.assertIsNone(combo.currentData(), key)
            self.assertEqual(combo.currentText(), '', key)
            self.assertEqual(tuple(combo.itemText(i) for i in range(combo.count())), offered[key], key)
            self.assertTrue(offered[key])
        self.assertEqual(dialog.choices(), {})
        # Converting without a choice leaves both memories exactly as they were.
        out = Path(self.tmp.name) / 'no-choice.vspatterns'
        self.convert_to(dialog, out)
        saved = {p.slot: p.data for p in load_bank(out)}
        self.assertEqual(saved[2], self.bank[2].data)
        self.assertEqual(saved[7], self.bank[7].data)
        self.assertIn('Waiting for a choice: 2', dialog.summary.toPlainText())
        # Picking one option is the only way a value appears, and only for that part.
        combo = dialog.combos[(2, 3)]
        combo.setCurrentIndex(combo.findText('1/4'))
        self.assertEqual(dialog.choices(), {(2, 3): '1/4'})
        self.assertEqual(dialog.combos[(7, 9)].currentIndex(), -1)

    def test_the_row_details_and_summary_follow_each_spacing_choice(self):
        # Regia's addendum (round 2), defects 1 and 2: a chosen spacing shows in the memory's row, its details and the
        # summary box at once, and goes back to waiting when cleared; the count line has plain words.
        from volcastudio.outie_model import PLAN_WORDS
        dialog = self.open_dialog()
        from volcastudio import bank_conversion

        def row(name):
            return next(r for r in self.rows(dialog) if r[0] == name)

        waiting = ('Memory 3', bank_conversion.SOURCE_LABELS['lmx3'], PLAN_WORDS['needs_choice'])
        self.assertEqual(row('Memory 3')[:3], waiting)
        self.assertEqual(dialog.state.text(), '5 memories will be converted. Waiting for a choice: 2. Refused: 2. '
                                              'Already in the format or empty: 2.')
        texts = {issue['part']: issue.get('text') for issue in bank_conversion.plan(self.bank)[2].issues}
        self.assertEqual(texts, {3: 'Part 3: Echo spacing 1/4. has no equivalent in DataBeat OS 1.1.'})
        self.assertIn(texts[3], row('Memory 3')[3])
        combo = dialog.combos[(2, 3)]
        combo.setCurrentIndex(combo.findText('1/8'))
        self.assertEqual(row('Memory 3')[2], PLAN_WORDS['ready'])
        self.assertEqual(row('Memory 3')[3], 'Part 3: Echo spacing 1/4. → 1/8 (your choice).')
        report = dialog.summary.toPlainText()
        self.assertIn('Memory 3 — Ready to convert:\n  Part 3: Echo spacing 1/4. → 1/8 (your choice).', report)
        self.assertNotIn('Memory 3 — Waiting', report)
        self.assertIn('Memory 8 — Waiting for your spacing choice:', report)
        self.assertEqual(row('Memory 8')[2], PLAN_WORDS['needs_choice'])
        self.assertEqual(dialog.state.text(), '6 memories will be converted. Waiting for a choice: 1. Refused: 2. '
                                              'Already in the format or empty: 2.')
        # Cleared again: waiting, with the backend's words, everywhere.
        combo.setCurrentIndex(-1)
        self.assertEqual(row('Memory 3')[:3], waiting)
        self.assertIn(texts[3], row('Memory 3')[3])
        self.assertNotIn('your choice', row('Memory 3')[3])
        self.assertIn('Memory 3 — Waiting for your spacing choice:', dialog.summary.toPlainText())
        self.assertNotIn('Memory 3 — Ready', dialog.summary.toPlainText())
        self.assertEqual(dialog.state.text(), '5 memories will be converted. Waiting for a choice: 2. Refused: 2. '
                                              'Already in the format or empty: 2.')

    def test_a_memory_with_two_waiting_parts_is_ready_only_when_both_are_chosen(self):
        # Regia's addendum (round 2), defect 1: the row follows the choices of every listed part, not of the first one.
        from volcastudio.outie_model import PLAN_WORDS
        dialog = self.open_dialog()
        two = with_spacing(with_spacing(blank_pattern('lumon-xl-internal', 4), 3, 5), 7, 7)   # 1/4. and one bar
        dialog.load([two])
        self.assertEqual(set(dialog.combos), {(4, 3), (4, 7)})
        status, details = (lambda: dialog.table.item(0, 2).text()), (lambda: dialog.table.item(0, 3).text())
        dialog.combos[(4, 3)].setCurrentIndex(dialog.combos[(4, 3)].findText('1/8'))
        self.assertEqual(status(), PLAN_WORDS['needs_choice'])
        lines = details().splitlines()
        self.assertEqual(lines[0], 'Part 3: Echo spacing 1/4. → 1/8 (your choice).')
        self.assertTrue(lines[1].startswith('Part 7: Echo spacing 1 bar has no equivalent in DataBeat OS 1.1.'), lines[1])
        self.assertIn('Memory 5 — Waiting for your spacing choice:', dialog.summary.toPlainText())
        self.assertEqual(dialog.state.text(), '0 memories will be converted. Waiting for a choice: 1. Refused: 0. '
                                              'Already in the format or empty: 0.')
        dialog.combos[(4, 7)].setCurrentIndex(dialog.combos[(4, 7)].findText('1/2'))
        self.assertEqual(status(), PLAN_WORDS['ready'])
        self.assertEqual(details().splitlines(), ['Part 3: Echo spacing 1/4. → 1/8 (your choice).',
                                                  'Part 7: Echo spacing 1 bar → 1/2 (your choice).'])
        self.assertIn('Memory 5 — Ready to convert:', dialog.summary.toPlainText())
        self.assertEqual(dialog.state.text(), '1 memory will be converted. Waiting for a choice: 0. Refused: 0. '
                                              'Already in the format or empty: 0.')

    def test_the_count_line_says_one_memory_in_the_singular(self):
        self.conversion_button()
        from volcastudio import bank_conversion
        plans = [bank_conversion.MemoryPlan(1, 'korg', 'ready', (), ())]
        with patch.object(bank_conversion, 'plan', return_value=plans):
            dialog = self.open_dialog()
        self.assertEqual(dialog.state.text(), '1 memory will be converted. Waiting for a choice: 0. Refused: 0. '
                                              'Already in the format or empty: 0.')

    def test_selectors_only_for_memories_waiting_for_a_choice(self):
        # A refused memory may list a dotted-1/4 part among its problems, but no choice can make it convertible:
        # it gets no selector (API-CHANGES 3). Only the memory waiting for a choice gets one, for each listed part.
        self.conversion_button()
        from volcastudio import bank_conversion
        options = ('1/32', '1/16t', '1/16', '1/8t', '1/8', '1/8.', '1/4', '1/2')
        issue = dict(slot=1, kind='noncanonical_motion', message='Memory 2: part 1, step 1: cell 50', part=1, step=1)
        plans = [bank_conversion.MemoryPlan(1, 'lmx3', 'refused', (issue,),
                                            (bank_conversion.SpacingChoice(1, 4, '1/4.', options),)),
                 bank_conversion.MemoryPlan(2, 'lmx3', 'needs_choice', (),
                                            (bank_conversion.SpacingChoice(2, 6, '1 bar', options),
                                             bank_conversion.SpacingChoice(2, 7, '1/4.', options)))]
        with patch.object(bank_conversion, 'plan', return_value=plans):
            dialog = self.open_dialog()
        self.assertEqual(set(dialog.combos), {(2, 6), (2, 7)})
        self.assertTrue(all(combo.currentIndex() == -1 for combo in dialog.combos.values()))

    def test_convert_writes_a_new_file_whose_bytes_equal_convert_output(self):
        dialog = self.open_dialog()
        from volcastudio import bank_conversion
        combo = dialog.combos[(2, 3)]
        combo.setCurrentIndex(combo.findText('1/2'))
        out = Path(self.tmp.name) / 'converted.vspatterns'
        self.convert_to(dialog, out)
        expected = bank_conversion.convert(self.bank, {(2, 3): '1/2'})
        self.assertEqual(out.read_bytes(), bank_to_json(expected.patterns).encode())
        self.assertEqual(self.bank_path.read_bytes(), self.original)
        saved = load_bank(out)
        self.assertEqual([p.slot for p in saved], [p.slot for p in self.bank])
        for pattern, source in zip(saved, self.bank):
            kind, status, golden = self.expected[source.slot]
            if golden is not None:
                self.assertEqual(pattern.data, golden, source.slot)          # golden vector output
            elif source.slot != 2:
                self.assertEqual(pattern.data, source.data, source.slot)     # untouched: same bytes
        self.assertEqual(saved[2].firmware, LMX6_PROFILE)
        # The new bank opens in the Patterns section, ready for restoring.
        self.assertEqual(self.window.bank_path, out)
        self.assertEqual([p.data for p in self.window.bank], [p.data for p in saved])
        summary = dialog.summary.toPlainText()
        self.assertIn('Converted: 6', summary)
        self.assertIn(str(out), summary)

    def test_an_existing_file_is_never_replaced(self):
        dialog = self.open_dialog()
        other = Path(self.tmp.name) / 'other.vspatterns'
        other.write_bytes(b'another bank')
        for destination, content in ((self.bank_path, self.original), (other, b'another bank')):
            self.convert_to(dialog, destination)
            self.assertEqual(destination.read_bytes(), content)
            self.assertIn('already exists', dialog.summary.toPlainText())
            self.assertEqual(self.window.bank_path, self.bank_path)
        self.assertEqual(sorted(p.name for p in Path(self.tmp.name).glob('*.vspatterns')),
                         ['backup.vspatterns', 'other.vspatterns'])

    def test_open_a_backup_from_the_window(self):
        dialog = self.open_dialog()
        backup = save_bank(Path(self.tmp.name) / 'volca-backup.vspatterns', self.bank[:2])
        dialog.ask_bank = lambda: str(backup)
        dialog.open_button.click()
        self.app.processEvents()
        self.assertEqual([row[0] for row in self.rows(dialog)], ['Memory 1', 'Memory 2'])
        self.assertIn(str(backup), dialog.source.text())
        self.assertEqual(dialog.combos, {})

    def wait_for(self, dialog):
        deadline = time.monotonic() + 20
        while dialog.job is not None and time.monotonic() < deadline:
            self.app.processEvents()
            time.sleep(0.01)
        self.app.processEvents()
        self.assertIsNone(dialog.job)

    def test_rebuild_korg_factory_patterns_as_a_new_bank(self):
        dialog = self.open_dialog()
        from volcastudio import bank_conversion
        from volcastudio.outie_model import PLAN_WORDS
        factory = [blank_pattern(LMX6_PROFILE, slot) for slot in range(10)]
        updater = Path(self.tmp.name) / 'synthetic-updater.zip'
        updater.write_bytes(b'synthetic, no Korg bytes')
        out = Path(self.tmp.name) / 'factory.vspatterns'
        dialog.ask_updater = lambda: str(updater)
        dialog.ask_destination = lambda title, name: str(out)
        self.assertTrue(hasattr(dialog, 'factory_set'), 'the window offers no choice of factory set')
        dialog.factory_set.setCurrentIndex(dialog.factory_set.findData(1))   # the user chooses set 1
        with patch.object(bank_conversion, 'factory_bank', return_value=factory) as rebuild:
            dialog.factory_button.click()
            self.wait_for(dialog)
        rebuild.assert_called_once_with(str(updater), factory_set=1)
        self.assertEqual(out.read_bytes(), bank_to_json(factory).encode())
        self.assertEqual([row[2] for row in self.rows(dialog)], [PLAN_WORDS['already_latest']] * 10)
        self.assertEqual(self.window.bank_path, out)
        # An existing destination is refused before the updater is read.
        with patch.object(bank_conversion, 'factory_bank', return_value=factory) as rebuild:
            dialog.factory_button.click()
            self.wait_for(dialog)
        rebuild.assert_not_called()
        self.assertEqual(out.read_bytes(), bank_to_json(factory).encode())
        self.assertIn('already exists', dialog.summary.toPlainText())

    def test_the_factory_set_is_chosen_by_the_user_and_never_preselected(self):
        # Round 2: the Korg 1.42 updater holds two sets of ten factory patterns. The set is an explicit choice, as the
        # spacing choice of decision S1: no set is preselected and the rebuild waits for one.
        from PySide6.QtWidgets import QComboBox
        dialog = self.open_dialog()
        from volcastudio import bank_conversion
        selector = getattr(dialog, 'factory_set', None)
        self.assertIsInstance(selector, QComboBox, 'the window offers no choice of factory set')
        self.assertEqual([(selector.itemText(i), selector.itemData(i)) for i in range(selector.count())],
                         [('Set 1', 1), ('Set 2', 2)])
        self.assertEqual(selector.currentIndex(), -1)
        self.assertEqual(selector.currentText(), '')
        self.assertFalse(dialog.factory_button.isEnabled())
        factory = [blank_pattern(LMX6_PROFILE, slot) for slot in range(10)]
        updater = Path(self.tmp.name) / 'synthetic-updater.zip'
        updater.write_bytes(b'synthetic, no Korg bytes')
        asked = []
        dialog.ask_updater = lambda: asked.append('updater') or str(updater)
        dialog.ask_destination = lambda title, name: asked.append((title, name)) or str(Path(self.tmp.name) / name)
        # Without a set: refused with a clear message, before any file is asked for or read.
        with patch.object(bank_conversion, 'factory_bank', return_value=factory) as rebuild:
            dialog.factory_button.click()                      # disabled: nothing happens
            dialog.guarded(dialog.rebuild_factory)             # called anyway: refused
            self.wait_for(dialog)
        rebuild.assert_not_called()
        self.assertEqual(asked, [])
        self.assertIn('Choose set 1 or set 2 of the Korg factory patterns', dialog.summary.toPlainText())
        self.assertEqual(sorted(p.name for p in Path(self.tmp.name).glob('korg-factory*')), [])
        # Each set is reachable; the suggested name says the set and is never an existing bank.
        for number in (2, 1):
            selector.setCurrentIndex(selector.findData(number))
            self.assertTrue(dialog.factory_button.isEnabled())
            asked.clear()
            with patch.object(bank_conversion, 'factory_bank', return_value=factory) as rebuild:
                dialog.factory_button.click()
                self.assertIsNotNone(dialog.job)
                self.assertFalse(selector.isEnabled(), 'the set can change while the updater is read')
                self.assertFalse(dialog.factory_button.isEnabled())
                self.wait_for(dialog)
            rebuild.assert_called_once_with(str(updater), factory_set=number)
            name = f'korg-factory-set-{number}-databeat-os-1.1.vspatterns'
            self.assertEqual(asked, ['updater', (f'Save the Korg factory patterns, set {number}, as a new bank', name)])
            self.assertEqual((Path(self.tmp.name) / name).read_bytes(), bank_to_json(factory).encode())
            self.assertIn(f'Korg factory patterns, set {number}', dialog.summary.toPlainText())
            self.assertEqual(selector.currentData(), number)       # the choice stays the user's
            self.assertTrue(dialog.factory_button.isEnabled())
        # A bank with set 1's suggested name exists: the suggestion moves to a new name.
        self.config.patterns.mkdir(parents=True, exist_ok=True)
        (self.config.patterns / 'korg-factory-set-1-databeat-os-1.1.vspatterns').write_text('an existing bank')
        asked.clear()
        selector.setCurrentIndex(selector.findData(1))
        with patch.object(bank_conversion, 'factory_bank', return_value=factory):
            dialog.factory_button.click()
            self.wait_for(dialog)
        self.assertEqual(asked[1][1], 'korg-factory-set-1-databeat-os-1.1-2.vspatterns')

    def test_the_conversion_button_does_not_widen_the_patterns_section(self):
        # Other rows of the section already need more than 640 px (the page scrolls there); the row that holds
        # the conversion button must fit the smallest window on its own, with the button in view.
        from PySide6 import QtCore
        from PySide6.QtWidgets import QPushButton
        from volcastudio.outie import STYLE
        self.open_dialog().close()
        self.app.setStyleSheet(STYLE)
        self.addCleanup(self.app.setStyleSheet, '')
        self.window.tabs.setCurrentIndex(1)
        self.window.show()
        page = self.window.tabs.widget(1)
        button = next(b for b in page.findChildren(QPushButton) if b.text() == CONVERT)
        layout = page.widget().layout()
        rows = [layout.itemAt(i) for i in range(layout.count()) if layout.itemAt(i).layout() is not None]
        row = next(item for item in rows
                   if any(item.layout().itemAt(j).widget() is button for j in range(item.layout().count())))
        for size in ((640, 480), (800, 600)):
            self.window.resize(*size)
            self.app.processEvents()
            self.assertLessEqual(row.minimumSize().width(), page.viewport().width(), size)
            rect = QtCore.QRect(button.mapTo(page.viewport(), QtCore.QPoint()), button.size())
            self.assertTrue(page.viewport().rect().contains(rect), (size, rect, page.viewport().rect()))

    def test_manual_button_opens_the_conversion_chapter(self):
        from PySide6.QtWidgets import QPushButton
        dialog = self.open_dialog()
        from volcastudio.manual import TOPICS
        buttons = {b.text(): b for b in dialog.findChildren(QPushButton)}
        buttons['Manual: converting patterns'].click()
        self.app.processEvents()
        self.assertEqual(self.window.tabs.tabText(self.window.tabs.currentIndex()), '05 / Manual')
        self.assertEqual(self.window.manual.current, TOPICS['conversion'])


if __name__ == '__main__':
    unittest.main()

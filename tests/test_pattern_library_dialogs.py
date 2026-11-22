"""Desktop App: every pattern-bank dialog starts in the pattern library, created first on a fresh home.

Regia's addendum to the round-2 integration (22 Nov 2026), from a media run on a fresh home (no pattern library
folder yet): the save dialog of the Korg factory-pattern rebuild opened in the home folder instead of the pattern
library (``config.patterns``). A file dialog given a folder that does not exist starts somewhere else, so the
folder must exist when the dialog opens. The same holds for every dialog that opens or saves a pattern bank: the
conversion screen (converted bank, factory bank, open a bank) and the 02 / Patterns section (open a bank, save a
copy, save a captured backup, decode a recorded backup, save a groove bank).

The expected folder is the configuration's pattern library, by definition of the requirement; each dialog is
opened from a home where that folder has just been removed. Offscreen Qt, temporary storage; device discovery,
MIDI and playback are refused by guards; every dialog is answered "cancel" once its start folder is recorded.
"""
import os
os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
os.environ['QT_QPA_PLATFORMTHEME'] = 'none'
import importlib.util
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from volcastudio.patterns import LMX3_PROFILE, SLOT_COUNT, blank_pattern

QT_AVAILABLE = importlib.util.find_spec('PySide6') is not None


@unittest.skipUnless(QT_AVAILABLE, 'Optional Desktop App dependencies are not installed')
class PatternLibraryDialogTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from PySide6.QtWidgets import QApplication
        cls.app = QApplication.instance() or QApplication([])

    def setUp(self):
        from volcastudio.config import Config
        from volcastudio.outie import Studio
        for target in ('volcastudio.desktop_audio._backend', 'volcastudio.desktop_audio._midi',
                       'volcastudio.desktop_audio.send_midi', 'volcastudio.pattern_device.send_current',
                       'volcastudio.transfer.play_stream', 'volcastudio.pattern_transfer.play_stream',
                       'volcastudio.pattern_device.backup_audio', 'volcastudio.bank_conversion.factory_bank'):
            guard = patch(target, side_effect=AssertionError('Nothing may run once a dialog is cancelled'))
            guard.start()
            self.addCleanup(guard.stop)
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        p = Path(tmp.name)
        self.config = Config(p/'config', p/'data', p/'state', p/'cache', p/'packs', p/'syro')
        self.window = Studio(self.config, discover_devices=False)
        self.addCleanup(self.window.close)
        self.dialogs = []

    def record(self, kind):
        """A stand-in for QFileDialog.<kind>: records the start folder and whether it exists, then cancels."""
        def dialog(parent, title, start, *args, **kwargs):
            start = Path(start)
            folder = start if kind == 'getOpenFileName' else start.parent
            self.dialogs.append((title, folder, folder.is_dir()))
            if 'updater' in title:    # not a bank: the factory rebuild asks for the Korg updater first
                return (str(Path(self.config.data) / 'volcasample_updater_1_42.zip'), '')
            return ('', '')
        return dialog

    def open_dialogs(self, action):
        from PySide6.QtWidgets import QFileDialog, QMessageBox
        shutil.rmtree(self.config.patterns, ignore_errors=True)   # a fresh home: no pattern library yet
        self.dialogs = []
        with patch.object(QFileDialog, 'getOpenFileName', self.record('getOpenFileName')), \
             patch.object(QFileDialog, 'getSaveFileName', self.record('getSaveFileName')), \
             patch.object(QMessageBox, 'question', return_value=QMessageBox.StandardButton.Yes):
            action()
        return [(title, folder, exists) for title, folder, exists in self.dialogs if 'updater' not in title]

    def conversion_window(self, patterns=None):
        from volcastudio.desktop_conversion import ConversionDialog
        window = ConversionDialog(self.config, patterns=patterns)
        self.addCleanup(window.close)
        return window

    def factory_rebuild(self):
        window = self.conversion_window()
        window.factory_set.setCurrentIndex(window.factory_set.findData(1))
        window.rebuild_factory()

    def converted_bank(self):
        window = self.conversion_window([blank_pattern(LMX3_PROFILE, slot) for slot in range(SLOT_COUNT)])
        window.convert()

    def captured_backup(self):
        self.window.backup_midi.addItem('Test MIDI output', 'test-port')
        self.window.backup_midi.setCurrentIndex(self.window.backup_midi.count() - 1)
        self.window.backup_input.addItem('Test audio input', 'test-input')
        self.window.backup_input.setCurrentIndex(self.window.backup_input.count() - 1)
        self.window.capture_backup()

    def bank_copy(self):
        self.window.set_bank([blank_pattern(LMX3_PROFILE, slot) for slot in range(SLOT_COUNT)])
        self.window.save_bank_copy()

    def recorded_backup(self):
        from volcastudio import outie_pattern_actions as actions
        from PySide6.QtWidgets import QFileDialog
        # The recording is chosen (a WAV path), then the destination dialog is cancelled.
        with patch.object(QFileDialog, 'getOpenFileName', lambda *a, **k: (
                self.record('getOpenFileName')(*a, **k), (str(Path(self.config.data) / 'backup.wav'), ''))[1]):
            actions.decode_recorded_backup(self.window)

    def groove_bank(self):
        self.window.reset_groove.setChecked(True)
        self.window.groove_combos[0].setCurrentIndex(1)
        self.window.save_grooves()

    def test_every_pattern_bank_dialog_starts_in_the_library_even_on_a_fresh_home(self):
        actions = {
            'conversion screen: Korg factory patterns, set 1': (self.factory_rebuild, 1),
            'conversion screen: converted bank': (self.converted_bank, 1),
            'conversion screen: open a bank': (lambda: self.conversion_window().open_bank(), 1),
            '02 / Patterns: open a bank': (self.window.open_bank, 1),
            '02 / Patterns: save a bank copy': (self.bank_copy, 1),
            '02 / Patterns: save a captured backup': (self.captured_backup, 1),
            '02 / Patterns: decode a recorded backup': (self.recorded_backup, 2),
            '02 / Patterns: save a groove bank': (self.groove_bank, 1),
        }
        for name, (action, count) in actions.items():
            with self.subTest(dialog=name):
                dialogs = self.open_dialogs(action)
                self.assertEqual(len(dialogs), count, dialogs)
                for title, folder, exists in dialogs:
                    self.assertEqual((title, folder, exists), (title, Path(self.config.patterns), True))


if __name__ == '__main__':
    unittest.main()

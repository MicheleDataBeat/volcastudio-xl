"""Desktop App "02 / Patterns": the words a musician reads while backing up and in the bank view.

Regia addendum, round 2 (22 Nov 2026), from the media run of the Desktop App:
1. The pattern backup reported its progress as raw numbers in the activity log ("9 11", "10 11", ...). Progress
   is shown in words, "received N of 11 (10 memories + current snapshot)", on the progress bar, and the log is
   not flooded: it gets the result line only.
2. The bank view showed the internal profile token of each memory (e.g. "databeat-os-1.1-lmx6",
   "lumon-xl-internal"). It shows the user label instead: the words of the conversion screen,
   bank_conversion.SOURCE_LABELS.

Offscreen Qt, temporary storage; device discovery, MIDI and playback are refused by guards.
"""
import os
os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
os.environ['QT_QPA_PLATFORMTHEME'] = 'none'
import contextlib
import importlib.util
import re
import tempfile
import time
import unittest
from pathlib import Path
from unittest.mock import patch

from tools.check_product_name import NAMES
from volcastudio.bank_conversion import SOURCE_LABELS
from volcastudio.patterns import (LMX3_PROFILE, LMX5_PROFILE, LMX6_PROFILE, PATTERN_SIZE, SLOT_COUNT, Pattern,
                                  blank_pattern, save_bank)

QT_AVAILABLE = importlib.util.find_spec('PySide6') is not None
# Internal profile tokens (patterns.Pattern.firmware values) never on screen; nor the internal codename or edition
# names, matched with the product-name check's own pattern (tools/check_product_name.NAMES) instead of spelled here.
INTERNAL_TOKENS = ('lumon-xl', 'lumon-xl-internal', 'databeat-os-1.1-lmx6', 'databeat-os-1.1', 'pajen', 'opaque')


def internal_names(text):
    lowered = text.lower()
    return [token for token in INTERNAL_TOKENS if token in lowered] + NAMES.findall(text)


def with_marker(marker, slot):
    raw = bytearray(blank_pattern('lumon-xl', slot).data)
    raw[0xa20:0xa24] = marker
    return Pattern(slot, bytes(raw))


def every_format():
    """A bank with one memory per pattern format Studio reads, and a current snapshot; with the conversion
    screen's words for each (SOURCE_LABELS), chosen here by format, not by the code under test."""
    return [
        (with_marker(b'\0\0\0\0', 0), SOURCE_LABELS['korg']),               # native Korg pattern
        (blank_pattern('lumon-xl', 1), SOURCE_LABELS['lmx2']),               # earlier XL firmware
        (blank_pattern(LMX3_PROFILE, 2), SOURCE_LABELS['lmx3']),             # DataBeat OS 1.0
        (blank_pattern(LMX5_PROFILE, 3), SOURCE_LABELS['lmx5']),
        (blank_pattern(LMX6_PROFILE, 4), SOURCE_LABELS['lmx6']),             # DataBeat OS 1.1
        (Pattern(5, bytes(PATTERN_SIZE)), SOURCE_LABELS['empty']),           # uninitialized memory
        (with_marker(b'LUM1', 6), SOURCE_LABELS['unsupported']),             # historical, archived only
        (with_marker(b'LMX4', 7), SOURCE_LABELS['unsupported']),
        (blank_pattern(LMX3_PROFILE), SOURCE_LABELS['lmx3']),                # current snapshot
    ]


@unittest.skipUnless(QT_AVAILABLE, 'Optional Desktop App dependencies are not installed')
class PatternsSectionTextTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from PySide6.QtWidgets import QApplication
        cls.app = QApplication.instance() or QApplication([])

    def setUp(self):
        from volcastudio.config import Config
        from volcastudio.outie import Studio
        for target in ('volcastudio.desktop_audio._backend', 'volcastudio.desktop_audio._midi',
                       'volcastudio.desktop_audio.send_midi', 'volcastudio.pattern_device.send_current',
                       'volcastudio.transfer.play_stream', 'volcastudio.pattern_transfer.play_stream'):
            guard = patch(target, side_effect=AssertionError('No device operation is allowed'))
            guard.start()
            self.addCleanup(guard.stop)
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        p = self.root
        self.window = Studio(Config(p/'config', p/'data', p/'state', p/'cache', p/'packs', p/'syro'),
                             discover_devices=False)
        self.addCleanup(self.window.close)

    def test_bank_view_names_every_format_with_the_conversion_screens_words(self):
        bank = every_format()
        self.window.set_bank([pattern for pattern, _ in bank], self.root / 'every-format.vspatterns')
        lines = [line for line in self.window.bank_info.toPlainText().splitlines() if line.startswith('Memory ')]
        self.assertEqual(lines, [f'Memory {pattern.slot + 1 if pattern.slot is not None else "current (not restored)"}: '
                                 f'{label} · {pattern.sha256[:12]}' for pattern, label in bank])

    def test_no_internal_token_reaches_the_bank_view_for_banks_in_every_format(self):
        for pattern, label in every_format():
            with self.subTest(format=label, slot=pattern.slot):
                self.window.set_bank([pattern], self.root / 'one.vspatterns')
                shown = self.window.bank_info.toPlainText() + '\n' + self.window.bank_label.text()
                self.assertEqual(internal_names(shown), [], shown)

    def test_backup_progress_is_words_on_the_progress_bar_not_numbers_in_the_log(self):
        from PySide6.QtWidgets import QFileDialog, QMessageBox
        target = self.root / 'machine.vspatterns'
        captured = [blank_pattern(LMX6_PROFILE, slot) for slot in range(SLOT_COUNT)] + [blank_pattern(LMX6_PROFILE)]
        reported = []

        def backup_audio(config, port, node, path, progress_callback=None):
            # The decoder's own calls: frames received so far, of SLOT_COUNT + 1 (pattern_device.backup_audio).
            for received in range(1, SLOT_COUNT + 2):
                progress_callback(received, SLOT_COUNT + 1)
            save_bank(path, captured)

        self.window.backup_midi.addItem('Test MIDI output', 'test-port')
        self.window.backup_midi.setCurrentIndex(self.window.backup_midi.count() - 1)
        self.window.backup_input.addItem('Test audio input', 'test-input')
        self.window.backup_input.setCurrentIndex(self.window.backup_input.count() - 1)
        before = self.window.log.toPlainText().splitlines()
        original = self.window.progress.setFormat
        with patch('volcastudio.pattern_device.backup_audio', backup_audio), \
             patch('volcastudio.desktop_audio.audio_operation', lambda **kw: contextlib.nullcontext()), \
             patch.object(QMessageBox, 'question', return_value=QMessageBox.StandardButton.Yes), \
             patch.object(QFileDialog, 'getSaveFileName', return_value=(str(target), '')), \
             patch.object(self.window.progress, 'setFormat', side_effect=lambda text: (reported.append(text), original(text))):
            self.window.capture_backup()
            deadline = time.monotonic() + 30
            while self.window.job is not None and time.monotonic() < deadline:
                self.app.processEvents()
                time.sleep(.01)
        self.assertIsNone(self.window.job, 'the backup job did not finish')
        added = self.window.log.toPlainText().splitlines()[len(before):]
        self.assertEqual([line for line in added if re.fullmatch(r'[\d\s]+', line)], [], added)
        self.assertEqual(added, ['Backup captured and verified.'])
        self.assertEqual(reported, [f'Pattern backup: received {n} of 11 (10 memories + current snapshot) · %p%'
                                    for n in range(1, 12)])
        self.assertEqual(self.window.progress.text(), 'Pattern backup: received 11 of 11 (10 memories + current snapshot) · 100%')
        self.assertEqual(self.window.bank, captured)


if __name__ == '__main__':
    unittest.main()

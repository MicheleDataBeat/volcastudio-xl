"""The Firmware section names each entry in plain words, in both apps.

The manifest keeps the release's status token (`HARDWARE_ACCEPTED_OWNER_REPORT`), which the pinned release check
compares; the apps show `DataBeat OS 1.1` and `Korg volca sample <version>` instead, with plain detail lines, and never
the status token, the internal variant or the entry's file path. The patch file and its pinned hash
stay as they are. Synthetic updater only (lumon_build.synthetic_case): no Korg bytes.
Expected values: the label from the brief (round 2, C3: "DataBeat OS 1.1"), the rest from the shared function
`firmware.plain_words`, which both apps use.
"""
import hashlib
import os
os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
os.environ['QT_QPA_PLATFORMTHEME'] = 'none'
import importlib.util
import re
import shutil
import tempfile
import threading
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from volcastudio import lumon_build

ROOT = Path(__file__).resolve().parents[1]
QT_AVAILABLE = importlib.util.find_spec('PySide6') is not None
# The shipped release's status and the Korg entry's status: classification tokens, never shown.
TOKENS = ('HARDWARE_ACCEPTED_OWNER_REPORT', 'OFFICIAL_KORG_UPDATER_SUPPLIED_BY_USER')


def shipped_release_case():
    """The synthetic updater with the release metadata of the shipped DataBeat OS 1.1 patch."""
    korg_wav, synthetic = lumon_build.synthetic_case()
    synthetic['release'] = dict(lumon_build.load_patch()['release'])
    return korg_wav, synthetic


def expected_labels(synthetic):
    return ['DataBeat OS 1.1', f'Korg volca sample {synthetic["base"]["version"]}']


class PlainWordsCase(unittest.TestCase):
    def assert_plain(self, shown, entries):
        """No status token (nor any upper-case token), no internal variant or codename and no file path in what the
        user sees. The provenance line keeps naming the Korg entry the release was built from, as before."""
        text = '\n'.join(shown)
        for token in TOKENS:
            self.assertNotIn(token, text)
        self.assertEqual(re.findall(r'\b[A-Z]+(?:_[A-Z]+)+\b', text), [], text)
        self.assertNotIn('lu' + 'mon', text.lower())   # the internal variant and codename, spelled in parts
        for entry in entries:
            self.assertNotIn(entry['path'], text)

    def start(self, root):
        """The Browser App helper on bench devices, with temporary storage (the offline self-check's start)."""
        from volcastudio.wmc.verify import start
        helper, server, bench, client = start(root)

        def stop():
            server.shutdown()
            server.server_close()
            bench.uninstall()
        self.addCleanup(stop)
        return helper, server, client


class BackendTests(PlainWordsCase):
    def test_listed_entries_carry_plain_words_and_the_patch_is_unchanged(self):
        # The patch keeps its status token and its pinned hash: only what the apps show changes.
        self.assertEqual(lumon_build.PATCH_SHA256, '5e7f59edb6cb512f58054a09fef4569c90dbeace16fec5ecf52171c214a74c30')
        self.assertEqual(hashlib.sha256(lumon_build.PATCH_FILE.read_bytes()).hexdigest(), lumon_build.PATCH_SHA256)
        self.assertEqual(lumon_build.load_patch()['release']['status'], 'HARDWARE_ACCEPTED_OWNER_REPORT')
        from volcastudio.firmware import add_korg_updater, list_firmware
        korg_wav, synthetic = shipped_release_case()
        with tempfile.TemporaryDirectory() as tmp, lumon_build.override(synthetic):
            config = SimpleNamespace(data=Path(tmp) / 'data', state=Path(tmp) / 'state')
            updater = Path(tmp) / 'synthetic.wav'
            updater.write_bytes(korg_wav)
            add_korg_updater(updater, config)
            listed = list_firmware(config)
        self.assertEqual([e.get('label') for e in listed], expected_labels(synthetic))
        # The manifest still records the token: the release check compares it.
        self.assertEqual([e['status'] for e in listed], list(TOKENS))
        for entry in listed:
            self.assertEqual(entry['details'][0], entry['label'])
            self.assertEqual(entry['details'][1], entry['about'])
            self.assertIn(f'SHA-256: {entry["sha256"]}', entry['details'])
        self.assert_plain([e['label'] for e in listed] + [e['about'] for e in listed]
                          + [line for e in listed for line in e['details']], listed)


@unittest.skipUnless(QT_AVAILABLE, 'Optional Desktop App dependencies are not installed')
class DesktopTests(PlainWordsCase):
    @classmethod
    def setUpClass(cls):
        from PySide6.QtWidgets import QApplication
        cls.app = QApplication.instance() or QApplication([])

    def test_firmware_list_details_and_confirmation_use_plain_words(self):
        from PySide6 import QtWidgets as W
        from volcastudio.config import Config
        from volcastudio.firmware import add_korg_updater, list_firmware, transfer_firmware
        from volcastudio.outie import Studio
        korg_wav, synthetic = shipped_release_case()
        with tempfile.TemporaryDirectory() as tmp, lumon_build.override(synthetic):
            p = Path(tmp)
            config = Config(p/'config', p/'data', p/'state', p/'cache', p/'packs', p/'syro')
            updater = p / 'synthetic.wav'
            updater.write_bytes(korg_wav)
            add_korg_updater(updater, config)
            listed = list_firmware(config)
            window = Studio(config, discover_devices=False)
            try:
                window.refresh_firmware()
                shown = [window.firmware_list.item(i).text() for i in range(window.firmware_list.count())]
                self.assertEqual(shown, expected_labels(synthetic))
                from volcastudio.firmware import plain_words
                details = []
                for row, entry in enumerate(listed):
                    window.firmware_list.setCurrentRow(row)
                    details.append(window.firmware_details.toPlainText())
                    self.assertEqual(details[-1], '\n'.join(plain_words(entry)['details']))
                self.assert_plain(shown + details, listed)
                # The confirmation before sending: its details are the same plain lines, not the raw record.
                manifest = transfer_firmware(config, listed[0]['id'], dry_run=True)
                captured = []

                def answer(box):
                    captured.append(box.detailedText())
                    return W.QMessageBox.StandardButton.Cancel
                window.job = SimpleNamespace(approved=None, answer_event=threading.Event())
                with patch('PySide6.QtWidgets.QMessageBox.exec', answer):
                    window.confirm_job(manifest)
                self.assertFalse(window.job.approved)
                self.assertEqual(captured, ['\n'.join(plain_words(manifest)['details'])])
                self.assertTrue(captured[0].startswith('DataBeat OS 1.1\n'))
                self.assert_plain(captured, listed)
            finally:
                window.job = None
                window.close()


class BrowserTests(PlainWordsCase):
    def test_helper_lists_plain_words_and_the_page_shows_them(self):
        korg_wav, synthetic = shipped_release_case()
        with tempfile.TemporaryDirectory() as tmp, lumon_build.override(synthetic):
            _, _, client = self.start(Path(tmp) / 'helper')
            client.put('/api/firmware/korg', korg_wav, headers={'X-WMC-Name': 'synthetic.wav'})
            listed = client.get('/api/firmware')['entries']
        self.assertEqual([e.get('label') for e in listed], expected_labels(synthetic))
        from volcastudio.firmware import plain_words
        for entry in listed:
            words = plain_words(entry)
            self.assertEqual((entry['label'], entry['about'], entry['details']),
                             (words['label'], words['about'], words['details']))
        self.assert_plain([line for e in listed for line in e['details']], listed)
        # The page renders those words: the list row shows the label, the detail shows the detail lines, and the
        # firmware section never reads the status token.
        script = (ROOT / 'volcastudio/wmc/web' / 'wmc.js').read_text(encoding='utf-8')
        section = script[script.index('async function loadFirmware()'):script.index("$('#firmware-refresh')")]
        self.assertIn("h('span', { class: 'name' }, entry.label", section)
        self.assertIn('entry.details', section)
        self.assertNotIn('entry.status', section)


try:
    from playwright.sync_api import sync_playwright, expect
except ImportError:
    sync_playwright = None
CHROME = os.environ.get('WMC_TEST_CHROME') or shutil.which('chromium') or shutil.which('google-chrome')


@unittest.skipUnless(sync_playwright and CHROME, 'Playwright and a Chromium-based browser are required')
class ChromiumTests(PlainWordsCase):
    def test_firmware_space_shows_plain_words(self):
        from volcastudio.firmware import plain_words
        korg_wav, synthetic = shipped_release_case()
        with tempfile.TemporaryDirectory() as tmp, lumon_build.override(synthetic):
            helper, server, client = self.start(Path(tmp) / 'helper')
            client.put('/api/firmware/korg', korg_wav, headers={'X-WMC-Name': 'synthetic.wav'})
            listed = client.get('/api/firmware')['entries']
            words = [plain_words(entry) for entry in listed]
            with sync_playwright() as pw:
                browser = pw.chromium.launch(executable_path=CHROME, args=['--no-sandbox'])
                try:
                    page = browser.new_page()
                    page.goto(f'{server.url}#k={helper.token}')
                    expect(page.locator('#minutes-last')).to_contain_text('Welcome')
                    page.locator('[data-space="firmware"]').click()
                    page.locator('#firmware-refresh').click()
                    rows = page.locator('#firmware-list .item')
                    expect(rows).to_have_count(2)
                    self.assertEqual([rows.nth(i).locator('.name').text_content() for i in range(2)],
                                     expected_labels(synthetic))
                    shown = [page.text_content('#firmware-list')]
                    for i, expected in enumerate(words):
                        rows.nth(i).click()
                        self.assertEqual(page.text_content('#firmware-detail'), '\n'.join(expected['details']))
                        shown.append(page.text_content('#firmware-detail'))
                    self.assert_plain(shown, listed)
                finally:
                    browser.close()


if __name__ == '__main__':
    unittest.main()

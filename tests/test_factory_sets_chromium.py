"""Browser App in a real Chromium: the two sets of Korg factory patterns (round 2).

The page must never pick the set: the selector starts on "Choose a set…", the rebuild button is disabled and the
updater file is refused with a message until the user chooses set 1 or set 2; each set reaches the backend as
chosen, and the suggested bank name says the set. The backend is the contract-shaped fake of
test_browser_conversion (it records the set it receives); the Korg updater is the synthetic one of
lumon_build.synthetic_case. Expected names come from bank_names.suggested_name's rule (stem + '-databeat-os-1.1').
Temporary storage and bench devices only. Skipped when Playwright or a Chromium-based browser is unavailable
(WMC_TEST_CHROME chooses the binary).
"""
import tempfile
import unittest
from pathlib import Path

from tests.test_wmc_browser import browser_binary, sync_playwright
from tests.test_browser_conversion import FakeBackend, backend
from volcastudio import lumon_build
from volcastudio.patterns import bank_to_json

if sync_playwright:
    from playwright.sync_api import expect


@unittest.skipUnless(sync_playwright and browser_binary(), 'Playwright and a Chromium-based browser are required')
class FactorySetBrowserTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from volcastudio.wmc.verify import start
        cls.tmp = tempfile.TemporaryDirectory(prefix='browser-factory-')
        cls.root = Path(cls.tmp.name)
        cls.helper, cls.server, cls.bench, cls.client = start(cls.root)
        cls.pw = sync_playwright().start()
        cls.browser = cls.pw.chromium.launch(executable_path=browser_binary())
        cls.port = cls.server.server_address[1]

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.pw.stop()
        cls.server.shutdown()
        cls.server.server_close()
        cls.bench.uninstall()
        cls.tmp.cleanup()

    def page(self):
        context = self.browser.new_context(viewport={'width': 1400, 'height': 950})
        self.addCleanup(context.close)
        page = context.new_page()
        page.errors = []
        page.on('pageerror', lambda exc: page.errors.append(str(exc)))
        page.goto(f'http://127.0.0.1:{self.port}/#k={self.helper.token}')
        expect(page.locator('#minutes-last')).to_contain_text('Welcome')
        return page

    def close_dialog(self, page, text):
        expect(page.locator('#dialog')).to_contain_text(text)
        page.locator('#dialog-actions button').first.click()
        expect(page.locator('#dialog')).not_to_be_visible()

    def test_the_set_is_chosen_by_the_user_and_each_set_reaches_the_backend(self):
        fake = FakeBackend(backend())
        fake.install(self)
        korg_wav, synthetic = lumon_build.synthetic_case()
        self.enterContext(lumon_build.override(synthetic))
        self.client.request('PUT', '/api/firmware/korg', korg_wav, headers={'X-WMC-Name': 'synthetic.wav'})
        updater = self.root / 'volcasample_updater_1_42.wav'
        updater.write_bytes(korg_wav)
        page = self.page()
        page.click('.spaces button[data-space=memory]')
        # Nothing chosen: no set, no name, the rebuild disabled, the updater file refused with a message.
        expect(page.locator('#factory-set')).to_have_value('')
        expect(page.locator('#factory-set option').first).to_have_text('Choose a set…')
        expect(page.locator('#factory-archive')).to_be_disabled()
        expect(page.locator('#factory-name')).to_have_value('')
        page.set_input_files('#factory-upload', str(updater))
        self.close_dialog(page, 'Choose a set first')
        self.assertEqual(fake.factory_calls, [])
        # Set 2 from the updater added in Firmware.
        page.select_option('#factory-set', '2')
        expect(page.locator('#factory-archive')).to_be_enabled()
        expect(page.locator('#factory-name')).to_have_value('korg-factory-set-2-databeat-os-1.1')
        page.click('#factory-archive')
        expect(page.locator('#minutes-last')).to_contain_text(
            'Korg factory patterns, set 2 rebuilt as korg-factory-set-2-databeat-os-1.1.vspatterns', timeout=30000)
        self.assertEqual(fake.factory_calls, [(korg_wav, 2)])
        written = self.helper.config.patterns / 'korg-factory-set-2-databeat-os-1.1.vspatterns'
        self.assertEqual(written.read_text(), bank_to_json(fake.factory_result))
        # The listing after the rebuild suggests the next free name for set 2.
        expect(page.locator('#factory-name')).to_have_value('korg-factory-set-2-databeat-os-1.1-2')
        # Set 1 from the updater file; the name follows the set.
        page.select_option('#factory-set', '1')
        expect(page.locator('#factory-name')).to_have_value('korg-factory-set-1-databeat-os-1.1')
        page.set_input_files('#factory-upload', str(updater))
        expect(page.locator('#minutes-last')).to_contain_text(
            'Korg factory patterns, set 1 rebuilt as korg-factory-set-1-databeat-os-1.1.vspatterns', timeout=30000)
        self.assertEqual(fake.factory_calls, [(korg_wav, 2), (korg_wav, 1)])
        # Back to no set: disabled again, and a name the user typed is kept.
        page.fill('#factory-name', 'my-factory-bank')
        page.select_option('#factory-set', '')
        expect(page.locator('#factory-archive')).to_be_disabled()
        expect(page.locator('#factory-name')).to_have_value('my-factory-bank')
        self.assertEqual(page.errors, [])


if __name__ == '__main__':
    unittest.main()

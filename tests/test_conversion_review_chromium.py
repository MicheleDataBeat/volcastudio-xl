"""Browser App in a real Chromium: the review follows the user's spacing choices, as the Desktop App does.

Regia's second addendum to the round-2 integration (lane C1's open point 7). The helper runs the real shared backend;
expected words come from the shared Python functions both apps use (``bank_conversion.PLAN_WORDS``, ``plan_status``,
``count_line``). Temporary storage and bench devices only. Skipped when Playwright or a Chromium-based browser is
unavailable (WMC_TEST_CHROME chooses the binary).
"""
import tempfile
import unittest
from pathlib import Path

from tests.test_wmc_browser import browser_binary, sync_playwright
from tests.test_browser_conversion import mixed_bank, with_spacing
from volcastudio import bank_conversion
from volcastudio.patterns import LMX3_PROFILE, bank_to_json, blank_pattern

if sync_playwright:
    from playwright.sync_api import expect


@unittest.skipUnless(sync_playwright and browser_binary(), 'Playwright and a Chromium-based browser are required')
class ReviewFollowsChoicesBrowserTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from volcastudio.wmc.verify import start
        cls.tmp = tempfile.TemporaryDirectory(prefix='browser-review-')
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

    def review(self, bank, name):
        context = self.browser.new_context(viewport={'width': 1400, 'height': 950}, locale='en-US')
        self.addCleanup(context.close)
        page = context.new_page()
        page.errors = []
        page.on('pageerror', lambda exc: page.errors.append(str(exc)))
        page.goto(f'http://127.0.0.1:{self.port}/#k={self.helper.token}')
        expect(page.locator('#minutes-last')).to_contain_text('Welcome')
        source = self.root / f'{name}.vspatterns'
        source.write_text(bank_to_json(bank))
        page.click('.spaces button[data-space=memory]')
        page.set_input_files('#bank-upload', str(source))
        expect(page.locator('#bank-view .memory-card')).to_have_count(len(bank))
        page.click('#convert-review')
        expect(page.locator('#convert-table tbody tr')).to_have_count(len(bank))
        return page

    def test_a_memory_is_ready_once_every_part_has_a_spacing_and_waits_again_when_one_is_cleared(self):
        bank = mixed_bank()
        plans = bank_conversion.plan(bank)
        words = lambda chosen: [bank_conversion.PLAN_WORDS[bank_conversion.plan_status(item, chosen)] for item in plans]
        page = self.review(bank, 'mixed')
        rows = page.locator('#convert-table tbody tr')
        status = page.locator('#convert-table tbody tr td.status')
        selects = page.locator('#convert-table select')
        summary = page.locator('#convert-summary')
        expect(selects).to_have_count(2)                       # Memory 3, parts 3 (1/4.) and 7 (one bar)
        steps = [({}, None),
                 ({(2, 3): '1/8'}, (0, '1/8')),                # one part chosen: still waiting
                 ({(2, 3): '1/8', (2, 7): '1/2'}, (1, '1/2')), # both: ready
                 ({(2, 7): '1/2'}, (0, '')),                   # one cleared: waiting again
                 ({}, (1, ''))]
        for chosen, action in steps:
            with self.subTest(chosen=chosen):
                if action:
                    selects.nth(action[0]).select_option(action[1])
                expect(status).to_have_text(words(chosen))
                expect(rows.nth(2)).to_have_attribute('data-status', bank_conversion.plan_status(plans[2], chosen))
                expect(summary).to_have_text(bank_conversion.count_line(plans, chosen))
                expect(page.locator('#convert-run')).to_be_enabled()   # other memories are ready throughout
        self.assertEqual(words({(2, 3): '1/8', (2, 7): '1/2'})[2], 'Ready to convert')
        self.assertEqual(words({(2, 3): '1/8'})[2], 'Waiting for your spacing choice')
        self.assertEqual(page.errors, [])

    def test_convert_waits_for_the_only_memory_that_needs_a_spacing(self):
        bank = [with_spacing(blank_pattern(LMX3_PROFILE, 0), 3, 5)]   # part 3 on the dotted 1/4
        plans = bank_conversion.plan(bank)
        page = self.review(bank, 'only-waiting')
        select = page.locator('#convert-table select')
        expect(page.locator('#convert-summary')).to_have_text(bank_conversion.count_line(plans))
        expect(page.locator('#convert-run')).to_be_disabled()
        select.select_option('1/8')
        expect(page.locator('#convert-table tbody tr td.status')).to_have_text([bank_conversion.PLAN_WORDS['ready']])
        expect(page.locator('#convert-summary')).to_have_text(bank_conversion.count_line(plans, {(0, 3): '1/8'}))
        expect(page.locator('#convert-run')).to_be_enabled()
        select.select_option('')
        expect(page.locator('#convert-run')).to_be_disabled()
        self.assertEqual(page.errors, [])


if __name__ == '__main__':
    unittest.main()

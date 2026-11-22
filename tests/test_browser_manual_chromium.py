"""Browser App in a real Chromium: the English / Italiano switch of "Guide & manual".

Decision S3 (manual in English, then Italian): the guide opens in Italian when the browser language starts with
"it" and in English otherwise; the reader's choice on the switch is kept in the browser and wins over the browser
language. Expected titles and search results come from ``volcastudio.manual`` in the same language. Temporary
storage and bench devices only. Skipped when Playwright or a Chromium-based browser is unavailable
(WMC_TEST_CHROME chooses the binary).
"""
import tempfile
import textwrap
import unittest
from pathlib import Path

from tests.test_browser_manual import FIXTURE
from tests.test_wmc_browser import browser_binary, sync_playwright

if sync_playwright:
    from playwright.sync_api import expect


@unittest.skipUnless(sync_playwright and browser_binary(), 'Playwright and a Chromium-based browser are required')
class ManualLanguageBrowserTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from volcastudio.wmc.verify import start
        cls.tmp = tempfile.TemporaryDirectory(prefix='browser-manual-language-')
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

    def context(self, locale):
        context = self.browser.new_context(viewport={'width': 1400, 'height': 950}, locale=locale)
        self.addCleanup(context.close)
        return context

    def page(self, context):
        page = context.new_page()
        page.errors = []
        page.on('pageerror', lambda exc: page.errors.append(str(exc)))
        page.goto(f'http://127.0.0.1:{self.port}/#k={self.helper.token}')
        expect(page.locator('#minutes-last')).to_contain_text('Welcome')
        return page

    def guide(self, page):
        page.click('.spaces button[data-space=guide]')
        expect(page.locator('#space-guide')).to_be_visible()
        return page

    def test_the_browser_language_chooses_the_starting_language(self):
        from volcastudio import manual
        for locale, language in (('it-IT', 'it'), ('it', 'it'), ('en-US', 'en'), ('de-DE', 'en')):
            with self.subTest(locale=locale):
                page = self.guide(self.page(self.context(locale)))
                first = manual.chapters(language=language)[0]
                expect(page.locator('#manual-text h1')).to_have_text(first.title)
                expect(page.locator(f'input[name="manual-language"][value="{language}"]')).to_be_checked()
                expect(page.locator('#manual-text')).to_have_attribute('lang', language)
                expect(page.locator('#manual-index button')).to_have_count(len(manual.chapters(language=language)))
                self.assertEqual(page.errors, [])

    def test_the_switch_keeps_the_chapter_searches_in_its_language_and_is_remembered(self):
        from volcastudio import manual
        file = 'a05-converting-patterns.md'
        context = self.context('en-US')
        page = self.guide(self.page(context))
        page.click(f'#manual-index button[data-file="{file}"]')
        expect(page.locator('#manual-text h1')).to_have_text(manual.chapter(file).title)
        page.check('input[name="manual-language"][value="it"]')
        expect(page.locator('#manual-text h1')).to_have_text(manual.chapter(file, language='it').title)
        expect(page.locator(f'#manual-index button[data-file="{file}"]')).to_have_attribute('aria-current', 'page')
        expect(page.locator('#manual-index button')).to_have_text([c.title for c in manual.chapters(language='it')])
        page.fill('#manual-search', 'battuta')
        expect(page.locator('#manual-index button')).to_have_text([c.title for c in manual.search('battuta', language='it')])
        page.fill('#manual-search', '')
        # A new page in the same browser keeps the choice, over the browser language.
        again = self.guide(self.page(context))
        expect(again.locator('input[name="manual-language"][value="it"]')).to_be_checked()
        expect(again.locator('#manual-text h1')).to_have_text(manual.chapters(language='it')[0].title)
        again.check('input[name="manual-language"][value="en"]')
        expect(again.locator('#manual-text h1')).to_have_text(manual.chapters()[0].title)
        third = self.guide(self.page(context))
        expect(third.locator('input[name="manual-language"][value="en"]')).to_be_checked()
        self.assertEqual(page.errors + again.errors + third.errors, [])

    def test_section_help_opens_the_chapter_in_the_language_shown(self):
        from volcastudio import manual
        from tests.test_browser_conversion_chromium import section_help_with_the_first_chapter_answering_last
        page = self.page(self.context('it-IT'))
        page.click('.spaces button[data-space=memory]')
        expect(page.locator('#convert-panel [data-manual-topic="conversion"]')).to_be_visible()
        # Deterministic: the first chapter's answer is held until the conversion chapter is shown (regia, addendum 3).
        section_help_with_the_first_chapter_answering_last(self, page, 'conversion', 'it')
        expect(page.locator('#manual-text h1')).to_have_text(manual.chapter(manual.TOPICS['conversion'], language='it').title)
        self.assertEqual(page.errors, [])

    def test_a_manual_without_a_translation_stays_english_in_an_italian_browser(self):
        folder = self.root / 'manual'
        folder.mkdir(exist_ok=True)
        for name, text in FIXTURE.items():
            (folder / name).write_text(textwrap.dedent(text), encoding='utf-8')
        self.addCleanup(setattr, self.helper.workspace, 'manual_root', None)
        self.helper.workspace.manual_root = folder
        page = self.guide(self.page(self.context('it-IT')))
        expect(page.locator('#manual-text h1')).to_have_text('Start here')
        expect(page.locator('input[name="manual-language"][value="en"]')).to_be_checked()
        expect(page.locator('input[name="manual-language"][value="it"]')).to_be_disabled()
        self.assertEqual(page.errors, [])


if __name__ == '__main__':
    unittest.main()

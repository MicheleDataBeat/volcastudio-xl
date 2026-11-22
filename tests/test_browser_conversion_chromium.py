"""Browser App in a real Chromium: the conversion panel and "Guide & manual".

The conversion backend is the contract-shaped fake of test_browser_conversion (so the page is
tested whatever the backend's state); the manual is the fixture of test_browser_manual.
Temporary storage and bench devices only. Skipped when Playwright or a Chromium-based
browser is unavailable (WMC_TEST_CHROME chooses the binary).
"""
import tempfile
import textwrap
import unittest
from pathlib import Path
from unittest.mock import patch

from tests.test_wmc_browser import browser_binary, sync_playwright
from tests.test_browser_conversion import FakeBackend, backend, mixed_bank
from tests.test_browser_manual import FIXTURE
from volcastudio.patterns import bank_to_json, load_bank

if sync_playwright:
    from playwright.sync_api import expect


def section_help_with_the_first_chapter_answering_last(test, page, topic, language):
    """Click a section's "? Manual" in a guide never opened, while the answer for the manual's first chapter is held
    until the topic chapter is shown, then released: the page must keep the topic chapter.

    Regia's third addendum to the round-2 integration: the click opens the guide, whose loader asked for the first
    chapter, and asks for the topic chapter; the answer that arrived last was shown, so "? Manual" sometimes showed
    the first chapter. The latest request must win, whatever the order of the answers. Expected titles come from
    ``manual.TOPICS`` and ``manual.chapter`` in the language shown.
    """
    from urllib.parse import parse_qs, urlparse
    from volcastudio import manual
    first = manual.chapters(language=language)[0].file
    topic_file = manual.TOPICS[topic]
    test.assertNotEqual(first, topic_file)
    title = manual.chapter(topic_file, language=language).title
    held = []

    def hold_the_first_chapter(route):
        if parse_qs(urlparse(route.request.url).query).get('file') == [first]:
            held.append(route)
        else:
            route.continue_()
    page.route('**/api/manual/chapter?*', hold_the_first_chapter)
    page.click(f'[data-manual-topic="{topic}"]')
    expect(page.locator('#space-guide')).to_be_visible()
    expect(page.locator('#manual-text h1')).to_have_text(title)
    test.assertLessEqual(len(held), 1)
    if held:
        # The first chapter's answer now arrives after the topic chapter's; give the page time to handle it.
        held[0].continue_()
        page.wait_for_timeout(500)
    expect(page.locator('#manual-text h1')).to_have_text(title)
    expect(page.locator(f'#manual-index [data-file="{topic_file}"]')).to_have_attribute('aria-current', 'page')
    page.unroute('**/api/manual/chapter?*')


@unittest.skipUnless(sync_playwright and browser_binary(), 'Playwright and a Chromium-based browser are required')
class ConversionAndManualBrowserTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from volcastudio.wmc.verify import start
        cls.tmp = tempfile.TemporaryDirectory(prefix='browser-conversion-')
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
        context = self.browser.new_context(viewport={'width': 1400, 'height': 950}, locale='en-US')  # the guide follows the browser language
        self.addCleanup(context.close)
        page = context.new_page()
        page.errors = []
        page.on('pageerror', lambda exc: page.errors.append(str(exc)))
        page.goto(f'http://127.0.0.1:{self.port}/#k={self.helper.token}')
        expect(page.locator('#minutes-last')).to_contain_text('Welcome')
        return page

    def test_review_shows_empty_spacing_selectors_and_convert_sends_only_the_users_choices(self):
        fake = FakeBackend(backend())
        fake.install(self)
        source = self.root / 'mixed.vspatterns'
        source.write_text(bank_to_json(mixed_bank()))
        page = self.page()
        page.click('.spaces button[data-space=memory]')
        expect(page.locator('#convert-run')).to_be_disabled()
        page.set_input_files('#bank-upload', str(source))
        expect(page.locator('#bank-view .memory-card')).to_have_count(7)
        page.click('#convert-review')
        rows = page.locator('#convert-table tbody tr')
        expect(rows).to_have_count(7)
        expect(rows.nth(0)).to_contain_text('Korg volca sample')
        expect(rows.nth(5)).to_contain_text('Memory 6: LMX4 is kept unchanged')
        selects = page.locator('#convert-table select')
        expect(selects).to_have_count(2)
        for index in range(2):
            expect(selects.nth(index)).to_have_value('')
            expect(selects.nth(index).locator('option').first).to_have_text('Choose a spacing…')
        expect(page.locator('#convert-run')).to_be_enabled()
        page.fill('#convert-name', 'browser-no-choice')
        page.click('#convert-run')
        expect(page.locator('#convert-summary')).to_contain_text('Saved browser-no-choice.vspatterns', timeout=30000)
        expect(page.locator('#convert-summary')).to_contain_text('1 waiting for a spacing')
        self.assertEqual(fake.convert_calls, [{}])
        written = self.helper.config.patterns / 'browser-no-choice.vspatterns'
        self.assertEqual(written.read_text(), bank_to_json(fake.convert(mixed_bank(), {}).patterns))
        # Choose both spacings on the source bank and convert into another new file.
        page.set_input_files('#bank-upload', str(source))
        page.click('#convert-review')
        expect(selects).to_have_count(2)
        selects.nth(0).select_option('1/8')
        selects.nth(1).select_option('1/2')
        page.fill('#convert-name', 'browser-chosen')
        page.click('#convert-run')
        expect(page.locator('#convert-summary')).to_contain_text('Saved browser-chosen.vspatterns', timeout=30000)
        self.assertEqual(fake.convert_calls[-1], {(2, 3): '1/8', (2, 7): '1/2'})
        self.assertEqual(load_bank(self.helper.config.patterns / 'browser-chosen.vspatterns')[2].firmware,
                         'databeat-os-1.1-lmx6')
        # An existing name is refused and nothing is overwritten.
        before = written.read_bytes()
        page.set_input_files('#bank-upload', str(source))
        page.click('#convert-review')
        page.fill('#convert-name', 'browser-no-choice')
        page.click('#convert-run')
        expect(page.locator('#dialog')).to_contain_text('already exists')
        self.assertEqual(written.read_bytes(), before)
        self.assertEqual(page.errors, [])

    def test_guide_and_manual_open_chapters_and_follow_links(self):
        folder = self.root / 'manual'
        folder.mkdir(exist_ok=True)
        for name, text in FIXTURE.items():
            (folder / name).write_text(textwrap.dedent(text), encoding='utf-8')
        self.addCleanup(setattr, self.helper.workspace, 'manual_root', None)
        self.helper.workspace.manual_root = folder
        page = self.page()
        expect(page.locator('.spaces button[data-space=guide]')).to_contain_text('Guide & manual')
        page.click('.spaces button[data-space=guide]')
        expect(page.locator('#manual-index button')).to_have_count(3)
        expect(page.locator('#manual-text h1')).to_have_text('Start here')
        page.locator('#manual-text a', has_text='converting').click()
        expect(page.locator('#manual-text h1')).to_have_text('Convert')
        expect(page.locator('#manual-choose-a-spacing')).to_be_visible()
        expect(page.locator('#manual-index button[data-file="convert.md"]')).to_have_attribute('aria-current', 'page')
        page.locator('#manual-text a', has_text='the second cables heading').click()
        expect(page.locator('#manual-cables-1')).to_be_in_viewport()
        expect(page.locator('#manual-text a', has_text='download')).to_have_attribute('target', '_blank')
        # A search finds what a reader sees (manual.search): "Choose a spacing" in convert.md and the link
        # labelled "spacing" in echo.md; start.md has the word only inside a link target, which is never shown.
        from volcastudio import manual
        found = manual.search('spacing', folder)
        self.assertEqual([c.file for c in found], ['convert.md', 'echo.md'])
        page.fill('#manual-search', 'spacing')
        expect(page.locator('#manual-index button')).to_have_count(2)
        expect(page.locator('#manual-index button')).to_have_text([c.title for c in found])
        self.assertEqual(manual.search('cables-1', folder), [])
        page.fill('#manual-search', 'cables-1')
        expect(page.locator('#manual-index')).to_contain_text('No chapter contains “cables-1”.')
        expect(page.locator('#manual-index button')).to_have_count(0)
        page.fill('#manual-search', '')
        expect(page.locator('#manual-index button')).to_have_count(3)
        self.assertEqual(page.errors, [])

    def test_section_help_opens_the_conversion_chapter(self):
        from volcastudio import manual
        page = self.page()
        page.click('.spaces button[data-space=memory]')
        expect(page.locator('#convert-panel [data-manual-topic="conversion"]')).to_be_visible()
        # Deterministic: the first chapter's answer is held until the conversion chapter is shown (regia, addendum 3).
        section_help_with_the_first_chapter_answering_last(self, page, 'conversion', 'en')
        expect(page.locator('#manual-text h1')).to_have_text(manual.chapter(manual.TOPICS['conversion']).title)
        self.assertEqual(page.errors, [])


if __name__ == '__main__':
    unittest.main()

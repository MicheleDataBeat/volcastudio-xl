"""Browser App, 03 Memory: "From the updater file…" looks disabled while no factory set is chosen.

Regia's second addendum to the round-2 integration, from lane C1's open point 3: without a chosen set the rebuild
button is disabled (it fades and shows the not-allowed pointer), but the file button next to it, a label around an
input that carries ``aria-disabled="true"``, looked active. It must have the same disabled look as the button.

The expected look is the page's own rule for a disabled button (``button:disabled`` in wmc.css); the Chromium class
compares the computed styles of the two controls in a real page (skipped without Chromium).
"""
import re
import tempfile
import unittest
from html.parser import HTMLParser
from pathlib import Path

from tests.test_wmc_browser import browser_binary, sync_playwright

WEB = Path(__file__).resolve().parents[1] / 'volcastudio/wmc/web'
DISABLED_FILE_BUTTON = '.file-button:has(> input[aria-disabled="true"])'

if sync_playwright:
    from playwright.sync_api import expect


def css_rules():
    """{selector: {property: value}} of wmc.css (each selector of a group gets the group's declarations)."""
    css = re.sub(r'/\*.*?\*/', '', (WEB / 'wmc.css').read_text(encoding='utf-8'), flags=re.S)
    rules = {}
    for selectors, body in re.findall(r'([^{}]+)\{([^{}]*)\}', css):
        declarations = dict((name.strip(), value.strip()) for name, value in
                            (part.split(':', 1) for part in body.split(';') if ':' in part))
        for selector in re.split(r',(?![^()]*\))', selectors):
            rules.setdefault(' '.join(selector.split()), {}).update(declarations)
    return rules


class FactoryUploadLookTests(unittest.TestCase):
    def test_the_file_button_of_a_disabled_input_looks_like_a_disabled_button(self):
        rules = css_rules()
        self.assertEqual(rules['button:disabled'], {'opacity': '.45', 'cursor': 'not-allowed'})
        self.assertTrue(DISABLED_FILE_BUTTON in rules, 'wmc.css gives a file button with a disabled input no disabled look')
        self.assertEqual(rules[DISABLED_FILE_BUTTON], rules['button:disabled'])
        # No hover highlight and no pointer on the hidden input while disabled.
        self.assertEqual(rules[DISABLED_FILE_BUTTON + ':hover'], {'background': rules['.file-button']['background']})
        self.assertEqual(rules[DISABLED_FILE_BUTTON + ' input'], {'cursor': 'not-allowed'})

    def test_the_rule_reaches_the_updater_file_input(self):
        # The selector needs the input as a direct child of the .file-button label, aria-disabled at load.
        found = []

        class Page(HTMLParser):
            stack = []

            def handle_starttag(self, tag, attrs):
                attrs = dict(attrs)
                if tag == 'input' and attrs.get('id') == 'factory-upload':
                    found.append((self.stack[-1] if self.stack else None, attrs.get('aria-disabled')))
                if tag not in ('input', 'br', 'img', 'meta', 'link'):
                    self.stack.append((tag, attrs.get('class', '')))

            def handle_endtag(self, tag):
                if tag not in ('input', 'br', 'img', 'meta', 'link') and self.stack:
                    self.stack.pop()

        Page().feed((WEB / 'index.html').read_text(encoding='utf-8'))
        self.assertEqual(found, [(('label', 'file-button'), 'true')])


@unittest.skipUnless(sync_playwright and browser_binary(), 'Playwright and a Chromium-based browser are required')
class FactoryUploadLookBrowserTests(unittest.TestCase):
    def test_the_file_button_fades_with_the_rebuild_button_until_a_set_is_chosen(self):
        from volcastudio.wmc.verify import start
        tmp = tempfile.TemporaryDirectory(prefix='factory-look-')
        self.addCleanup(tmp.cleanup)
        helper, server, bench, _ = start(Path(tmp.name))
        self.addCleanup(bench.uninstall)
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        pw = sync_playwright().start()
        self.addCleanup(pw.stop)
        browser = pw.chromium.launch(executable_path=browser_binary())
        self.addCleanup(browser.close)
        page = browser.new_page(viewport={'width': 1400, 'height': 950}, locale='en-US')
        page.goto(f'http://127.0.0.1:{server.server_address[1]}/#k={helper.token}')
        expect(page.locator('#minutes-last')).to_contain_text('Welcome')
        page.click('.spaces button[data-space=memory]')
        label = page.locator('label.file-button:has(#factory-upload)')
        style = lambda locator, name: locator.evaluate(f'(e) => getComputedStyle(e).{name}')
        expect(page.locator('#factory-archive')).to_be_disabled()
        self.assertEqual(style(label, 'opacity'), style(page.locator('#factory-archive'), 'opacity'))
        self.assertEqual(style(label, 'opacity'), '0.45')
        self.assertEqual(style(label, 'cursor'), 'not-allowed')
        page.select_option('#factory-set', '1')
        expect(page.locator('#factory-archive')).to_be_enabled()
        self.assertEqual(style(label, 'opacity'), '1')
        self.assertEqual(style(label, 'cursor'), 'pointer')


if __name__ == '__main__':
    unittest.main()

"""Browser App "Guide & manual": the shared manual chapters, served by the real HTTP helper.

Chapters, titles, parts and order come from ``volcastudio.manual`` (contract:
shared/MANUAL-API.md), the same source as the Desktop App. Every chapter must be
reachable, and every link inside a chapter must lead to a chapter the helper serves
and to a heading that chapter has. No path is built from a request.
"""
import html
import json
import re
import tempfile
import textwrap
import unittest
from pathlib import Path
from urllib.parse import quote

from volcastudio.wmc.verify import start

ROOT = Path(__file__).resolve().parents[1]
HREF = re.compile(r'<a href="([^"]*)">')


def served_links(page):
    return [html.unescape(href) for href in HREF.findall(page)]


def served_ids(page):
    return re.findall(r'<h[1-3] id="([^"]*)">', page)


class ManualCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name).resolve()
        self.helper, self.server, self.bench, self.client = start(self.root)

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.bench.uninstall()
        self.tmp.cleanup()

    def get(self, path):
        status, data, _ = self.client.request('GET', path, raw=True)
        return status, (json.loads(data) if data else None)

    def ok(self, path):
        status, value = self.get(path)
        self.assertEqual(status, 200, value)
        return value

    def chapter(self, file, lang=None):
        return self.ok('/api/manual/chapter?file=' + quote(file) + (f'&lang={quote(lang)}' if lang else ''))

    def assert_every_link_reachable(self, lang=None):
        """Walk the manual as the page does (in one language when given); return the served pages by file."""
        listing = self.ok('/api/manual' + (f'?lang={quote(lang)}' if lang else ''))
        files = [c['file'] for part in listing['parts'] for c in part['chapters']]
        self.assertTrue(files, 'The manual lists no chapter')
        self.assertEqual(len(files), len(set(files)))
        pages = {file: self.chapter(file, lang) for file in files}
        problems = []
        for file, page in pages.items():
            ids = served_ids(page['html'])
            if not all(value.startswith('manual-') for value in ids) or len(ids) != len(set(ids)):
                problems.append(f'{file}: heading ids {ids} are not unique manual- ids')
            for href in served_links(page['html']):
                if href.startswith('https://'):
                    continue
                if not href.startswith('#manual/'):
                    problems.append(f'{file}: link {href} leaves the manual')
                    continue
                target, _, anchor = href[len('#manual/'):].partition('/')
                if target not in pages:
                    problems.append(f'{file}: link {href} points to a chapter that is not served')
                elif anchor and 'manual-' + anchor not in served_ids(pages[target]['html']):
                    problems.append(f'{file}: link {href} points to a missing heading')
        self.assertEqual(problems, [])
        return listing, pages


class ShippedManualTests(ManualCase):
    def test_every_chapter_of_the_shared_manual_is_listed_in_order_and_served(self):
        listing = self.ok('/api/manual')
        from volcastudio import manual
        chapters = manual.chapters()
        self.assertEqual([(c['file'], c['title'], part['part']) for part in listing['parts'] for c in part['chapters']],
                         [(c.file, c.title, c.part) for c in chapters])
        self.assertEqual([part['part'] for part in listing['parts']],
                         list(dict.fromkeys(c.part for c in chapters)))
        for item in chapters:
            with self.subTest(chapter=item.file):
                page = self.chapter(item.file)
                self.assertEqual((page['file'], page['title'], page['part']), (item.file, item.title, item.part))
                self.assertEqual(served_ids(page['html']), ['manual-' + value for value in manual.heading_ids(item.text)])
        self.assertEqual(manual.check(), [])
        self.assertTrue(set(listing['topics'].values()) <= {c.file for c in chapters})
        self.assertEqual(listing['topics'].get('conversion'), manual.TOPICS.get('conversion'))

    def test_every_internal_link_of_the_shared_manual_is_reachable(self):
        self.assert_every_link_reachable()

    def test_chapters_are_addressed_only_by_the_names_in_the_index(self):
        values = ['', 'index.md', '../README.md', '/etc/passwd', 'a05-converting-patterns', 'A05-CONVERTING-PATTERNS.MD',
                  'nothing.md']
        for value in values:
            status, answer = self.get('/api/manual/chapter?file=' + quote(value))
            self.assertEqual(status, 400, (value, answer))
            self.assertIn('not in the manual', answer['error'])
        from volcastudio import manual
        status, answer = self.get('/api/manual/chapter?file=' + quote(str(manual.MANUAL_DIR / manual.chapters()[0].file)))
        self.assertEqual(status, 400, answer)
        status, _ = self.get('/api/manual/chapter')
        self.assertEqual(status, 400)
        self.assertEqual(self.client.request('GET', '/api/manual', token=False, raw=True)[0], 401)

    def test_search_finds_the_chapters_the_shared_search_finds(self):
        self.assertEqual(self.ok('/api/manual/search?q=')['chapters'], [])
        from volcastudio import manual
        first = manual.chapters()[0]
        word = first.title.split()[0]
        for query in (word, word.upper(), first.title, 'zzzz-no-such-word', ''):
            with self.subTest(query=query):
                found = self.ok('/api/manual/search?q=' + quote(query))['chapters']
                expected = manual.search(query) if query.strip() else []
                self.assertEqual([c['file'] for c in found], [c.file for c in expected])


class ItalianManualApiTests(ManualCase):
    """The same API in both languages (decision S3): ``lang`` names a language of the shared manual, English when
    absent; anything else is refused. Expected chapters, titles, parts and search results come from
    ``volcastudio.manual`` with the same language."""

    def test_the_api_serves_the_italian_manual(self):
        from volcastudio import manual
        english = self.ok('/api/manual')
        self.assertEqual(english.get('language'), 'en')
        self.assertEqual(english.get('languages'), [{'code': 'en', 'name': 'English'}, {'code': 'it', 'name': 'Italiano'}])
        listing = self.ok('/api/manual?lang=it')
        self.assertEqual(listing.get('language'), 'it')
        chapters = manual.chapters(language='it')
        self.assertEqual([(c['file'], c['title'], part['part']) for part in listing['parts'] for c in part['chapters']],
                         [(c.file, c.title, c.part) for c in chapters])
        self.assertNotEqual([part['part'] for part in listing['parts']], [part['part'] for part in english['parts']])
        self.assertEqual(listing['topics'], english['topics'])   # the same file names in both languages
        for item in chapters:
            with self.subTest(chapter=item.file):
                page = self.chapter(item.file, 'it')
                self.assertEqual((page['language'], page['file'], page['title'], page['part']), ('it', item.file, item.title, item.part))
                self.assertEqual(served_ids(page['html']), ['manual-' + value for value in manual.heading_ids(item.text)])
                self.assertNotEqual(page['html'], self.chapter(item.file)['html'])
        self.assert_every_link_reachable('it')

    def test_an_unknown_language_is_refused(self):
        first = 'a01-before-you-start.md'
        for value in ('fr', 'IT', 'It', 'english', 'Italiano', 'it/', '../it', 'it/index.md', 'en-US', 'it-IT', 'xx'):
            for path in ('/api/manual?lang=', f'/api/manual/chapter?file={first}&lang=', '/api/manual/search?q=kit&lang='):
                with self.subTest(path=path, lang=value):
                    status, answer = self.get(path + quote(value))
                    self.assertEqual(status, 400, answer)
                    self.assertIn('not in the manual', answer['error'])
        # Without a language: English, as before.
        from volcastudio import manual
        self.assertEqual(self.chapter(first)['title'], manual.chapter(first).title)

    def test_search_in_italian_finds_the_italian_chapters(self):
        from volcastudio import manual
        for query in ('battuta', 'Battuta', 'zzzz-nessuna-parola', ''):
            with self.subTest(query=query):
                found = self.ok('/api/manual/search?q=' + quote(query) + '&lang=it')
                self.assertEqual(found.get('language'), 'it')
                expected = manual.search(query, language='it') if query.strip() else []
                self.assertEqual([(c['file'], c['title']) for c in found['chapters']], [(c.file, c.title) for c in expected])
        found = self.ok('/api/manual/search?q=battuta&lang=it')['chapters']
        self.assertIn('b03-predictability-bars-time.md', [c['file'] for c in found])
        self.assertEqual(self.ok('/api/manual/search?q=battuta')['chapters'], [])


FIXTURE = {
    'index.md': """\
        # Manual

        ## Studio

        1. [Start](start.md)
        2. [Convert](convert.md)

        ## Firmware

        - [Echo](echo.md)
        """,
    'start.md': """\
        # Start here

        Read [converting](convert.md#choose-a-spacing) and [this section](#cables) first, then [echo](echo.md).

        ## Cables

        Korg: [download](https://www.korg.com/us/support/download/software/0/370/1475/).

        ## Cables

        Second heading with the same words.
        """,
    'convert.md': """\
        # Convert

        ## Choose a spacing

        Back to [the second cables heading](start.md#cables-1). Plain: [notes](../NOTES.md), [mail](mailto:x@example.org).

        ```
        [not a link](missing.md)
        ```
        """,
    'echo.md': """\
        # Echo

        | Step | Echo |
        | --- | --- |
        | 1 | [spacing](convert.md#choose-a-spacing) |
        """,
}


class FixtureManualTests(ManualCase):
    """A small manual with every kind of link, so the translation of each one is checked."""

    def setUp(self):
        super().setUp()
        folder = self.root / 'manual'
        folder.mkdir()
        for name, text in FIXTURE.items():
            (folder / name).write_text(textwrap.dedent(text), encoding='utf-8')
        self.helper.workspace.manual_root = folder

    def test_links_become_manual_addresses_and_all_resolve(self):
        listing, pages = self.assert_every_link_reachable()
        self.assertEqual([(p['part'], [c['file'] for c in p['chapters']]) for p in listing['parts']],
                         [('Studio', ['start.md', 'convert.md']), ('Firmware', ['echo.md'])])
        self.assertEqual(pages['start.md']['title'], 'Start here')
        self.assertEqual(served_ids(pages['start.md']['html']), ['manual-start-here', 'manual-cables', 'manual-cables-1'])
        self.assertEqual(served_links(pages['start.md']['html']),
                         ['#manual/convert.md/choose-a-spacing', '#manual/start.md/cables', '#manual/echo.md',
                          'https://www.korg.com/us/support/download/software/0/370/1475/'])
        self.assertEqual(served_links(pages['convert.md']['html']), ['#manual/start.md/cables-1'])
        self.assertIn('Plain: notes, mail.', pages['convert.md']['html'])
        self.assertIn('[not a link](missing.md)', pages['convert.md']['html'])
        self.assertEqual(served_links(pages['echo.md']['html']), ['#manual/convert.md/choose-a-spacing'])
        self.assertIn('<table>', pages['echo.md']['html'])

    def test_a_manual_without_a_translation_offers_english_only(self):
        listing = self.ok('/api/manual')
        self.assertEqual(listing.get('languages'), [{'code': 'en', 'name': 'English'}])
        for path in ('/api/manual?lang=it', '/api/manual/chapter?file=start.md&lang=it', '/api/manual/search?q=echo&lang=it'):
            with self.subTest(path=path):
                status, answer = self.get(path)
                self.assertEqual(status, 400, answer)
                self.assertIn('not in the manual', answer['error'])
        self.assertEqual(self.ok('/api/manual?lang=en')['parts'], listing['parts'])

    def test_a_link_to_a_missing_heading_is_caught(self):
        self.assert_every_link_reachable()   # the intact fixture is fully reachable
        folder = self.helper.workspace.manual_root
        (folder / 'echo.md').write_text('# Echo\n\nSee [nothing](convert.md#no-such-heading).\n', encoding='utf-8')
        with self.assertRaises(AssertionError):
            self.assert_every_link_reachable()


class PageAndSiteTests(unittest.TestCase):
    def test_the_page_offers_guide_and_manual(self):
        page = (ROOT / 'volcastudio/wmc/web' / 'index.html').read_text()
        self.assertIn('data-space="guide"><span class="num">?</span> Guide &amp; manual', page)
        self.assertIn('id="space-guide" data-title="Guide &amp; manual"', page)
        for element in ('id="manual-index"', 'id="manual-text"', 'id="manual-search"', 'data-manual-topic="conversion"'):
            self.assertIn(element, page)
        guide = page[page.index('id="space-guide"'):]
        self.assertLess(guide.index('class="steps"'), guide.index('id="manual-index"'),
                        'The short guide stays above the chapter index')

    def test_the_guide_has_an_english_italiano_switch(self):
        page = (ROOT / 'volcastudio/wmc/web' / 'index.html').read_text()
        guide = page[page.index('id="manual"'):]
        self.assertIn('id="manual-language"', guide, 'The manual has no language switch')
        switch = guide[guide.index('id="manual-language"'):guide.index('</fieldset>')]
        self.assertEqual(re.findall(r'<input type="radio" name="manual-language" value="(\w+)"[^>]*> (\w+)</label>', switch),
                         [('en', 'English'), ('it', 'Italiano')])
        self.assertLess(guide.index('id="manual-language"'), guide.index('id="manual-search"'))

    def test_the_page_asks_for_the_chosen_language_and_remembers_it_like_the_motion_setting(self):
        script = (ROOT / 'volcastudio/wmc/web' / 'wmc.js').read_text()
        manual_part = script[script.index('// ------------------------------------------------------------------ manual'):
                             script.index('// ------------------------------------------------------------------ start')]
        # Every manual request names the language shown.
        for request in ('/api/manual?lang=${q(language)}', '/api/manual/chapter?file=${q(file)}&lang=${q(manualLanguage())}',
                        '/api/manual/search?q=${q(query)}&lang=${q(language)}'):
            self.assertIn(request, manual_part)
        self.assertNotIn("get('/api/manual/chapter?file=${q(file)}')", manual_part)
        # The choice is kept in this browser's storage, as the motion setting is (localStorage, guarded).
        self.assertIn("localStorage.getItem('wmc-motion')", script)
        self.assertIn("const MANUAL_LANGUAGE_KEY = 'volcastudio-manual-language';", manual_part)
        self.assertIn('try { localStorage.setItem(MANUAL_LANGUAGE_KEY, code); } catch (e)', manual_part)
        self.assertIn("$$('input[name=\"manual-language\"]').forEach((input) => input.addEventListener('change'", manual_part)

    def test_the_default_language_follows_the_browser_language(self):
        # The page's own function, run in Qt's JavaScript engine with a stub navigator and storage.
        import importlib.util
        import os
        import subprocess
        import sys
        if importlib.util.find_spec('PySide6.QtQml') is None:
            self.skipTest('Qt JavaScript engine not installed')
        script = (ROOT / 'volcastudio/wmc/web' / 'wmc.js').read_text()
        start = script.find('function preferredManualLanguage()')
        self.assertGreaterEqual(start, 0, 'The page has no default for the manual language')
        depth, end = 0, script.index('{', start)
        for end in range(end, len(script)):
            depth += {'{': 1, '}': -1}.get(script[end], 0)
            if depth == 0:
                break
        function = script[start:end + 1]
        key = re.search(r"const MANUAL_LANGUAGE_KEY = ('[^']+');", script)
        self.assertIsNotNone(key, 'The page keeps no manual language')
        key = key.group(1)
        cases = [  # (navigator.language, stored choice, storage blocked) -> language
            ('it-IT', None, False, 'it'), ('it', None, False, 'it'), ('it-CH', None, False, 'it'),
            ('en-US', None, False, 'en'), ('de-DE', None, False, 'en'), ('fr', None, False, 'en'),
            ('', None, False, 'en'), (None, None, False, 'en'),
            ('it-IT', 'en', False, 'en'), ('en-GB', 'it', False, 'it'), ('it-IT', None, True, 'it'), ('en-US', None, True, 'en')]
        runner = textwrap.dedent('''
            import json, sys
            from PySide6.QtCore import QCoreApplication
            from PySide6.QtQml import QJSEngine
            app = QCoreApplication([])
            data = json.load(sys.stdin)
            results = []
            for language, stored, blocked in data['cases']:
                engine = QJSEngine()
                source = ('var MANUAL_LANGUAGE_KEY = ' + data['key'] + ';'
                          'var navigator = ' + (json.dumps({'language': language}) if language is not None else '{}') + ';'
                          'var stored = ' + json.dumps({data['key'].strip("'"): stored} if stored else {}) + ';'
                          'var localStorage = {getItem: function (k) {' + ('throw new Error("blocked");' if blocked else '')
                          + 'return Object.prototype.hasOwnProperty.call(stored, k) ? stored[k] : null; }};'
                          + data['function'] + '; preferredManualLanguage();')
                value = engine.evaluate(source)
                results.append(value.toString() if not value.isError() else 'ERROR ' + value.toString())
            print(json.dumps(results))
            ''')
        done = subprocess.run([sys.executable, '-B', '-c', runner], input=json.dumps(
            {'key': key, 'function': function, 'cases': [case[:3] for case in cases]}), capture_output=True, text=True,
            timeout=60, env={**os.environ, 'QT_QPA_PLATFORM': 'offscreen'})
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(json.loads(done.stdout.strip().splitlines()[-1]), [case[3] for case in cases])

    def test_the_site_builder_has_no_renderer_of_its_own(self):
        import tools.prepare_wmc_site as site
        self.assertFalse(hasattr(site, 'inline'), 'The site builder still has its own inline renderer')
        from unittest.mock import patch
        from volcastudio import manual
        with patch.object(manual, 'render', wraps=manual.render) as shared:
            rendered = site.markdown('See [patterns](patterns.md#banks), [x](https://example.org) and [y](other.md).')
        shared.assert_called_once()
        self.assertEqual(rendered, '<p>See <a href="patterns.html#banks">patterns</a>, '
                                   '<a href="https://example.org">x</a> and y.</p>')


if __name__ == '__main__':
    unittest.main()

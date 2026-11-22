"""The shared manual search finds what a reader can see, in the Desktop App and in the Browser App.

Michele's rule for Studio (round 2, 22 Nov 2026): a search should find what a reader can see. A reader sees a
chapter as ``manual.render`` shows it: headings, paragraphs, tables, code blocks as written, and every link by its
words. A link target (``convert.md#choose-a-spacing``, a URL) is never shown, so a word that appears only there
does not make a chapter a match; neither do Markdown marks such as ``**`` or backticks.

Expected chapters come from that rule applied by hand to the fixture of test_browser_manual (the manual the
Chromium test of the page uses) and, independently of the search code, from the plain text that Qt shows for
each rendered chapter in the Desktop App.
"""
import os
os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
os.environ['QT_QPA_PLATFORMTHEME'] = 'none'
import importlib.util
import re
import tempfile
import textwrap
import unittest
from pathlib import Path
from urllib.parse import quote

from tests.test_browser_manual import FIXTURE, ManualCase
from volcastudio import manual

QT_AVAILABLE = importlib.util.find_spec('PySide6') is not None

# Query -> chapters of FIXTURE, in index order (start.md, convert.md, echo.md), by what a reader sees.
FIXTURE_SEARCHES = (
    # "spacing": the heading "Choose a spacing" (convert.md) and the table link labelled "spacing" (echo.md).
    # start.md has the word only inside the target of its "converting" link.
    ('spacing', ['convert.md', 'echo.md']),
    ('choose-a-spacing', []),         # only link targets (start.md, echo.md)
    ('cables-1', []),                 # only the target start.md#cables-1 (convert.md shows "the second cables heading")
    ('korg.com', []),                 # only the https target in start.md, which shows "download"
    ('mailto', []),                   # convert.md shows "mail" as plain text
    ('notes.md', []),                 # convert.md shows "notes" as plain text
    ('spacing echo', ['echo.md']),    # start.md shows "echo", but "spacing" only in a target
    # What the reader sees is still found.
    ('converting', ['start.md']),     # a link label
    ('download', ['start.md']),       # the label of an https link
    ('korg', ['start.md']),           # "Korg:" in the text
    ('notes mail', ['convert.md']),   # labels of links printed as plain text
    ('second cables heading', ['start.md', 'convert.md']),   # start.md: heading "Cables", "Second heading ..."
    ('missing.md', ['convert.md']),   # a code block is shown as written: "[not a link](missing.md)"
    ('[not a link](missing.md)', ['convert.md']),
    ('start here', ['start.md']),     # the title
    ('SPACING', ['convert.md', 'echo.md']),
    ('   ', []),
)


def write(folder, files):
    folder.mkdir(parents=True, exist_ok=True)
    for name, text in files.items():
        (folder / name).write_text(textwrap.dedent(text), encoding='utf-8')
    return folder


class FixtureCase(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = write(Path(tmp.name) / 'manual', FIXTURE)


class SharedSearchTests(FixtureCase):
    def test_the_fixture_is_found_by_what_its_reader_sees(self):
        for query, expected in FIXTURE_SEARCHES:
            with self.subTest(query=query):
                self.assertEqual([c.file for c in manual.search(query, self.folder)], expected)

    def test_markdown_marks_and_escapes_count_as_shown(self):
        folder = write(self.folder.parent / 'marks', {
            'index.md': '# Contents\n\n## Part\n\n1. [Marks](marks.md)\n',
            'marks.md': '# Marks\n\nKick & snare: `Convert`, **strong** and *slanted* words.\n'})
        for query, expected in (('&', ['marks.md']), ('kick & snare', ['marks.md']), ('amp', []),
                                ('convert', ['marks.md']), ('strong', ['marks.md']), ('slanted', ['marks.md']),
                                ('`convert`', []), ('**strong**', []), ('*slanted*', [])):
            with self.subTest(query=query):
                self.assertEqual([c.file for c in manual.search(query, folder)], expected)


@unittest.skipUnless(QT_AVAILABLE, 'Optional Desktop App dependencies are not installed')
class DesktopAppSearchTests(FixtureCase):
    @classmethod
    def setUpClass(cls):
        from PySide6.QtWidgets import QApplication
        cls.app = QApplication.instance() or QApplication([])

    def shown(self, chapter):
        """Title and the plain text Qt shows for the chapter, as the Desktop App renders it."""
        from PySide6.QtGui import QTextDocument
        document = QTextDocument()
        document.setHtml(manual.render(chapter.text))
        return (chapter.title + '\n' + document.toPlainText()).lower()

    def test_search_agrees_with_the_text_the_desktop_app_shows(self):
        for name, folder in (('fixture', self.folder), ('shipped manual', None)):
            chapters = manual.chapters(folder)
            shown = {c.file: self.shown(c) for c in chapters}
            # Every word of every link target, and the targets themselves; plus each heading word.
            queries = set()
            for chapter in chapters:
                for target in manual.links(chapter.text):
                    queries.add(target.lower())
                    queries.update(part for part in re.split(r'[#/:.]+', target.lower()) if len(part) > 2)
                queries.update(word.lower() for word in re.findall(r'^#+ (.+)', chapter.text, re.M)[0].split())
            self.assertGreater(len(queries), 10)
            wrong = {}
            for query in sorted(queries):
                expected = [c.file for c in chapters if query in shown[c.file]]
                found = [c.file for c in manual.search(query, folder)]
                if found != expected:
                    wrong[query] = {'found': found, 'shown in': expected}
            with self.subTest(manual=name, queries=len(queries)):
                self.assertEqual(wrong, {})

    def test_the_desktop_search_lists_only_chapters_where_the_word_is_shown(self):
        from PySide6 import QtCore
        from volcastudio.desktop_manual import ManualPanel
        panel = ManualPanel(root=self.folder)
        self.addCleanup(panel.close)
        panel.show()
        panel.search.setText('spacing')
        self.app.processEvents()
        listed = [item for item in panel.items()
                  if item.data(0, QtCore.Qt.ItemDataRole.UserRole) != 'index.md' and not item.isHidden()]
        self.assertEqual([item.text(0) for item in listed], ['Convert', 'Echo'])
        self.assertEqual(panel.matches.text(), '2 chapter(s) contain “spacing”.')
        # Each listed chapter opens with the word highlighted: the reader sees why it was found.
        for item in listed:
            with self.subTest(chapter=item.text(0)):
                panel.contents.setCurrentItem(item)
                self.app.processEvents()
                self.assertEqual(panel.browser.textCursor().selectedText().lower(), 'spacing')


class BrowserAppSearchTests(ManualCase):
    def setUp(self):
        super().setUp()
        self.helper.workspace.manual_root = write(self.root / 'manual', FIXTURE)

    def test_the_helper_route_returns_what_the_reader_sees(self):
        for query, expected in FIXTURE_SEARCHES:
            with self.subTest(query=query):
                found = self.ok('/api/manual/search?q=' + quote(query))['chapters']
                self.assertEqual([c['file'] for c in found], expected)


if __name__ == '__main__':
    unittest.main()

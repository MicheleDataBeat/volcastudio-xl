"""The shared manual search finds what a reader sees, in each language of the manual.

Round 2 changed ``manual.search`` twice, in parallel: lane C2 gave it a ``language`` (the Italian manual), lane C4
made it search what a reader sees (a link by its words, never by its target; no Markdown marks; a code block as
written). The integration keeps both, so these tests ask for the two together: the visible-text rule holds in the
Italian manual too, in the shared function, in the Browser App's helper route and against the text the Desktop
App shows.

Expected chapters come from that rule applied by hand to the small fixture below (one comment per row) and,
independently of the search code, from the plain text Qt shows for each rendered Italian chapter.
"""
import os
os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
os.environ['QT_QPA_PLATFORMTHEME'] = 'none'
import importlib.util
import inspect
import re
import tempfile
import textwrap
import unittest
from pathlib import Path
from urllib.parse import quote

from tests.test_browser_manual import ManualCase
from volcastudio import manual

QT_AVAILABLE = importlib.util.find_spec('PySide6') is not None

ENGLISH = {
    'index.md': '# Contents\n\n## Part\n\n1. [Start](start.md)\n2. [Convert](convert.md)\n',
    'start.md': '# Start here\n\nRead about [converting](convert.md#choose-a-spacing).\n',
    'convert.md': '# Convert\n\n## Choose a spacing\n\nPick one.\n',
}
ITALIAN = {
    'index.md': '# Indice\n\n## Parte\n\n1. [Inizia](start.md)\n2. [Converti](convert.md)\n',
    'start.md': '''\
        # Inizia qui

        Leggi come [convertire](convert.md#scegli-una-spaziatura) e scarica da [Korg](https://www.korg.com/it/).
        Premi **WRITE**, poi *salva*.

        ```
        [non un link](mancante.md)
        ```
        ''',
    'convert.md': '# Converti\n\n## Scegli una spaziatura\n\nScegline una.\n',
}

# (language, query) -> chapters in index order (start.md, convert.md), by what a reader of that language sees.
SEARCHES = (
    # "spaziatura": the heading "Scegli una spaziatura" (convert.md); start.md has it only in a link target.
    ('it', 'spaziatura', ['convert.md']),
    ('it', 'scegli-una-spaziatura', []),   # only the target convert.md#scegli-una-spaziatura
    ('it', 'korg.com', []),                # only the https target; start.md shows "Korg"
    ('it', 'korg', ['start.md']),          # the label of the https link
    ('it', 'convertire', ['start.md']),    # a link label
    ('it', 'write', ['start.md']),         # shown in bold
    ('it', '**write**', []),               # the bold marks are not text
    ('it', '*salva*', []),
    ('it', 'mancante.md', ['start.md']),   # a code block is shown as written: "[non un link](mancante.md)"
    ('it', 'inizia qui', ['start.md']),    # the title
    ('it', 'SPAZIATURA', ['convert.md']),
    ('it', 'spacing', []),                 # English words are not in the Italian chapters
    ('it', '   ', []),
    # English still follows the same rule, on its own chapters.
    ('en', 'spacing', ['convert.md']),     # start.md has it only in the target convert.md#choose-a-spacing
    ('en', 'converting', ['start.md']),
    ('en', 'spaziatura', []),
)


def write(folder, files):
    folder.mkdir(parents=True, exist_ok=True)
    for name, text in files.items():
        (folder / name).write_text(textwrap.dedent(text), encoding='utf-8')
    return folder


def fixture(parent):
    folder = write(Path(parent) / 'manual', ENGLISH)
    write(folder / 'it', ITALIAN)
    return folder


class SharedSearchTests(unittest.TestCase):
    def test_each_language_is_searched_by_what_its_reader_sees(self):
        self.assertIn('language', inspect.signature(manual.search).parameters, 'search() has no language')
        with tempfile.TemporaryDirectory() as tmp:
            folder = fixture(tmp)
            for language, query, expected in SEARCHES:
                with self.subTest(language=language, query=query):
                    found = manual.search(query, folder, language)
                    self.assertEqual([c.file for c in found], expected)
                    for chapter in found:
                        self.assertEqual(chapter.text, manual.chapter(chapter.file, folder, language).text)


class BrowserAppSearchTests(ManualCase):
    def test_the_helper_route_searches_what_the_reader_sees_in_the_language_asked(self):
        self.helper.workspace.manual_root = fixture(self.root)
        for language, query, expected in SEARCHES:
            with self.subTest(language=language, query=query):
                found = self.ok(f'/api/manual/search?q={quote(query)}&lang={language}')['chapters']
                self.assertEqual([c['file'] for c in found], expected)


@unittest.skipUnless(QT_AVAILABLE, 'Optional Desktop App dependencies are not installed')
class ShippedItalianManualTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from PySide6.QtWidgets import QApplication
        cls.app = QApplication.instance() or QApplication([])

    @staticmethod
    def shown(chapter):
        """Title and the plain text Qt shows for the chapter, as the Desktop App renders it."""
        from PySide6.QtGui import QTextDocument
        document = QTextDocument()
        document.setHtml(manual.render(chapter.text))
        return (chapter.title + '\n' + document.toPlainText()).lower()

    def test_the_italian_search_agrees_with_the_text_the_desktop_app_shows(self):
        self.assertTrue((manual.MANUAL_DIR / 'it' / 'index.md').is_file(), 'no Italian manual in volcastudio/data/manual/it')
        chapters = manual.chapters(language='it')
        shown = {c.file: self.shown(c) for c in chapters}
        # Every link target and each of its pieces (file names and anchors stay as in English or follow the
        # Italian headings), plus each Italian title word.
        queries = set()
        for chapter in chapters:
            for target in manual.links(chapter.text):
                queries.add(target.lower())
                queries.update(part for part in re.split(r'[#/:.]+', target.lower()) if len(part) > 2)
            queries.update(word.lower() for word in chapter.title.split())
        self.assertGreater(len(queries), 100)
        wrong = {}
        for query in sorted(queries):
            expected = [c.file for c in chapters if query in shown[c.file]]
            found = [c.file for c in manual.search(query, language='it')]
            if found != expected:
                wrong[query] = {'found': found, 'shown in': expected}
        self.assertEqual(wrong, {})


if __name__ == '__main__':
    unittest.main()

"""Desktop App section "05 / Manual": every chapter listed, chapters shown, internal links followed, search.

Expected chapters come from the package manual folder (one file per chapter, order from its index).
"""
import os
os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
os.environ['QT_QPA_PLATFORMTHEME'] = 'none'
import importlib.util
import tempfile
import unittest
from pathlib import Path

QT_AVAILABLE = importlib.util.find_spec('PySide6') is not None
TAB = '05 / Manual'


@unittest.skipUnless(QT_AVAILABLE, 'Optional Desktop App dependencies are not installed')
class ManualSectionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from PySide6.QtWidgets import QApplication
        cls.app = QApplication.instance() or QApplication([])

    def setUp(self):
        from volcastudio.config import Config
        from volcastudio.outie import Studio
        from PySide6.QtCore import QLocale
        # The manual opens in the system language (Italian on an Italian system): these tests read the English
        # chapters, so they run under an English locale whatever the machine's.
        previous = QLocale()
        QLocale.setDefault(QLocale(QLocale.Language.English, QLocale.Country.UnitedStates))
        self.addCleanup(QLocale.setDefault, previous)
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        p = Path(self.tmp.name)
        self.config = Config(p/'config', p/'data', p/'state', p/'cache', p/'packs', p/'syro')
        self.window = Studio(self.config, discover_devices=False)
        self.addCleanup(self.window.close)

    def section(self):
        tabs = [self.window.tabs.tabText(i) for i in range(self.window.tabs.count())]
        self.assertIn(TAB, tabs, 'the Desktop App has no Manual section')
        self.assertEqual(tabs[-1], TAB)
        self.window.tabs.setCurrentIndex(tabs.index(TAB))
        self.window.show()
        self.app.processEvents()
        return self.window.manual

    def chapter_items(self, panel):
        from PySide6 import QtCore
        return [item for item in panel.items()
                if item.data(0, QtCore.Qt.ItemDataRole.UserRole) != 'index.md']

    def test_contents_list_every_chapter_in_index_order_under_its_part(self):
        panel = self.section()
        from volcastudio import manual
        chapters = manual.chapters()
        items = self.chapter_items(panel)
        self.assertEqual([item.text(0) for item in items], [c.title for c in chapters])
        self.assertEqual([item.parent().text(0) for item in items], [c.part for c in chapters])
        # The section opens on the contents page.
        self.assertEqual(panel.current, 'index.md')
        self.assertIn(manual.index().title, panel.browser.toPlainText())

    def test_every_chapter_is_shown_and_every_internal_link_leads_to_its_target(self):
        from PySide6 import QtCore
        panel = self.section()
        from volcastudio import manual
        pages = {'index.md': manual.index(), **{c.file: c for c in manual.chapters()}}
        for item in self.chapter_items(panel):
            panel.contents.setCurrentItem(item)
            self.app.processEvents()
            file = item.data(0, QtCore.Qt.ItemDataRole.UserRole)
            self.assertEqual(panel.current, file)
            self.assertIn(pages[file].title, panel.browser.toPlainText())
        followed = 0
        for file, page in pages.items():
            for target in manual.links(page.text):
                if target.startswith('https://'):
                    continue
                panel.show_chapter(file)
                panel.browser.anchorClicked.emit(QtCore.QUrl(target))
                self.app.processEvents()
                expected = target.partition('#')[0] or file
                self.assertEqual(panel.current, expected, (file, target))
                followed += 1
        self.assertGreaterEqual(followed, len(pages) - 1)

    def test_a_link_to_a_heading_scrolls_to_it(self):
        from PySide6 import QtCore
        panel = self.section()
        # A long synthetic chapter: the heading near the end is out of view until the link is followed.
        folder = Path(self.tmp.name) / 'manual'
        folder.mkdir()
        (folder / 'index.md').write_text('# Contents\n\n## Part\n\n1. [Long](long.md)\n', encoding='utf-8')
        body = '\n\n'.join(f'Paragraph {n}.' for n in range(200))
        (folder / 'long.md').write_text(f'# Long\n\n[Jump](#last-heading)\n\n{body}\n\n## Last heading\n\nEnd.\n',
                                        encoding='utf-8')
        from volcastudio.desktop_manual import ManualPanel
        other = ManualPanel(root=folder)
        self.addCleanup(other.close)
        other.resize(600, 400)
        other.show()
        other.show_chapter('long.md')
        self.app.processEvents()
        self.assertEqual(other.browser.verticalScrollBar().value(), 0)
        other.browser.anchorClicked.emit(QtCore.QUrl('#last-heading'))
        self.app.processEvents()
        self.assertGreater(other.browser.verticalScrollBar().value(), 0)
        self.assertEqual(other.current, 'long.md')

    def test_search_shows_only_matching_chapters(self):
        panel = self.section()
        from volcastudio import manual
        chapters = manual.chapters()
        word = chapters[0].title.split()[0]
        panel.search.setText(word)
        self.app.processEvents()
        visible = [item.text(0) for item in self.chapter_items(panel) if not item.isHidden()]
        self.assertEqual(visible, [c.title for c in manual.search(word)])
        self.assertLess(len(visible), len(chapters))
        panel.search.setText('')
        self.app.processEvents()
        self.assertEqual(len([i for i in self.chapter_items(panel) if not i.isHidden()]), len(chapters))

    def test_sections_open_their_chapter(self):
        self.section()
        from volcastudio.manual import TOPICS
        self.window.tabs.setCurrentIndex(0)
        for topic, file in TOPICS.items():
            self.window.show_manual(topic)
            self.app.processEvents()
            self.assertEqual(self.window.tabs.tabText(self.window.tabs.currentIndex()), TAB)
            self.assertEqual(self.window.manual.current, file)


PACKAGE_MANUAL = Path(__file__).resolve().parents[1] / 'volcastudio' / 'data' / 'manual'


def first_heading(path):
    """The title of a chapter file, read from the file itself."""
    for line in path.read_text(encoding='utf-8').splitlines():
        if line.startswith('# '):
            return line[2:].strip()
    return ''


@unittest.skipUnless(QT_AVAILABLE, 'Optional Desktop App dependencies are not installed')
class ManualLanguageTests(unittest.TestCase):
    """The English / Italiano switch of "05 / Manual" (decision S3): Italian when the system locale is Italian,
    English otherwise; the user's choice is kept in the Desktop App preferences. Expected titles come from the
    chapter files of each language."""

    @classmethod
    def setUpClass(cls):
        from PySide6.QtWidgets import QApplication
        cls.app = QApplication.instance() or QApplication([])

    def setUp(self):
        from PySide6.QtCore import QLocale
        self.assertTrue((PACKAGE_MANUAL / 'it' / 'index.md').is_file(), 'no Italian manual')
        previous = QLocale()
        self.addCleanup(QLocale.setDefault, previous)
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)

    def studio(self, locale_name):
        """A Desktop App window started under a locale, with this test's configuration (kept across windows)."""
        from PySide6.QtCore import QLocale
        from volcastudio.config import Config
        from volcastudio.outie import Studio
        QLocale.setDefault(QLocale(locale_name))
        p = Path(self.tmp.name)
        window = Studio(Config(p/'config', p/'data', p/'state', p/'cache', p/'packs', p/'syro'), discover_devices=False)
        self.addCleanup(window.close)
        tabs = [window.tabs.tabText(i) for i in range(window.tabs.count())]
        window.tabs.setCurrentIndex(tabs.index(TAB))
        window.show()
        self.app.processEvents()
        return window

    def switch(self, panel):
        buttons = getattr(panel, 'language_buttons', {})
        self.assertEqual(sorted(buttons), ['en', 'it'], 'the Manual section has no English / Italiano switch')
        self.assertEqual([buttons[code].text() for code in ('en', 'it')], ['English', 'Italiano'])
        self.assertTrue(all(button.isVisible() and button.isEnabled() for button in buttons.values()))
        return buttons

    def titles(self, panel):
        from PySide6 import QtCore
        return [item.text(0) for item in panel.items() if item.data(0, QtCore.Qt.ItemDataRole.UserRole) != 'index.md']

    def test_the_locale_chooses_the_starting_language(self):
        italian_index, english_index = first_heading(PACKAGE_MANUAL / 'it' / 'index.md'), first_heading(PACKAGE_MANUAL / 'index.md')
        for locale_name, language in (('it_IT', 'it'), ('it_CH', 'it'), ('en_US', 'en'), ('en_GB', 'en'), ('de_DE', 'en'),
                                      ('fr_FR', 'en'), ('C', 'en')):
            with self.subTest(locale=locale_name):
                panel = self.studio(locale_name).manual
                buttons = self.switch(panel)
                self.assertTrue(buttons[language].isChecked())
                self.assertEqual(panel.current, 'index.md')
                self.assertIn(italian_index if language == 'it' else english_index, panel.browser.toPlainText())
                folder = PACKAGE_MANUAL / 'it' if language == 'it' else PACKAGE_MANUAL
                first = self.titles(panel)[0]
                self.assertEqual(first, first_heading(folder / 'a01-before-you-start.md'))

    def test_the_switch_changes_the_shown_chapter_and_is_remembered(self):
        from volcastudio.outie_state import load_preferences
        window = self.studio('en_US')
        panel = window.manual
        buttons = self.switch(panel)
        file = 'a05-converting-patterns.md'
        panel.show_chapter(file)
        self.assertIn(first_heading(PACKAGE_MANUAL / file), panel.browser.toPlainText())
        buttons['it'].click()
        self.app.processEvents()
        self.assertEqual(panel.current, file)   # the same chapter, now in Italian
        self.assertIn(first_heading(PACKAGE_MANUAL / 'it' / file), panel.browser.toPlainText())
        self.assertNotIn(first_heading(PACKAGE_MANUAL / file), panel.browser.toPlainText())
        self.assertEqual(self.titles(panel)[:2], [first_heading(PACKAGE_MANUAL / 'it' / name)
                                                  for name in ('a01-before-you-start.md', 'a02-samples-and-libraries.md')])
        # Search reads the Italian chapters: «battuta» is in the Italian bar chapter, and in no English one.
        panel.search.setText('battuta')
        self.app.processEvents()
        visible = [item.text(0) for item in panel.items() if not item.isHidden() and item.parent() is not None]
        self.assertIn(first_heading(PACKAGE_MANUAL / 'it' / 'b03-predictability-bars-time.md'), visible)
        # Links and section help stay in the chosen language.
        window.show_manual('factory')
        self.assertIn(first_heading(PACKAGE_MANUAL / 'it' / 'a08-back-to-factory-state.md'), panel.browser.toPlainText())
        self.assertEqual(load_preferences(window.config).get('manual_language'), 'it')
        # The next start opens in Italian even under an English locale, and English again once chosen.
        again = self.studio('en_US').manual
        self.assertTrue(self.switch(again)['it'].isChecked())
        self.assertIn(first_heading(PACKAGE_MANUAL / 'it' / 'index.md'), again.browser.toPlainText())
        self.switch(again)['en'].click()
        self.app.processEvents()
        self.assertIn(first_heading(PACKAGE_MANUAL / 'index.md'), again.browser.toPlainText())
        self.assertEqual(load_preferences(window.config).get('manual_language'), 'en')
        self.assertTrue(self.switch(self.studio('it_IT').manual)['en'].isChecked())

    def test_a_manual_without_a_translation_stays_in_english(self):
        from PySide6.QtCore import QLocale
        from volcastudio.desktop_manual import ManualPanel
        folder = Path(self.tmp.name) / 'manual'
        folder.mkdir()
        (folder / 'index.md').write_text('# Contents\n\n## Part\n\n1. [Only](only.md)\n', encoding='utf-8')
        (folder / 'only.md').write_text('# Only English\n', encoding='utf-8')
        panel = ManualPanel(root=folder, locale=QLocale('it_IT'), language='it')
        self.addCleanup(panel.close)
        self.assertTrue(panel.language_buttons['en'].isChecked())
        self.assertFalse(panel.language_buttons['it'].isEnabled())
        self.assertEqual(self.titles(panel), ['Only English'])


if __name__ == '__main__':
    unittest.main()

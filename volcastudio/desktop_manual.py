"""Desktop App section "05 / Manual": contents on the left, the chapter on the right, and a search field.

The chapters are the Markdown files shipped in the package, rendered by
``volcastudio.manual`` (the renderer shared with the Browser App and the site).
An English / Italiano switch above the search chooses the language of the
chapters; the app's own labels stay in English. The panel starts in the language
the user chose last (kept by the Desktop App in its preferences), otherwise in
Italian when the system locale is Italian and in English for any other locale.
"""
import math

from PySide6 import QtCore, QtGui, QtWidgets as W

from . import manual

DOCUMENT_STYLE = '''
a { color: #eee6be; }
h1, h2, h3 { color: #ddd9c6; }
code, pre { color: #eee6be; }
th { text-align: left; }
'''


def default_language(locale=None):
    """Italian when the locale (QLocale(), the system locale unless the app sets another) is Italian; else English."""
    locale = QtCore.QLocale() if locale is None else locale
    return 'it' if locale.language() == QtCore.QLocale.Language.Italian else manual.DEFAULT_LANGUAGE


class WrappedTitles(W.QStyledItemDelegate):
    """Row heights for wrapped titles, measured where the style draws them.

    QTreeView asks for a row's height without the column's width, and the style's own measure of an item, even given
    a width, is not taken in the rectangle the style draws the text in (item padding, text margins); with some fonts
    and platforms a title got one line there and two on screen. So the lines are laid out here as the style lays
    them out when it draws (QTextLayout, word wrap, the item's font), in the item's text rectangle at the column's
    current width: with any font, a row is as tall as the lines drawn in it."""

    def sizeHint(self, option, index):
        hint = super().sizeHint(option, index)               # one line, as Qt measures it
        view = self.parent()
        depth, parent = 0, index.parent()
        while parent.isValid():
            depth, parent = depth + 1, parent.parent()
        cell = W.QStyleOptionViewItem(option)
        self.initStyleOption(cell, index)
        width = view.columnWidth(index.column()) - view.indentation() * (depth + view.rootIsDecorated())
        cell.rect = QtCore.QRect(0, 0, max(1, width), hint.height())
        style = view.style()
        text = style.subElementRect(W.QStyle.SubElement.SE_ItemViewItemText, cell, view)
        margin = style.pixelMetric(W.QStyle.PixelMetric.PM_FocusFrameHMargin, None, view) + 1   # as when drawing
        wrap = QtGui.QTextOption()
        wrap.setWrapMode(QtGui.QTextOption.WrapMode.WordWrap)
        layout = QtGui.QTextLayout(cell.text, cell.font)
        layout.setTextOption(wrap)
        layout.beginLayout()
        height = 0.0
        while (line := layout.createLine()).isValid():
            line.setLineWidth(max(1, text.width() - 2 * margin))
            height += line.height()
        layout.endLayout()
        needed = math.ceil(height) + cell.rect.height() - text.height()   # the text rectangle plus what surrounds it
        return QtCore.QSize(hint.width(), max(hint.height(), needed))


class Contents(W.QTreeWidget):
    """The chapter list: a title longer than the panel is wide wraps onto more lines; the tooltip repeats it."""

    def __init__(self):
        super().__init__()
        self.setWordWrap(True)
        self.setItemDelegate(WrappedTitles(self))
        self.header().sectionResized.connect(lambda *_: self.scheduleDelayedItemsLayout())


class ManualPanel(W.QWidget):
    # The language the user picked with the switch (not emitted for the starting language).
    language_changed = QtCore.Signal(str)

    def __init__(self, parent=None, root=None, language=None, locale=None):
        super().__init__(parent)
        self.root = root
        self.current = None
        self.chapters = ()
        try:
            available = manual.languages(root)
        except (OSError, ValueError):
            available = ()
        start = language if language in available else default_language(locale)
        self.language = start if start in available else manual.DEFAULT_LANGUAGE
        layout = W.QHBoxLayout(self)
        split = W.QSplitter(QtCore.Qt.Orientation.Horizontal)
        split.setChildrenCollapsible(False)
        side = W.QWidget()
        side_layout = W.QVBoxLayout(side)
        side_layout.setContentsMargins(0, 0, 0, 0)
        switch = W.QHBoxLayout()
        switch.addWidget(W.QLabel('Language'))
        self.language_buttons = {}
        group = W.QButtonGroup(self)
        group.setExclusive(True)
        for code, name in manual.LANGUAGES.items():
            button = W.QRadioButton(name)
            button.setAccessibleName(f'Manual in {name}')
            button.setEnabled(code in available)
            button.setChecked(code == self.language)
            button.toggled.connect(lambda checked, code=code: checked and self.choose_language(code))
            group.addButton(button)
            switch.addWidget(button)
            self.language_buttons[code] = button
        switch.addStretch(1)
        side_layout.addLayout(switch)
        self.search = W.QLineEdit()
        self.search.setPlaceholderText('Search the manual')
        self.search.setAccessibleName('Search the manual')
        self.search.setClearButtonEnabled(True)
        side_layout.addWidget(self.search)
        self.contents = Contents()
        self.contents.setHeaderHidden(True)
        self.contents.setAccessibleName('Manual contents')
        side_layout.addWidget(self.contents, 1)
        self.matches = W.QLabel()
        self.matches.setWordWrap(True)
        side_layout.addWidget(self.matches)
        split.addWidget(side)
        self.browser = W.QTextBrowser()
        self.browser.setAccessibleName('Manual chapter')
        self.browser.setOpenLinks(False)
        self.browser.document().setDefaultStyleSheet(DOCUMENT_STYLE)
        split.addWidget(self.browser)
        split.setStretchFactor(0, 1)
        split.setStretchFactor(1, 3)
        layout.addWidget(split)
        self.contents.currentItemChanged.connect(self.item_selected)
        self.search.textChanged.connect(self.filter)
        self.browser.anchorClicked.connect(self.follow)
        self.reload()

    def choose_language(self, code):
        """Show the manual in another language, on the same chapter (chapters share file names across languages)."""
        if code == self.language or code not in self.language_buttons or not self.language_buttons[code].isEnabled():
            return
        self.language = code
        if not self.language_buttons[code].isChecked():
            self.language_buttons[code].setChecked(True)   # also when called from code, not from a click
        current = self.current
        self.reload()
        if current and current != manual.INDEX_FILE and any(item.file == current for item in self.chapters):
            self.show_chapter(current)
        self.filter(self.search.text())
        self.language_changed.emit(code)

    def reload(self):
        try:
            self.chapters = manual.chapters(self.root, self.language)
        except (OSError, ValueError) as exc:
            self.chapters = ()
            self.contents.clear()
            self.browser.setPlainText(f'The manual could not be loaded: {exc}')
            return
        self.contents.blockSignals(True)
        self.contents.clear()
        start = W.QTreeWidgetItem([manual.index(self.root, self.language).title or 'Contents'])
        start.setData(0, QtCore.Qt.ItemDataRole.UserRole, manual.INDEX_FILE)
        start.setToolTip(0, start.text(0))
        self.contents.addTopLevelItem(start)
        parts = {}
        for chapter in self.chapters:
            if chapter.part not in parts:
                parts[chapter.part] = W.QTreeWidgetItem([chapter.part or 'Chapters'])
                parts[chapter.part].setFlags(QtCore.Qt.ItemFlag.ItemIsEnabled)
                parts[chapter.part].setToolTip(0, parts[chapter.part].text(0))
                self.contents.addTopLevelItem(parts[chapter.part])
            item = W.QTreeWidgetItem([chapter.title])
            item.setData(0, QtCore.Qt.ItemDataRole.UserRole, chapter.file)
            item.setToolTip(0, chapter.title)
            parts[chapter.part].addChild(item)
        self.contents.expandAll()
        self.contents.blockSignals(False)
        self.show_chapter(manual.INDEX_FILE)

    def items(self):
        found = []
        for top in range(self.contents.topLevelItemCount()):
            item = self.contents.topLevelItem(top)
            found.append(item)
            found.extend(item.child(index) for index in range(item.childCount()))
        return [item for item in found if item.data(0, QtCore.Qt.ItemDataRole.UserRole)]

    def item_selected(self, item, previous=None):
        if item is not None and item.data(0, QtCore.Qt.ItemDataRole.UserRole):
            self.show_chapter(item.data(0, QtCore.Qt.ItemDataRole.UserRole), select=False)

    def show_chapter(self, file, anchor=None, select=True):
        """Show a chapter (or the contents page) and scroll to a heading id when one is given."""
        page = (manual.index(self.root, self.language) if file == manual.INDEX_FILE
                else manual.chapter(file, self.root, self.language))
        self.current = file
        self.browser.setHtml(manual.render(page.text))   # Qt scrolls to the heading ids
        if anchor:
            self.browser.scrollToAnchor(anchor)
        else:
            self.browser.verticalScrollBar().setValue(0)
        if select:
            for item in self.items():
                if item.data(0, QtCore.Qt.ItemDataRole.UserRole) == file:
                    self.contents.blockSignals(True)
                    self.contents.setCurrentItem(item)
                    self.contents.blockSignals(False)
                    break
        query = self.search.text().strip()
        if query:
            self.browser.find(query.split()[0])

    def follow(self, url):
        target = url.toString()
        if url.scheme() in ('http', 'https'):
            QtGui.QDesktopServices.openUrl(url)
            return
        page, _, anchor = target.partition('#')
        if not page:
            self.browser.scrollToAnchor(anchor)
            return
        try:
            self.show_chapter(page, anchor or None)
        except (OSError, ValueError) as exc:
            self.browser.setPlainText(f'This link leads nowhere in the manual: {target} ({exc})')

    def filter(self, text):
        query = text.strip()
        try:
            found = {chapter.file for chapter in manual.search(query, self.root, self.language)} if query else None
        except (OSError, ValueError):
            found = set()
        for top in range(self.contents.topLevelItemCount()):
            parent = self.contents.topLevelItem(top)
            if parent.childCount() == 0:
                parent.setHidden(found is not None)
                continue
            visible = 0
            for index in range(parent.childCount()):
                child = parent.child(index)
                hidden = found is not None and child.data(0, QtCore.Qt.ItemDataRole.UserRole) not in found
                child.setHidden(hidden)
                visible += not hidden
            parent.setHidden(visible == 0)
        if found is None:
            self.matches.setText('')
        else:
            self.matches.setText(f'{len(found)} chapter(s) contain “{query}”.' if found else f'No chapter contains “{query}”.')

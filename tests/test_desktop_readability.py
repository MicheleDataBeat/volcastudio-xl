"""Desktop App readability: the progress label reads at every value, and the manual contents show whole titles.

Both oracles measure what Qt draws with the app's stylesheet; neither reads a colour or a size from the stylesheet.

- Progress bar: the label's glyph pixels are the pixels that differ between the bar rendered with its label and the
  same bar rendered with an empty format. Each glyph pixel is compared with the pixel under it (the same bar without
  the label) using the WCAG 2 contrast ratio; the label must reach 4.5:1 (WCAG 1.4.3, normal-size text) over the
  chunk and over the groove. Anti-aliased edge pixels are blends of the label and the surface, so the label's colour
  is what its strongest pixels show: the test takes the 90th percentile of the per-pixel ratios on each surface.
- Manual contents: a paint device records every text item the contents tree draws. Each title must be drawn whole
  (the drawn lines put together give the title, without an ellipsis) and every drawn line must lie inside its row,
  the item's clip and the viewport: at the default window sizes, with the side panel narrowed, and at every side-panel
  width (1 px steps) with other fonts forced (monospace, proportional, larger) and with padded items.
"""
import os
os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
os.environ['QT_QPA_PLATFORMTHEME'] = 'none'
import importlib.util
import tempfile
import unittest
from pathlib import Path

QT_AVAILABLE = importlib.util.find_spec('PySide6') is not None
WCAG_TEXT = 4.5          # WCAG 2.x SC 1.4.3, contrast (minimum) for normal-size text
CORE = 0.9               # the strongest tenth of a label's pixels on a surface: its glyph cores
LAPTOP_DEFAULT = (1120, 760)   # the size the Desktop App opens with on any screen of at least 1168 x 824


def luminance(rgb):
    """WCAG 2 relative luminance of an sRGB colour (0..255 channels)."""
    def linear(value):
        value /= 255
        return value / 12.92 if value <= 0.04045 else ((value + 0.055) / 1.055) ** 2.4
    r, g, b = (linear(v) for v in rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(a, b):
    high, low = sorted((luminance(a), luminance(b)), reverse=True)
    return (high + 0.05) / (low + 0.05)


def percentile(values, share):
    ordered = sorted(values)
    return ordered[min(len(ordered) - 1, int(share * len(ordered)))]


class StyledWindow(unittest.TestCase):
    """The real Desktop App window, with the stylesheet the app applies at startup (main)."""

    @classmethod
    def setUpClass(cls):
        from PySide6.QtWidgets import QApplication
        cls.app = QApplication.instance() or QApplication([])

    def setUp(self):
        from PySide6.QtCore import QLocale
        previous_locale = QLocale()
        QLocale.setDefault(QLocale(QLocale.Language.English, QLocale.Country.UnitedStates))
        self.addCleanup(QLocale.setDefault, previous_locale)
        self.addCleanup(self.app.setStyleSheet, self.app.styleSheet())
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.window = self.open_window()

    def open_window(self, extra_style=''):
        """A new window; extra_style is added after the app's stylesheet (other fonts, as on other machines)."""
        from volcastudio.outie import STYLE, Studio
        from volcastudio.config import Config
        self.app.setStyleSheet(STYLE + extra_style)
        p = Path(self.tmp.name)
        window = Studio(Config(p/'config', p/'data', p/'state', p/'cache', p/'packs', p/'syro'), discover_devices=False)
        self.addCleanup(window.close)
        window.show()
        self.app.processEvents()
        return window


@unittest.skipUnless(QT_AVAILABLE, 'Optional Desktop App dependencies are not installed')
class ProgressLabelContrastTests(StyledWindow):
    # Long labels as the operations show them (format: message · percent), at 0 %, 50 % and 100 %.
    VALUES = (
        ('Pattern backup: received 0 of 11 (10 memories + current snapshot)', 0, 11, {'groove'}),
        ('Loading samples: 50 of 100 (audio transfer has no acknowledgement)', 50, 100, {'chunk', 'groove'}),
        ('Pattern backup: received 11 of 11 (10 memories + current snapshot)', 11, 11, {'chunk'}),
    )

    def render(self, bar):
        from PySide6 import QtGui
        self.app.processEvents()
        image = bar.grab().toImage().convertToFormat(QtGui.QImage.Format.Format_RGB32)
        return image, lambda x, y: image.pixelColor(x, y).getRgb()[:3]

    def glyph_pixels(self, bar):
        """(surface, glyph colour, colour under it) for every pixel the label changes; surface is chunk or groove."""
        labelled, at = self.render(bar)
        label = bar.format()
        bar.setFormat('')
        _, plain = self.render(bar)             # the same bar without its label: what lies under the glyphs
        value = bar.value()
        bar.setValue(bar.minimum())
        _, groove = self.render(bar)            # no chunk at all: a pixel that differs from this one is chunk
        bar.setValue(value)
        bar.setFormat(label)
        self.app.processEvents()
        found = []
        for y in range(labelled.height()):
            for x in range(labelled.width()):
                if at(x, y) != plain(x, y):
                    found.append(('chunk' if plain(x, y) != groove(x, y) else 'groove', at(x, y), plain(x, y)))
        return found

    def test_label_reads_on_the_chunk_and_on_the_groove_at_0_50_and_100_percent(self):
        bar = self.window.progress
        self.assertTrue(bar.isTextVisible())
        failures = []
        for label, current, total, surfaces in self.VALUES:
            percent = round(100 * current / total)
            self.window.report_progress(label, current, total)   # the window's own progress path
            self.assertEqual(bar.text(), f'{label} · {percent}%')
            by_surface = {}
            for surface, glyph, under in self.glyph_pixels(bar):
                by_surface.setdefault(surface, []).append(contrast(glyph, under))
            self.assertLessEqual(surfaces, set(by_surface), f'{percent}%: the label does not cross {surfaces}')
            for surface, ratios in sorted(by_surface.items()):
                core = percentile(ratios, CORE)
                if core < WCAG_TEXT:
                    failures.append(f'{percent}% over the {surface}: {core:.2f}:1 (strongest pixel {max(ratios):.2f}:1,'
                                    f' {len(ratios)} glyph pixels)')
        self.assertEqual(failures, [], f'progress label below {WCAG_TEXT}:1')


class DrawnText:
    """A paint device that records the text items drawn on it: (text, baseline y, box, clip), in device pixels."""

    def __init__(self, width, height):
        from PySide6 import QtCore, QtGui

        class Engine(QtGui.QPaintEngine):
            # Everything but text is ignored. Each kind of drawing has its own no-op: QPaintEngine's defaults turn
            # some calls into others (polygons with QPoint into QPointF and back), which never ends if neither exists.
            def __init__(engine):
                super().__init__(QtGui.QPaintEngine.PaintEngineFeature.AllFeatures)
                engine.texts = []

            def begin(engine, device):
                return True

            def end(engine):
                return True

            def updateState(engine, state):
                pass

            def drawPixmap(engine, rect, pixmap, source):
                pass

            def drawTiledPixmap(engine, rect, pixmap, offset):
                pass

            def drawImage(engine, rect, image, source, flags=None):
                pass

            def drawPath(engine, path):
                pass

            def drawPolygon(engine, points, mode=None):
                pass

            def drawLines(engine, lines):
                pass

            def drawRects(engine, rects):
                pass

            def drawPoints(engine, points):
                pass

            def drawEllipse(engine, rect):
                pass

            def drawTextItem(engine, origin, item):
                painter = engine.painter()
                transform = painter.transform()
                metrics = QtGui.QFontMetricsF(item.font())
                start = transform.map(origin)
                box = QtCore.QRectF(start.x(), start.y() - metrics.ascent(), item.width(),
                                    metrics.ascent() + metrics.descent())
                clip = transform.mapRect(painter.clipBoundingRect()) if painter.hasClipping() else None
                engine.texts.append((item.text(), start.y(), box, clip))

            def type(engine):
                return QtGui.QPaintEngine.Type.User

        class Device(QtGui.QPaintDevice):
            def __init__(device):
                super().__init__()
                device.engine = Engine()

            def paintEngine(device):
                return device.engine

            def metric(device, metric):
                M = QtGui.QPaintDevice.PaintDeviceMetric
                return {M.PdmWidth: width, M.PdmHeight: height, M.PdmWidthMM: width * 254 // 960,
                        M.PdmHeightMM: height * 254 // 960, M.PdmNumColors: 0x7fffffff, M.PdmDepth: 32,
                        M.PdmDpiX: 96, M.PdmDpiY: 96, M.PdmPhysicalDpiX: 96, M.PdmPhysicalDpiY: 96,
                        M.PdmDevicePixelRatio: 1,
                        M.PdmDevicePixelRatioScaled: int(QtGui.QPaintDevice.devicePixelRatioFScale())}.get(metric, 0)

        self.device = Device()

    @property
    def texts(self):
        return self.device.engine.texts


def letters(text):
    """The text without its spaces: wrapped lines put together, whether they broke at a space or after a hyphen."""
    return ''.join(text.split())


class ContentsChecks(StyledWindow):
    TAB = '05 / Manual'

    def open_manual(self, window, size=None):
        if size:
            window.resize(*size)
        tabs = [window.tabs.tabText(i) for i in range(window.tabs.count())]
        window.tabs.setCurrentIndex(tabs.index(self.TAB))
        self.app.processEvents()
        return window.manual

    def tree_items(self, tree):
        for top in range(tree.topLevelItemCount()):
            item = tree.topLevelItem(top)
            yield item
            for index in range(item.childCount()):
                yield item.child(index)

    def expected_titles(self, language):
        """Contents page title, then each part followed by its chapters, read from the manual files."""
        from volcastudio import manual
        titles, part = [manual.index(None, language).title], object()
        for chapter in manual.chapters(None, language):
            if chapter.part != part:
                titles.append(chapter.part)
                part = chapter.part
            titles.append(chapter.title)
        return titles

    def language_items(self, panel, language):
        panel.choose_language(language)
        self.app.processEvents()
        items = list(self.tree_items(panel.contents))
        self.assertEqual([item.text(0) for item in items], self.expected_titles(language))
        return items

    def row_problems(self, tree, items, where):
        """Titles not drawn whole, or with a drawn line outside their row, the item's clip or the viewport.

        The viewport is rendered page by page (scrolled so that every row is seen whole once). A line belongs to the
        row whose cell clip it was drawn with (the style clips each item to its cell), so a line that spills out of
        a row that is too short is still counted for that row."""
        from PySide6 import QtCore
        from PySide6.QtWidgets import QAbstractItemView
        viewport = tree.viewport()
        found, todo = [], list(items)
        tree.verticalScrollBar().setValue(0)
        self.app.processEvents()
        while todo:
            drawn = DrawnText(viewport.width(), viewport.height())
            viewport.render(drawn.device)
            left = []
            for item in todo:
                row = QtCore.QRectF(tree.visualItemRect(item))
                if row.top() < 0 or row.bottom() > viewport.height():
                    left.append(item)
                    continue
                lines = [(text, box, clip) for text, baseline, box, clip in drawn.texts
                         if (row.top() - 0.5 <= clip.top() and clip.bottom() <= row.bottom() + 0.5
                             if clip is not None else row.top() <= baseline <= row.bottom())]
                title = item.text(0)
                if letters(''.join(text for text, _, _ in lines)) != letters(title):
                    found.append(f'{where}: drawn {[text for text, _, _ in lines]} for {title!r}')
                for text, box, clip in lines:
                    area = row.intersected(QtCore.QRectF(viewport.rect()))
                    if clip is not None:
                        area = area.intersected(clip)
                    if not area.adjusted(-1, -1, 1, 1).contains(box):
                        found.append(f'{where}: {text!r} of {title!r} cut ({box} outside {area})')
            if len(left) == len(todo):                     # the first row left is taller than the viewport
                found.append(f'{where}: {left[0].text(0)!r} is taller than the contents panel')
                left = left[1:]
            todo = left
            if todo:
                tree.scrollToItem(todo[0], QAbstractItemView.ScrollHint.PositionAtTop)
                self.app.processEvents()
        return found


@unittest.skipUnless(QT_AVAILABLE, 'Optional Desktop App dependencies are not installed')
class ManualContentsTitleTests(ContentsChecks):
    def problems(self, panel, where, tooltips=False):
        """Every title in both languages that the tree does not draw whole (or has no full-title tooltip)."""
        found = []
        for language in ('en', 'it'):
            items = self.language_items(panel, language)
            if tooltips:
                found += [f'{where} {language}: tooltip {item.toolTip(0)!r} for {item.text(0)!r}'
                          for item in items if item.toolTip(0) != item.text(0)]
            found += self.row_problems(panel.contents, items, f'{where} {language}')
        return found

    def test_every_title_is_drawn_whole_at_the_default_window_size(self):
        default = (self.window.width(), self.window.height())   # what the app chose for this screen
        found = self.problems(self.open_manual(self.window), f'{default[0]}x{default[1]}')
        panel = self.open_manual(self.window, LAPTOP_DEFAULT)
        found += self.problems(panel, '{}x{}'.format(*LAPTOP_DEFAULT))
        self.assertEqual(found, [])

    def test_titles_stay_whole_with_a_tooltip_when_the_side_panel_is_narrowed(self):
        from PySide6.QtWidgets import QSplitter
        panel = self.open_manual(self.window, LAPTOP_DEFAULT)
        split = panel.findChild(QSplitter)
        total = sum(split.sizes())
        split.setSizes([total // 2, total - total // 2])   # the user widens the contents first,
        self.app.processEvents()
        wide = split.sizes()[0]
        split.setSizes([1, total - 1])                     # then narrows them as far as the panel allows
        self.app.processEvents()
        narrow = split.sizes()[0]
        self.assertLess(narrow, wide)
        self.assertEqual(self.problems(panel, f'side panel {narrow} px', tooltips=True), [])


@unittest.skipUnless(QT_AVAILABLE, 'Optional Desktop App dependencies are not installed')
class ManualContentsEveryWidthTests(ContentsChecks):
    """Every side-panel width, 1 px at a time, from the narrowest the panel allows to its width at 1120 x 760 plus
    200 px, in both languages, with fonts forced as other machines would give them: the app asks for DejaVu Sans Mono,
    Menlo or Consolas and gets whatever the system has. Each forced family falls back to the generic family of the
    same kind, so the test still forces a monospace and a proportional font on machines without DejaVu."""

    MONO = 'QWidget { font-family: "DejaVu Sans Mono", monospace; font-size: %s; }'
    SANS = 'QWidget { font-family: "DejaVu Sans", sans-serif; font-size: %s; }'

    def sweep(self, extra_style, fixed_pitch=None):
        from PySide6.QtGui import QFontInfo
        from PySide6.QtWidgets import QSplitter
        panel = self.open_manual(self.open_window(extra_style), LAPTOP_DEFAULT)
        tree = panel.contents
        font = QFontInfo(tree.font())
        if fixed_pitch is not None:
            self.assertEqual(font.fixedPitch(), fixed_pitch, f'{font.family()} is not the kind of font forced')
        split = panel.findChild(QSplitter)
        total = sum(split.sizes())
        default = split.sizes()[0]
        split.setSizes([1, total - 1])
        self.app.processEvents()
        narrowest = split.sizes()[0]
        self.assertLess(narrowest, default + 200)
        found, widths = [], 0
        for language in ('en', 'it'):
            items = self.language_items(panel, language)
            for width in range(narrowest, default + 201):
                split.setSizes([width, total - width])
                self.app.processEvents()
                self.assertEqual(split.sizes()[0], width)
                found += self.row_problems(tree, items, f'{font.family()} {font.pixelSize()} px, {language}, '
                                                        f'side panel {width} px')
                widths += 1
        self.assertEqual(widths, 2 * (default + 201 - narrowest))
        if found:
            self.fail(f'{len(found)} problems, the first ones:\n' + '\n'.join(found[:12]))

    def test_every_width_with_the_monospace_font(self):
        self.sweep(self.MONO % '13px', fixed_pitch=True)

    def test_every_width_with_a_proportional_font(self):
        self.sweep(self.SANS % '13px', fixed_pitch=False)

    def test_every_width_with_a_larger_monospace_font(self):
        self.sweep(self.MONO % '13pt', fixed_pitch=True)

    def test_every_width_with_a_larger_proportional_font(self):
        self.sweep(self.SANS % '13pt', fixed_pitch=False)

    def test_every_width_with_padded_items(self):
        # Item padding as another style or theme can give it: the text is drawn in a narrower rectangle than the cell.
        self.sweep('QTreeWidget::item { padding: 2px 6px; }')


if __name__ == '__main__':
    unittest.main()

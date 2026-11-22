"""The manual shipped in the package: chapters from the index, every internal link, and the shared renderer.

Expected values come from the plan (PIANO-STUDIO 6.1/6.2, decision S2), from the link contract in MANUAL-API.md
and, for the renderer, from the output of the 1.1.0 site builder's own converter, which the backend renderer
replaces (golden files in tests/data/renderer-1.1.0).
"""
import importlib.util
import re
import tempfile
import unittest
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PACKAGE_MANUAL = ROOT / 'volcastudio' / 'data' / 'manual'
ITALIAN_MANUAL = PACKAGE_MANUAL / 'it'


def backend(test):
    """The backend module that loads and renders the manual (absent before this feature)."""
    test.assertIsNotNone(importlib.util.find_spec('volcastudio.manual'), 'the backend has no manual module')
    from volcastudio import manual
    return manual


def write(folder, files):
    folder.mkdir(parents=True, exist_ok=True)
    for name, text in files.items():
        (folder / name).write_text(text, encoding='utf-8')
    return folder


class ShippedManualTests(unittest.TestCase):
    def test_the_package_ships_an_index_and_every_listed_chapter_loads(self):
        self.assertTrue((PACKAGE_MANUAL / 'index.md').is_file(), 'no manual index in volcastudio/data/manual')
        manual = backend(self)
        self.assertEqual(manual.MANUAL_DIR.resolve(), PACKAGE_MANUAL.resolve())
        chapters = manual.chapters()
        files = [chapter.file for chapter in chapters]
        self.assertEqual(len(files), len(set(files)))
        # One file per chapter: every Markdown file of the folder except the index is a listed chapter.
        self.assertEqual(sorted(files), sorted(p.name for p in PACKAGE_MANUAL.glob('*.md') if p.name != 'index.md'))
        for chapter in chapters:
            self.assertTrue(chapter.title, chapter.file)
            self.assertTrue(chapter.part, chapter.file)
            self.assertEqual(chapter.text, (PACKAGE_MANUAL / chapter.file).read_text(encoding='utf-8'))
            self.assertEqual(manual.chapter(chapter.file), chapter)
        # Two parts (PIANO-STUDIO 6.2): VolcaStudio XL first, then DataBeat OS.
        parts = list(dict.fromkeys(chapter.part for chapter in chapters))
        self.assertEqual(len(parts), 2, parts)
        self.assertIn('VolcaStudio XL', parts[0])
        self.assertIn('DataBeat OS', parts[1])
        # The sections the Desktop App links to are chapters, including the conversion chapter and the
        # "back to factory state" chapter that decision S2 asks for.
        for topic in ('conversion', 'factory', 'patterns', 'firmware'):
            self.assertIn(manual.TOPICS[topic], files, topic)

    def test_every_internal_link_of_the_shipped_manual_resolves(self):
        self.assertTrue((PACKAGE_MANUAL / 'index.md').is_file(), 'no manual index in volcastudio/data/manual')
        manual = backend(self)
        self.assertEqual(manual.check(), [])
        pages = {'index.md': manual.index().text, **{c.file: c.text for c in manual.chapters()}}
        local = 0
        for name, text in pages.items():
            for target in manual.links(text):
                page, _, anchor = target.partition('#')
                if target.startswith('https://'):
                    continue
                local += 1
                page = page or name
                self.assertIn(page, pages, (name, target))
                if anchor:
                    self.assertIn(anchor, manual.heading_ids(pages[page]), (name, target))
        # The index links every chapter, so at least as many local links as chapters were followed.
        self.assertGreaterEqual(local, len(pages) - 1)

    def test_product_names_only(self):
        self.assertTrue((PACKAGE_MANUAL / 'index.md').is_file(), 'no manual index in volcastudio/data/manual')
        retired = ('lu' + 'mon', 'inn' + 'ie', 'out' + 'ie', 'sever' + 'ance', 'w' + 'mc')
        for path in PACKAGE_MANUAL.glob('*.md'):
            text = path.read_text(encoding='utf-8').lower()
            for word in retired:
                self.assertNotIn(word, text, path.name)


class ManualLoaderTests(unittest.TestCase):
    def test_order_and_parts_come_from_the_index(self):
        manual = backend(self)
        with tempfile.TemporaryDirectory() as tmp:
            folder = write(Path(tmp), {
                'index.md': '# Contents\n\n## First part\n\n1. [Zebra](z.md)\n2. [Alpha](a.md)\n\n'
                            '## Second part\n\n- [Middle](m.md) — with a note\n- not a chapter\n',
                'a.md': '# Alpha title\n\nText.\n', 'm.md': 'No title line\n', 'z.md': '# Zebra title\n'})
            chapters = manual.chapters(folder)
            self.assertEqual([(c.file, c.title, c.part) for c in chapters],
                             [('z.md', 'Zebra title', 'First part'), ('a.md', 'Alpha title', 'First part'),
                              ('m.md', 'Middle', 'Second part')])
            self.assertEqual(manual.index(folder).title, 'Contents')
            with self.assertRaises(ValueError):
                manual.chapter('missing.md', folder)

    def test_an_index_listing_a_missing_file_or_nothing_is_an_error(self):
        manual = backend(self)
        with tempfile.TemporaryDirectory() as tmp:
            folder = write(Path(tmp), {'index.md': '# Contents\n\n## Part\n\n1. [Gone](gone.md)\n'})
            with self.assertRaises(ValueError):
                manual.chapters(folder)
            write(folder, {'index.md': '# Contents\n\nNo chapters yet.\n'})
            with self.assertRaises(ValueError):
                manual.chapters(folder)

    def test_check_reports_every_problem_of_a_broken_folder(self):
        manual = backend(self)
        with tempfile.TemporaryDirectory() as tmp:
            folder = write(Path(tmp), {
                'index.md': '# Contents\n\n## Part\n\n1. [A](a.md)\n2. [B](b.md)\n3. [Gone](gone.md)\n4. [A again](a.md)\n',
                'a.md': ('# A\n\n## Here\n\nSee [here](#here), [there](#there), [B heading](b.md#b-section), '
                         '[B nowhere](b.md#nope), [unlisted](extra.md), [plain web](http://example.com), '
                         '[secure web](https://example.com) and [outside](../docs/patterns.md).\n'
                         '`[in code](nowhere.md)` is still a link for the renderer.\n'),
                'b.md': 'No title here.\n\n## B section\n',
                'extra.md': '# Extra\n'})
            problems = manual.check(folder)
            expected = [('index.md', 'gone.md'), ('index.md', 'a.md more than once'),          # missing file, listed twice
                        ('extra.md', 'not listed'), ('b.md', 'title'),
                        ('a.md', '#there'), ('a.md', 'b.md#nope'), ('a.md', 'extra.md'),
                        ('a.md', 'http://example.com'), ('a.md', '../docs/patterns.md'), ('a.md', 'nowhere.md')]
            for file, needle in expected:
                self.assertTrue(any(p.startswith(file + ':') and needle in p for p in problems), (file, needle, problems))
            for fine in ('#here', 'b.md#b-section', 'https://example.com'):
                self.assertFalse(any(fine + ' ' in p for p in problems), (fine, problems))
            # TOPICS name the package chapters, which this folder lacks: each one is reported too.
            topics = [p for p in problems if p.startswith('TOPICS')]
            self.assertEqual(len(topics), len(manual.TOPICS))
            self.assertEqual(len(problems), len(expected) + len(topics), problems)

    def test_search_needs_every_word_and_keeps_the_index_order(self):
        manual = backend(self)
        with tempfile.TemporaryDirectory() as tmp:
            folder = write(Path(tmp), {
                'index.md': '# Contents\n\n## Part\n\n1. [B](b.md)\n2. [A](a.md)\n',
                'a.md': '# Echo\n\nSpacing B follows spacing A.\n', 'b.md': '# Ratchet\n\nThe echo SPACING table.\n'})
            self.assertEqual([c.file for c in manual.search('spacing echo', folder)], ['b.md', 'a.md'])
            self.assertEqual([c.file for c in manual.search('ratchet', folder)], ['b.md'])
            self.assertEqual(manual.search('spacing missing-word', folder), [])
            self.assertEqual(manual.search('   ', folder), [])


def headings(text):
    """(level, title) of every Markdown heading outside ``` blocks, read from the source, not from the renderer."""
    found, fenced = [], False
    for line in text.splitlines():
        stripped = line.strip()
        if stripped.startswith('```'):
            fenced = not fenced
            continue
        match = re.match(r'(#{1,3}) (.+)', stripped)
        if match and not fenced:
            found.append((len(match.group(1)), match.group(2).strip()))
    return found


def italian(test):
    """The package's Italian manual and the language names of the switch (both absent before this feature)."""
    test.assertTrue((ITALIAN_MANUAL / 'index.md').is_file(), 'no Italian manual in volcastudio/data/manual/it')
    manual = backend(test)
    test.assertEqual(getattr(manual, 'LANGUAGES', None), {'en': 'English', 'it': 'Italiano'})
    return manual


class ItalianManualTests(unittest.TestCase):
    """The manual in Italian (decision S3: first English, then Italian): one Italian file per English chapter, same
    name, same structure, links and context-help topics resolving among the Italian chapters. Expected values come
    from the English chapters."""

    def pages(self, manual, language):
        return {'index.md': manual.index(language=language),
                **{chapter.file: chapter for chapter in manual.chapters(language=language)}}

    def test_every_english_chapter_has_an_italian_one_with_the_same_sections(self):
        manual = italian(self)
        self.assertEqual(manual.languages(), ('en', 'it'))
        self.assertEqual(manual.folder('it').resolve(), ITALIAN_MANUAL.resolve())
        english, translated = manual.chapters(), manual.chapters(language='it')
        self.assertEqual([c.file for c in translated], [c.file for c in english])
        position = lambda chapters: [list(dict.fromkeys(c.part for c in chapters)).index(c.part) for c in chapters]
        self.assertEqual(position(translated), position(english))
        parts = list(dict.fromkeys(c.part for c in translated))
        self.assertEqual(len(parts), 2, parts)
        self.assertIn('VolcaStudio XL', parts[0])
        self.assertIn('DataBeat OS', parts[1])
        # One Italian file per English file, index included, and nothing else.
        self.assertEqual(sorted(p.name for p in ITALIAN_MANUAL.glob('*.md')), sorted(p.name for p in PACKAGE_MANUAL.glob('*.md')))
        for file, page in self.pages(manual, 'en').items():
            with self.subTest(file=file):
                text = (ITALIAN_MANUAL / file).read_text(encoding='utf-8')
                self.assertEqual([level for level, _ in headings(text)], [level for level, _ in headings(page.text)])
        for chapter in translated:
            with self.subTest(file=chapter.file):
                self.assertEqual(chapter.text, (ITALIAN_MANUAL / chapter.file).read_text(encoding='utf-8'))
                self.assertEqual(chapter.title, headings(chapter.text)[0][1])
                self.assertEqual(manual.chapter(chapter.file, language='it'), chapter)
                self.assertNotEqual(chapter.text, manual.chapter(chapter.file).text)

    def test_italian_chapters_keep_the_english_lists_tables_and_code(self):
        manual = italian(self)

        def form(text):
            rendered = manual.render(text, link=lambda target: None)
            rendered = re.sub(r'<pre><code>.*?</code></pre>', '<pre>', rendered, flags=re.S)
            return re.findall(r'</?(?:h[123]|p|ul|ol|li|table|tr|th|td|pre)\b', rendered)
        blocks = lambda text: re.findall(r'^```\n(.*?)^```', text, flags=re.S | re.M)
        spans = lambda text: Counter(re.findall(r'`([^`]+)`', re.sub(r'^```\n.*?^```', '', text, flags=re.S | re.M)))
        for file, page in self.pages(manual, 'en').items():
            with self.subTest(file=file):
                text = (ITALIAN_MANUAL / file).read_text(encoding='utf-8')
                self.assertEqual(form(text), form(page.text))
                self.assertEqual(blocks(text), blocks(page.text))     # commands, byte for byte
                self.assertEqual(spans(text), spans(page.text))       # display values, file names, checksums

    def test_every_italian_link_and_topic_resolves_to_the_same_section_as_in_english(self):
        manual = italian(self)
        self.assertEqual(manual.check(), [])
        pages = {file: page.text for file, page in self.pages(manual, 'it').items()}
        english = {file: page.text for file, page in self.pages(manual, 'en').items()}

        def targets(texts, name):
            # (page, position of the heading among that page's headings) for every link; https links by address.
            found = set()
            for target in manual.links(texts[name]):
                page, _, anchor = target.partition('#')
                if target.startswith('https://'):
                    found.add((target, None))
                    continue
                page = page or name
                found.add((page, manual.heading_ids(texts[page]).index(anchor) if anchor else None))
            return found
        local = 0
        for name, text in pages.items():
            for target in manual.links(text):
                page, _, anchor = target.partition('#')
                if target.startswith('https://'):
                    continue
                local += 1
                page = page or name
                self.assertIn(page, pages, (name, target))
                if anchor:
                    self.assertIn(anchor, manual.heading_ids(pages[page]), (name, target))
            with self.subTest(file=name):
                self.assertEqual(targets(pages, name), targets(english, name))
        self.assertGreaterEqual(local, len(pages) - 1)
        for topic, file in manual.TOPICS.items():
            self.assertIn(file, pages, topic)

    def test_product_names_only_in_italian(self):
        self.assertTrue((ITALIAN_MANUAL / 'index.md').is_file(), 'no Italian manual in volcastudio/data/manual/it')
        retired = ('lu' + 'mon', 'inn' + 'ie', 'out' + 'ie', 'sever' + 'ance', 'w' + 'mc')
        for path in ITALIAN_MANUAL.glob('*.md'):
            text = path.read_text(encoding='utf-8').lower()
            for word in retired:
                self.assertNotIn(word, text, path.name)

    def test_search_in_italian_finds_the_italian_chapters(self):
        manual = italian(self)
        # «battuta» (bar) is Italian only: the chapter on bars (Predictability, bar filter) has it in Italian.
        for word in ('battuta', 'BATTUTA'):
            found = manual.search(word, language='it')
            self.assertIn('b03-predictability-bars-time.md', [c.file for c in found])
            self.assertEqual([c.file for c in found],
                             [c.file for c in manual.chapters(language='it') if 'battuta' in (c.title + '\n' + c.text).lower()])
            for chapter in found:
                self.assertEqual(chapter.text, (ITALIAN_MANUAL / chapter.file).read_text(encoding='utf-8'))
            self.assertEqual(manual.search(word), [])
        self.assertEqual(manual.search('   ', language='it'), [])

    def test_the_italian_chapters_ship_in_both_apps(self):
        manual = italian(self)
        # Both apps are PyInstaller builds that add the package data folder whole, at the same place: the Italian
        # chapters travel inside it, where manual.folder('it') looks for them.
        self.assertEqual(manual.folder('it').resolve().relative_to(ROOT), Path('volcastudio/data/manual/it'))
        whole_folder = {
            'tools/build_outie.py': "'--add-data', str(ROOT / 'volcastudio/data') + os.pathsep + 'volcastudio/data'",
            'tools/build_wmc.py': """'--add-data', f'{ROOT / "volcastudio/data"}{sep}volcastudio/data'""",
        }
        for script, option in whole_folder.items():
            source = (ROOT / script).read_text(encoding='utf-8')
            self.assertIn(option, source, script)
            self.assertNotIn('manual', ' '.join(re.findall(r"--exclude[^\n]*", source)), script)
        self.assertTrue(all((ITALIAN_MANUAL / chapter.file).is_file() for chapter in manual.chapters()))


class TranslationCheckTests(unittest.TestCase):
    """check() on a manual folder with a translation: everything it checks in English, inside the translation's
    folder, plus the comparison with English (chapters, order, parts, sections)."""

    ENGLISH = {
        'index.md': '# Contents\n\n## One\n\n1. [A](a.md)\n2. [B](b.md)\n\n## Two\n\n- [C](c.md)\n',
        'a.md': '# A\n\n## First\n\n## Second\n\nSee [b](b.md#b-part).\n',
        'b.md': '# B\n\n## B part\n', 'c.md': '# C\n'}

    def test_a_translation_is_checked_against_english(self):
        manual = backend(self)
        with tempfile.TemporaryDirectory() as tmp:
            folder = write(Path(tmp), self.ENGLISH)
            write(folder / 'it', {
                'index.md': '# Indice\n\n## Uno\n\n1. [A](a.md)\n\n## Due\n\n- [C](c.md)\n- [X](x.md)\n',
                'a.md': '# A it\n\n## Primo\n\nVedi [b](b.md#b-part) e [il primo](#primo).\n',
                'c.md': '# C it\n', 'x.md': '# X\n', 'stray.md': '# Fuori indice\n'})
            problems = manual.check(folder)
            expected = [('it/index.md', 'b.md'),            # an English chapter the translation does not list
                        ('it/index.md', 'x.md'),            # a chapter English does not have
                        ('it/a.md', 'headings'),            # two headings where English has three
                        ('it/a.md', 'b.md#b-part'),         # links resolve among the Italian chapters only
                        ('it/stray.md', 'not listed')]
            for file, needle in expected:
                self.assertTrue(any(p.startswith(file + ':') and needle in p for p in problems), (file, needle, problems))
            self.assertFalse(any('#primo' in p for p in problems), problems)
            # TOPICS name package chapters, missing here: reported once per language.
            self.assertEqual(len([p for p in problems if p.startswith('TOPICS')]), len(manual.TOPICS))
            self.assertEqual(len([p for p in problems if p.startswith('it/TOPICS')]), len(manual.TOPICS))
            self.assertEqual(len(problems), len(expected) + 2 * len(manual.TOPICS), problems)
            # Only English when asked; the translation must exist when it is asked for.
            self.assertEqual(len(manual.check(folder, languages=('en',))), len(manual.TOPICS))
        with tempfile.TemporaryDirectory() as tmp:
            folder = write(Path(tmp), self.ENGLISH)
            self.assertFalse(any(p.startswith('it/') for p in manual.check(folder)))
            self.assertTrue(any(p.startswith('it/index.md: cannot be read') for p in manual.check(folder, languages=('en', 'it'))))

    def test_order_and_parts_of_a_translation_follow_english(self):
        manual = backend(self)
        translated = {'a.md': '# A it\n\n## Primo\n\n## Secondo\n\nVedi [b](b.md#parte-b).\n',
                      'b.md': '# B it\n\n## Parte B\n', 'c.md': '# C it\n'}
        indexes = {
            'another order': '# Indice\n\n## Uno\n\n1. [B](b.md)\n2. [A](a.md)\n\n## Due\n\n- [C](c.md)\n',
            'into parts differently': '# Indice\n\n## Uno\n\n1. [A](a.md)\n\n## Due\n\n- [B](b.md)\n- [C](c.md)\n',
            None: '# Indice\n\n## Uno\n\n1. [A](a.md)\n2. [B](b.md)\n\n## Due\n\n- [C](c.md)\n'}
        for needle, index_text in indexes.items():
            with self.subTest(problem=needle), tempfile.TemporaryDirectory() as tmp:
                folder = write(Path(tmp), self.ENGLISH)
                write(folder / 'it', {**translated, 'index.md': index_text})
                problems = [p for p in manual.check(folder) if 'TOPICS' not in p]
                if needle:
                    self.assertEqual(len(problems), 1, problems)
                    self.assertTrue(problems[0].startswith('it/index.md: ') and needle in problems[0], problems)
                else:
                    self.assertEqual(problems, [])

    def test_search_reads_the_language_it_is_given(self):
        import inspect
        manual = backend(self)
        for function in (manual.search, manual.chapters, manual.chapter, manual.index):
            self.assertIn('language', inspect.signature(function).parameters, f'{function.__name__}() has no language')
        with tempfile.TemporaryDirectory() as tmp:
            folder = write(Path(tmp), {'index.md': '# Contents\n\n## Part\n\n1. [Echo](a.md)\n',
                                       'a.md': '# Echo\n\nThe repeats come later.\n'})
            write(folder / 'it', {'index.md': '# Indice\n\n## Parte\n\n1. [Eco](a.md)\n',
                                  'a.md': '# Eco\n\nLe ripetizioni arrivano dopo.\n'})
            found = manual.search('ripetizioni', folder, 'it')
            self.assertEqual([(c.file, c.title, c.part) for c in found], [('a.md', 'Eco', 'Parte')])
            self.assertEqual(manual.search('ripetizioni', folder), [])
            self.assertEqual(manual.search('repeats', folder, 'it'), [])
            self.assertEqual([c.title for c in manual.search('repeats', folder)], ['Echo'])
            with self.assertRaises(ValueError):
                manual.chapters(folder, 'fr')


class RendererTests(unittest.TestCase):
    def test_same_html_as_the_site_builder_for_every_document(self):
        # The oracle is the VolcaStudio XL 1.1.0 site builder: tests/data/renderer-1.1.0 holds each of its docs and
        # the HTML its own markdown() made of them (generated from the base tools/prepare_wmc_site.py, whose SHA-256
        # is in MANIFEST.json, by rifinitura/log/make_renderer_golden.py). With that site's link policy, the shared
        # renderer must give the same HTML byte for byte; comparing with today's site builder would be a tautology,
        # since it calls manual.render.
        import hashlib
        import json
        import re
        manual = backend(self)
        golden = ROOT / 'tests' / 'data' / 'renderer-1.1.0'
        manifest = json.loads((golden / 'MANIFEST.json').read_text(encoding='utf-8'))
        self.assertEqual(manifest['renderer_sha256'], '862bfc361af379552164b8cfc15c174844189bc6e177048c8e7086d283740675')
        pages = manifest['pages']

        def site_link(target):
            page, _, anchor = target.partition('#')
            if page in pages:
                return pages[page] + (f'#{anchor}' if anchor else '')
            return target if re.match(r'https?://|#', target) else None
        self.assertEqual(len(manifest['documents']), 11)
        for name, digests in manifest['documents'].items():
            text = (golden / name).read_text(encoding='utf-8')
            expected = (golden / (name[:-3] + '.html')).read_text(encoding='utf-8')
            self.assertEqual(hashlib.sha256(text.encode()).hexdigest(), digests['markdown_sha256'], name)
            self.assertEqual(hashlib.sha256(expected.encode()).hexdigest(), digests['html_sha256'], name)
            self.assertEqual(manual.render(text, link=site_link), expected, name)

    def test_escaping_links_and_heading_ids(self):
        manual = backend(self)
        text = ('# Echo & <Ratchet>\n\n'
                'Read [the chapter](a05-converting-patterns.md#spacing-choice), [this page](#echo), '
                '[Korg](https://www.korg.com/), [a script](javascript:void) and [a file](../docs/x.md).\n\n'
                '## Echo\n\n## Echo\n\n'
                '- **bold** and *italic* and `<code>`\n'
                '  continued\n')
        self.assertEqual(manual.render(text), '\n'.join([
            '<h1 id="echo--ratchet">Echo &amp; &lt;Ratchet&gt;</h1>',
            '<p>Read <a href="a05-converting-patterns.md#spacing-choice">the chapter</a>, '
            '<a href="#echo">this page</a>, <a href="https://www.korg.com/">Korg</a>, a script and a file.</p>',
            '<h2 id="echo">Echo</h2>',
            '<h2 id="echo-1">Echo</h2>',
            '<ul>',
            '<li><strong>bold</strong> and <em>italic</em> and <code>&lt;code&gt;</code> continued</li>',
            '</ul>']))
        self.assertEqual(manual.heading_ids(text), ['echo--ratchet', 'echo', 'echo-1'])
        self.assertEqual(manual.links(text), ['a05-converting-patterns.md#spacing-choice', '#echo',
                                              'https://www.korg.com/', 'javascript:void', '../docs/x.md'])

    def test_code_blocks_and_tables(self):
        manual = backend(self)
        text = ('| Old | New |\n| --- | --- |\n| `1/4.` | [choose](#choice) |\n\n'
                '```\n[not a link](x.md) <b>\n```\n')
        self.assertEqual(manual.render(text), '\n'.join([
            '<div style="overflow-x: auto;" tabindex="0"><table><tr><th>Old</th><th>New</th></tr>'
            '<tr><td><code>1/4.</code></td><td><a href="#choice">choose</a></td></tr></table></div>',
            '<pre><code>[not a link](x.md) &lt;b&gt;</code></pre>']))
        self.assertEqual(manual.links(text), ['#choice'])


if __name__ == '__main__':
    unittest.main()

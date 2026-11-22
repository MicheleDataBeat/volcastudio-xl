"""The manual shipped inside VolcaStudio XL: chapter loader, link check and the Markdown renderer.

One source for every edition: ``volcastudio/data/manual/*.md``, one file per
chapter, plus ``index.md``. The index is the only source of chapter order: a
``## `` heading opens a part, and each list item that links to a local
``NAME.md`` file is a chapter of that part. The Desktop App, the Browser App and
the download page render the same files with :func:`render`, the small
converter that the site builder used for its pages, moved here unchanged.

The manual exists in English and Italian. English is the folder itself; each other
language is a subfolder named by its code (``it/``) with the same file names, the
same index layout and the same sections, so a chapter, a link target or a
``TOPICS`` entry names the same file in every language. Heading ids come from each
language's own titles.

The contract is written in ``MANUAL-API.md`` (lane notes); names here match it.
"""
import html
import re
from dataclasses import dataclass
from pathlib import Path

MANUAL_DIR = Path(__file__).with_name('data') / 'manual'
INDEX_FILE = 'index.md'
# Language code -> its name, as the language switch of both apps shows it. English first: the default.
LANGUAGES = {'en': 'English', 'it': 'Italiano'}
DEFAULT_LANGUAGE = 'en'
# App section -> chapter that explains it (the "?" links of the Desktop App).
TOPICS = {
    'samples': 'a02-samples-and-libraries.md',
    'kits': 'a03-kits.md',
    'patterns': 'a04-patterns.md',
    'conversion': 'a05-converting-patterns.md',
    'grooves': 'a06-grooves.md',
    'firmware': 'a07-firmware.md',
    'factory': 'a08-back-to-factory-state.md',
}

_LINK = re.compile(r'\[([^\]]+)\]\(([^)\s]+)\)')
_LOCAL_CHAPTER = re.compile(r'[A-Za-z0-9][A-Za-z0-9._-]*\.md')
_HEADING = re.compile(r'(#{1,3}) (.*)')
_ITEM = re.compile(r'(?:[-*]|\d+\.) (.*)')


@dataclass(frozen=True)
class Chapter:
    file: str
    title: str
    part: str
    text: str


def default_link(target):
    """Keep https/http, in-page anchors and NAME.md[#anchor] links; print anything else as plain text."""
    page = target.partition('#')[0]
    if re.match(r'https?://|#', target) or _LOCAL_CHAPTER.fullmatch(page):
        return target
    return None


def inline(text, link=None):
    """One line of inline Markdown: `code`, **strong**, *em* and [links](target), HTML-escaped."""
    link = default_link if link is None else link
    text = html.escape(text, quote=False)
    text = re.sub(r'`([^`]+)`', r'<code>\1</code>', text)
    text = re.sub(r'\*\*([^*]+)\*\*', r'<strong>\1</strong>', text)
    text = re.sub(r'(?<![\w*])\*([^*]+)\*(?![\w*])', r'<em>\1</em>', text)

    def replace(match):
        target = link(match.group(2))
        if target is None:
            return match.group(1)  # targets the reader cannot open stay plain text
        return f'<a href="{html.escape(target)}">{match.group(1)}</a>'
    return _LINK.sub(replace, text)


def _anchor(title, seen):
    anchor = re.sub(r'[^\w\s-]', '', title.lower()).replace(' ', '-')
    occurrence = seen.get(anchor, 0)
    seen[anchor] = occurrence + 1
    return anchor + (f'-{occurrence}' if occurrence else '')


def render(text, link=None):
    """A deliberately small Markdown converter: an HTML fragment, every text escaped."""
    out, paragraph, listing = [], [], None
    heading_ids = {}
    last_item = None

    def flush():
        nonlocal listing
        if paragraph:
            out.append('<p>' + inline(' '.join(paragraph), link) + '</p>')
            paragraph.clear()
        if listing:
            out.append(f'</{listing}>')
            listing = None
    lines = text.splitlines()
    index = 0
    while index < len(lines):
        line = lines[index]
        index += 1
        stripped = line.strip()
        if stripped.startswith('```'):
            flush()
            code = []
            while index < len(lines) and not lines[index].strip().startswith('```'):
                code.append(lines[index])
                index += 1
            index += 1
            out.append('<pre><code>' + html.escape('\n'.join(code)) + '</code></pre>')
            continue
        if stripped.startswith('|') and index < len(lines) and re.fullmatch(r'\|[\s:|-]+\|', lines[index].strip()):
            flush()
            cells = lambda row: [c.strip() for c in row.strip().strip('|').split('|')]
            rows = ['<tr>' + ''.join(f'<th>{inline(c, link)}</th>' for c in cells(stripped)) + '</tr>']
            index += 1
            while index < len(lines) and lines[index].strip().startswith('|'):
                rows.append('<tr>' + ''.join(f'<td>{inline(c, link)}</td>' for c in cells(lines[index])) + '</tr>')
                index += 1
            out.append('<div style="overflow-x: auto;" tabindex="0"><table>' + ''.join(rows) + '</table></div>')
            continue
        heading = _HEADING.match(stripped)
        item = _ITEM.match(stripped)
        if not stripped:
            flush()
        elif heading:
            flush()
            level = len(heading.group(1))
            anchor = _anchor(heading.group(2), heading_ids)
            out.append(f'<h{level} id="{anchor}">{inline(heading.group(2), link)}</h{level}>')
        elif item:
            if paragraph:
                out.append('<p>' + inline(' '.join(paragraph), link) + '</p>')
                paragraph.clear()
            kind = 'ol' if stripped[0].isdigit() else 'ul'
            if listing != kind:
                if listing:
                    out.append(f'</{listing}>')
                out.append(f'<{kind}>')
                listing = kind
            last_item = item.group(1)
            out.append('<li>' + inline(last_item, link) + '</li>')
        elif listing and line.startswith(('  ', '\t')):
            last_item += ' ' + stripped
            out[-1] = '<li>' + inline(last_item, link) + '</li>'
        else:
            paragraph.append(stripped)
    flush()
    return '\n'.join(out)


def heading_ids(text):
    """The ids that render() gives to the headings of ``text``, in order."""
    rendered = render(text, link=lambda target: None)
    return [html.unescape(value) for value in re.findall(r'<h[123] id="([^"]*)">', rendered)]


def links(text):
    """Every link target that render() would turn into a link, in order (code blocks excluded)."""
    targets = []

    def record(target):
        targets.append(html.unescape(target))
        return None
    render(text, link=record)
    return targets


def _root(root):
    return MANUAL_DIR if root is None else Path(root)


def folder(language=DEFAULT_LANGUAGE, root=None):
    """The folder of one language: the manual folder itself for English, its ``it/`` subfolder for Italian."""
    if not isinstance(language, str) or language not in LANGUAGES:
        raise ValueError(f'{language!r} is not a language of the manual')
    base = _root(root)
    return base if language == DEFAULT_LANGUAGE else base / language


def languages(root=None):
    """The languages a manual folder has, in LANGUAGES order: those whose index exists."""
    return tuple(code for code in LANGUAGES if (folder(code, root) / INDEX_FILE).is_file())


def _title(text):
    for line in text.splitlines():
        match = re.match(r'# (.+)', line.strip())
        if match:
            return match.group(1).strip()
    return ''


def _entries(index_text):
    """(file, link text, part) for every chapter listed in an index, duplicates included."""
    entries, part, fenced = [], '', False
    for line in index_text.splitlines():
        stripped = line.strip()
        if stripped.startswith('```'):
            fenced = not fenced
            continue
        if fenced:
            continue
        heading = re.match(r'## (.+)', stripped)
        if heading:
            part = heading.group(1).strip()
            continue
        if not _ITEM.match(stripped):
            continue
        for label, target in _LINK.findall(stripped):
            if _LOCAL_CHAPTER.fullmatch(target) and target != INDEX_FILE:
                entries.append((target, label, part))
                break
    return entries


def _read(path):
    return path.read_text(encoding='utf-8')


def index(root=None, language=DEFAULT_LANGUAGE):
    """The table of contents itself, as a chapter with file 'index.md' and no part."""
    text = _read(folder(language, root) / INDEX_FILE)
    return Chapter(INDEX_FILE, _title(text), '', text)


def chapters(root=None, language=DEFAULT_LANGUAGE):
    """Every chapter in index order. A file listed but missing, or an empty index, is an error."""
    place = folder(language, root)
    seen, result = set(), []
    for file, label, part in _entries(index(place).text):
        if file in seen:
            continue
        seen.add(file)
        path = place / file
        if not path.is_file():
            raise ValueError(f'The manual index lists {file}, which is missing')
        text = _read(path)
        result.append(Chapter(file, _title(text) or label, part, text))
    if not result:
        raise ValueError('The manual index lists no chapter')
    return tuple(result)


def chapter(file, root=None, language=DEFAULT_LANGUAGE):
    for item in chapters(root, language):
        if item.file == file:
            return item
    raise ValueError(f'{file} is not a chapter of the manual')


def _check_folder(place, prefix):
    """The problems of one language folder (file names prefixed with ``prefix``), its pages and its index entries."""
    problems = []
    try:
        contents = index(place)
    except (OSError, UnicodeDecodeError) as exc:
        return [f'{prefix}{INDEX_FILE}: cannot be read ({exc})'], {}, None
    entries = _entries(contents.text)
    listed = [file for file, _, _ in entries]
    if not listed:
        problems.append(f'{prefix}{INDEX_FILE}: lists no chapter')
    for file in sorted({file for file in listed if listed.count(file) > 1}):
        problems.append(f'{prefix}{INDEX_FILE}: lists {file} more than once')
    pages = {INDEX_FILE: contents.text}
    for file in dict.fromkeys(listed):
        try:
            pages[file] = _read(place / file)
        except (OSError, UnicodeDecodeError) as exc:
            problems.append(f'{prefix}{INDEX_FILE}: lists {file}, which cannot be read ({type(exc).__name__})')
    for path in sorted(place.glob('*.md')):
        if path.name not in pages and path.name not in listed:
            problems.append(f'{prefix}{path.name}: not listed in {INDEX_FILE}')
    ids = {file: set(heading_ids(text)) for file, text in pages.items()}
    for file, text in pages.items():
        if not _title(text):
            problems.append(f'{prefix}{file}: no "# " title')
        for target in links(text):
            page, hash_, anchor = target.partition('#')
            if re.match(r'https://', target):
                continue
            if re.match(r'[a-z][a-z0-9+.-]*:', target, re.I):
                problems.append(f'{prefix}{file}: link {target} is neither a chapter nor https')
                continue
            if page == '':
                if not anchor or anchor not in ids[file]:
                    problems.append(f'{prefix}{file}: link {target} points to a heading that does not exist')
                continue
            if page not in pages:
                if page not in listed:   # a listed but unreadable chapter is reported once, above
                    problems.append(f'{prefix}{file}: link {target} points to a chapter that does not exist')
            elif hash_ and anchor not in ids[page]:
                problems.append(f'{prefix}{file}: link {target} points to a heading that does not exist in {page}')
    for topic, file in TOPICS.items():
        if file not in pages:
            problems.append(f'{prefix}TOPICS[{topic!r}]: {file} is not a chapter')
    return problems, pages, entries


def _sections(text):
    """The levels of the headings that render() makes of ``text``, in order (1 for '# ', 2 for '## ', 3 for '### ')."""
    return [int(level) for level in re.findall(r'<h([123]) id="', render(text, link=lambda target: None))]


def _parts(entries):
    """Chapter file -> the position of its part in the index (0 for the first part), first listing only."""
    order = list(dict.fromkeys(part for _, _, part in entries))
    result = {}
    for file, _, part in entries:
        result.setdefault(file, order.index(part))
    return result


def _compare(code, english_pages, english_entries, pages, entries):
    """A translation against the English manual: the same chapters, in the same parts and order, same sections."""
    problems, prefix = [], f'{code}/'
    english = list(dict.fromkeys(file for file, _, _ in english_entries))
    translated = list(dict.fromkeys(file for file, _, _ in entries))
    for file in english:
        if file not in translated:
            problems.append(f'{prefix}{INDEX_FILE}: does not list {file}, a chapter of the English manual')
    for file in translated:
        if file not in english:
            problems.append(f'{prefix}{INDEX_FILE}: lists {file}, which is not a chapter of the English manual')
    if set(english) == set(translated):
        if english != translated:
            problems.append(f'{prefix}{INDEX_FILE}: lists the chapters in another order than the English index')
        elif _parts(english_entries) != _parts(entries):
            problems.append(f'{prefix}{INDEX_FILE}: groups the chapters into parts differently from the English index')
    for file, text in english_pages.items():
        if file in pages and _sections(pages[file]) != _sections(text):
            problems.append(f'{prefix}{file}: has {len(_sections(pages[file]))} headings '
                            f'(levels {_sections(pages[file])}) where the English chapter has '
                            f'{len(_sections(text))} (levels {_sections(text)})')
    return problems


def check(root=None, languages=None):
    """Every problem of a manual folder; an empty list means every chapter loads and every link resolves.

    English is always checked. ``languages`` names the translations to check as well; by default every language of
    LANGUAGES for the package manual (root None), and the translation folders a given root has. For each
    translation: the same checks inside its folder (its links must resolve among its own chapters and headings,
    every TOPICS entry must be one of its chapters), problems prefixed with its folder (``it/``), plus the
    comparison with English: every English chapter listed, nothing else, same order, same parts, and in every
    chapter the same headings at the same levels.
    """
    if languages is None:
        languages = tuple(LANGUAGES) if root is None else tuple(
            code for code in LANGUAGES if code == DEFAULT_LANGUAGE or folder(code, root).is_dir())
    problems, english_pages, english_entries = _check_folder(folder(DEFAULT_LANGUAGE, root), '')
    for code in dict.fromkeys(languages):
        if code == DEFAULT_LANGUAGE:
            continue
        found, pages, entries = _check_folder(folder(code, root), f'{code}/')
        problems.extend(found)
        if english_entries is not None and entries is not None:
            problems.extend(_compare(code, english_pages, english_entries, pages, entries))
    return problems


def search(query, root=None, language=DEFAULT_LANGUAGE):
    """Chapters of one language whose title or text contains every word of ``query`` (case-insensitive), in index
    order.

    The text is what a reader sees: the chapter as :func:`render` shows it. A link counts by its words, never by
    its target, and Markdown marks are not text; a code block counts as written.
    """
    words = query.lower().split()
    if not words:
        return []
    found = []
    for item in chapters(root, language):
        page = re.sub(r'</?(?:code|strong|em)>', '', render(item.text, link=lambda target: None))
        shown = (item.title + '\n' + html.unescape(re.sub(r'<[^>]*>', ' ', page))).lower()
        if all(word in shown for word in words):
            found.append(item)
    return found

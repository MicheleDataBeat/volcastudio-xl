"""The manual in the Browser App: the shared chapters (``volcastudio.manual``), shown in place.

Chapters are addressed only by the file names that ``manual.chapters()`` lists; no path is
built from a request. Links between chapters become ``#manual/<file>/<heading id>``
addresses that the page opens itself, heading ids get a ``manual-`` prefix so they never
collide with the page's own ids, and ``https://`` links stay as written.

Every request names one language of the manual (``manual.LANGUAGES``; English when
none is given); a language the manual folder does not have is refused, like an
unknown one.
"""
import re

from . import manual

PREFIX = 'manual-'


def address(file, anchor=''):
    return f'#manual/{file}' + (f'/{anchor}' if anchor else '')


def _link(current, known):
    def link(target):
        if target.startswith('https://'):
            return target
        page, _, anchor = target.partition('#')
        if not page and target.startswith('#'):
            return address(current, anchor)
        if page in known:
            return address(page, anchor)
        return None   # neither a chapter nor https://: plain text, as on the site
    return link


def language(code, root=None):
    """The language a request asks for: English when none is given; refused unless the manual has it."""
    if code is None:
        code = manual.DEFAULT_LANGUAGE
    if not isinstance(code, str) or code not in manual.LANGUAGES or code not in manual.languages(root):
        raise ValueError('This language is not in the manual.')
    return code


def listing(root=None, lang=None):
    lang = language(lang, root)
    parts = []
    for item in manual.chapters(root, lang):
        if not parts or parts[-1]['part'] != item.part:
            parts.append({'part': item.part, 'chapters': []})
        parts[-1]['chapters'].append({'file': item.file, 'title': item.title})
    known = {entry['file'] for part in parts for entry in part['chapters']}
    return {'language': lang,
            'languages': [{'code': code, 'name': manual.LANGUAGES[code]} for code in manual.languages(root)],
            'parts': parts, 'topics': {key: value for key, value in manual.TOPICS.items() if value in known}}


def page(file, root=None, lang=None):
    lang = language(lang, root)
    if not isinstance(file, str):
        raise ValueError('This chapter is not in the manual.')
    chapters = manual.chapters(root, lang)
    known = {item.file for item in chapters}
    item = next((entry for entry in chapters if entry.file == file), None)
    if item is None:
        raise ValueError('This chapter is not in the manual.')
    html = manual.render(item.text, link=_link(item.file, known))
    html = re.sub(r'<h([1-6]) id="', rf'<h\1 id="{PREFIX}', html)
    return {'language': lang, 'file': item.file, 'title': item.title, 'part': item.part, 'html': html}


def search(query, root=None, lang=None):
    lang = language(lang, root)
    if not isinstance(query, str) or len(query) > 200:
        raise ValueError('Invalid manual search.')
    if not query.strip():
        return {'language': lang, 'chapters': []}
    return {'language': lang, 'chapters': [{'file': item.file, 'title': item.title, 'part': item.part}
                                           for item in manual.search(query, root, lang)]}

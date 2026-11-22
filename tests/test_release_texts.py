"""VolcaStudio XL 1.2.0: one version everywhere, a changelog entry for it, and the public texts that name it.

The changelog's newest entry carries the date of its release. Until the release day it is the literal UNRELEASED;
on that day the date replaces it in the form of the earlier entries ("30 October 2026"). Any other placeholder
("unreleased", "TBD", a missing date) fails here, so the launch-day edit is checked too.
Expected values: the brief of round 2 (lane C3) and the 1.1.0 entry already published.
"""
import re
import tomllib
import unittest
from pathlib import Path

from volcastudio import __version__
from volcastudio.wmc import WMC_VERSION

ROOT = Path(__file__).resolve().parents[1]
MONTHS = ('January|February|March|April|May|June|July|August|September|October|November|December')
ENTRY = re.compile(rf'^## (\S+) — (UNRELEASED|[1-9][0-9]? (?:{MONTHS}) 20[0-9][0-9])$', re.M)


def read(path):
    return (ROOT / path).read_text(encoding='utf-8')


def changelog_entries():
    """(version, date, body) for each '## ' entry, newest first."""
    text = read('CHANGELOG.md')
    heads = list(re.finditer(r'^## .*$', text, re.M))
    entries = []
    for i, head in enumerate(heads):
        match = ENTRY.fullmatch(head.group(0))
        end = heads[i + 1].start() if i + 1 < len(heads) else len(text)
        entries.append((match.group(1), match.group(2), text[head.end():end]) if match else (head.group(0), None, ''))
    return entries


class VersionTests(unittest.TestCase):
    def test_the_release_is_1_2_0_in_every_place_that_pins_it(self):
        self.assertEqual(__version__, '1.2.0')
        self.assertEqual(WMC_VERSION, '1.2.0')
        self.assertEqual(tomllib.loads(read('pyproject.toml'))['project']['version'], '1.2.0')


class ChangelogTests(unittest.TestCase):
    def test_newest_entry_is_the_current_version_dated_or_unreleased(self):
        entries = changelog_entries()
        version, date, body = entries[0]
        self.assertEqual(version, __version__, 'the newest changelog entry must be the current version')
        self.assertIsNotNone(date, 'the date must be UNRELEASED or "D Month YYYY"')
        # The earlier entry stays as published.
        self.assertEqual(entries[1][:2], ('1.1.0', '30 October 2026'))
        for version, date, _ in entries:
            self.assertIsNotNone(date, f'{version}: heading must be "## VERSION — UNRELEASED" or "## VERSION — D Month YYYY"')
        self.assertNotIn('UNRELEASED', [date for _, date, _ in entries[1:]], 'only the newest entry can wait for its date')
        # What the entry tells a user of 1.2.0 (brief, round 2): the firmware it installs, the conversion with the
        # spacing choice, both Korg factory sets, the manual in English and Italian, and 1.1.0 for DataBeat OS 1.0.
        for words in ('DataBeat OS 1.1', 'Korg 1.42 updater', 'LMX2', 'dotted 1/4', 'one bar', 'set 1', 'set 2',
                      'Italian', '**VolcaStudio XL 1.1.0**'):
            self.assertIn(words, ' '.join(body.split()), words)


class PublicTextTests(unittest.TestCase):
    def test_guides_name_1_2_0_and_keep_1_1_0_for_databeat_os_1_0(self):
        for path, phrase in (('docs/desktop.md', '**VolcaStudio XL Desktop App {}**'),
                             ('docs/browser.md', '**VolcaStudio XL Browser App {}**'),
                             ('docs/browser-quick-start.md', 'VolcaStudio XL Browser App {},'),
                             ('docs/browser-quick-start.it.md', 'VolcaStudio XL Browser App {},')):
            text = read(path)
            self.assertEqual(text.count(phrase.format('1.1.0')), 0, path)
            self.assertEqual(text.count(phrase.format('1.2.0')), 1, path)
        packages = re.findall(r'VolcaStudio-XL-Browser-([0-9.]+)-', read('docs/browser.md'))
        self.assertEqual(set(packages), {'1.2.0'})
        # People who stay on DataBeat OS 1.0 keep VolcaStudio XL 1.1.0, under "All versions and release notes".
        for path in ('README.md', 'docs/firmware.md', 'site/index.html'):
            self.assertIn('VolcaStudio XL 1.1.0', read(path), path)
        site = read('site/site.js')
        self.assertIn('for a Volca that stays on 1.0, VolcaStudio XL 1.1.0 remains under All versions and release notes', site)
        self.assertIn('per una Volca che resta su 1.0, VolcaStudio XL 1.1.0 resta in Tutte le versioni e le note di rilascio', site)


if __name__ == '__main__':
    unittest.main()

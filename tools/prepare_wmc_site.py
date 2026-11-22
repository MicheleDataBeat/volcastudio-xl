#!/usr/bin/env python3
"""Assemble the VolcaStudio XL download page into a NEW folder.

    python tools/prepare_wmc_site.py --packages DIR_WITH_ARCHIVES --output NEW_DIR \
        [--download-base https://github.com/OWNER/REPO/releases/download/vX.Y.Z]
    python tools/prepare_wmc_site.py --unreleased --output NEW_DIR

Browser App and Desktop App archives of the current version are listed with their
SHA-256. With --download-base the page links to the release assets instead
of copying the archives into the folder (static hosts limit file sizes).
With --unreleased the page lists no packages: use it before the version's
release exists, so the page never links to missing files.
The folder can be checked locally through any static web server. This script
publishes nothing: publishing is a separate, explicit step.
"""
import argparse
import subprocess
import hashlib
import html
import json
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from volcastudio import __version__  # noqa: E402
from volcastudio.wmc import WMC_VERSION  # noqa: E402
from volcastudio import manual  # noqa: E402

SYSTEMS = (('windows', 'windows-'), ('macos', 'macos-'), ('linux', 'linux-'))
EDITIONS = (('browser', f'VolcaStudio-XL-Browser-{WMC_VERSION}-'), ('desktop', f'VolcaStudio-XL-Desktop-{__version__}-'))
RELEASES = 'https://github.com/MicheleDataBeat/volcastudio-xl-releases'
PAGES = {'browser-quick-start.md': 'browser-quick-start.html',
         'browser-quick-start.it.md': 'browser-quick-start.it.html',
         'browser.md': 'browser.html', 'desktop.md': 'desktop.html', 'tuning.md': 'tuning.html',
         'firmware.md': 'firmware.html', 'return-to-korg.md': 'return-to-korg.html',
         'patterns.md': 'patterns.html', 'pattern-audio.md': 'pattern-audio.html',
         'grooves.md': 'grooves.html'}
# The guides link the manual inside Studio by its path in the package, which also works in the repository and
# in the app folders (docs/ and volcastudio/data/manual/ sit side by side); on the site it is docs/manual/.
MANUAL_PATH = re.compile(r'\.\./volcastudio/data/manual/([A-Za-z0-9][A-Za-z0-9._-]*)\.md')
# The download page's DataBeat OS manual: the contents of the part of the manual that describes the firmware.
FIRMWARE_PAGE = 'databeat-os.html'


def site_link(target):
    """Documents of the site become its pages; https:// and #anchors stay; others are plain text."""
    page, _, anchor = target.partition('#')
    if page in PAGES:
        return PAGES[page] + (f'#{anchor}' if anchor else '')
    chapter = MANUAL_PATH.fullmatch(page)
    if chapter:
        return f'manual/{chapter.group(1)}.html' + (f'#{anchor}' if anchor else '')
    if re.match(r'https?://|#', target):
        return target
    return None


def chapter_link(target):
    """Links inside the manual: a chapter becomes its page in the same folder; https:// and #anchors stay."""
    page, _, anchor = target.partition('#')
    if re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9._-]*\.md', page):
        return page[:-3] + '.html' + (f'#{anchor}' if anchor else '')
    if re.match(r'https?://|#', target):
        return target
    return None


def markdown(text):
    """The shared manual renderer (volcastudio.manual), with the site's page addresses."""
    return manual.render(text, link=site_link)


def page(title, body, lang, root='../'):
    return (f'<!doctype html>\n<html lang="{lang}"><head><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width, initial-scale=1">'
            f'<title>{html.escape(title)} — DataBeat</title><link rel="stylesheet" href="{root}site.css"></head>'
            '<body><main class="doc"><header class="top"><a class="brand" '
            f'href="https://micheledatabeat.github.io/"><img src="{root}assets/databeat-mark.svg" '
            'alt="DataBeat" width="32" height="32"><span>DataBeat · VolcaStudio XL</span></a></header>'
            f'{body}<p><a href="{root}index.html">← VolcaStudio XL</a></p>'
            '<footer>© 2026 Michele Ibba · <a href="https://micheledatabeat.github.io/">DataBeat</a>'
            '</footer></main></body></html>\n')


def manual_pages(docs):
    """The manual inside Studio as pages of the site: docs/manual/ (every chapter and the contents) and the
    DataBeat OS manual page, which lists the chapters of the part about the firmware. One source: the package's
    volcastudio/data/manual, rendered by the same renderer as in the apps."""
    folder = docs / 'manual'
    folder.mkdir()
    contents, chapters = manual.index(), manual.chapters()
    for item in (contents, *chapters):
        (folder / (item.file[:-3] + '.html')).write_text(
            page(item.title, manual.render(item.text, link=chapter_link), 'en', root='../../'), encoding='utf-8')
    parts = [part for part in dict.fromkeys(item.part for item in chapters) if 'DataBeat OS' in part]
    if len(parts) != 1:
        raise SystemExit(f'The manual index needs exactly one part about DataBeat OS, found {parts}')
    lines, inside = [], False
    for line in contents.text.splitlines():
        if line.startswith('## '):
            inside = line[3:].strip() == parts[0]
        elif inside:
            lines.append(line)
    text = (f'# {parts[0].split(":", 1)[-1].strip()} manual\n\n'
            'The chapters on the firmware that VolcaStudio XL installs. The same manual is inside both apps: '
            '**05 / Manual** in the Desktop App, **Guide & manual** in the Browser App.\n'
            + '\n'.join(lines) + '\n\nThe [whole manual](manual/index.md), VolcaStudio XL included.\n')
    def firmware_link(target):
        link = chapter_link(target)
        return None if link is None else link if re.match(r'https?://|#', link) else 'manual/' + link
    (docs / FIRMWARE_PAGE).write_text(page(f'{parts[0].split(":", 1)[-1].strip()} manual',
                                           manual.render(text, link=firmware_link), 'en'), encoding='utf-8')


def main(argv=None):
    subprocess.run([sys.executable, str(ROOT / 'tools/check_product_name.py'), '--root', str(ROOT)], check=True)
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument('--packages', type=Path)
    source.add_argument('--unreleased', action='store_true', help='List no packages (release not published yet)')
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--download-base', help='Link packages to this URL instead of copying them')
    parser.add_argument('--release-url', default=RELEASES, help='Page with all versions and release notes')
    args = parser.parse_args(argv)
    if args.output.exists():
        parser.error('--output must be a new folder')
    if args.download_base and not args.download_base.startswith('https://'):
        parser.error('--download-base must be an https:// URL')
    found = []
    for edition, prefix in EDITIONS if args.packages else ():
        for archive in sorted(args.packages.glob(prefix + '*')):
            if not archive.name.endswith(('.zip', '.tar.gz')):
                continue
            digest = hashlib.sha256(archive.read_bytes()).hexdigest()
            sidecar = Path(str(archive) + '.sha256')
            if sidecar.is_file() and sidecar.read_text().split()[0] != digest:
                parser.error(f'Checksum mismatch: {archive.name}')
            tag = archive.name[len(prefix):]
            system = next((name for name, start in SYSTEMS if tag.startswith(start)), None)
            if system:
                found.append((edition, system, archive, digest))
    if args.unreleased and args.download_base:
        parser.error('--download-base needs --packages')
    if args.packages and not any(edition == 'browser' for edition, *_ in found):
        parser.error('No Browser App archives for this version were found')
    args.output.mkdir(parents=True)
    for name in ('index.html', 'site.css', 'site.js', 'browser-app-icon.svg'):
        shutil.copy2(ROOT / 'site' / name, args.output / name)
    shutil.copytree(ROOT / 'site' / 'assets', args.output / 'assets')
    (args.output / 'docs').mkdir()
    packages = []
    for edition, system, archive, digest in found:
        if args.download_base:
            link = args.download_base.rstrip('/') + '/' + archive.name
        else:
            (args.output / 'downloads').mkdir(exist_ok=True)
            shutil.copy2(archive, args.output / 'downloads' / archive.name)
            (args.output / 'downloads' / (archive.name + '.sha256')).write_text(f'{digest}  {archive.name}\n')
            link = f'downloads/{archive.name}'
        packages.append({'edition': edition, 'system': system, 'file': link, 'sha256': digest,
                         'bytes': archive.stat().st_size})
    (args.output / 'downloads.json').write_text(json.dumps({'version': __version__, 'release_url': args.release_url,
                                                            'packages': packages}, indent=2) + '\n')
    for source, target, lang, title in (('browser-quick-start.md', 'browser-quick-start.html', 'en', 'Browser App quick start'),
                                        ('browser-quick-start.it.md', 'browser-quick-start.it.html', 'it', 'Browser App: guida rapida'),
                                        ('browser.md', 'browser.html', 'en', 'VolcaStudio XL Browser App guide'),
                                        ('desktop.md', 'desktop.html', 'en', 'VolcaStudio XL Desktop App guide'),
                                        ('tuning.md', 'tuning.html', 'en', 'Varispeed and key alignment'),
                                        ('firmware.md', 'firmware.html', 'en', 'Firmware: DataBeat OS and the Korg updater'),
                                        ('return-to-korg.md', 'return-to-korg.html', 'en', 'Return to Korg firmware'),
                                        ('patterns.md', 'patterns.html', 'en', 'Pattern banks'),
                                        ('pattern-audio.md', 'pattern-audio.html', 'en', 'Pattern audio backup'),
                                        ('grooves.md', 'grooves.html', 'en', 'Groove templates')):
        text = (ROOT / 'docs' / source).read_text(encoding='utf-8')
        (args.output / 'docs' / target).write_text(page(title, markdown(text), lang), encoding='utf-8')
    manual_pages(args.output / 'docs')
    print(json.dumps({'output': str(args.output), 'packages': packages}, indent=2))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())

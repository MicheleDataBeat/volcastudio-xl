"""Desktop workflows, independent of Qt and terminal applications."""
import contextlib
import re
import shutil
import tempfile
from pathlib import Path

from .bank_conversion import PLAN_WORDS, plan_status  # noqa: F401 (the conversion window's words)
from .kits import commit_kit, fingerprint, owned_kit
from .transfer import device_lock, inspect_wav, pack_files, MAX_SECONDS, MAX_SAMPLES


def open_ordered_kit(config, path):
    """Read a saved kit in the same slot order used for SYRO transfers."""
    path = owned_kit(config, path, allow_external=True)
    expected = fingerprint(path)
    path, files, _ = pack_files(path)
    if fingerprint(path) != expected:
        raise ValueError('The kit changed while opening it. Open it again.')
    return path, tuple(files), expected


def save_ordered_kit(config, name, sources, *, edit=None, expected=None):
    """Copy an ordered selection; explicit edits archive the previous kit."""
    if edit is None and not re.fullmatch(r'[a-z0-9][a-z0-9._-]*', name):
        raise ValueError('Use a kit name containing lowercase letters, numbers, dots or dashes.')
    sources = [Path(p).expanduser().resolve(strict=True) for p in sources]
    if not 1 <= len(sources) <= MAX_SAMPLES:
        raise ValueError('Choose between 1 and 100 samples.')
    if sum(inspect_wav(p) for p in sources) > MAX_SECONDS:
        raise ValueError('The selection exceeds the 65 second sample budget.')
    config.initialize()
    target = owned_kit(config, edit, allow_external=True) if edit is not None else config.kits / name
    # As in the Browser App: do not replace a kit while another edition is sending.
    with device_lock(config.state) if edit is not None else contextlib.nullcontext():
        stage = Path(tempfile.mkdtemp(prefix='.volcastudio-', dir=target.parent))
        try:
            for slot, source in enumerate(sources):
                destination = stage / f'{slot:02d}-{source.name}'
                shutil.copy2(source, destination)
                if source.with_suffix('.json').is_file():
                    shutil.copy2(source.with_suffix('.json'), destination.with_suffix('.json'))
            return commit_kit(config, stage, name, edit=edit, expected=expected)
        finally:
            if stage.exists():
                shutil.rmtree(stage)


def parse_slots(text):
    """Human one-based slots to the backend's zero-based slots."""
    if text.strip().lower() == 'all':
        return tuple(range(10))
    result = set()
    for group in text.split(','):
        bounds = group.strip().split('-')
        if len(bounds) not in (1, 2) or any(not n.isdecimal() for n in bounds):
            raise ValueError('Use all, 1,3,5 or 1-4 for pattern memories.')
        first, last = int(bounds[0]), int(bounds[-1])
        if not 1 <= first <= last <= 10:
            raise ValueError('Pattern memories are numbered 1–10.')
        result.update(range(first - 1, last))
    return tuple(sorted(result))


def library_roots(config):
    roots = [config.kits, config.sources_dir]
    if config.libraries.is_file():
        for line in config.libraries.read_text().splitlines():
            if '=' in line and not line.lstrip().startswith('#'):
                roots.append(Path(line.split('=', 1)[1]).expanduser())
    return tuple(dict.fromkeys(p.resolve() for p in roots if p.is_dir()))


def predictability_summary(pattern):
    """Readable part/step settings for an XL bank; legacy bytes remain archival.

    An LMX5 pattern also lists its per-step Echo, Ratchet and sixteen-bar settings;
    an LMX6 pattern the Echo state of every step and both spacings of every part.
    """
    from .pattern_format import predictability
    from .patterns import LMX5_PROFILE, LMX6_PROFILE
    if pattern.firmware not in ('lumon-xl', 'lumon-xl-internal', LMX5_PROFILE, LMX6_PROFILE):
        return 'Archive only: not a recognized LMX2/LMX3/LMX5/LMX6 pattern'
    labels = []
    for part in range(1, 11):
        try:
            modes = predictability(pattern, part)
        except ValueError as exc:
            return f'Archive retained; invalid {pattern.pattern_format}: {exc}'
        if any(modes):
            labels.append(f'part {part}: ' + ' '.join('ALL' if mode == 0 else f'P.{mode:02d}' for mode in modes))
    summary = '; '.join(labels) if labels else 'Predictability ALL on every step/part'
    if pattern.firmware in (LMX5_PROFILE, LMX6_PROFILE):
        try:
            summary += '\n' + (step_settings_summary(pattern) if pattern.firmware == LMX5_PROFILE
                               else echo_ab_summary(pattern))
        except ValueError as exc:
            return f'Archive retained; invalid {pattern.pattern_format}: {exc}'
    return summary


def step_settings_summary(pattern):
    """Per-part Echo spacing, steps without Echo, steps with own Ratchet hits and excluded bars (LMX5)."""
    from .pattern_format import (bar_filter, echo_ratchet, step_echo, step_hits, validate_lmx5)
    validate_lmx5(pattern)
    lines = []
    for part in range(1, 11):
        settings = echo_ratchet(pattern, part)
        details = []
        off = [str(step) for step, on in enumerate(step_echo(pattern, part), 1) if not on]
        if off:
            details.append('Echo off on steps ' + ' '.join(off))
        hits = [f'{step}:{value}' for step, value in enumerate(step_hits(pattern, part), 1) if value]
        if hits:
            details.append('own Ratchet hits ' + ' '.join(hits))
        excluded = [str(bar) for bar, plays in enumerate(bar_filter(pattern, part), 1) if not plays]
        if excluded:
            details.append('excluded in bars ' + ' '.join(excluded))
        if settings['echoes'] or details:
            details.insert(0, f'Echo {settings["echoes"]} × {settings["spacing_name"]}, Ratchet {settings["hits"]}')
            lines.append(f'part {part}: ' + '; '.join(details))
    return '\n'.join(lines) if lines else 'Echo and Ratchet as the parts on every step; all sixteen bars play'


def echo_ab_summary(pattern):
    """Every part of an LMX6 pattern: echoes, spacing A and B, Ratchet and the panel word of each step's Echo.

    Steps with their own Ratchet hits and excluded bars follow when there are any.
    """
    from .pattern_format import (ECHO_NAMES, bar_filter, echo_ratchet, step_echo_states, step_hits,
                                 validate_lmx6)
    validate_lmx6(pattern)
    lines = []
    for part in range(1, 11):
        settings = echo_ratchet(pattern, part)
        line = (f'part {part}: Echo {settings["echoes"]} · A {settings["spacing_name"]} · '
                f'B {settings["spacing_b_name"]} · Ratchet {settings["hits"]}; steps '
                + ' '.join(ECHO_NAMES[state] for state in step_echo_states(pattern, part)))
        hits = [f'{step}:{value}' for step, value in enumerate(step_hits(pattern, part), 1) if value]
        if hits:
            line += '; own Ratchet hits ' + ' '.join(hits)
        excluded = [str(bar) for bar, plays in enumerate(bar_filter(pattern, part), 1) if not plays]
        if excluded:
            line += '; excluded in bars ' + ' '.join(excluded)
        lines.append(line)
    return '\n'.join(lines)


# Conversion to the DataBeat OS 1.1 pattern format. The window calls only
# bank_conversion; these helpers turn its plan and results into words.
# The status words (PLAN_WORDS) and the ready-once-chosen rule (plan_status) are the shared backend's, imported
# above, so the Browser App reads the same.
RESULT_WORDS = {
    'converted': 'Converted',
    'unchanged': 'Unchanged',
    'skipped_needs_choice': 'Waiting for a choice',
    'refused': 'Refused',
}


def memory_name(slot):
    return 'Current snapshot' if slot is None else f'Memory {slot + 1}'


def issue_words(issue):
    """The backend's words for one problem, without the memory (bank_conversion: ``text``; the row names the memory)."""
    return str(issue.get('text') or issue.get('message') or issue.get('kind'))


def plan_details(item, chosen=None):
    """The reasons shown next to a memory's status: every issue, or each part's spacing problem or chosen spacing.

    ``chosen`` holds the spacings the user picked so far, {(slot, part): spacing}.
    """
    if item.status == 'needs_choice':
        chosen = chosen or {}
        problems = {issue.get('part'): issue_words(issue) for issue in item.issues}
        lines = []
        for choice in item.choices:
            pick = chosen.get((choice.slot, choice.part))
            if pick is not None:
                lines.append(f'Part {choice.part}: Echo spacing {choice.current} → {pick} (your choice).')
            else:
                problem = problems.get(choice.part, f'Part {choice.part}: Echo spacing {choice.current}.')
                lines.append(f'{problem} Choose a replacement spacing below; the echoes of this part will sound '
                             'different.')
        return '\n'.join(lines)
    if item.issues:
        return '\n'.join(issue_words(issue) for issue in item.issues)
    if item.status in ('already_latest', 'empty'):
        return 'Kept byte for byte.'
    return ''


def plan_report(plans, chosen=None):
    """Before converting: every memory that waits for a choice or is refused, with all of its reasons, and the
    spacings already chosen."""
    lines = []
    for item in plans:
        if item.status in ('needs_choice', 'refused'):
            lines.append(f'{memory_name(item.slot)} — {PLAN_WORDS[plan_status(item, chosen)]}:')
            lines.extend('  ' + line for line in plan_details(item, chosen).splitlines())
    if not any(plan_status(item, chosen) in ('needs_choice', 'refused') for item in plans):
        lines.append('Nothing waits for a choice and nothing is refused.')
    return '\n'.join(lines)


def conversion_summary(plans, results, path=None):
    """Converted / unchanged / waiting for a choice / refused, with the memories and the reasons."""
    groups = {status: [] for status in RESULT_WORDS}
    for item, result in zip(plans, results):
        groups.setdefault(result.status, []).append((item, result))
    lines = []
    converted = groups['converted']
    lines.append(f'Converted: {len(converted)}' + (' — ' + ', '.join(memory_name(r.slot) for _, r in converted)
                                                  if converted else ''))
    unchanged = groups['unchanged']
    lines.append(f'Unchanged: {len(unchanged)}' + (' — ' + ', '.join(
        f'{memory_name(r.slot)} ({"already DataBeat OS 1.1" if item.status == "already_latest" else "empty"})'
        for item, r in unchanged) if unchanged else ''))
    waiting = groups['skipped_needs_choice']
    lines.append(f'Waiting for a choice: {len(waiting)}' + (' — ' + '; '.join(
        memory_name(r.slot) + ' (' + ', '.join(f'part {c.part}: {c.current}' for c in item.choices) + ')'
        for item, r in waiting) if waiting else ''))
    refused = groups['refused']
    lines.append(f'Refused: {len(refused)}' + (' — ' + ', '.join(memory_name(r.slot) for _, r in refused)
                                              if refused else ''))
    for _, result in refused:
        for issue in result.issues:
            lines.append('  ' + str(issue.get('message') or issue.get('kind')))
    if waiting or refused:
        lines.append('Memories waiting for a choice or refused stay exactly as they were.')
    if path is not None:
        lines.append(f'Saved as a new bank: {path}. The original file is unchanged.')
    return '\n'.join(lines)


def save_new_bank(path, patterns):
    """Save a bank to a file that does not exist yet; an existing file is never replaced."""
    from .patterns import save_bank
    path = Path(path).expanduser()
    if path.exists() or path.is_symlink():
        raise FileExistsError(f'{path} already exists. Choose a new file name; existing banks are never replaced.')
    return save_bank(path, patterns)

"""Convert a pattern bank to the DataBeat OS 1.1 pattern format (LMX6), memory by memory.

Public backend module: the Desktop App, the Browser App and ``python -m
volcastudio.convert`` call only this module for conversion. Every format rule
stays in pattern_format and pattern_conversion; this module chooses the chain
for each memory and reports the outcome:

* Korg patterns (no marker): the firmware's own first-use formatting,
  native → LMX2 packing → LMX3 → LMX5 → LMX6 (pattern_format.convert_native,
  then pattern_conversion.convert_pattern);
* LMX2 (earlier XL firmware) and LMX3 (DataBeat OS 1.0): LMX2 → LMX3 → LMX5 → LMX6;
* LMX5: LMX5 → LMX6;
* LMX6 memories and empty (uninitialized) memories are already as they should be.

Conversions are exact. A memory that cannot be represented exactly is refused
with every problem listed and stays byte for byte. The one exception, by the
owner's decision S1: a DataBeat OS 1.0 (or earlier XL firmware) part whose Echo
spacing is dotted 1/4 or one bar, which the LMX6 table does not have. Its memory
needs an explicit spacing for every such part (plan() lists them, with no
default and no preselection); convert() applies exactly that spacing, as spacing
A and spacing B (the conversion always starts with B = A), and changes nothing
else. Without a choice for every listed part the memory stays byte for byte.

Memories that are not converted are the very same bytes (the same Pattern
objects) in the result; inputs are never mutated. Memories in other formats
(LUM1, LMX1, LMX4, unknown markers) are refused and kept.
"""
import os
from dataclasses import dataclass

from .lumon_build import FACTORY_PATTERN_COUNT, FACTORY_PATTERN_SIZE, FACTORY_SETS, korg_image, load_patch, read_updater, \
    updater_wav
from .pattern_conversion import _issue, convert_pattern
from .pattern_format import (LMX3_SPACING_NAMES, LMX6_SPACING_NAMES, MOTION_ROWS, P2_PARAMS, PREDICTABILITY_OFFSETS,
                             convert_native, lmx2_issues, lmx6_issues, native_lmx5_issues, set_echo_spacing,
                             validate_lmx6)
from .patterns import LMX3_PROFILE, LMX5_PROFILE, LMX6_PROFILE, Pattern, _unique

TARGET = LMX6_PROFILE

# Plain user words for each source_kind(); the marker in brackets for formats the
# user may meet under that name in a bank file.
SOURCE_LABELS = {
    'korg': 'original Korg pattern',
    'lmx2': 'earlier XL firmware (LMX2)',
    'lmx3': 'DataBeat OS 1.0 (LMX3)',
    'lmx5': 'LMX5 pattern format',
    'lmx6': 'DataBeat OS 1.1 (LMX6)',
    'empty': 'empty memory',
    'unsupported': 'unsupported pattern format',
}
_KINDS = {'pajen7': 'korg', 'lumon-xl': 'lmx2', LMX3_PROFILE: 'lmx3', LMX5_PROFILE: 'lmx5', LMX6_PROFILE: 'lmx6',
          'opaque': 'empty', 'unsupported': 'unsupported'}
PLAN_STATUSES = ('ready', 'already_latest', 'needs_choice', 'refused', 'empty')
RESULT_STATUSES = ('converted', 'unchanged', 'skipped_needs_choice', 'refused')
SPACING_ISSUE = 'spacing_without_equivalent'
# The two sets of ten Korg factory patterns in the Korg 1.42 image (FACTORY_SETS of the firmware build module), as
# the apps name them.
# Their use in the Korg firmware is not documented: the words say only which set it is.
FACTORY_SET_LABELS = {1: 'Korg factory patterns, set 1', 2: 'Korg factory patterns, set 2'}
# The name both apps suggest for a new bank of each set (bank_names.suggested_name adds the format and a counter).
FACTORY_SET_NAMES = {1: 'korg-factory-set-1', 2: 'korg-factory-set-2'}

# The status of each memory in the review, in the user's words: the same in the Desktop App and the Browser App.
# A memory waiting for a spacing choice reads as ready once the user has chosen a spacing for every listed part
# (plan_status), and the line under the review counts the memories that way (count_line).
PLAN_WORDS = {
    'ready': 'Ready to convert',
    'already_latest': 'Already in the DataBeat OS 1.1 pattern format',
    'needs_choice': 'Waiting for your spacing choice',
    'refused': 'Refused',
    'empty': 'Empty memory',
}


def plan_status(item, chosen=None):
    """The status shown for a memory: one waiting for a choice is ready once every listed part has the user's
    spacing. ``chosen`` holds the spacings picked so far, {(slot, part): spacing}."""
    if item.status == 'needs_choice' and chosen and all((c.slot, c.part) in chosen for c in item.choices):
        return 'ready'
    return item.status


def count_line(plans, chosen=None):
    """The line under the review: memories that will be converted with the spacings chosen so far, then those
    waiting for a choice, refused, and already in the format or empty."""
    statuses = [plan_status(item, chosen) for item in plans]
    ready, waiting = statuses.count('ready'), statuses.count('needs_choice')
    refused = statuses.count('refused')
    kept = statuses.count('already_latest') + statuses.count('empty')
    return (f'{ready} {"memory" if ready == 1 else "memories"} will be converted. Waiting for a choice: {waiting}. '
            f'Refused: {refused}. Already in the format or empty: {kept}.')


# What the user reads for each problem, in both apps and on the command line: plain words, no format names, no byte
# offsets. The format modules keep their technical messages; every issue this module returns is worded here once.
_DAMAGED = 'the stored data of this step is damaged, so it cannot be converted exactly'
_ISSUE_WORDS = {
    SPACING_ISSUE: lambda issue: f'Echo spacing {LMX3_SPACING_NAMES[issue["spacing"]]} has no equivalent in DataBeat OS 1.1',
    'noncanonical_motion': lambda issue: _motion_words(issue),
    'unrepresentable_p2_cell': lambda issue: _motion_words(issue),
    'invalid_lmx2_mode': 'the stored Predictability of this step is damaged, so it cannot be converted exactly',
    'invalid_lmx2_motion': _DAMAGED,
    'invalid_lmx3_triplet': _DAMAGED,
    'invalid_p1_code': _DAMAGED,
    'invalid_p2_code': _DAMAGED,
    'reserved_bar_bits': 'the bar setting holds extra data that the conversion would lose',
    'reserved_0x3b': 'a reserved setting of this part holds data that the conversion would lose',
    'spacing_b_high_bits': 'the stored second Echo spacing of this part is damaged',
    'invalid_source': 'the stored pattern data is damaged, so it cannot be converted exactly',
    'unsupported_source': 'this pattern format cannot be converted; the memory is kept as it is',
    'not_a_factory_pattern': lambda issue: f'the updater holds no original Korg pattern here ({SOURCE_LABELS[issue["source"]]})',
}


def _motion_words(issue):
    value = f' the value {issue["raw"]},' if isinstance(issue.get('raw'), int) else ''
    return f'a recorded knob motion holds{value} which DataBeat OS 1.1 cannot store' if value else \
        'a recorded knob motion holds a value that DataBeat OS 1.1 cannot store'


def worded_issue(issue):
    """The issue with the user's words: ``text`` without the memory (for that memory's own row) and ``message``,
    the same words after 'Memory N: ' or 'Current snapshot: ' (for lists that mix memories). Other keys stay."""
    what = _ISSUE_WORDS.get(issue['kind'], 'this memory cannot be converted exactly')
    what = what(issue) if callable(what) else what
    part, step = issue.get('part'), issue.get('step')
    where = f'part {part}, step {step}: ' if part and step else (f'part {part}: ' if part else '')
    words = f'{where}{what}.'
    location = 'Current snapshot' if issue['slot'] is None else f'Memory {issue["slot"] + 1}'
    return dict(issue, message=f'{location}: {words}', text=words[0].upper() + words[1:])


@dataclass(frozen=True)
class SpacingChoice:
    slot: int | None             # memory index 0-based, None = current snapshot
    part: int                    # 1..10
    current: str                 # old spacing name with no LMX6 equivalent ('1/4.' or '1 bar')
    options: tuple[str, ...]     # LMX6 spacing names offered; no default, no preselection


@dataclass(frozen=True)
class MemoryPlan:
    slot: int | None
    source: str                  # source_kind()
    status: str                  # PLAN_STATUSES
    issues: tuple[dict, ...]     # every problem (kind, message, part, step, ...)
    choices: tuple[SpacingChoice, ...]


@dataclass(frozen=True)
class MemoryResult:
    slot: int | None
    source: str
    status: str                  # RESULT_STATUSES
    issues: tuple[dict, ...]


@dataclass(frozen=True)
class BankResult:
    patterns: list               # new list, same length/order/slots; untouched memories are the same objects
    results: list


class FactoryBankError(ValueError):
    """The factory patterns could not all be rebuilt exactly; ``issues`` lists every problem."""

    def __init__(self, message, issues=()):
        super().__init__(message)
        self.issues = tuple(issues)


def source_kind(pattern):
    """'korg', 'lmx2', 'lmx3', 'lmx5', 'lmx6', 'empty' or 'unsupported' (labels in SOURCE_LABELS)."""
    if not isinstance(pattern, Pattern):
        raise ValueError('A Volca Sample pattern is required')
    return _KINDS.get(pattern.firmware, 'unsupported')


def _native_issues(pattern):
    """Every cell that keeps a Korg pattern from the firmware's formatting, as conversion issues."""
    issues = []
    for part, step, row, value in native_lmx5_issues(pattern):
        param = MOTION_ROWS.index(row)
        if param in P2_PARAMS:
            kind, allowed = 'unrepresentable_p2_cell', f'0, 1–{8 if param < 8 else 16} or 128–255'
        else:
            kind, allowed = 'noncanonical_motion', '0 or 128–255'
        issues.append(_issue(pattern, kind,
            f'part {part}, step {step}: parameter {param} cell {value} is not {allowed}; '
            'DataBeat OS 1.1 cannot represent it', part=part, step=step, param=param, raw=value))
    return issues


def _lmx2_probe(pattern, bars):
    """A copy for finding later problems only: the LMX2 fields that only the LMX2 → LMX3 step reads are zeroed.

    Those are the packed motion/Predictability codes (rows 0xa0, 0xb0, 0x110 and
    the Predictability bytes) and, with ``bars``, the bar byte 0x3b. The cells
    and the Echo byte that the later steps check are untouched, so their issues
    are the source's own. Never returned as a result.
    """
    raw = bytearray(pattern.data)
    for part in range(10):
        base = part * 256
        for step in range(16):
            for row in (0xa0, 0xb0, 0x110):
                raw[base + row + step] = 0
        for offset in PREDICTABILITY_OFFSETS + ((0x3b,) if bars else ()):
            raw[base + offset] = 0
    return Pattern(pattern.slot, bytes(raw))


def _inspect(pattern, kind):
    """(every problem that keeps the memory from LMX6, S1 spacings included; its exact LMX6 conversion or None).

    Problems are grouped by step of the chain. The conversion is the chain's own
    result on the memory itself, returned only when there is no problem at all.
    """
    if kind == 'lmx6':
        return [_issue(pattern, item['kind'], item['message'],
                       **{key: value for key, value in item.items() if key not in ('kind', 'message')})
                for item in lmx6_issues(pattern)], None
    if kind == 'korg':
        issues = _native_issues(pattern)                 # the whole list; convert_native stops at the first
        if issues:
            return issues, None
        try:
            source = convert_native(pattern)
        except ValueError as exc:
            return [_issue(pattern, 'invalid_source', str(exc))], None
        converted, issues = convert_pattern(source, TARGET)
    elif kind != 'lmx2':
        converted, issues = convert_pattern(pattern, TARGET)   # LMX3 and LMX5 list every problem at once
    else:
        issues = [_issue(pattern, item['kind'], item['message'], part=item['part'], step=item['step'])
                  for item in lmx2_issues(pattern)]
        probe = _lmx2_probe(pattern, bars=False) if issues else pattern
        middle, bars = convert_pattern(probe, LMX3_PROFILE)
        issues += bars
        if bars:
            middle = convert_pattern(_lmx2_probe(pattern, bars=True), LMX3_PROFILE)[0]
        converted, later = convert_pattern(middle, TARGET)
        issues += later
    return list(issues), (None if issues else Pattern(pattern.slot, validate_lmx6(converted).data))


def _spacing_choice(pattern, issue):
    return SpacingChoice(pattern.slot, issue['part'], LMX3_SPACING_NAMES[issue['spacing']], LMX6_SPACING_NAMES)


def _plan_one(pattern):
    """(MemoryPlan with the user's words for every issue, the exact LMX6 conversion when 'ready', else None)."""
    item, converted = _plan_raw(pattern)
    return MemoryPlan(item.slot, item.source, item.status, tuple(worded_issue(issue) for issue in item.issues),
                      item.choices), converted


def _plan_raw(pattern):
    kind = source_kind(pattern)
    if kind == 'empty':
        return MemoryPlan(pattern.slot, kind, 'empty', (), ()), None
    if kind == 'unsupported':
        issue = _issue(pattern, 'unsupported_source', 'this pattern format cannot be converted; the memory is kept as it is')
        return MemoryPlan(pattern.slot, kind, 'refused', (issue,), ()), None
    issues, converted = _inspect(pattern, kind)
    if kind == 'lmx6':
        return MemoryPlan(pattern.slot, kind, 'refused' if issues else 'already_latest', tuple(issues), ()), None
    if issues and all(item['kind'] == SPACING_ISSUE for item in issues) and kind in ('lmx2', 'lmx3'):
        choices = tuple(_spacing_choice(pattern, item) for item in issues)
        return MemoryPlan(pattern.slot, kind, 'needs_choice', tuple(issues), choices), None
    return MemoryPlan(pattern.slot, kind, 'refused' if issues else 'ready', tuple(issues), ()), converted


def plan(patterns):
    """Pure: inspects, never modifies. One MemoryPlan per input pattern, same order."""
    return [_plan_one(pattern)[0] for pattern in _unique(patterns)]


def _convert_with_choices(pattern, kind, picks):
    """LMX2/LMX3 → LMX6 with the chosen spacing (A and B) for each listed part, every other byte as the chain makes it."""
    lmx3 = pattern
    if kind == 'lmx2':
        lmx3, issues = convert_pattern(pattern, LMX3_PROFILE)
        if issues:
            raise ValueError(issues[0]['message'])
    probe = lmx3
    for part in picks:
        probe = set_echo_spacing(probe, part, 0)          # any spacing with an equivalent; replaced below
    result, issues = convert_pattern(probe, TARGET)
    if issues:
        raise ValueError(issues[0]['message'])
    for part, name in picks.items():
        index = LMX6_SPACING_NAMES.index(name)
        result = set_echo_spacing(result, part, index, spacing_b=index)
    return Pattern(pattern.slot, validate_lmx6(result).data)


def _checked_choices(plans, choices):
    if choices is None:
        return {}
    if not isinstance(choices, dict):
        raise ValueError('Spacing choices must map (slot, part) to an LMX6 spacing name')
    offered = {(choice.slot, choice.part): choice for item in plans for choice in item.choices}
    checked = {}
    for key, name in choices.items():
        if key not in offered:
            raise ValueError(f'No spacing choice is asked for {key!r}; choices are asked only for the listed parts')
        if name not in offered[key].options:
            raise ValueError(f'{name!r} is not one of the offered spacings {", ".join(offered[key].options)}')
        checked[key] = name
    return checked


def convert(patterns, choices=None):
    """Exact conversion to TARGET.

    A memory that needs a choice is converted only when every one of its
    SpacingChoice entries has an explicit option in ``choices`` ({(slot, part):
    spacing name}); otherwise it stays byte-identical, 'skipped_needs_choice'.
    A choice for a part that plan() does not list, or a name that is not offered,
    is a ValueError and nothing is converted. Inputs are never mutated.
    """
    patterns = _unique(patterns)
    inspected = [_plan_one(pattern) for pattern in patterns]
    plans = [item for item, _ in inspected]
    picks = _checked_choices(plans, choices)
    out, results = [], []
    for pattern, (item, ready) in zip(patterns, inspected):
        status, issues, converted = item.status, item.issues, pattern
        if status == 'ready':
            converted, status, issues = ready, 'converted', ()
        elif status == 'needs_choice':
            missing = [choice.part for choice in item.choices if (item.slot, choice.part) not in picks]
            if missing:
                status = 'skipped_needs_choice'
                issues = tuple(issue for issue in item.issues if issue['part'] in missing)
            else:
                mine = {choice.part: picks[item.slot, choice.part] for choice in item.choices}
                converted, status, issues = _convert_with_choices(pattern, item.source, mine), 'converted', ()
        elif status in ('already_latest', 'empty'):
            status = 'unchanged'
        out.append(converted)
        results.append(MemoryResult(item.slot, item.source, status, tuple(issues)))
    return BankResult(out, results)


def factory_set_number(factory_set):
    """The factory set as 1 or 2; anything else (a missing choice included) is a ValueError."""
    if type(factory_set) is not int or factory_set not in FACTORY_SETS:
        raise ValueError('Choose set 1 or set 2 of the Korg factory patterns.')
    return factory_set


def factory_bank(korg_updater, *, factory_set=1):
    """One set of Korg factory patterns as an LMX6 bank (memories 1–10), rebuilt from the user's own Korg 1.42 updater.

    ``korg_updater`` is the path of the downloaded .zip or of the .wav it contains,
    or the bytes of either. ``factory_set`` is 1 or 2 (FACTORY_SETS of the
    firmware build module; 1 when not given, as before set 2 existed). The
    updater must be the one Studio builds DataBeat OS from (pinned SHA-256 of
    the updater and of its decoded image); the ten patterns of the set are read
    from its window of the image and each is converted with the Korg chain. If
    any of them cannot be converted exactly, FactoryBankError lists every problem
    of every pattern and no bank is returned. Ships no Korg bytes.
    """
    factory_set = factory_set_number(factory_set)
    patch = load_patch()
    if isinstance(korg_updater, (bytes, bytearray, memoryview)):
        wav = updater_wav(bytes(korg_updater), patch)
    elif isinstance(korg_updater, (str, os.PathLike)):
        wav = read_updater(korg_updater, patch)
    else:
        raise ValueError('Give the Korg updater as a path or as bytes')
    image = korg_image(wav, patch)
    start, size = FACTORY_SETS[factory_set], FACTORY_PATTERN_SIZE
    sources = [Pattern(slot, image[start + slot * size:start + (slot + 1) * size])
               for slot in range(FACTORY_PATTERN_COUNT)]
    issues, bank = [], []
    for pattern in sources:
        kind = source_kind(pattern)
        if kind != 'korg':
            issues.append(worded_issue(_issue(pattern, 'not_a_factory_pattern', '', source=kind)))
            continue
        item, converted = _plan_one(pattern)
        issues += item.issues
        bank.append(converted)
    if issues:
        raise FactoryBankError(f'The Korg factory patterns, set {factory_set}, could not all be rebuilt exactly: '
                               + '; '.join(issue['message'] for issue in issues), issues)
    return bank

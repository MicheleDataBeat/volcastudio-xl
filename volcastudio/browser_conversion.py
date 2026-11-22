"""Browser input and records for the shared bank conversion (``volcastudio.bank_conversion``).

The Browser App holds no format logic: ``plan()``, ``convert()`` and ``factory_bank()``
decide every source, status, problem and spacing option. This module only describes
their results for the page, validates the spacing choices the user made (each must be
one that ``plan()`` offered; nothing is ever chosen for the user), reads the Korg
factory set the user chose (set 1 or set 2; there is no default) and checks that a
converted bank keeps the shape the contract promises before anything is written.
"""
import hashlib
from collections import Counter
from collections.abc import Mapping

from . import bank_conversion

TARGET_LABEL = 'DataBeat OS 1.1 pattern format'
# The Desktop App's words for each status, from the shared backend: the review reads the same in both apps.
STATUS_LABELS = bank_conversion.PLAN_WORDS
RESULT_LABELS = {'converted': 'Converted',
                 'unchanged': 'Kept as it is',
                 'skipped_needs_choice': 'Not converted: a spacing was not chosen',
                 'refused': 'Not converted: it cannot be converted exactly'}


def memory_label(slot):
    return 'Current snapshot' if slot is None else f'Memory {slot + 1}'


def fingerprint(patterns):
    """Identifies the exact bank a review was made for."""
    digest = hashlib.sha256()
    for pattern in patterns:
        digest.update(f'{pattern.slot}:{pattern.sha256};'.encode())
    return digest.hexdigest()


def _issues(items):
    return [dict(item) for item in items]


def _source_label(source):
    return bank_conversion.SOURCE_LABELS.get(source, source)


def describe_plan(patterns):
    """One row per memory, in bank order, exactly as ``plan()`` reports it."""
    plans = list(bank_conversion.plan(patterns))
    if [item.slot for item in plans] != [pattern.slot for pattern in patterns]:
        raise RuntimeError('The conversion review does not match the bank. Nothing was changed.')
    rows = []
    for pattern, item in zip(patterns, plans):
        rows.append({'slot': item.slot, 'memory': memory_label(item.slot), 'sha256': pattern.sha256,
                     'source': item.source, 'source_label': _source_label(item.source),
                     'status': item.status, 'status_label': STATUS_LABELS.get(item.status, item.status),
                     'issues': _issues(item.issues),
                     # No default and no preselection: the page shows an empty choice.
                     'choices': [{'slot': choice.slot, 'part': choice.part, 'current': choice.current,
                                  'options': list(choice.options)} for choice in item.choices]})
    # status_words: the page relabels a row as the user chooses spacings (bank_conversion.plan_status) and writes the
    # count line as bank_conversion.count_line does; summary is that line before any choice.
    return {'target': bank_conversion.TARGET, 'target_label': TARGET_LABEL, 'fingerprint': fingerprint(patterns),
            'memories': rows, 'counts': dict(Counter(item.status for item in plans)),
            'status_words': dict(bank_conversion.PLAN_WORDS), 'summary': bank_conversion.count_line(plans)}


def parse_choices(value, plans):
    """``{(slot, part): spacing}`` from the page; only spacings that ``plan()`` offered."""
    if value is None:
        value = []
    if not isinstance(value, list):
        raise ValueError('Invalid spacing choices.')
    offered = {(choice.slot, choice.part): tuple(choice.options) for item in plans for choice in item.choices}
    chosen = {}
    for item in value:
        if not isinstance(item, Mapping) or set(item) - {'slot', 'part', 'spacing'}:
            raise ValueError('Invalid spacing choice.')
        slot, part, spacing = item.get('slot'), item.get('part'), item.get('spacing')
        if (slot is not None and type(slot) is not int) or type(part) is not int or not isinstance(spacing, str):
            raise ValueError('Invalid spacing choice.')
        key = (slot, part)
        if key not in offered:
            raise ValueError(f'{memory_label(slot) if slot is None or 0 <= slot < 10 else "This memory"}, '
                             f'part {part}: there is no spacing to choose.')
        if spacing not in offered[key]:
            raise ValueError(f'{memory_label(slot)}, part {part}: choose one of the offered spacings.')
        if key in chosen:
            raise ValueError(f'{memory_label(slot)}, part {part}: the spacing was chosen twice.')
        chosen[key] = spacing
    return chosen


def checked_result(patterns, result):
    """Refuse a result that breaks the contract: same slots and order, and every memory
    that was not converted byte-identical to the input."""
    output, results = list(result.patterns), list(result.results)
    if ([p.slot for p in output] != [p.slot for p in patterns]
            or [r.slot for r in results] != [p.slot for p in patterns]):
        raise RuntimeError('The converted bank does not match the original memories. Nothing was saved.')
    for before, after, item in zip(patterns, output, results):
        if item.status != 'converted' and after.data != before.data:
            raise RuntimeError(f'{memory_label(item.slot)} changed although it was not converted. Nothing was saved.')
    return output, results


def convert(patterns, request):
    """Validate the page's request, then let ``convert()`` do every change."""
    if not isinstance(request, Mapping):
        raise ValueError('Invalid conversion request.')
    if request.get('fingerprint') != fingerprint(patterns):
        raise ValueError('The loaded bank changed since the review. Review the conversion again.')
    choices = parse_choices(request.get('choices'), bank_conversion.plan(patterns))
    output, results = checked_result(patterns, bank_conversion.convert(patterns, choices))
    rows = [{'slot': item.slot, 'memory': memory_label(item.slot), 'source': item.source,
             'source_label': _source_label(item.source), 'status': item.status,
             'status_label': RESULT_LABELS.get(item.status, item.status), 'issues': _issues(item.issues),
             'sha256_before': before.sha256, 'sha256_after': after.sha256}
            for before, after, item in zip(patterns, output, results)]
    counts = Counter(item.status for item in results)
    return output, {'results': rows, 'counts': dict(counts), 'converted': counts.get('converted', 0),
                    'choices': [{'slot': slot, 'part': part, 'spacing': spacing}
                                for (slot, part), spacing in chosen_order(choices)]}


def parse_factory_set(value):
    """The Korg factory set the user chose on the page: 1 or 2 (a number, or its digit in a query string).

    A missing or other value is refused: the page never chooses a set for the user.
    """
    if isinstance(value, str) and value.strip() in ('1', '2'):
        value = int(value.strip())
    return bank_conversion.factory_set_number(value)


def chosen_order(choices):
    return sorted(choices.items(), key=lambda entry: (entry[0][0] is None, entry[0][0] or 0, entry[0][1]))

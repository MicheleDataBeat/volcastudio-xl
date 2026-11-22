"""Convert a pattern bank to the DataBeat OS 1.1 pattern format, from a source checkout.

  python -m volcastudio.convert IN_BANK OUT_BANK [--choice SLOT:PART=SPACING ...] [--dry-run]

IN_BANK is a bank Studio opens (.vspatterns, .syx or a single pattern). OUT_BANK is
a new bank file; an existing file is never overwritten. SLOT is the memory 1–10
as listed, or ``current`` for the current snapshot; PART is 1–10; SPACING is one
of the DataBeat OS 1.1 Echo spacings offered for that part. A memory whose Echo
spacing has no DataBeat OS 1.1 equivalent is converted only with a choice for
every such part; without it, and for every refused memory, the memory is kept as
it is in OUT_BANK. When no memory converts, OUT_BANK is not written and the
command says so, as the apps do.

Exit status: 0 every memory converted or already in the format; 1 something
refused or waiting for a choice (listed); 2 usage error.
"""
import argparse
import sys
from pathlib import Path

from . import bank_conversion
from .patterns import load_bank, save_bank

USAGE_ERROR = 2


class _Parser(argparse.ArgumentParser):
    def error(self, message):
        self.print_usage(sys.stderr)
        print(f'{self.prog}: error: {message}', file=sys.stderr)
        raise SystemExit(USAGE_ERROR)


def _choice(text):
    """'SLOT:PART=SPACING' → ((slot 0-based or None, part), spacing)."""
    where, equals, spacing = text.partition('=')
    slot_text, colon, part_text = where.partition(':')
    if not equals or not colon or not spacing:
        raise argparse.ArgumentTypeError(f'{text!r}: write SLOT:PART=SPACING, for example 3:2=1/4')
    if slot_text.strip().lower() == 'current':
        slot = None
    elif slot_text.strip().isdigit() and 1 <= int(slot_text) <= 10:
        slot = int(slot_text) - 1
    else:
        raise argparse.ArgumentTypeError(f'{text!r}: SLOT is a memory 1–10 or "current"')
    if not part_text.strip().isdigit() or not 1 <= int(part_text) <= 10:
        raise argparse.ArgumentTypeError(f'{text!r}: PART is 1–10')
    return (slot, int(part_text)), spacing.strip()


def _where(slot):
    return 'Current snapshot' if slot is None else f'Memory {slot + 1}'


def _slot_word(slot):
    return 'current' if slot is None else str(slot + 1)


def _report(plans, result, out):
    words = {'converted': 'converted', 'unchanged': 'kept (already in the format or empty)',
             'skipped_needs_choice': 'kept: waiting for a spacing choice', 'refused': 'kept: cannot be converted'}
    for item, memory in zip(plans, result.results):
        label = bank_conversion.SOURCE_LABELS[memory.source]
        print(f'{_where(memory.slot)} ({label}): {words[memory.status]}', file=out)
        for issue in memory.issues:
            print(f'  - {issue["message"]}', file=out)
        if memory.status == 'skipped_needs_choice':
            waiting = {issue['part'] for issue in memory.issues}
            for choice in item.choices:
                if choice.part in waiting:
                    print(f'  choose with --choice {_slot_word(choice.slot)}:{choice.part}=SPACING, SPACING one of: '
                          f'{" ".join(choice.options)} (now {choice.current})', file=out)


def main(argv=None):
    parser = _Parser(prog='python -m volcastudio.convert',
                     description='Convert a pattern bank to the DataBeat OS 1.1 pattern format (a new file).')
    parser.add_argument('in_bank', metavar='IN_BANK', type=Path)
    parser.add_argument('out_bank', metavar='OUT_BANK', type=Path)
    parser.add_argument('--choice', action='append', default=[], type=_choice, metavar='SLOT:PART=SPACING',
                        help='Echo spacing for a part whose spacing has no DataBeat OS 1.1 equivalent')
    parser.add_argument('--dry-run', action='store_true', help='show what would happen; write nothing')
    args = parser.parse_args(argv)
    choices = {}
    for key, spacing in args.choice:
        if key in choices:
            parser.error(f'{_where(key[0])}, part {key[1]} has more than one --choice')
        choices[key] = spacing
    out_bank = args.out_bank.expanduser()
    if out_bank.exists() or out_bank.is_symlink():
        parser.error(f'{out_bank} already exists; choose a new file name (it is never overwritten)')
    try:
        patterns = load_bank(args.in_bank)
    except (OSError, ValueError, UnicodeDecodeError) as exc:
        parser.error(f'cannot open {args.in_bank}: {exc}')
    try:
        plans = bank_conversion.plan(patterns)
        result = bank_conversion.convert(patterns, choices)
    except ValueError as exc:
        parser.error(str(exc))
    _report(plans, result, sys.stdout)
    if args.dry_run:
        print('Dry run: nothing written.')
    elif not any(memory.status == 'converted' for memory in result.results):
        print(f'No memory was converted, so {out_bank} was not written.')
    else:
        try:
            save_bank(out_bank, result.patterns)
        except FileExistsError:
            parser.error(f'{out_bank} already exists; choose a new file name (it is never overwritten)')
        except OSError as exc:
            parser.error(f'cannot write {out_bank}: {exc}')
        print(f'Saved {out_bank}')
    done = all(memory.status in ('converted', 'unchanged') for memory in result.results)
    return 0 if done else 1


if __name__ == '__main__':
    sys.exit(main())

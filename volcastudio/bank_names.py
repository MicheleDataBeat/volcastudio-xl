"""Names of new pattern banks, shared by the Desktop App and the Browser App.

Both apps propose the same name for a converted bank and for the rebuilt Korg
factory patterns: the first one no bank uses yet, so the proposal is never an
existing file (banks are never overwritten).
"""
import re


def suggested_name(label, exists):
    """A new, unused bank name derived from the loaded bank's name."""
    stem = re.sub(r'\.vspatterns$|\.syx$|\.json$|\.bin$', '', str(label or 'bank').split(' (')[0])
    stem = re.sub(r'[^a-z0-9._-]+', '-', stem.lower()).strip('-._')[:40] or 'bank'
    base = f'{stem}-databeat-os-1.1'
    name, counter = base, 2
    while exists(name):
        name, counter = f'{base}-{counter}', counter + 1
    return name

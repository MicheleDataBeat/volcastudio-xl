"""One rule for the names of new banks in both apps (finishing lane, item 2): volcastudio.bank_names.

The rule is the one both apps follow since the integration (INTEGRAZIONE step 4): the loaded bank's name without
its extension, in lower case, other characters as '-', at most 40 characters, then '-databeat-os-1.1'; when a bank
already has that name, the first free one with -2, -3, …
"""
import ast
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def imported_from(path, name):
    """The modules (relative dots included) from which a file imports ``name``."""
    found = set()
    for node in ast.walk(ast.parse(path.read_text(encoding='utf-8'))):
        if isinstance(node, ast.ImportFrom) and any(alias.name == name for alias in node.names):
            found.add('.' * node.level + (node.module or ''))
    return found


class BankNamesTests(unittest.TestCase):
    def test_one_neutral_module_gives_both_apps_their_bank_names(self):
        defined = [path.relative_to(ROOT).as_posix() for path in sorted((ROOT / 'volcastudio').rglob('*.py'))
                   if re.search(r'^def suggested_name\(', path.read_text(encoding='utf-8'), re.M)]
        self.assertEqual(defined, ['volcastudio/bank_names.py'])
        self.assertEqual(imported_from(ROOT / 'volcastudio/desktop_conversion.py', 'suggested_name'), {'.bank_names'})
        import volcastudio.wmc.workspace as browser_workspace
        self.assertEqual(imported_from(Path(browser_workspace.__file__), 'suggested_name'), {'..bank_names'})
        from volcastudio.bank_names import suggested_name
        taken = set()
        self.assertEqual(suggested_name('Tuesday Patterns.vspatterns', taken.__contains__),
                         'tuesday-patterns-databeat-os-1.1')
        self.assertEqual(suggested_name('backup.syx (Volca)', taken.__contains__), 'backup-databeat-os-1.1')
        self.assertEqual(suggested_name(None, taken.__contains__), 'bank-databeat-os-1.1')
        self.assertEqual(suggested_name('***', taken.__contains__), 'bank-databeat-os-1.1')
        self.assertEqual(suggested_name('x' * 60, taken.__contains__), 'x' * 40 + '-databeat-os-1.1')
        taken.update({'korg-factory-patterns-databeat-os-1.1', 'korg-factory-patterns-databeat-os-1.1-2'})
        self.assertEqual(suggested_name('korg-factory-patterns', taken.__contains__),
                         'korg-factory-patterns-databeat-os-1.1-3')


if __name__ == '__main__':
    unittest.main()

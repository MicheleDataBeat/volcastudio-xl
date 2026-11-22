"""Browser App review: each row's status and the count line follow the user's spacing choices, as in the Desktop App.

Regia's second addendum to the round-2 integration (22 Nov 2026), from lane C1's open point 7: in the Desktop App a
memory waiting for a spacing choice reads "Ready to convert" once every listed part has a spacing, waits again when
a choice is cleared, and the line under the review counts it that way ("N memories will be converted. Waiting for a
choice: …"). The Browser App's review did not change when a spacing was picked. Both apps now read the same words,
from the shared backend: ``bank_conversion.PLAN_WORDS``, ``plan_status`` and ``count_line``.

Expected values: the Desktop App's words as lane C1's Desktop tests pin them (literal lines below) and, for every
combination of choices, the shared Python functions the Desktop App calls. The page's own code (wmc.js) runs in Qt's
JavaScript engine against a recording page; the real page in Chromium is tests/test_conversion_review_chromium.py.
"""
import importlib.util
import itertools
import json
import os
import re
import unittest
from pathlib import Path

from tests.test_browser_conversion import mixed_bank as browser_bank
from volcastudio import bank_conversion

WEB = Path(__file__).resolve().parents[1] / 'volcastudio/wmc/web'
QT_AVAILABLE = importlib.util.find_spec('PySide6') is not None
# The Desktop App's words (lane C1's Desktop tests and report).
WAITING, READY = 'Waiting for your spacing choice', 'Ready to convert'


def count(ready, waiting, refused, kept):
    return (f'{ready} {"memory" if ready == 1 else "memories"} will be converted. Waiting for a choice: {waiting}. '
            f'Refused: {refused}. Already in the format or empty: {kept}.')


def every_choice_state(plans):
    """Every combination of the listed parts left empty or given a spacing (the first, then the last option)."""
    choices = [choice for item in plans for choice in item.choices]
    for picks in itertools.product(*[(None, c.options[0], c.options[-1]) for c in choices]):
        yield {(c.slot, c.part): pick for c, pick in zip(choices, picks) if pick is not None}


class ReviewWordsTests(unittest.TestCase):
    def test_the_review_carries_the_desktop_apps_words_and_count_line(self):
        from volcastudio.browser_conversion import describe_plan
        bank = browser_bank()
        review = describe_plan(bank)
        self.assertIn('status_words', review, 'the review carries no status words for the page')
        self.assertEqual(review['status_words'], {
            'ready': READY, 'already_latest': 'Already in the DataBeat OS 1.1 pattern format',
            'needs_choice': WAITING, 'refused': 'Refused', 'empty': 'Empty memory'})
        from volcastudio.outie_model import PLAN_WORDS as DESKTOP_WORDS
        self.assertEqual(review['status_words'], DESKTOP_WORDS)   # the Desktop App's own table
        self.assertEqual([row['status_label'] for row in review['memories']],
                         [READY, READY, WAITING, 'Already in the DataBeat OS 1.1 pattern format', 'Empty memory',
                          'Refused', READY])
        # The bank: Korg, DataBeat OS 1.0, a 1.0 memory with two parts waiting (1/4. and one bar), 1.1, empty,
        # LMX4 (refused), earlier XL firmware as the current snapshot.
        self.assertEqual(review['summary'], count(3, 1, 1, 2))

    def test_the_count_line_is_the_desktop_apps(self):
        from tests.test_desktop_conversion import mixed_bank as desktop_bank
        plans = bank_conversion.plan(desktop_bank()[0])
        self.assertTrue(hasattr(bank_conversion, 'count_line'), 'the count line is not in the shared backend')
        # The Desktop App's lines for this bank (lane C1's test_the_row_details_and_summary_follow_each_spacing_choice).
        self.assertEqual(bank_conversion.count_line(plans), count(5, 2, 2, 2))
        self.assertEqual(bank_conversion.count_line(plans, {(2, 3): '1/8'}), count(6, 1, 2, 2))


@unittest.skipUnless(QT_AVAILABLE, "Qt's JavaScript engine (PySide6) is required")
class ReviewPageTests(unittest.TestCase):
    """wmc.js's review code, run in Qt's JavaScript engine."""

    @classmethod
    def setUpClass(cls):
        os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
        from PySide6.QtWidgets import QApplication
        cls.app = QApplication.instance() or QApplication([])

    def page_code(self):
        script = (WEB / 'wmc.js').read_text(encoding='utf-8')
        start = script.find('  function spacingSelect(choice) {')
        end = script.find('  function showReview(review) {')
        self.assertTrue(0 < start < end, 'wmc.js has no review code')
        code = script[start:end]
        self.assertIn('function reviewStatus(', code, 'wmc.js has no review status that follows the choices')
        self.assertIn('function followChoices(', code, 'wmc.js does not follow the choices in the review')
        memory_name = re.findall(r'^  const memoryName = .*;$', script, re.M)
        self.assertEqual(len(memory_name), 1)
        return memory_name[0] + '\n' + code

    def evaluate(self, program):
        from PySide6.QtQml import QJSEngine
        engine = QJSEngine()
        result = engine.evaluate(program)
        self.assertFalse(result.isError(), result.toString())
        return json.loads(result.toString())

    def test_the_page_counts_and_words_each_state_as_the_shared_backend_does(self):
        from tests.test_desktop_conversion import mixed_bank as desktop_bank
        from volcastudio.browser_conversion import describe_plan
        from tests.test_browser_conversion import with_spacing
        from volcastudio.patterns import LMX3_PROFILE, blank_pattern
        code = self.page_code()
        # The current snapshot waiting too: its selects are keyed 'current', as spacingSelect writes them.
        snapshot = [with_spacing(blank_pattern(LMX3_PROFILE, 0), 2, 7), with_spacing(blank_pattern(LMX3_PROFILE, None), 3, 5)]
        for name, bank in (('browser bank', browser_bank()), ('desktop bank', desktop_bank()[0]),
                           ('snapshot waiting', snapshot)):
            review = describe_plan(bank)
            plans = bank_conversion.plan(bank)
            states = list(every_choice_state(plans))
            keyed = [{f'{"current" if slot is None else slot}:{part}': spacing for (slot, part), spacing in state.items()}
                     for state in states]
            shown = self.evaluate('(function () {\n' + code + '\nconst review = %s;\nreturn JSON.stringify(%s.map((chosen) => ({'
                                  'statuses: review.memories.map((m) => review.status_words[reviewStatus(m, chosen)]), '
                                  'line: reviewCountLine(review, chosen)})));\n})()' % (json.dumps(review), json.dumps(keyed)))
            self.assertEqual(len(shown), len(states))
            with self.subTest(bank=name, states=len(states)):
                for state, page in zip(states, shown):
                    self.assertEqual(page, {
                        'statuses': [bank_conversion.PLAN_WORDS[bank_conversion.plan_status(item, state)] for item in plans],
                        'line': bank_conversion.count_line(plans, state)}, state)

    def test_the_rows_summary_and_convert_follow_each_choice_and_its_clearing(self):
        from volcastudio.browser_conversion import describe_plan
        review = describe_plan(browser_bank())
        program = '''(function () {
  %s
  const conversion = { review: %s };
  // A recording page: the selects come from spacingSelect itself, the rows hold a status cell.
  function h(tag, attrs, ...children) { return { tag: tag, attrs: attrs || {}, children: children, value: '',
    dataset: (attrs && attrs.dataset) || {} }; }
  const selects = [];
  for (const m of conversion.review.memories) for (const c of m.choices) selects.push(spacingSelect(c).children[1]);
  const cells = conversion.review.memories.map((m) => ({ textContent: m.status_label }));
  const rows = conversion.review.memories.map((m, i) => ({ dataset: { status: m.status }, querySelector: (s) => s === '.status' ? cells[i] : null }));
  const summary = { textContent: '' }, run = { disabled: false };
  const $ = (s) => ({ '#convert-summary': summary, '#convert-run': run })[s];
  const $$ = (s) => ({ '#convert-table select': selects, '#convert-table tbody tr': rows })[s] || [];
  const steps = [[], [[0, '1/8']], [[1, '1/2']], [[0, '']], [[0, '1/16'], [1, '']]];
  const seen = [];
  for (const step of steps) {
    for (const [index, value] of step) selects[index].value = value;
    followChoices();
    seen.push({ memory3: cells[2].textContent, status3: rows[2].dataset.status, summary: summary.textContent,
                convert: !run.disabled, others: cells.filter((c, i) => i !== 2).map((c) => c.textContent) });
  }
  return JSON.stringify({ seen: seen, keys: selects.map((s) => [s.dataset.slot, s.dataset.part]) });
})()''' % (self.page_code(), json.dumps(review))
        result = self.evaluate(program)
        self.assertEqual(result['keys'], [['2', '3'], ['2', '7']])
        others = [READY, READY, 'Already in the DataBeat OS 1.1 pattern format', 'Empty memory', 'Refused', READY]
        self.assertEqual(result['seen'], [
            # No choice: Memory 3 waits for its two parts.
            {'memory3': WAITING, 'status3': 'needs_choice', 'summary': count(3, 1, 1, 2), 'convert': True, 'others': others},
            # One of its two parts chosen: it still waits.
            {'memory3': WAITING, 'status3': 'needs_choice', 'summary': count(3, 1, 1, 2), 'convert': True, 'others': others},
            # Both chosen: ready.
            {'memory3': READY, 'status3': 'ready', 'summary': count(4, 0, 1, 2), 'convert': True, 'others': others},
            # One cleared: waiting again.
            {'memory3': WAITING, 'status3': 'needs_choice', 'summary': count(3, 1, 1, 2), 'convert': True, 'others': others},
            # The first part chosen again, the second cleared: still waiting.
            {'memory3': WAITING, 'status3': 'needs_choice', 'summary': count(3, 1, 1, 2), 'convert': True, 'others': others},
        ])

    def test_convert_is_enabled_only_when_a_memory_will_be_converted(self):
        from volcastudio.browser_conversion import describe_plan
        from volcastudio.patterns import LMX3_PROFILE, blank_pattern
        from tests.test_browser_conversion import with_spacing
        # Only a memory waiting for one spacing: nothing converts until it is chosen (the Desktop App's rule).
        review = describe_plan([with_spacing(blank_pattern(LMX3_PROFILE, 0), 3, 5)])
        program = '''(function () {
  %s
  const conversion = { review: %s };
  function h(tag, attrs, ...children) { return { tag: tag, attrs: attrs || {}, children: children, value: '',
    dataset: (attrs && attrs.dataset) || {} }; }
  const select = spacingSelect(conversion.review.memories[0].choices[0]).children[1];
  const cell = { textContent: '' }, summary = { textContent: '' }, run = { disabled: false };
  const $ = (s) => ({ '#convert-summary': summary, '#convert-run': run })[s];
  const $$ = (s) => ({ '#convert-table select': [select], '#convert-table tbody tr': [{ dataset: {}, querySelector: () => cell }] })[s] || [];
  const seen = [];
  for (const value of ['', '1/8', '']) { select.value = value; followChoices(); seen.push([cell.textContent, summary.textContent, !run.disabled]); }
  return JSON.stringify(seen);
})()''' % (self.page_code(), json.dumps(review))
        self.assertEqual(self.evaluate(program), [[WAITING, count(0, 1, 0, 0), False],
                                                  [READY, count(1, 0, 0, 0), True],
                                                  [WAITING, count(0, 1, 0, 0), False]])

    def test_the_review_is_wired_to_follow_the_choices(self):
        script = (WEB / 'wmc.js').read_text(encoding='utf-8')
        show = script[script.find('  function showReview(review) {'):script.find('  function showConversionResult(result) {')]
        self.assertIn("h('td', { class: 'status' }, m.status_label)", show, 'the status cell cannot be found by followChoices')
        self.assertIn('followChoices();', show, 'the review does not start from the shared count line')
        self.assertIn("$('#convert-table').addEventListener('change', (event) => { if (event.target.matches('select')) "
                      "followChoices(); });", show, 'a choice does not update the review')


if __name__ == '__main__':
    unittest.main()

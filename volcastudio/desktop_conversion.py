"""Desktop App window: convert a pattern bank to the DataBeat OS 1.1 pattern format.

Every format decision comes from ``bank_conversion``: the window shows its plan,
collects the spacing choices the user makes (none is preselected), calls
``convert()`` and saves the result to a new file. The original bank is never
changed and an existing file is never replaced. The same window rebuilds one
set of Korg factory patterns (set 1 or set 2, chosen by the user: none is
preselected) from the user's own Korg updater as a new bank.
"""
from pathlib import Path

from PySide6 import QtCore, QtWidgets as W

from . import bank_conversion
from .bank_names import suggested_name
from .firmware import korg_updater_path
from .outie_model import (PLAN_WORDS, conversion_summary, memory_name, plan_details, plan_report, plan_status,
                          save_new_bank)
from .config import pattern_library
from .patterns import load_bank

PLACEHOLDER = 'Choose a spacing…'
SET_PLACEHOLDER = 'Choose a set…'


class ConversionDialog(W.QDialog):
    HEADERS = ('Memory', 'Source', 'Status', 'Details')

    def __init__(self, config, patterns=None, path=None, parent=None, on_saved=None, on_help=None):
        super().__init__(parent)
        self.config = config
        self.on_saved = on_saved
        self.patterns = None
        self.path = None
        self.plans = []
        self.combos = {}
        self.job = None
        self.setWindowTitle('Convert to DataBeat OS 1.1')
        self.resize(980, 640)
        layout = W.QVBoxLayout(self)
        intro = W.QLabel('Studio converts a copy of the bank to the DataBeat OS 1.1 pattern format and saves it as '
                         'a new file. The original stays as it is. Memories already in that format, empty memories, '
                         'memories waiting for your choice and refused memories keep every byte.')
        intro.setWordWrap(True)
        layout.addWidget(intro)
        row = W.QHBoxLayout()
        self.open_button = W.QPushButton('Open bank or backup…')
        self.open_button.setAccessibleName('Open a pattern bank or a backup taken from the Volca')
        self.factory_set = W.QComboBox()
        for number in bank_conversion.FACTORY_SETS:
            self.factory_set.addItem(f'Set {number}', number)
        self.factory_set.setPlaceholderText(SET_PLACEHOLDER)
        self.factory_set.setCurrentIndex(-1)   # never preselect: the user chooses the set
        self.factory_set.setAccessibleName('Which set of Korg factory patterns to rebuild: set 1 or set 2')
        self.factory_set.setToolTip('The Korg 1.42 updater holds two sets of ten factory patterns.')
        self.factory_button = W.QPushButton('Rebuild Korg factory patterns…')
        self.factory_button.setAccessibleName('Rebuild the chosen set of Korg factory patterns from your Korg 1.42 updater')
        row.addWidget(self.open_button)
        row.addWidget(self.factory_set)
        row.addWidget(self.factory_button)
        if on_help is not None:
            help_button = W.QPushButton('Manual: converting patterns')
            help_button.clicked.connect(lambda: on_help())
            row.addWidget(help_button)
        row.addStretch(1)
        layout.addLayout(row)
        self.source = W.QLabel('No bank open. Open a bank or a backup taken from the Volca.')
        self.source.setWordWrap(True)
        layout.addWidget(self.source)
        self.table = W.QTableWidget(0, len(self.HEADERS))
        self.table.setHorizontalHeaderLabels(self.HEADERS)
        self.table.setAccessibleName('Memories, their source format and conversion status')
        self.table.setEditTriggers(W.QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.setWordWrap(True)
        self.table.verticalHeader().setVisible(False)
        self.table.horizontalHeader().setStretchLastSection(True)
        layout.addWidget(self.table, 3)
        self.choices_box = W.QGroupBox('Spacing choices')
        self.choices_form = W.QFormLayout(self.choices_box)
        layout.addWidget(self.choices_box)
        self.state = W.QLabel()
        self.state.setWordWrap(True)
        self.state.setAccessibleName('What Convert will do')
        layout.addWidget(self.state)
        self.summary = W.QPlainTextEdit()
        self.summary.setReadOnly(True)
        self.summary.setAccessibleName('Conversion summary')
        layout.addWidget(self.summary, 2)
        self.buttons = W.QDialogButtonBox(W.QDialogButtonBox.StandardButton.Close)
        self.convert_button = self.buttons.addButton('Convert and save as a new bank…',
                                                     W.QDialogButtonBox.ButtonRole.ActionRole)
        self.convert_button.setAutoDefault(False)
        self.buttons.rejected.connect(self.reject)
        layout.addWidget(self.buttons)
        self.open_button.clicked.connect(lambda: self.guarded(self.open_bank))
        self.factory_button.clicked.connect(lambda: self.guarded(self.rebuild_factory))
        self.factory_set.currentIndexChanged.connect(self.update_factory)
        self.convert_button.clicked.connect(lambda: self.guarded(self.convert))
        self.load(patterns, path)
        self.update_factory()

    # File choices are methods so that tests and other front ends can supply them.
    def ask_bank(self):
        return W.QFileDialog.getOpenFileName(self, 'Open a pattern bank or backup', str(pattern_library(self.config)),
                                             'Pattern banks (*.vspatterns *.syx *.json);;All files (*)')[0]

    def ask_updater(self):
        return W.QFileDialog.getOpenFileName(self, 'Choose your Korg volca sample 1.42 updater', str(Path.home()),
                                             'Korg updater (*.zip *.wav)')[0]

    def ask_destination(self, title, name):
        return W.QFileDialog.getSaveFileName(self, title, str(pattern_library(self.config) / name),
                                             'Pattern banks (*.vspatterns)')[0]

    def free_name(self, stem):
        """The new bank's suggested file name: the Browser App's rule, so both apps offer the same name."""
        exists = lambda name: (self.config.patterns / f'{name}.vspatterns').exists() or \
            (self.config.patterns / f'{name}.vspatterns').is_symlink()
        return suggested_name(stem, exists) + '.vspatterns'

    def guarded(self, callback):
        try:
            callback()
        except Exception as exc:
            self.summary.setPlainText(f'Not completed: {exc}')

    def load(self, patterns, path=None):
        """Show a bank and the plan for it. Nothing is converted or written."""
        self.patterns = list(patterns) if patterns is not None else None
        self.path = Path(path) if path is not None else None
        self.plans = bank_conversion.plan(self.patterns) if self.patterns else []
        self.combos = {}
        self.show_rows()
        self.build_choices()
        if self.patterns is None:
            self.source.setText('No bank open. Open a bank or a backup taken from the Volca.')
        else:
            self.source.setText(f'Bank: {self.path}' if self.path else 'Bank: the bank open in Patterns (not saved)')
        self.summary.setPlainText(plan_report(self.plans) if self.plans else '')
        self.update_state()

    def show_rows(self):
        """One row per memory: its source, its status and details as the user's spacing choices make them."""
        chosen = self.choices()
        self.table.setRowCount(len(self.plans))
        for row, item in enumerate(self.plans):
            label = bank_conversion.SOURCE_LABELS.get(item.source, item.source)
            details = plan_details(item, chosen)
            status = plan_status(item, chosen)
            for column, text in enumerate((memory_name(item.slot), label, PLAN_WORDS.get(status, status), details)):
                cell = W.QTableWidgetItem(text)
                cell.setToolTip(details or text)
                self.table.setItem(row, column, cell)
        self.table.resizeColumnsToContents()
        self.table.resizeRowsToContents()

    def choice_changed(self, *_):
        """A spacing was chosen or cleared: the rows, the summary box and the count line follow at once."""
        self.show_rows()
        self.summary.setPlainText(plan_report(self.plans, self.choices()))
        self.update_state()

    def build_choices(self):
        while self.choices_form.rowCount():
            self.choices_form.removeRow(0)
        self.combos = {}
        for item in self.plans:
            if item.status != 'needs_choice':
                continue
            for choice in item.choices:
                combo = W.QComboBox()
                for option in choice.options:
                    combo.addItem(option, option)
                combo.setPlaceholderText(PLACEHOLDER)
                combo.setCurrentIndex(-1)   # never preselect: the user chooses every replacement
                name = memory_name(choice.slot)
                combo.setAccessibleName(f'Replacement Echo spacing for {name}, part {choice.part}')
                combo.currentIndexChanged.connect(self.choice_changed)
                self.choices_form.addRow(f'{name} · part {choice.part} · Echo spacing {choice.current} →', combo)
                self.combos[(choice.slot, choice.part)] = combo
        if not self.combos:
            self.choices_form.addRow(W.QLabel('No memory needs a spacing choice.'))

    def choices(self):
        """Only the choices the user made: a selector without a selection gives nothing."""
        return {key: combo.currentData() for key, combo in self.combos.items() if combo.currentIndex() >= 0}

    def update_state(self, *_):
        if not self.plans:
            self.state.setText('Open a bank to see what Studio can convert.')
            self.convert_button.setEnabled(False)
            return
        chosen = self.choices()
        # The words and the counting are the shared backend's: the Browser App's review shows the same line.
        ready = sum(plan_status(item, chosen) == 'ready' for item in self.plans)
        self.state.setText(bank_conversion.count_line(self.plans, chosen))
        self.convert_button.setEnabled(ready > 0 and self.job is None)

    def convert(self):
        if not self.patterns:
            raise ValueError('Open a bank first.')
        result = bank_conversion.convert(self.patterns, self.choices())
        if not any(item.status == 'converted' for item in result.results):
            self.summary.setPlainText('Nothing to convert, so no file was saved.\n'
                                      + conversion_summary(self.plans, result.results))
            return None
        stem = self.path.stem if self.path else 'patterns'
        destination = self.ask_destination('Save the converted bank as a new file', self.free_name(stem))
        if not destination:
            return None
        saved = save_new_bank(destination, result.patterns)   # never replaces a file, the original included
        self.summary.setPlainText(conversion_summary(self.plans, result.results, saved))
        if self.on_saved is not None:
            self.on_saved(saved)
        return saved

    def chosen_factory_set(self):
        """The set the user chose, 1 or 2; None while no set is chosen."""
        return self.factory_set.currentData() if self.factory_set.currentIndex() >= 0 else None

    def update_factory(self, *_):
        self.factory_button.setEnabled(self.chosen_factory_set() is not None and self.job is None)

    def rebuild_factory(self):
        if self.job is not None:
            raise ValueError('Wait for the current operation first.')
        factory_set = self.chosen_factory_set()
        if factory_set is None:
            raise ValueError('Choose set 1 or set 2 of the Korg factory patterns first.')
        label = bank_conversion.FACTORY_SET_LABELS[factory_set]
        # The updater added in 04 / Firmware, as the Browser App does; the file only when none was added.
        updater = korg_updater_path(self.config) or self.ask_updater()
        if not updater:
            return
        destination = self.ask_destination(f'Save the {label}, as a new bank',
                                           self.free_name(bank_conversion.FACTORY_SET_NAMES[factory_set]))
        if not destination:
            return
        destination = Path(destination).expanduser()
        if destination.exists() or destination.is_symlink():
            raise FileExistsError(f'{destination} already exists. Choose a new file name; existing banks are never replaced.')
        from .outie import Job
        self.summary.setPlainText(f'Reading the {label} from your updater… Nothing is sent to the Volca.')
        self.set_busy(True)
        job = Job(lambda job: bank_conversion.factory_bank(updater, factory_set=factory_set))
        self.job = job
        job.result.connect(lambda patterns: self.guarded(lambda: self.factory_done(patterns, destination, label)))
        job.failed.connect(lambda text: self.summary.setPlainText(f'Not completed: {text} No file was saved.'))
        job.finished.connect(self.job_finished)
        job.start()

    def factory_done(self, patterns, destination, label):
        saved = save_new_bank(destination, patterns)
        self.load(load_bank(saved), saved)
        self.summary.setPlainText(f'Rebuilt the {label} ({len(patterns)} patterns) in the DataBeat OS 1.1 pattern '
                                  f'format and saved them as a new bank: {saved}. Nothing was sent to the Volca.')
        if self.on_saved is not None:
            self.on_saved(saved)

    def set_busy(self, busy):
        for widget in (self.open_button, self.factory_set, self.table, self.choices_box):
            widget.setEnabled(not busy)
        self.factory_button.setEnabled(False)
        self.convert_button.setEnabled(False)

    def job_finished(self):
        job, self.job = self.job, None
        if job is not None:
            job.deleteLater()
        self.set_busy(False)
        self.update_state()
        self.update_factory()

    def open_bank(self):
        path = self.ask_bank()
        if path:
            self.load(load_bank(path), Path(path))

    def reject(self):
        if self.job is not None:
            self.summary.setPlainText('Wait until the Korg factory patterns are read.')
            return
        super().reject()

    def closeEvent(self, event):
        if self.job is not None:
            event.ignore()
            self.reject()
        else:
            super().closeEvent(event)

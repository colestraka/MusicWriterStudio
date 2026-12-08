
from PySide6.QtCore import Signal
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QFormLayout,
    QLineEdit,
    QComboBox,
    QSpinBox,
    QPushButton
)

from models.settings import CompositionSettings
from music.notes import NOTE_NAMES


class CompositionControls(QWidget):

    generate_requested = Signal()

    def __init__(self):
        super().__init__()

        self.create_layout()

    def create_layout(self):
        layout = QVBoxLayout(self)
        form = QFormLayout()

        # Composition title
        self.title_input = QLineEdit("Untitled")

        # Key
        self.tonic_input = QComboBox()
        self.tonic_input.addItems(NOTE_NAMES)

        # Mode
        self.mode_input = QComboBox()
        self.mode_input.addItems([
            "major",
            "minor"
        ])

        # Tempo
        self.tempo_input = QSpinBox()
        self.tempo_input.setRange(20, 300)
        self.tempo_input.setValue(120)
        self.tempo_input.setSuffix(" BPM")

        # Time signature
        self.time_signature_input = QComboBox()
        self.time_signature_input.addItems([
            "2/4",
            "3/4",
            "4/4",
            "5/4",
            "6/8",
            "7/8",
            "9/8",
            "12/8"
        ])

        self.time_signature_input.setCurrentText("4/4")

        # Composition length
        self.measures_input = QSpinBox()
        self.measures_input.setRange(3, 128)
        self.measures_input.setValue(8)

        # Cadence
        self.cadence_input = QComboBox()
        self.cadence_input.addItems([
            "authentic",
            "half",
            "plagal",
            "deceptive"
        ])

        # Add controls to the form
        form.addRow("Title:", self.title_input)
        form.addRow("Key:", self.tonic_input)
        form.addRow("Mode:", self.mode_input)
        form.addRow("Tempo:", self.tempo_input)
        form.addRow("Meter:", self.time_signature_input)
        form.addRow("Measures:", self.measures_input)
        form.addRow("Cadence:", self.cadence_input)

        layout.addLayout(form)

        # Generate button
        self.generate_button = QPushButton("Generate")

        self.generate_button.clicked.connect(
            self.request_generation
        )

        layout.addWidget(self.generate_button)
        layout.addStretch()

    def request_generation(self):
        self.generate_requested.emit()

    def get_title(self):
        return self.title_input.text().strip() or "Untitled"

    def get_settings(self):
        meter = self.time_signature_input.currentText()

        numerator, denominator = map(
            int,
            meter.split("/")
        )

        return CompositionSettings(
            tonic=self.tonic_input.currentText(),
            mode=self.mode_input.currentText(),
            tempo=self.tempo_input.value(),
            time_signature=(numerator, denominator),
            measures=self.measures_input.value(),
            cadence_type=self.cadence_input.currentText()
        )

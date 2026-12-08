from gui.piano_roll import PianoRoll
from models.track import Track
from music.notes import Note
from gui.staff_view import StaffView
from gui.controls import CompositionControls
from gui.track_panel import TrackPanel

from music.composition_generator import generate_composition
from PySide6.QtWidgets import QMessageBox

from gui.workspace_toolbar import (
    StaffToolbar,
    PianoRollToolbar
)

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QMainWindow,
    QWidget,
    QLabel,
    QVBoxLayout,
    QHBoxLayout,
    QSplitter,
    QGroupBox
)

from models.composition import Composition


class MusicWriterApp(QMainWindow):

    def __init__(self):
        super().__init__()

        self.composition = Composition()
        self.load_demo_composition()

        self.setWindowTitle("Music Writer Studio")
        self.resize(1400, 900)
        self.setMinimumSize(900, 600)

        self.create_menu_bar()
        self.create_main_layout()
        self.create_status_bar()


    def load_demo_composition(self):
        self.composition.title = "Demo Composition"
        self.composition.tonic = "A"
        self.composition.mode = "minor"

        melody = Track("Melody")
        harmony = Track("Harmony")

        melody.add_notes([
            Note(69, 0, 1),
            Note(72, 1, 1),
            Note(71, 2, 1),
            Note(69, 3, 1),

            Note(76, 4, 2),
            Note(72, 6, 2),

            Note(71, 8, 1),
            Note(74, 9, 1),
            Note(71, 10, 2),

            Note(69, 12, 4)
        ])

        harmony.add_notes([
            Note(57, 0, 4),
            Note(60, 0, 4),
            Note(64, 0, 4),

            Note(53, 4, 4),
            Note(57, 4, 4),
            Note(60, 4, 4),

            Note(52, 8, 4),
            Note(56, 8, 4),
            Note(59, 8, 4),

            Note(57, 12, 4),
            Note(60, 12, 4),
            Note(64, 12, 4)
        ])

        self.composition.add_track(melody)
        self.composition.add_track(harmony)


    def generate_composition(self):
        """
        Generate a new composition using the
        selected settings and refresh the workspace.
        """

        try:
            settings = self.controls.get_settings()
            title = self.controls.get_title()

            self.statusBar().showMessage(
                "Generating composition..."
            )

            new_composition = generate_composition(
                settings=settings,
                title=title
            )

        except Exception as error:

            QMessageBox.critical(
                self,
                "Generation Error",
                str(error)
            )

            self.statusBar().showMessage(
                "Generation failed."
            )

            return

        # Replace the current composition.
        self.composition = new_composition

        # Refresh both musical views.
        self.staff_view.set_composition(
            self.composition
        )

        self.piano_roll.set_composition(
            self.composition
        )

        self.track_panel.set_composition(
            self.composition
        )

        self.piano_roll.fit_composition()

        # Update the status bar.
        self.statusBar().showMessage(
            f"Generated: {self.composition.title} | "
            f"{self.composition.track_count} tracks | "
            f"{self.composition.note_count} notes | "
            f"{self.composition.measure_count} measures"
        )



    def create_menu_bar(self):
        menu_bar = self.menuBar()

        menu_bar.addMenu("File")
        menu_bar.addMenu("Edit")
        menu_bar.addMenu("View")
        menu_bar.addMenu("Generate")
        menu_bar.addMenu("Help")

    def create_main_layout(self):
        central_widget = QWidget()
        main_layout = QHBoxLayout(central_widget)

        main_splitter = QSplitter(
            Qt.Orientation.Horizontal
        )

        # Left sidebar
        sidebar = QWidget()
        sidebar_layout = QVBoxLayout(sidebar)

        self.controls_panel = QGroupBox(
            "Composition Settings"
        )

        controls_layout = QVBoxLayout(
            self.controls_panel
        )

        self.controls = CompositionControls()

        controls_layout.addWidget(self.controls)

        self.controls.generate_requested.connect(
            self.generate_composition
        )

        self.tracks_panel = QGroupBox("Tracks")

        tracks_layout = QVBoxLayout(self.tracks_panel)

        self.track_panel = TrackPanel(self.composition)

        tracks_layout.addWidget(self.track_panel)

        sidebar_layout.addWidget(self.controls_panel, 0)
        sidebar_layout.addWidget(self.tracks_panel, 1)

        # Main musical workspace
        workspace = QSplitter(
            Qt.Orientation.Vertical
        )

        self.staff_panel = QGroupBox("Staff Notation")
        staff_layout = QVBoxLayout(self.staff_panel)

        self.staff_view = StaffView(self.composition)

        self.staff_toolbar = StaffToolbar(
            self.staff_view
        )

        staff_layout.addWidget(self.staff_toolbar)
        staff_layout.addWidget(self.staff_view, 1)

        self.piano_roll_panel = QGroupBox("Piano Roll")
        piano_roll_layout = QVBoxLayout(self.piano_roll_panel)

        self.piano_roll = PianoRoll(self.composition)

        self.piano_roll_toolbar = PianoRollToolbar(
            self.piano_roll
        )

        piano_roll_layout.addWidget(self.piano_roll_toolbar)
        piano_roll_layout.addWidget(self.piano_roll, 1)

        workspace.addWidget(self.staff_panel)
        workspace.addWidget(self.piano_roll_panel)

        workspace.setSizes([400, 400])

        # Combine sidebar and workspace
        main_splitter.addWidget(sidebar)
        main_splitter.addWidget(workspace)

        main_splitter.setSizes([300, 1100])
        main_splitter.setStretchFactor(0, 0)
        main_splitter.setStretchFactor(1, 1)

        main_layout.addWidget(main_splitter)

        self.setCentralWidget(central_widget)

    def create_panel(self, title, message):
        panel = QGroupBox(title)
        layout = QVBoxLayout(panel)

        label = QLabel(message)
        label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        label.setWordWrap(True)

        layout.addWidget(label)

        return panel

    def create_status_bar(self):
        self.statusBar().showMessage("Ready")

from PySide6.QtWidgets import (
    QWidget,
    QHBoxLayout,
    QPushButton,
    QLabel
)


class StaffToolbar(QWidget):

    def __init__(self, staff_view):
        super().__init__()

        self.staff_view = staff_view

        self.create_layout()

        self.staff_view.zoom_changed.connect(
            self.update_zoom_label
        )

        self.update_zoom_label(
            self.staff_view.zoomFactor()
        )

    def create_layout(self):
        layout = QHBoxLayout(self)

        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(6)

        self.zoom_out_button = QPushButton("-")
        self.zoom_in_button = QPushButton("+")
        self.reset_button = QPushButton("Reset Zoom")

        self.zoom_label = QLabel("100%")

        self.zoom_out_button.setFixedWidth(32)
        self.zoom_in_button.setFixedWidth(32)

        self.zoom_out_button.setToolTip("Zoom out")
        self.zoom_in_button.setToolTip("Zoom in")
        self.reset_button.setToolTip("Restore default zoom")

        self.zoom_out_button.clicked.connect(
            self.zoom_out
        )

        self.zoom_in_button.clicked.connect(
            self.zoom_in
        )

        self.reset_button.clicked.connect(
            self.reset_zoom
        )

        layout.addStretch()

        layout.addWidget(self.zoom_out_button)
        layout.addWidget(self.zoom_label)
        layout.addWidget(self.zoom_in_button)
        layout.addWidget(self.reset_button)

    def zoom_in(self):
        self.staff_view.zoom_in()

    def zoom_out(self):
        self.staff_view.zoom_out()

    def reset_zoom(self):
        self.staff_view.reset_zoom()

    def update_zoom_label(self, zoom):
        percentage = round(zoom * 100)

        self.zoom_label.setText(f"{percentage}%")


class PianoRollToolbar(QWidget):

    def __init__(self, piano_roll):
        super().__init__()

        self.piano_roll = piano_roll

        self.create_layout()

    def create_layout(self):
        layout = QHBoxLayout(self)

        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(6)

        self.horizontal_out_button = QPushButton("-")
        self.horizontal_in_button = QPushButton("+")

        self.vertical_out_button = QPushButton("-")
        self.vertical_in_button = QPushButton("+")

        self.reset_button = QPushButton("Reset Zoom")
        self.fit_button = QPushButton("Fit Composition")

        for button in [
            self.horizontal_out_button,
            self.horizontal_in_button,
            self.vertical_out_button,
            self.vertical_in_button
        ]:
            button.setFixedWidth(28)

        self.horizontal_out_button.clicked.connect(
            self.zoom_horizontal_out
        )

        self.horizontal_in_button.clicked.connect(
            self.zoom_horizontal_in
        )

        self.vertical_out_button.clicked.connect(
            self.zoom_vertical_out
        )

        self.vertical_in_button.clicked.connect(
            self.zoom_vertical_in
        )

        self.reset_button.clicked.connect(
            self.piano_roll.reset_zoom
        )

        self.fit_button.clicked.connect(
            self.piano_roll.fit_composition
        )

        layout.addStretch()

        layout.addWidget(QLabel("Horizontal"))
        layout.addWidget(self.horizontal_out_button)
        layout.addWidget(self.horizontal_in_button)

        layout.addSpacing(8)

        layout.addWidget(QLabel("Vertical"))
        layout.addWidget(self.vertical_out_button)
        layout.addWidget(self.vertical_in_button)

        layout.addSpacing(8)

        layout.addWidget(self.reset_button)
        layout.addWidget(self.fit_button)

    def zoom_horizontal_in(self):
        self.piano_roll.zoom_horizontal(
            self.piano_roll.ZOOM_STEP
        )

    def zoom_horizontal_out(self):
        self.piano_roll.zoom_horizontal(
            1 / self.piano_roll.ZOOM_STEP
        )

    def zoom_vertical_in(self):
        self.piano_roll.zoom_vertical(
            self.piano_roll.ZOOM_STEP
        )

    def zoom_vertical_out(self):
        self.piano_roll.zoom_vertical(
            1 / self.piano_roll.ZOOM_STEP
        )
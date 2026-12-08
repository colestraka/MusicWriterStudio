
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QFrame,
    QScrollArea
)


class TrackPanel(QWidget):

    TRACK_COLORS = [
        "#A78BFA",
        "#2DD4BF",
        "#60A5FA",
        "#F59E0B",
        "#F472B6",
        "#A3E635"
    ]

    def __init__(self, composition):

        super().__init__()

        self.composition = composition

        self.create_layout()
        self.refresh()

    def create_layout(self):

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(4, 4, 4, 4)

        self.summary_label = QLabel()
        main_layout.addWidget(self.summary_label)

        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)

        self.scroll_area.setFrameShape(
            QFrame.Shape.NoFrame
        )

        self.track_container = QWidget()

        self.track_layout = QVBoxLayout(
            self.track_container
        )

        self.track_layout.setContentsMargins(
            0, 0, 0, 0
        )

        self.track_layout.setSpacing(6)

        self.scroll_area.setWidget(
            self.track_container
        )

        main_layout.addWidget(self.scroll_area)

    def set_composition(self, composition):

        self.composition = composition

        self.refresh()

    def clear_tracks(self):

        while self.track_layout.count():

            item = self.track_layout.takeAt(0)

            widget = item.widget()

            if widget is not None:
                widget.deleteLater()

    def refresh(self):

        self.clear_tracks()

        self.summary_label.setText(
            f"{self.composition.track_count} tracks | "
            f"{self.composition.note_count} notes"
        )

        if not self.composition.tracks:

            self.track_layout.addWidget(
                QLabel("No tracks added.")
            )

        else:

            for index, track in enumerate(
                self.composition.tracks
            ):

                color = self.TRACK_COLORS[
                    index % len(self.TRACK_COLORS)
                ]

                track_widget = self.create_track_widget(
                    track,
                    color
                )

                self.track_layout.addWidget(
                    track_widget
                )

        self.track_layout.addStretch()

    def create_track_widget(self, track, color):

        frame = QFrame()

        frame.setStyleSheet("""
            QFrame {
                background-color: #292929;
                border-radius: 5px;
            }
        """)

        layout = QHBoxLayout(frame)

        layout.setContentsMargins(8, 8, 8, 8)

        color_indicator = QFrame()

        color_indicator.setFixedWidth(4)
        color_indicator.setMinimumHeight(36)

        color_indicator.setStyleSheet(
            f"background-color: {color};"
            "border-radius: 2px;"
        )

        layout.addWidget(color_indicator)

        information_layout = QVBoxLayout()

        name_label = QLabel(track.name)

        name_label.setStyleSheet(
            "font-weight: bold;"
            "font-size: 13px;"
        )

        details_label = QLabel(
            f"{track.instrument} | "
            f"{track.note_count} notes"
        )

        details_label.setStyleSheet(
            "color: #AAAAAA;"
            "font-size: 11px;"
        )

        information_layout.addWidget(name_label)
        information_layout.addWidget(details_label)

        layout.addLayout(information_layout)
        layout.addStretch()

        return frame

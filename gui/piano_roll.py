
from math import ceil

from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QPen, QBrush
from PySide6.QtWidgets import QGraphicsView, QGraphicsScene
from PySide6.QtGui import QPainter, QColor, QPen, QFont
from PySide6.QtCore import QRect

from models.composition import Composition


class PianoRoll(QGraphicsView):

    KEY_WIDTH = 65
    NOTE_HEIGHT = 18
    BEAT_WIDTH = 60
    HEADER_HEIGHT = 30

    MIN_PITCH = 0
    MAX_PITCH = 127

    BLACK_KEYS = {1, 3, 6, 8, 10}

    MIN_HORIZONTAL_ZOOM = 0.25
    MAX_HORIZONTAL_ZOOM = 4.0

    MIN_VERTICAL_ZOOM = 0.1
    MAX_VERTICAL_ZOOM = 3.0

    ZOOM_STEP = 1.1

    TRACK_COLORS = [
        "#A78BFA",
        "#2DD4BF",
        "#60A5FA",
        "#F59E0B",
        "#F472B6",
        "#A3E635"
    ]

    def __init__(self, composition: Composition):
        super().__init__()

        self._is_panning = False
        self._pan_start = None

        self.setTransformationAnchor(
            QGraphicsView.ViewportAnchor.AnchorUnderMouse
        )

        self.composition = composition

        self.graphics_scene = QGraphicsScene(self)
        self.setScene(self.graphics_scene)

        self.setBackgroundBrush(QBrush(QColor("#181E27")))

        self.setAlignment(
            Qt.AlignmentFlag.AlignLeft |
            Qt.AlignmentFlag.AlignTop
        )

        self.refresh()
        self.center_on_middle_c()

        self.horizontalScrollBar().valueChanged.connect(
            self.viewport().update
        )

        self.verticalScrollBar().valueChanged.connect(
            self.viewport().update
        )

    def pitch_to_y(self, pitch):
        return (
            self.HEADER_HEIGHT
            + (self.MAX_PITCH - pitch) * self.NOTE_HEIGHT
        )

    def beat_to_x(self, beat):
        return self.KEY_WIDTH + beat * self.BEAT_WIDTH

    def set_composition(self, composition):
        self.composition = composition
        self.refresh()

    def refresh(self):
        self.graphics_scene.clear()

        beats_per_measure = self.composition.beats_per_measure

        measures = max(
            8,
            ceil(
                self.composition.duration / beats_per_measure
            )
        )

        total_beats = measures * beats_per_measure

        width = self.beat_to_x(total_beats)

        height = (
            self.HEADER_HEIGHT
            + (self.MAX_PITCH - self.MIN_PITCH + 1)
            * self.NOTE_HEIGHT
        )

        self.graphics_scene.setSceneRect(
            0, 0, width, height
        )

        self.draw_pitch_rows(width)
        self.draw_time_grid(measures, height)
        self.draw_notes()

    def draw_pitch_rows(self, width):
        for pitch in range(
            self.MIN_PITCH,
            self.MAX_PITCH + 1
        ):
            y = self.pitch_to_y(pitch)

            if pitch % 12 in self.BLACK_KEYS:
                color = "#222B37"
            else:
                color = "#303C49"

            self.graphics_scene.addRect(
                self.KEY_WIDTH,
                y,
                width - self.KEY_WIDTH,
                self.NOTE_HEIGHT,
                QPen(QColor("#414B58")),
                QBrush(QColor(color))
            )

    def draw_piano_keys(self):
        for pitch in range(
            self.MIN_PITCH,
            self.MAX_PITCH + 1
        ):
            y = self.pitch_to_y(pitch)

            self.graphics_scene.addRect(
                0,
                y,
                self.KEY_WIDTH,
                self.NOTE_HEIGHT,
                QPen(QColor("#777777")),
                QBrush(QColor("#EEEEEE"))
            )

            if pitch % 12 in self.BLACK_KEYS:
                self.graphics_scene.addRect(
                    0,
                    y,
                    self.KEY_WIDTH * 0.65,
                    self.NOTE_HEIGHT,
                    QPen(QColor("#111111")),
                    QBrush(QColor("#222222"))
                )

            if pitch % 12 == 0:
                octave = pitch // 12 - 1

                label = self.graphics_scene.addText(
                    f"C{octave}"
                )

                label.setDefaultTextColor(
                    QColor("#222222")
                )

                label.setPos(
                    self.KEY_WIDTH - 32,
                    y - 3
                )

    def draw_time_grid(self, measures, height):
        numerator, denominator = (
            self.composition.time_signature
        )

        beat_unit = 4 / denominator
        beats_per_measure = (
            self.composition.beats_per_measure
        )

        for measure in range(measures):
            start = measure * beats_per_measure

            for subdivision in range(numerator * 2):
                beat = start + subdivision * beat_unit / 2
                x = self.beat_to_x(beat)

                if subdivision == 0:
                    color = "#94A3B8"
                elif subdivision % 2 == 0:
                    color = "#536273"
                else:
                    color = "#394554"

                self.graphics_scene.addLine(
                    x,
                    self.HEADER_HEIGHT,
                    x,
                    height,
                    QPen(QColor(color))
                )


        end_x = self.beat_to_x(
            measures * beats_per_measure
        )

        self.graphics_scene.addLine(
            end_x,
            self.HEADER_HEIGHT,
            end_x,
            height,
            QPen(QColor("#94A3B8"))
        )

    def draw_notes(self):
        for index, track in enumerate(
            self.composition.tracks
        ):
            color = self.TRACK_COLORS[
                index % len(self.TRACK_COLORS)
            ]

            for note in track.notes:
                x = self.beat_to_x(note.start_beat)
                y = self.pitch_to_y(note.pitch)

                width = max(
                    1,
                    note.duration * self.BEAT_WIDTH - 2
                )

                item = self.graphics_scene.addRect(
                    x + 1,
                    y + 1,
                    width,
                    self.NOTE_HEIGHT - 2,
                    QPen(QColor(color)),
                    QBrush(QColor(color))
                )

                item.setToolTip(
                    f"{track.name}\n"
                    f"Note: {note.name}\n"
                    f"Start: {note.start_beat}\n"
                    f"Duration: {note.duration}"
                )

    def center_on_middle_c(self):
        self.centerOn(
            self.beat_to_x(4),
            self.pitch_to_y(60)
        )


    def fit_composition(self):
        """
        Automatically fit the composition's
        pitch range into the visible piano roll.
        """

        pitch_range = self.composition.pitch_range

        # Reset any previous zoom transformation.
        self.resetTransform()

        if pitch_range is None:

            self.center_on_middle_c()
            return

        lowest_pitch, highest_pitch = pitch_range

        # Add padding around the musical notes.
        padding = 3

        lowest_pitch = max(
            self.MIN_PITCH,
            lowest_pitch - padding
        )

        highest_pitch = min(
            self.MAX_PITCH,
            highest_pitch + padding
        )

        # Determine the height of the pitch range.
        top_y = self.pitch_to_y(highest_pitch)

        bottom_y = (
            self.pitch_to_y(lowest_pitch)
            + self.NOTE_HEIGHT
        )

        content_height = bottom_y - top_y

        available_height = max(
            1,
            self.viewport().height() - 20
        )

        vertical_scale = min(
            1.0,
            available_height / content_height
        )

        # Preserve horizontal scaling.
        self.scale(1.0, vertical_scale)

        center_y = (top_y + bottom_y) / 2

        # Center vertically and return to the start.
        center_x = (
            self.viewport().width() / 2
        )

        self.centerOn(center_x, center_y)

        self.horizontalScrollBar().setValue(
            self.horizontalScrollBar().minimum()
        )


    def paintEvent(self, event):
        """
        Draw the piano roll and a persistent
        measure timeline over the viewport.
        """

        super().paintEvent(event)

        painter = QPainter(self.viewport())

        self.draw_fixed_keyboard(painter)

        header_height = 28
        viewport_width = self.viewport().width()

        # Draw the timeline background.
        painter.fillRect(
            QRect(
                0,
                0,
                viewport_width,
                header_height
            ),
            QColor("#353D49")
        )

        painter.setFont(QFont("Segoe UI", 9))

        measure_length = (
            self.composition.beats_per_measure
        )

        measures = max(
            8,
            self.composition.measure_count
        )

        # Draw measure numbers.
        for measure in range(measures):

            beat = measure * measure_length

            scene_x = self.beat_to_x(beat)

            viewport_x = self.mapFromScene(
                scene_x, 0.0
            ).x()

            if viewport_x < self.KEY_WIDTH:
                continue

            if viewport_x > viewport_width:
                break

            painter.setPen(QPen(
                QColor("#8792A3")
            ))

            painter.drawLine(
                viewport_x,
                0,
                viewport_x,
                header_height
            )

            painter.setPen(QPen(
                QColor("#E2E8F0")
            ))

            painter.drawText(
                viewport_x + 6,
                18,
                str(measure + 1)
            )

        # Draw the bottom border.
        painter.setPen(QPen(
            QColor("#8792A3")
        ))

        painter.drawLine(
            0,
            header_height - 1,
            viewport_width,
            header_height - 1
        )

        painter.end()


    def draw_fixed_keyboard(self, painter):

        keyboard_width = self.KEY_WIDTH
        header_height = 28
        viewport_height = self.viewport().height()

        painter.save()

        # Prevent the keyboard from covering the timeline.
        painter.setClipRect(
            QRect(
                0,
                header_height,
                keyboard_width,
                max(0, viewport_height - header_height)
            )
        )

        painter.fillRect(
            QRect(
                0,
                header_height,
                keyboard_width,
                max(0, viewport_height - header_height)
            ),
            QColor("#292929")
        )

        painter.setFont(QFont("Segoe UI", 8))

        for pitch in range(
            self.MAX_PITCH,
            self.MIN_PITCH - 1,
            -1
        ):

            scene_y = self.pitch_to_y(pitch)

            top_y = self.mapFromScene(
                0.0, scene_y
            ).y()

            bottom_y = self.mapFromScene(
                0.0,
                scene_y + self.NOTE_HEIGHT
            ).y()

            key_height = max(1, bottom_y - top_y)

            # Skip pitches outside the visible area.
            if bottom_y <= header_height:
                continue

            if top_y >= viewport_height:
                continue

            is_black_key = (
                pitch % 12 in self.BLACK_KEYS
            )

            if is_black_key:
                key_color = "#353535"
                text_color = "#FFFFFF"
            else:
                key_color = "#E5E5E5"
                text_color = "#222222"

            painter.fillRect(
                QRect(
                    0,
                    top_y,
                    keyboard_width,
                    key_height
                ),
                QColor(key_color)
            )

            painter.setPen(
                QPen(QColor("#777777"))
            )

            painter.drawLine(
                0,
                bottom_y - 1,
                keyboard_width,
                bottom_y - 1
            )

            # Label every C.
            if pitch % 12 == 0:

                octave = pitch // 12 - 1

                painter.setPen(
                    QColor(text_color)
                )

                painter.drawText(
                    5,
                    top_y + (key_height + 8) // 2,
                    f"C{octave}"
                )

        # Draw the keyboard's right border.
        painter.setPen(
            QPen(QColor("#94A3B8"))
        )

        painter.drawLine(
            keyboard_width - 1,
            header_height,
            keyboard_width - 1,
            viewport_height
        )

        painter.restore()

    def zoom_horizontal(self, factor):
        current_zoom = self.transform().m11()

        target_zoom = max(
            self.MIN_HORIZONTAL_ZOOM,
            min(
                current_zoom * factor,
                self.MAX_HORIZONTAL_ZOOM
            )
        )

        self.scale(target_zoom / current_zoom, 1.0)

    def zoom_vertical(self, factor):
        current_zoom = self.transform().m22()

        target_zoom = max(
            self.MIN_VERTICAL_ZOOM,
            min(
                current_zoom * factor,
                self.MAX_VERTICAL_ZOOM
            )
        )

        self.scale(1.0, target_zoom / current_zoom)

    def reset_zoom(self):
        self.resetTransform()
        self.viewport().update()

    def wheelEvent(self, event):
        modifiers = event.modifiers()
        delta = event.angleDelta().y()

        ctrl = bool(
            modifiers & Qt.KeyboardModifier.ControlModifier
        )

        shift = bool(
            modifiers & Qt.KeyboardModifier.ShiftModifier
        )

        if ctrl and delta != 0:
            factor = (
                self.ZOOM_STEP
                if delta > 0
                else 1 / self.ZOOM_STEP
            )

            if shift:
                self.zoom_vertical(factor)
            else:
                self.zoom_horizontal(factor)

            self.viewport().update()
            event.accept()
            return

        if shift and delta != 0:
            scrollbar = self.horizontalScrollBar()
            scrollbar.setValue(scrollbar.value() - delta)

            event.accept()
            return

        super().wheelEvent(event)
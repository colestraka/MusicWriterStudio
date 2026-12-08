
from PySide6.QtCore import Qt
from PySide6.QtGui import (
    QColor,
    QPen,
    QBrush,
    QFont,
    QPainterPath
)
from PySide6.QtWidgets import QGraphicsView, QGraphicsScene

from models.composition import Composition


class StaffView(QGraphicsView):

    LINE_SPACING = 12
    STEP_HEIGHT = 6
    BEAT_WIDTH = 60
    LEFT_MARGIN = 120

    TREBLE_TOP = 80
    BASS_TOP = 220

    DIATONIC_STEPS = [
        0, 0, 1, 1, 2, 3,
        3, 4, 4, 5, 5, 6
    ]

    SHARP_PITCHES = {1, 3, 6, 8, 10}

    NOTE_STYLES = {
        4.0: {
            "hollow": True,
            "stem": False,
            "flags": 0,
            "dotted": False
        },
        3.0: {
            "hollow": True,
            "stem": True,
            "flags": 0,
            "dotted": True
        },
        2.0: {
            "hollow": True,
            "stem": True,
            "flags": 0,
            "dotted": False
        },
        1.5: {
            "hollow": False,
            "stem": True,
            "flags": 0,
            "dotted": True
        },
        1.0: {
            "hollow": False,
            "stem": True,
            "flags": 0,
            "dotted": False
        },
        0.5: {
            "hollow": False,
            "stem": True,
            "flags": 1,
            "dotted": False
        },
        0.25: {
            "hollow": False,
            "stem": True,
            "flags": 2,
            "dotted": False
        }
    }

    def __init__(self, composition: Composition):
        super().__init__()

        self.composition = composition

        self.graphics_scene = QGraphicsScene(self)
        self.setScene(self.graphics_scene)

        self.setBackgroundBrush(
            QBrush(QColor("#FFFFFF"))
        )

        self.setAlignment(
            Qt.AlignmentFlag.AlignLeft |
            Qt.AlignmentFlag.AlignTop
        )

        self.refresh()

    def set_composition(self, composition):
        self.composition = composition
        self.refresh()

    def pitch_to_diatonic_step(self, pitch):
        octave = pitch // 12
        pitch_class = pitch % 12

        return (
            octave * 7
            + self.DIATONIC_STEPS[pitch_class]
        )

    def pitch_to_y(self, pitch, clef):
        if clef == "treble":
            reference_pitch = 64  # E4
            staff_top = self.TREBLE_TOP
        else:
            reference_pitch = 43  # G2
            staff_top = self.BASS_TOP

        reference_step = self.pitch_to_diatonic_step(
            reference_pitch
        )

        note_step = self.pitch_to_diatonic_step(pitch)

        bottom_line = (
            staff_top + 4 * self.LINE_SPACING
        )

        return (
            bottom_line
            - (note_step - reference_step)
            * self.STEP_HEIGHT
        )

    def beat_to_x(self, beat):
        return self.LEFT_MARGIN + beat * self.BEAT_WIDTH

    def refresh(self):
        self.graphics_scene.clear()

        measures = max(
            4,
            self.composition.measure_count
        )

        total_beats = (
            measures
            * self.composition.beats_per_measure
        )

        width = self.beat_to_x(total_beats) + 30

        self.graphics_scene.setSceneRect(
            0, 0, width, 340
        )

        self.draw_staff(self.TREBLE_TOP, width)
        self.draw_staff(self.BASS_TOP, width)

        self.draw_clefs()
        self.draw_time_signature()
        self.draw_measure_lines(measures)
        self.draw_notes()

    def draw_staff(self, top, width):
        pen = QPen(QColor("#222222"))

        for line in range(5):
            y = top + line * self.LINE_SPACING

            self.graphics_scene.addLine(
                20, y,
                width - 30, y,
                pen
            )

    def draw_clefs(self):
        clefs = [
            ("𝄞", self.TREBLE_TOP - 22),
            ("𝄢", self.BASS_TOP - 12)
        ]

        for symbol, y in clefs:
            item = self.graphics_scene.addText(
                symbol,
                QFont("Segoe UI Symbol", 38)
            )

            item.setDefaultTextColor(
                QColor("#222222")
            )

            item.setPos(20, y)

    def draw_time_signature(self):
        numerator, denominator = (
            self.composition.time_signature
        )

        for top in (self.TREBLE_TOP, self.BASS_TOP):
            upper = self.graphics_scene.addText(
                str(numerator),
                QFont("Times New Roman", 18)
            )

            lower = self.graphics_scene.addText(
                str(denominator),
                QFont("Times New Roman", 18)
            )

            upper.setDefaultTextColor(QColor("#222222"))
            lower.setDefaultTextColor(QColor("#222222"))

            upper.setPos(75, top - 5)
            lower.setPos(75, top + 19)

    def draw_measure_lines(self, measures):
        beats_per_measure = (
            self.composition.beats_per_measure
        )

        pen = QPen(QColor("#222222"))

        for measure in range(measures + 1):
            x = self.beat_to_x(
                measure * beats_per_measure
            )

            self.graphics_scene.addLine(
                x,
                self.TREBLE_TOP,
                x,
                self.BASS_TOP + 4 * self.LINE_SPACING,
                pen
            )

            if measure < measures:
                label = self.graphics_scene.addText(
                    str(measure + 1)
                )

                label.setDefaultTextColor(
                    QColor("#777777")
                )

                label.setPos(
                    x + 4,
                    self.TREBLE_TOP - 40
                )

    def draw_ledger_lines(self, x, y, clef):
        if clef == "treble":
            top = self.TREBLE_TOP
        else:
            top = self.BASS_TOP

        bottom = top + 4 * self.LINE_SPACING

        pen = QPen(QColor("#222222"))

        ledger_y = top - self.LINE_SPACING

        while ledger_y >= y:
            self.graphics_scene.addLine(
                x - 11, ledger_y,
                x + 11, ledger_y,
                pen
            )

            ledger_y -= self.LINE_SPACING

        ledger_y = bottom + self.LINE_SPACING

        while ledger_y <= y:
            self.graphics_scene.addLine(
                x - 11, ledger_y,
                x + 11, ledger_y,
                pen
            )

            ledger_y += self.LINE_SPACING

    def draw_notes(self):
        for track in self.composition.tracks:
            for note in track.notes:
                clef = (
                    "treble"
                    if note.pitch >= 60
                    else "bass"
                )

                self.draw_note(note, clef)


    def draw_note(self, note, clef):

        x = self.beat_to_x(note.start_beat) + 22
        y = self.pitch_to_y(note.pitch, clef)

        style = self.NOTE_STYLES.get(note.duration)

        if style is None:
            raise ValueError(
                f"Unsupported note duration: {note.duration}"
            )

        pen = QPen(QColor("#222222"))
        pen.setWidthF(1.4)

        self.draw_ledger_lines(x, y, clef)

        # Determine notehead fill.
        if style["hollow"]:
            brush = QBrush(QColor("#FFFFFF"))
        else:
            brush = QBrush(QColor("#222222"))

        # Whole notes have wider, unrotated heads.
        if not style["stem"]:

            whole_pen = QPen(QColor("#222222"))
            whole_pen.setWidthF(2.2)

            head = self.graphics_scene.addEllipse(
                -8, -4.5,
                16, 9,
                whole_pen,
                brush
            )

        else:

            head = self.graphics_scene.addEllipse(
                -7, -4.5,
                14, 9,
                pen,
                brush
            )

            head.setRotation(-18)

        head.setPos(x, y)

        head.setToolTip(
            f"{note.name}\n"
            f"Start: {note.start_beat}\n"
            f"Duration: {note.duration}"
        )

        # Draw accidentals.
        if note.pitch % 12 in self.SHARP_PITCHES:

            accidental = self.graphics_scene.addText(
                "♯",
                QFont("Segoe UI Symbol", 14)
            )

            accidental.setDefaultTextColor(
                QColor("#222222")
            )

            accidental.setPos(x - 25, y - 15)

        # Draw the stem and any flags.
        if style["stem"]:

            stem_x, stem_y, direction = self.draw_stem(
                x, y, clef, pen
            )

            if style["flags"] > 0:

                self.draw_flags(
                    stem_x,
                    stem_y,
                    direction,
                    style["flags"]
                )

        # Draw the augmentation dot.
        if style["dotted"]:
            self.draw_augmentation_dot(x, y, clef)



    def draw_stem(self, x, y, clef, pen):

        if clef == "treble":
            top = self.TREBLE_TOP
        else:
            top = self.BASS_TOP

        middle_line = top + 2 * self.LINE_SPACING

        stem_length = 36

        if y <= middle_line:

            direction = "down"

            stem_x = x - 6
            stem_y = y + stem_length

        else:

            direction = "up"

            stem_x = x + 6
            stem_y = y - stem_length

        self.graphics_scene.addLine(
            stem_x,
            y,
            stem_x,
            stem_y,
            pen
        )

        return stem_x, stem_y, direction


    def draw_flags(
        self,
        stem_x,
        stem_y,
        direction,
        flag_count
    ):

        color = QColor("#222222")

        sign = 1 if direction == "up" else -1

        for index in range(flag_count):

            flag_y = stem_y + sign * index * 9

            path = QPainterPath()

            path.moveTo(stem_x, flag_y)

            path.cubicTo(
                stem_x + 2, flag_y + sign * 6,
                stem_x + 14, flag_y + sign * 8,
                stem_x + 12, flag_y + sign * 19
            )

            path.cubicTo(
                stem_x + 11, flag_y + sign * 12,
                stem_x + 5, flag_y + sign * 10,
                stem_x, flag_y + sign * 8
            )

            path.closeSubpath()

            self.graphics_scene.addPath(
                path,
                QPen(Qt.PenStyle.NoPen),
                QBrush(color)
            )


    def draw_augmentation_dot(self, x, y, clef):

        if clef == "treble":
            top = self.TREBLE_TOP
        else:
            top = self.BASS_TOP

        dot_x = x + 13
        dot_y = y

        # If the note is on a staff line,
        # move the dot into the space above.
        if (y - top) % self.LINE_SPACING == 0:
            dot_y -= self.STEP_HEIGHT

        self.graphics_scene.addEllipse(
            dot_x - 2,
            dot_y - 2,
            4,
            4,
            QPen(Qt.PenStyle.NoPen),
            QBrush(QColor("#222222"))
        )
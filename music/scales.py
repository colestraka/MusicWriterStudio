
from music.notes import NOTE_NAMES


# Number of semitones between each scale degree
MAJOR_SCALE_INTERVALS = [0, 2, 4, 5, 7, 9, 11]

NATURAL_MINOR_SCALE_INTERVALS = [0, 2, 3, 5, 7, 8, 10]

HARMONIC_MINOR_SCALE_INTERVALS = [0, 2, 3, 5, 7, 8, 11]


class Scale:
    def __init__(self, root, intervals):
        if root not in NOTE_NAMES:
            raise ValueError(f"Invalid root note: {root}")

        self.root = root
        self.intervals = intervals

    def get_notes(self):
        root_pitch = NOTE_NAMES.index(self.root)

        return [
            NOTE_NAMES[(root_pitch + interval) % 12]
            for interval in self.intervals
        ]

    def __str__(self):
        return f"{self.root} scale"


def major_scale(root):
    return Scale(root, MAJOR_SCALE_INTERVALS)


def natural_minor_scale(root):
    return Scale(root, NATURAL_MINOR_SCALE_INTERVALS)


def harmonic_minor_scale(root):
    """
    Construct a harmonic minor scale with a
    raised seventh scale degree.
    """
    return Scale(
        root,
        HARMONIC_MINOR_SCALE_INTERVALS
    )

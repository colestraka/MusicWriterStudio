
from music.notes import Note
from music.rhythm import TimeSignature
from music.notes import NOTE_NAMES
from music.scales import major_scale, natural_minor_scale
from music.voice_leading import get_chord_tone_pitch_classes
import random
from math import exp


class Melody:
    def __init__(
        self,
        title,
        key,
        time_signature,
        notes=None
    ):
        self.title = title
        self.key = key
        self.time_signature = time_signature
        self.notes = notes if notes is not None else []

    def add_note(self, note):
        if not isinstance(note, Note):
            raise TypeError("Expected a Note object.")

        self.notes.append(note)

    def remove_note(self, index):
        if 0 <= index < len(self.notes):
            return self.notes.pop(index)

        raise IndexError("Note index does not exist.")

    @property
    def duration(self):
        if not self.notes:
            return 0

        return max(note.end_beat for note in self.notes)

    @property
    def note_count(self):
        return len(self.notes)

    def __str__(self):
        return (
            f"{self.title} | "
            f"{self.key} | "
            f"{self.time_signature} | "
            f"{self.note_count} notes"
        )


def get_scale_pitch_classes(root, scale_type="major"):
    """
    Return the pitch classes belonging to a scale.
    """

    if scale_type == "major":
        scale = major_scale(root)

    elif scale_type == "minor":
        scale = natural_minor_scale(root)

    else:
        raise ValueError(
            "Scale type must be major or minor."
        )

    return {
        NOTE_NAMES.index(note)
        for note in scale.get_notes()
    }


def get_pitch_candidates(pitch_classes, pitch_range):
    """
    Return all MIDI pitches within a specified
    range that belong to the given pitch classes.
    """

    low, high = pitch_range

    if not 0 <= low <= high <= 127:
        raise ValueError("Invalid pitch range.")

    return [
        pitch
        for pitch in range(low, high + 1)
        if pitch % 12 in pitch_classes
    ]


def get_melodic_pitch_candidates(
    root,
    chord_root,
    chord_type,
    scale_type="major",
    pitch_range=(60, 79)
):
    """
    Separate possible melodic pitches into chord
    tones and non-chord scale tones.
    """

    scale_pitch_classes = get_scale_pitch_classes(
        root,
        scale_type
    )

    chord_pitch_classes = set(
        get_chord_tone_pitch_classes(
            chord_root,
            chord_type
        )
    )

    non_chord_pitch_classes = (
        scale_pitch_classes - chord_pitch_classes
    )

    return {
        "chord_tones": get_pitch_candidates(
            chord_pitch_classes,
            pitch_range
        ),

        "non_chord_tones": get_pitch_candidates(
            non_chord_pitch_classes,
            pitch_range
        )
    }


def get_melodic_movement_penalty(
    previous_pitch,
    current_pitch
):
    """
    Evaluate the interval between consecutive
    melodic pitches.
    """

    if previous_pitch is None:
        return 0

    distance = abs(current_pitch - previous_pitch)

    if distance == 0:
        return 1

    elif distance <= 2:
        return 0

    elif distance <= 4:
        return 2

    elif distance <= 7:
        return 4

    elif distance <= 12:
        return 8

    return 16


def get_harmonic_stability_penalty(
    pitch,
    chord_pitch_classes,
    scale_pitch_classes,
    strong_beat=False
):
    """
    Evaluate a melodic pitch based on its
    relationship to the harmony and meter.
    """

    pitch_class = pitch % 12

    if pitch_class in chord_pitch_classes:
        return 0

    if pitch_class in scale_pitch_classes:
        return 6 if strong_beat else 1

    return 12


def evaluate_melodic_pitch(
    pitch,
    previous_pitch,
    chord_pitch_classes,
    scale_pitch_classes,
    strong_beat=False
):
    """
    Calculate the total cost of a potential
    melodic pitch.
    """

    movement_penalty = get_melodic_movement_penalty(
        previous_pitch,
        pitch
    )

    stability_penalty = get_harmonic_stability_penalty(
        pitch,
        chord_pitch_classes,
        scale_pitch_classes,
        strong_beat
    )

    return movement_penalty + stability_penalty


def get_melodic_pitch_weights(
    candidate_scores,
    melodic_complexity=0.5
):
    """
    Convert melodic pitch costs into selection
    weights using temperature-based softmax.
    """

    if not 0 <= melodic_complexity <= 1:
        raise ValueError(
            "Melodic complexity must be between 0 and 1."
        )

    if not candidate_scores:
        raise ValueError("No melodic candidates available.")

    temperature = 0.25 + melodic_complexity * 3.75

    minimum_cost = min(candidate_scores.values())

    return {
        pitch: exp(
            -(cost - minimum_cost) / temperature
        )
        for pitch, cost in candidate_scores.items()
    }


def choose_melodic_pitch(
    candidates,
    previous_pitch,
    chord_pitch_classes,
    scale_pitch_classes,
    strong_beat=False,
    melodic_complexity=0.5,
    rng=None
):
    """
    Select a melodic pitch probabilistically
    using musical scoring and complexity.
    """

    if not candidates:
        raise ValueError("No melodic candidates available.")

    if rng is None:
        rng = random

    candidate_scores = {
        pitch: evaluate_melodic_pitch(
            pitch=pitch,
            previous_pitch=previous_pitch,
            chord_pitch_classes=chord_pitch_classes,
            scale_pitch_classes=scale_pitch_classes,
            strong_beat=strong_beat
        )
        for pitch in candidates
    }

    pitch_weights = get_melodic_pitch_weights(
        candidate_scores,
        melodic_complexity
    )

    return rng.choices(
        list(pitch_weights.keys()),
        weights=list(pitch_weights.values()),
        k=1
    )[0]

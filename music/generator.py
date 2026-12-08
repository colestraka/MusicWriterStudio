
import random
from music.melody import Melody
from music.notes import Note, NOTE_NAMES
from music.rhythm import TimeSignature
from music.scales import major_scale, natural_minor_scale

from music.melody import (
    get_scale_pitch_classes,
    get_melodic_pitch_candidates,
    choose_melodic_pitch
)

from music.rhythm import generate_rhythm

from music.voice_leading import (
    get_chord_tone_pitch_classes
)



def generate_melody(
    root,
    time_signature,
    measures=2,
    scale_type="major"
):
    # Select the scale
    if scale_type == "major":
        scale = major_scale(root)
    elif scale_type == "minor":
        scale = natural_minor_scale(root)
    else:
        raise ValueError("Scale type must be major or minor.")

    # Get the scale's intervals
    intervals = scale.intervals

    # Find the MIDI pitch of the root note
    root_pitch = 60 + NOTE_NAMES.index(root)

    # Calculate measure length
    measure_length = time_signature.beats_per_measure

    # Possible note durations, measured in quarter notes
    possible_durations = [0.5, 1.0, 1.5, 2.0]

    melody = []

    current_beat = 0.0
    degree = random.randint(0, 6)

    # Generate each measure
    for measure in range(measures):
        beat_in_measure = 0.0

        while beat_in_measure < measure_length:
            remaining = round(
                measure_length - beat_in_measure, 5
            )

            # Only choose durations that fit
            valid_durations = [
                duration
                for duration in possible_durations
                if duration <= remaining
            ]

            duration = random.choice(valid_durations)

            # Convert scale degree into a MIDI pitch
            octave, scale_degree = divmod(degree, 7)

            pitch = (
                root_pitch
                + intervals[scale_degree]
                + (12 * octave)
            )

            # Create the note
            note = Note(
                pitch=pitch,
                start_beat=current_beat,
                duration=duration
            )

            melody.append(note)

            # Move forward in time
            current_beat += duration
            beat_in_measure += duration

            # Choose the next scale degree.
            # Smaller movements are more likely.
            movement = random.choices(
                [-2, -1, 0, 1, 2],
                weights=[1, 3, 2, 3, 1]
            )[0]

            degree += movement

    return Melody(
        title="Untitled Melody",
        key=root,
        time_signature=time_signature,
        notes=melody
    )


def generate_harmonic_melody(
    root,
    time_signature,
    chord_identities,
    scale_type="major",
    pitch_range=(60, 79),
    melodic_complexity=0.5,
    rhythmic_complexity=0.5,
    rng=None
):
    """
    Generate a melody over a harmonic progression.

    Each chord identity represents one measure.
    """

    if not chord_identities:
        raise ValueError(
            "At least one chord is required."
        )

    if rng is None:
        rng = random

    measures = len(chord_identities)

    measure_length = time_signature.beats_per_measure

    # Generate the rhythmic structure.
    rhythm = generate_rhythm(
        time_signature=time_signature,
        measures=measures,
        rhythmic_complexity=rhythmic_complexity,
        rng=rng
    )

    # Determine the pitch classes of the key.
    scale_pitch_classes = get_scale_pitch_classes(
        root,
        scale_type
    )

    melody_notes = []
    previous_pitch = None

    for start_beat, duration in rhythm:

        # Identify the current chord.
        chord_index = int(
            start_beat / measure_length
        )

        chord_root, chord_type = (
            chord_identities[chord_index]
        )

        chord_pitch_classes = set(
            get_chord_tone_pitch_classes(
                chord_root,
                chord_type
            )
        )

        # Identify possible melodic pitches.
        pitch_groups = get_melodic_pitch_candidates(
            root=root,
            chord_root=chord_root,
            chord_type=chord_type,
            scale_type=scale_type,
            pitch_range=pitch_range
        )

        candidates = sorted(
            set(
                pitch_groups["chord_tones"]
                + pitch_groups["non_chord_tones"]
            )
        )

        # Determine metric emphasis.
        strong_beat = time_signature.is_strong_beat(
            start_beat
        )

        # Select the melodic pitch.
        pitch = choose_melodic_pitch(
            candidates=candidates,
            previous_pitch=previous_pitch,
            chord_pitch_classes=chord_pitch_classes,
            scale_pitch_classes=scale_pitch_classes,
            strong_beat=strong_beat,
            melodic_complexity=melodic_complexity,
            rng=rng
        )

        # Construct the musical note.
        note = Note(
            pitch=pitch,
            start_beat=start_beat,
            duration=duration
        )

        melody_notes.append(note)

        previous_pitch = pitch

    return Melody(
        title="Generated Melody",
        key=root,
        time_signature=time_signature,
        notes=melody_notes
    )

from music.scales import major_scale, natural_minor_scale
from music.chords import build_chord, optimize_progression
from music.optimizer import optimize_harmonic_progression

from music.harmony import (
    choose_next_chord,
    get_diatonic_chord,
    generate_cadential_sequence,
    get_cadence_bass_constraints,
    get_contextual_scale_types,
    get_diatonic_chord_identity
)

# Common chord progressions in major keys.
MAJOR_PROGRESSIONS = {
    "pop": [
        (1, "major"),
        (5, "major"),
        (6, "minor"),
        (4, "major")
    ],

    "classic": [
        (1, "major"),
        (4, "major"),
        (5, "major"),
        (1, "major")
    ],

    "emotional": [
        (6, "minor"),
        (4, "major"),
        (1, "major"),
        (5, "major")
    ],

    "jazz": [
        (2, "minor"),
        (5, "major"),
        (1, "major")
    ]
}


# Common chord progressions in natural minor keys.
MINOR_PROGRESSIONS = {
    "pop": [
        (1, "minor"),
        (6, "major"),
        (3, "major"),
        (7, "major")
    ],

    "classic": [
        (1, "minor"),
        (4, "minor"),
        (5, "minor"),
        (1, "minor")
    ],

    "emotional": [
        (6, "major"),
        (3, "major"),
        (7, "major"),
        (1, "minor")
    ]
}


def generate_progression(
    root,
    progression_name,
    scale_type="major",
    start_beat=0.0,
    chord_duration=4.0,
    octave=4
):
    """
    Generate a chord progression in a selected key.

    Returns:
        A list of chords, with each chord containing Note objects.
    """

    # Select the appropriate progression templates
    if scale_type == "major":
        scale = major_scale(root)
        progressions = MAJOR_PROGRESSIONS

    elif scale_type == "minor":
        scale = natural_minor_scale(root)
        progressions = MINOR_PROGRESSIONS

    else:
        raise ValueError("Scale type must be major or minor.")

    # Check whether the progression exists
    if progression_name not in progressions:
        raise ValueError(
            f"Unknown progression: {progression_name}"
        )

    # Get the selected progression
    progression = progressions[progression_name]

    # Get the notes of the scale
    scale_notes = scale.get_notes()

    chords = []

    # Build each chord
    for index, (degree, chord_type) in enumerate(progression):

        # Find the root note of the chord
        chord_root = scale_notes[degree - 1]

        # Calculate when the chord begins
        chord_start = start_beat + (index * chord_duration)

        # Generate the chord
        chord = build_chord(
            root=chord_root,
            chord_type=chord_type,
            start_beat=chord_start,
            duration=chord_duration,
            octave=octave
        )

        chords.append(chord)

    return chords


def generate_degree_sequence(
    length=4,
    scale_type="major",
    start_degree=1
):
    """
    Generate a sequence of scale degrees using
    weighted harmonic transitions.

    Returns:
        A list of integers representing chord degrees.
    """
    if not isinstance(length, int) or isinstance(length, bool):
        raise ValueError("Length must be an integer.")

    if length < 1:
        raise ValueError("Length must be at least 1.")

    if not isinstance(start_degree, int) or isinstance(start_degree, bool):
        raise ValueError("Starting degree must be an integer.")

    if not 1 <= start_degree <= 7:
        raise ValueError("Starting degree must be between 1 and 7.")

    if scale_type not in ["major", "minor"]:
        raise ValueError("Scale type must be major or minor.")

    degrees = [start_degree]

    while len(degrees) < length:
        current_degree = degrees[-1]

        next_degree = choose_next_chord(
            current_degree,
            scale_type
        )

        degrees.append(next_degree)

    return degrees



def build_progression_from_degrees(
    root,
    degrees,
    scale_type="major",
    start_beat=0.0,
    chord_duration=4.0,
    octave=4,
    cadence_type=None,
    raise_leading_tone=True,
    return_identities=False
):
    """
    Construct a chord progression using contextual
    harmonic alterations.

    Optionally return the harmonic identities
    alongside the constructed chords.
    """

    if chord_duration <= 0:
        raise ValueError(
            "Chord duration must be positive."
        )

    scale_types = get_contextual_scale_types(
        degrees=degrees,
        scale_type=scale_type,
        cadence_type=cadence_type,
        raise_leading_tone=raise_leading_tone
    )

    progression = []
    chord_identities = []

    for index, (degree, chord_scale) in enumerate(
        zip(degrees, scale_types)
    ):
        chord_start = (
            start_beat + index * chord_duration
        )

        identity = get_diatonic_chord_identity(
            root=root,
            degree=degree,
            scale_type=chord_scale
        )

        chord_root, chord_type = identity

        chord = build_chord(
            root=chord_root,
            chord_type=chord_type,
            start_beat=chord_start,
            duration=chord_duration,
            octave=octave
        )

        progression.append(chord)
        chord_identities.append(identity)

    if return_identities:
        return progression, chord_identities

    return progression



def generate_automatic_progression(
    root,
    length=4,
    scale_type="major",
    start_degree=1,
    start_beat=0.0,
    chord_duration=4.0,
    octave=4,
    optimize_voicing=True,
    octave_range=1,
    register_weight=0.5,
    cadence_type=None,
    enforce_cadential_voicing=True,
    raise_leading_tone=True,
    optimization_method="greedy",
    return_identities=False
):
    """
    Generate a harmonic progression with contextual
    alterations, cadential planning, and optional
    voice-leading optimization.
    """

    if optimization_method not in ["greedy", "satb"]:
        raise ValueError(
            "Optimization method must be greedy or satb."
        )

    # Generate the harmonic degree sequence.
    if cadence_type is None:

        degrees = generate_degree_sequence(
            length=length,
            scale_type=scale_type,
            start_degree=start_degree
        )

    else:

        degrees = generate_cadential_sequence(
            length=length,
            scale_type=scale_type,
            start_degree=start_degree,
            cadence_type=cadence_type
        )

    # Construct chords and preserve their identities.
    progression, chord_identities = build_progression_from_degrees(
        root=root,
        degrees=degrees,
        scale_type=scale_type,
        start_beat=start_beat,
        chord_duration=chord_duration,
        octave=octave,
        cadence_type=cadence_type,
        raise_leading_tone=raise_leading_tone,
        return_identities=True
    )

    # Determine cadential bass constraints.
    bass_constraints = {}

    if (
        cadence_type is not None
        and enforce_cadential_voicing
    ):

        bass_constraints = get_cadence_bass_constraints(
            root=root,
            degrees=degrees,
            scale_type=scale_type,
            cadence_type=cadence_type
        )

    # Optimize the progression.
    if optimize_voicing:

        if optimization_method == "greedy":

            progression = optimize_progression(
                progression,
                octave_range=octave_range,
                register_weight=register_weight,
                bass_constraints=bass_constraints
            )

        elif optimization_method == "satb":

            progression, total_cost = optimize_harmonic_progression(
                progression=progression,
                chord_identities=chord_identities,
                tonic=root,
                mode=scale_type,
                bass_constraints=bass_constraints
            )

    # Return harmonic identities when requested.
    if return_identities:
        return degrees, progression, chord_identities

    return degrees, progression






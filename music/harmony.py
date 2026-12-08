import random
from music.scales import (
    major_scale,
    natural_minor_scale,
    harmonic_minor_scale
)
from music.chords import build_chord
from music.notes import NOTE_NAMES

# Diatonic triad qualities in major keys.
MAJOR_CHORD_QUALITIES = [
    "major",
    "minor",
    "minor",
    "major",
    "major",
    "minor",
    "diminished"
]


# Diatonic triad qualities in natural minor keys.
MINOR_CHORD_QUALITIES = [
    "minor",
    "diminished",
    "major",
    "minor",
    "minor",
    "major",
    "major"
]

HARMONIC_MINOR_CHORD_QUALITIES = [
    "minor",
    "diminished",
    "augmented",
    "minor",
    "major",
    "major",
    "diminished"
]

# Simplified harmonic functions in major keys.
MAJOR_HARMONIC_FUNCTIONS = {
    1: "tonic",
    2: "predominant",
    3: "tonic",
    4: "predominant",
    5: "dominant",
    6: "tonic",
    7: "dominant"
}


# Simplified harmonic functions in natural minor keys.
MINOR_HARMONIC_FUNCTIONS = {
    1: "tonic",
    2: "predominant",
    3: "tonic",
    4: "predominant",
    5: "dominant",
    6: "tonic",
    7: "dominant"
}


# Weighted chord transitions for major keys.
MAJOR_CHORD_TRANSITIONS = {
    1: {1: 5, 2: 20, 3: 5, 4: 25, 5: 25, 6: 15, 7: 5},
    2: {1: 5, 2: 5, 3: 0, 4: 10, 5: 65, 6: 5, 7: 10},
    3: {1: 5, 2: 10, 3: 5, 4: 20, 5: 5, 6: 50, 7: 5},
    4: {1: 20, 2: 15, 3: 5, 4: 5, 5: 40, 6: 10, 7: 5},
    5: {1: 65, 2: 0, 3: 0, 4: 5, 5: 10, 6: 20, 7: 0},
    6: {1: 10, 2: 30, 3: 5, 4: 30, 5: 15, 6: 5, 7: 5},
    7: {1: 80, 2: 0, 3: 5, 4: 0, 5: 10, 6: 5, 7: 0}
}


# Weighted chord transitions for natural minor keys.
MINOR_CHORD_TRANSITIONS = {
    1: {1: 5, 2: 10, 3: 15, 4: 25, 5: 20, 6: 15, 7: 10},
    2: {1: 5, 2: 5, 3: 0, 4: 15, 5: 60, 6: 10, 7: 5},
    3: {1: 15, 2: 5, 3: 5, 4: 15, 5: 5, 6: 25, 7: 30},
    4: {1: 20, 2: 10, 3: 5, 4: 5, 5: 40, 6: 10, 7: 10},
    5: {1: 60, 2: 0, 3: 5, 4: 10, 5: 5, 6: 15, 7: 5},
    6: {1: 15, 2: 20, 3: 20, 4: 20, 5: 10, 6: 5, 7: 10},
    7: {1: 35, 2: 0, 3: 40, 4: 5, 5: 5, 6: 10, 7: 5}
}


# Cadential harmonic patterns for major keys.
MAJOR_CADENCE_PATTERNS = {
    "authentic": [
        [5, 1]
    ],
    "half": [
        [1, 5],
        [2, 5],
        [4, 5],
        [6, 5]
    ],
    "plagal": [
        [4, 1]
    ],
    "deceptive": [
        [5, 6]
    ]
}


# Cadential harmonic patterns for natural minor keys.
MINOR_CADENCE_PATTERNS = {
    "authentic": [
        [5, 1]
    ],
    "half": [
        [1, 5],
        [2, 5],
        [4, 5],
        [6, 5]
    ],
    "plagal": [
        [4, 1]
    ],
    "deceptive": [
        [5, 6]
    ]
}


def get_diatonic_chord_identity(
    root,
    degree,
    scale_type="major"
):
    """
    Return the root and quality of a diatonic chord.
    """

    if not isinstance(degree, int) or isinstance(degree, bool):
        raise ValueError(
            "Scale degree must be an integer."
        )

    if not 1 <= degree <= 7:
        raise ValueError(
            "Scale degree must be between 1 and 7."
        )

    if scale_type == "major":
        scale = major_scale(root)
        qualities = MAJOR_CHORD_QUALITIES

    elif scale_type == "minor":
        scale = natural_minor_scale(root)
        qualities = MINOR_CHORD_QUALITIES

    elif scale_type == "harmonic_minor":
        scale = harmonic_minor_scale(root)
        qualities = HARMONIC_MINOR_CHORD_QUALITIES

    else:
        raise ValueError(
            "Scale type must be major, minor, "
            "or harmonic_minor."
        )

    chord_root = scale.get_notes()[degree - 1]
    chord_type = qualities[degree - 1]

    return chord_root, chord_type


def get_diatonic_chord(
    root,
    degree,
    scale_type="major",
    start_beat=0.0,
    duration=4.0,
    octave=4
):
    """
    Construct a diatonic triad using its
    harmonic identity.
    """

    chord_root, chord_type = get_diatonic_chord_identity(
        root=root,
        degree=degree,
        scale_type=scale_type
    )

    return build_chord(
        root=chord_root,
        chord_type=chord_type,
        start_beat=start_beat,
        duration=duration,
        octave=octave
    )




def get_diatonic_chords(
    root,
    scale_type="major",
    octave=4
):
    """
    Generate all seven diatonic triads in a key.

    Returns:
        A dictionary mapping scale degrees to chords.
    """
    chords = {}

    for degree in range(1, 8):
        chords[degree] = get_diatonic_chord(
            root=root,
            degree=degree,
            scale_type=scale_type,
            octave=octave
        )

    return chords



def get_harmonic_function(degree, scale_type="major"):
    """
    Return the harmonic function of a scale degree.

    Returns:
        "tonic", "predominant", or "dominant".
    """
    if not isinstance(degree, int) or isinstance(degree, bool):
        raise ValueError("Scale degree must be an integer.")

    if not 1 <= degree <= 7:
        raise ValueError("Scale degree must be between 1 and 7.")

    if scale_type == "major":
        return MAJOR_HARMONIC_FUNCTIONS[degree]

    elif scale_type == "minor":
        return MINOR_HARMONIC_FUNCTIONS[degree]

    else:
        raise ValueError("Scale type must be major or minor.")


def get_transition_weights(degree, scale_type="major"):
    """
    Return the transition weights for a given scale degree.

    Returns:
        A dictionary mapping possible next scale degrees
        to their selection weights.
    """
    if not isinstance(degree, int) or isinstance(degree, bool):
        raise ValueError("Scale degree must be an integer.")

    if not 1 <= degree <= 7:
        raise ValueError("Scale degree must be between 1 and 7.")

    if scale_type == "major":
        return MAJOR_CHORD_TRANSITIONS[degree].copy()

    elif scale_type == "minor":
        return MINOR_CHORD_TRANSITIONS[degree].copy()

    else:
        raise ValueError("Scale type must be major or minor.")


def choose_next_chord(degree, scale_type="major"):
    """
    Choose the next chord degree using weighted
    harmonic transition probabilities.

    Returns:
        An integer representing the next scale degree.
    """
    transition_weights = get_transition_weights(
        degree, scale_type
    )

    degrees = list(transition_weights.keys())
    weights = list(transition_weights.values())

    next_degree = random.choices(
        degrees,
        weights=weights,
        k=1
    )[0]

    return next_degree


def get_cadence_patterns(cadence_type, scale_type="major"):
    """
    Return the available harmonic patterns for
    a specified cadence type and scale type.
    """
    if scale_type == "major":
        patterns = MAJOR_CADENCE_PATTERNS

    elif scale_type == "minor":
        patterns = MINOR_CADENCE_PATTERNS

    else:
        raise ValueError("Scale type must be major or minor.")

    if cadence_type not in patterns:
        raise ValueError(f"Invalid cadence type: {cadence_type}")

    return [pattern.copy() for pattern in patterns[cadence_type]]


def choose_cadence_pattern(
    cadence_type,
    scale_type="major",
    previous_degree=None
):
    """
    Select a cadence pattern based on the
    preceding harmonic context.
    """
    patterns = get_cadence_patterns(
        cadence_type,
        scale_type
    )

    if previous_degree is None:
        return random.choice(patterns)

    transition_weights = get_transition_weights(
        previous_degree,
        scale_type
    )

    weights = []

    for pattern in patterns:
        first_degree = pattern[0]
        weight = transition_weights.get(first_degree, 0)
        weights.append(weight)

    if sum(weights) == 0:
        raise ValueError(
            "No cadence pattern is compatible "
            "with the previous chord."
        )

    return random.choices(
        patterns,
        weights=weights,
        k=1
    )[0]



def build_reachability_table(
    target_degree,
    max_steps,
    scale_type="major"
):
    """
    Determine which scale degrees can reach a
    target degree in an exact number of transitions.

    Returns:
        A list of dictionaries containing
        Boolean reachability values.
    """
    if (
        not isinstance(target_degree, int)
        or isinstance(target_degree, bool)
        or not 1 <= target_degree <= 7
    ):
        raise ValueError(
            "Target degree must be an integer between 1 and 7."
        )

    if (
        not isinstance(max_steps, int)
        or isinstance(max_steps, bool)
        or max_steps < 0
    ):
        raise ValueError(
            "Maximum steps must be a nonnegative integer."
        )

    if scale_type not in ["major", "minor"]:
        raise ValueError(
            "Scale type must be major or minor."
        )

    table = []

    # Base case: zero transitions remaining.
    base_case = {
        degree: degree == target_degree
        for degree in range(1, 8)
    }

    table.append(base_case)

    # Build solutions using previous solutions.
    for steps in range(1, max_steps + 1):

        current_row = {}

        for degree in range(1, 8):

            weights = get_transition_weights(
                degree,
                scale_type
            )

            current_row[degree] = any(
                weight > 0
                and table[steps - 1][next_degree]
                for next_degree, weight in weights.items()
            )

        table.append(current_row)

    return table


def generate_path_to_degree(
    start_degree,
    target_degree,
    length,
    scale_type="major"
):
    """
    Generate a weighted harmonic sequence that begins
    and ends on specified scale degrees.

    Length includes both the starting and ending chords.
    """
    if (
        not isinstance(start_degree, int)
        or isinstance(start_degree, bool)
        or not 1 <= start_degree <= 7
    ):
        raise ValueError(
            "Starting degree must be an integer between 1 and 7."
        )

    if (
        not isinstance(length, int)
        or isinstance(length, bool)
        or length < 1
    ):
        raise ValueError(
            "Length must be a positive integer."
        )

    table = build_reachability_table(
        target_degree=target_degree,
        max_steps=length - 1,
        scale_type=scale_type
    )

    if not table[length - 1][start_degree]:
        raise ValueError(
            "Target degree cannot be reached "
            "within the specified length."
        )

    degrees = [start_degree]

    while len(degrees) < length:

        current_degree = degrees[-1]
        remaining_steps = length - len(degrees) - 1

        transition_weights = get_transition_weights(
            current_degree,
            scale_type
        )

        candidates = []
        weights = []

        for next_degree, weight in transition_weights.items():

            if (
                weight > 0
                and table[remaining_steps][next_degree]
            ):
                candidates.append(next_degree)
                weights.append(weight)

        next_degree = random.choices(
            candidates,
            weights=weights,
            k=1
        )[0]

        degrees.append(next_degree)

    return degrees


def generate_cadential_sequence(
    length=8,
    scale_type="major",
    start_degree=1,
    cadence_type="authentic"
):
    """
    Generate a harmonic sequence that begins on a
    specified degree and ends with a planned
    cadential pattern.
    """
    if (
        not isinstance(length, int)
        or isinstance(length, bool)
        or length < 2
    ):
        raise ValueError(
            "Cadential sequence length must be at least 2."
        )

    if (
        not isinstance(start_degree, int)
        or isinstance(start_degree, bool)
        or not 1 <= start_degree <= 7
    ):
        raise ValueError(
            "Starting degree must be an integer between 1 and 7."
        )

    patterns = get_cadence_patterns(
        cadence_type,
        scale_type
    )

    valid_patterns = []

    for pattern in patterns:

        path_length = length - len(pattern) + 1

        if path_length < 1:
            continue

        table = build_reachability_table(
            target_degree=pattern[0],
            max_steps=path_length - 1,
            scale_type=scale_type
        )

        if not table[path_length - 1][start_degree]:
            continue

        # Verify transitions within the cadence itself.
        if not all(
            get_transition_weights(current, scale_type)[following] > 0
            for current, following in zip(pattern, pattern[1:])
        ):
            continue

        valid_patterns.append(pattern)

    if not valid_patterns:
        raise ValueError(
            "No compatible cadence can be reached "
            "within the specified length."
        )

    cadence = random.choice(valid_patterns)

    path_length = length - len(cadence) + 1

    degrees = generate_path_to_degree(
        start_degree=start_degree,
        target_degree=cadence[0],
        length=path_length,
        scale_type=scale_type
    )

    degrees.extend(cadence[1:])

    return degrees



def get_cadence_bass_constraints(
    root,
    degrees,
    scale_type="major",
    cadence_type="authentic"
):
    """
    Generate bass pitch-class constraints for
    the ending of a harmonic progression.

    Dictionary keys represent chord indices.
    Dictionary values represent required bass
    pitch classes.
    """
    if scale_type == "major":
        scale = major_scale(root)

    elif scale_type == "minor":
        scale = natural_minor_scale(root)

    else:
        raise ValueError(
            "Scale type must be major or minor."
        )

    patterns = get_cadence_patterns(
        cadence_type,
        scale_type
    )

    # Verify that the progression actually ends
    # with the requested cadence pattern.
    if not any(
        len(degrees) >= len(pattern)
        and list(degrees[-len(pattern):]) == pattern
        for pattern in patterns
    ):
        raise ValueError(
            "Progression does not end with "
            "the requested cadence pattern."
        )

    scale_notes = scale.get_notes()

    # Determine which chords require root position.
    if cadence_type == "half":

        constrained_indices = [
            len(degrees) - 1
        ]

    else:

        constrained_indices = [
            len(degrees) - 2,
            len(degrees) - 1
        ]

    bass_constraints = {}

    for index in constrained_indices:

        degree = degrees[index]

        chord_root = scale_notes[degree - 1]

        pitch_class = NOTE_NAMES.index(chord_root)

        bass_constraints[index] = pitch_class

    return bass_constraints


def get_contextual_scale_types(
    degrees,
    scale_type="major",
    cadence_type=None,
    raise_leading_tone=True
):
    """
    Determine the appropriate scale type for each
    chord based on its harmonic context.
    """

    if scale_type not in [
        "major",
        "minor",
        "harmonic_minor"
    ]:
        raise ValueError("Invalid scale type.")

    # Validate every scale degree.
    for degree in degrees:

        if (
            not isinstance(degree, int)
            or isinstance(degree, bool)
            or not 1 <= degree <= 7
        ):
            raise ValueError(
                "Scale degrees must be integers "
                "between 1 and 7."
            )

    # Initially, every chord uses the base scale.
    scale_types = [scale_type] * len(degrees)

    # Validate the requested cadence.
    if cadence_type is not None:

        cadence_scale = (
            "minor"
            if scale_type == "harmonic_minor"
            else scale_type
        )

        patterns = get_cadence_patterns(
            cadence_type,
            cadence_scale
        )

        if not any(
            len(degrees) >= len(pattern)
            and list(degrees[-len(pattern):]) == pattern
            for pattern in patterns
        ):
            raise ValueError(
                "Progression does not end with "
                "the requested cadence pattern."
            )

    # Contextual alterations are only needed
    # when the base scale is natural minor.
    if scale_type != "minor":
        return scale_types

    # Allow natural minor to remain unchanged.
    if not raise_leading_tone:
        return scale_types

    # Authentic and deceptive cadences use
    # a major dominant as the penultimate chord.
    if cadence_type in ["authentic", "deceptive"]:

        scale_types[-2] = "harmonic_minor"

    # A half cadence ends on a major dominant.
    elif cadence_type == "half":

        scale_types[-1] = "harmonic_minor"

    return scale_types

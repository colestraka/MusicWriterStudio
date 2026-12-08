
from music.notes import NOTE_NAMES

from music.chords import CHORD_INTERVALS

from music.voicing import (
    get_doubled_pitch_classes,
    is_complete_chord_voicing,
    has_voice_crossing,
    is_valid_satb_voicing
)


# Default doubling penalties for tonal harmony.

ROOT_POSITION_DOUBLING_PENALTIES = {
    0: 0,
    1: 2,
    2: 1
}

FIRST_INVERSION_DOUBLING_PENALTIES = {
    0: 0,
    1: 0,
    2: 0
}

SECOND_INVERSION_DOUBLING_PENALTIES = {
    0: 2,
    1: 2,
    2: 0
}

DIMINISHED_DOUBLING_PENALTIES = {
    0: 2,
    1: 0,
    2: 2
}

LEADING_TONE_DOUBLING_PENALTY = 10


def get_chord_tone_pitch_classes(root, chord_type):
    """
    Return chord-tone pitch classes in their
    theoretical order: root, third, fifth,
    and seventh when applicable.
    """

    if root not in NOTE_NAMES:

        raise ValueError(f"Invalid root note: {root}")

    if chord_type not in CHORD_INTERVALS:

        raise ValueError(
            f"Invalid chord type: {chord_type}"
        )

    root_pitch_class = NOTE_NAMES.index(root)

    return [
        (root_pitch_class + interval) % 12
        for interval in CHORD_INTERVALS[chord_type]
    ]


def get_voicing_inversion(voicing, root, chord_type):
    """
    Determine the inversion of a chord using
    the lowest sounding pitch.
    """

    if not voicing:

        raise ValueError("Voicing cannot be empty.")

    chord_tones = get_chord_tone_pitch_classes(
        root,
        chord_type
    )

    bass_note = min(
        voicing,
        key=lambda note: note.pitch
    )

    bass_pitch_class = bass_note.pitch % 12

    if bass_pitch_class not in chord_tones:

        raise ValueError(
            "Bass note is not a chord tone."
        )

    return chord_tones.index(bass_pitch_class)


def get_doubling_penalties(chord_type, inversion):
    """
    Return the default doubling penalty for
    each chord-tone index.
    """

    if chord_type not in CHORD_INTERVALS:

        raise ValueError(
            f"Invalid chord type: {chord_type}"
        )

    chord_size = len(CHORD_INTERVALS[chord_type])

    if (
        not isinstance(inversion, int)
        or isinstance(inversion, bool)
        or not 0 <= inversion < chord_size
    ):

        raise ValueError("Invalid inversion.")

    # Complete seventh chords require no doubling.
    if chord_size == 4:

        return {}

    # Prefer doubling the bass in second inversion.
    if inversion == 2:

        return SECOND_INVERSION_DOUBLING_PENALTIES.copy()

    # Prefer doubling the third of diminished triads.
    if chord_type == "diminished":

        return DIMINISHED_DOUBLING_PENALTIES.copy()

    if inversion == 0:

        return ROOT_POSITION_DOUBLING_PENALTIES.copy()

    return FIRST_INVERSION_DOUBLING_PENALTIES.copy()


def evaluate_doubling(
    voicing,
    root,
    chord_type,
    leading_tone_pitch_class=None
):
    """
    Evaluate the doubling of a valid SATB voicing.

    Lower penalties indicate more desirable
    doubling choices.

    Leading-tone information is optional.
    """

    if len(voicing) != 4:

        raise ValueError(
            "Doubling evaluation requires "
            "exactly four notes."
        )

    chord_tones = get_chord_tone_pitch_classes(
        root,
        chord_type
    )

    if leading_tone_pitch_class is not None:

        if (
            not isinstance(leading_tone_pitch_class, int)
            or isinstance(leading_tone_pitch_class, bool)
            or not 0 <= leading_tone_pitch_class <= 11
        ):

            raise ValueError(
                "Leading-tone pitch class must be "
                "an integer between 0 and 11."
            )

    if has_voice_crossing(voicing):

        raise ValueError(
            "Voicing contains voice crossing."
        )

    if not is_valid_satb_voicing(voicing):

        raise ValueError(
            "Voicing violates SATB range or spacing."
        )

    voicing_pitch_classes = {
        note.pitch % 12
        for note in voicing
    }

    if voicing_pitch_classes != set(chord_tones):

        raise ValueError(
            "Voicing does not contain the "
            "required chord tones."
        )

    doubled_pitch_classes = (
        get_doubled_pitch_classes(voicing)
    )

    # Complete seventh chords have no doubled tones.
    if len(chord_tones) == 4:

        return 0

    inversion = get_voicing_inversion(
        voicing,
        root,
        chord_type
    )

    penalties = get_doubling_penalties(
        chord_type,
        inversion
    )

    total_penalty = 0

    for pitch_class in doubled_pitch_classes:

        chord_tone_index = chord_tones.index(
            pitch_class
        )

        total_penalty += penalties[chord_tone_index]

        if pitch_class == leading_tone_pitch_class:

            total_penalty += (
                LEADING_TONE_DOUBLING_PENALTY
            )

    return total_penalty


# Leading-tone resolution penalties.

LEADING_TONE_RESOLUTION_PENALTIES = {
    "resolved": 0,
    "retained": 0,
    "frustrated": 2,
    "unresolved_inner": 6,
    "unresolved_outer": 10
}


def get_leading_tone_pitch_class(tonic):
    """
    Return the pitch class one semitone below
    the specified tonic.
    """

    if tonic not in NOTE_NAMES:

        raise ValueError(
            f"Invalid tonic: {tonic}"
        )

    tonic_pitch_class = NOTE_NAMES.index(tonic)

    return (tonic_pitch_class - 1) % 12


def validate_satb_transition(
    previous_chord,
    current_chord
):
    """
    Validate the individual SATB voicings
    involved in a chord transition.
    """

    for label, chord in [
        ("Previous", previous_chord),
        ("Current", current_chord)
    ]:

        if len(chord) != 4:

            raise ValueError(
                f"{label} chord must contain "
                "exactly four notes."
            )

        if has_voice_crossing(chord):

            raise ValueError(
                f"{label} chord contains "
                "voice crossing."
            )

        if not is_valid_satb_voicing(chord):

            raise ValueError(
                f"{label} chord violates "
                "SATB range or spacing."
            )


def get_leading_tone_resolutions(
    previous_chord,
    current_chord,
    leading_tone_pitch_class,
    allow_retention=False,
    allow_frustrated=False
):
    """
    Examine the movement of every leading tone
    between two ordered SATB voicings.

    Return resolution information for each
    voice containing the leading tone.
    """

    validate_satb_transition(
        previous_chord,
        current_chord
    )

    if (
        not isinstance(leading_tone_pitch_class, int)
        or isinstance(leading_tone_pitch_class, bool)
        or not 0 <= leading_tone_pitch_class <= 11
    ):

        raise ValueError(
            "Leading-tone pitch class must be "
            "an integer between 0 and 11."
        )

    if not isinstance(allow_retention, bool):

        raise ValueError(
            "Allow retention must be a boolean."
        )

    if not isinstance(allow_frustrated, bool):

        raise ValueError(
            "Allow frustrated must be a boolean."
        )

    voices = [
        "bass",
        "tenor",
        "alto",
        "soprano"
    ]

    resolutions = {}

    for voice, previous_note, current_note in zip(
        voices,
        previous_chord,
        current_chord
    ):

        if (
            previous_note.pitch % 12
            != leading_tone_pitch_class
        ):
            continue

        movement = (
            current_note.pitch
            - previous_note.pitch
        )

        if movement == 1:

            status = "resolved"

        elif movement == 0 and allow_retention:

            status = "retained"

        elif (
            movement == -4
            and allow_frustrated
            and voice in ["tenor", "alto"]
        ):

            status = "frustrated"

        elif voice in ["tenor", "alto"]:

            status = "unresolved_inner"

        else:

            status = "unresolved_outer"

        resolutions[voice] = {
            "previous_pitch": previous_note.pitch,
            "current_pitch": current_note.pitch,
            "movement": movement,
            "status": status,
            "penalty": (
                LEADING_TONE_RESOLUTION_PENALTIES[
                    status
                ]
            )
        }

    return resolutions


def evaluate_leading_tone_resolution(
    previous_chord,
    current_chord,
    leading_tone_pitch_class,
    allow_retention=False,
    allow_frustrated=False
):
    """
    Return the total penalty for leading-tone
    resolution across a chord transition.
    """

    resolutions = get_leading_tone_resolutions(
        previous_chord,
        current_chord,
        leading_tone_pitch_class,
        allow_retention=allow_retention,
        allow_frustrated=allow_frustrated
    )

    return sum(
        resolution["penalty"]
        for resolution in resolutions.values()
    )


# Chordal seventh resolution penalties.

CHORDAL_SEVENTH_RESOLUTION_PENALTIES = {
    "resolved": 0,
    "retained": 0,
    "unresolved_inner": 6,
    "unresolved_outer": 10
}


def get_chordal_seventh_pitch_class(
    root,
    chord_type
):
    """
    Return the pitch class of the seventh
    of a seventh chord.

    Return None for triads.
    """

    chord_tones = get_chord_tone_pitch_classes(
        root,
        chord_type
    )

    if len(chord_tones) == 3:

        return None

    return chord_tones[3]


def get_chordal_seventh_resolutions(
    previous_chord,
    current_chord,
    seventh_pitch_class,
    allow_retention=False,
    target_pitch_class=None
):
    """
    Examine the resolution of each chordal
    seventh between two ordered SATB voicings.

    A seventh normally resolves downward
    by one or two semitones.

    An optional target pitch class can specify
    the exact expected destination.
    """

    validate_satb_transition(
        previous_chord,
        current_chord
    )

    if (
        not isinstance(seventh_pitch_class, int)
        or isinstance(seventh_pitch_class, bool)
        or not 0 <= seventh_pitch_class <= 11
    ):

        raise ValueError(
            "Seventh pitch class must be "
            "an integer between 0 and 11."
        )

    if not isinstance(allow_retention, bool):

        raise ValueError(
            "Allow retention must be a boolean."
        )

    if target_pitch_class is not None:

        if (
            not isinstance(target_pitch_class, int)
            or isinstance(target_pitch_class, bool)
            or not 0 <= target_pitch_class <= 11
        ):

            raise ValueError(
                "Target pitch class must be "
                "an integer between 0 and 11."
            )

        valid_targets = {
            (seventh_pitch_class - 1) % 12,
            (seventh_pitch_class - 2) % 12
        }

        if target_pitch_class not in valid_targets:

            raise ValueError(
                "Target pitch class must be "
                "a descending half or whole step."
            )

    voices = [
        "bass",
        "tenor",
        "alto",
        "soprano"
    ]

    resolutions = {}

    for voice, previous_note, current_note in zip(
        voices,
        previous_chord,
        current_chord
    ):

        if (
            previous_note.pitch % 12
            != seventh_pitch_class
        ):

            continue

        movement = (
            current_note.pitch
            - previous_note.pitch
        )

        correct_target = (
            target_pitch_class is None
            or current_note.pitch % 12
            == target_pitch_class
        )

        if (
            movement in [-1, -2]
            and correct_target
        ):

            status = "resolved"

        elif (
            movement == 0
            and allow_retention
        ):

            status = "retained"

        elif voice in ["tenor", "alto"]:

            status = "unresolved_inner"

        else:

            status = "unresolved_outer"

        resolutions[voice] = {
            "previous_pitch": previous_note.pitch,
            "current_pitch": current_note.pitch,
            "movement": movement,
            "status": status,
            "penalty": (
                CHORDAL_SEVENTH_RESOLUTION_PENALTIES[
                    status
                ]
            )
        }

    return resolutions


def evaluate_chordal_seventh_resolution(
    previous_chord,
    current_chord,
    seventh_pitch_class,
    allow_retention=False,
    target_pitch_class=None
):
    """
    Return the total chordal seventh
    resolution penalty for a transition.
    """

    resolutions = get_chordal_seventh_resolutions(
        previous_chord,
        current_chord,
        seventh_pitch_class,
        allow_retention=allow_retention,
        target_pitch_class=target_pitch_class
    )

    return sum(
        resolution["penalty"]
        for resolution in resolutions.values()
    )


# Parallel interval penalties.

PARALLEL_INTERVAL_PENALTIES = {
    "parallel_fifths": 12,
    "parallel_octaves": 15,
    "parallel_unisons": 15
}


def get_motion_type(
    previous_lower_pitch,
    previous_upper_pitch,
    current_lower_pitch,
    current_upper_pitch
):
    """
    Classify the contrapuntal motion between
    two voices.
    """

    pitches = [
        previous_lower_pitch,
        previous_upper_pitch,
        current_lower_pitch,
        current_upper_pitch
    ]

    for pitch in pitches:

        if (
            not isinstance(pitch, int)
            or isinstance(pitch, bool)
            or not 0 <= pitch <= 127
        ):

            raise ValueError(
                "Pitches must be integers "
                "between 0 and 127."
            )

    lower_movement = (
        current_lower_pitch
        - previous_lower_pitch
    )

    upper_movement = (
        current_upper_pitch
        - previous_upper_pitch
    )

    if (
        lower_movement == 0
        and upper_movement == 0
    ):

        return "stationary"

    if (
        lower_movement == 0
        or upper_movement == 0
    ):

        return "oblique"

    if lower_movement * upper_movement < 0:

        return "contrary"

    if lower_movement == upper_movement:

        return "parallel"

    return "similar"


def get_voice_pair_movements(
    previous_chord,
    current_chord
):
    """
    Return interval and movement information
    for all six SATB voice pairs.
    """

    validate_satb_transition(
        previous_chord,
        current_chord
    )

    voices = [
        "bass",
        "tenor",
        "alto",
        "soprano"
    ]

    movements = {}

    for lower_index in range(len(voices)):

        for upper_index in range(
            lower_index + 1,
            len(voices)
        ):

            previous_lower = (
                previous_chord[lower_index].pitch
            )

            previous_upper = (
                previous_chord[upper_index].pitch
            )

            current_lower = (
                current_chord[lower_index].pitch
            )

            current_upper = (
                current_chord[upper_index].pitch
            )

            previous_interval = (
                previous_upper - previous_lower
            )

            current_interval = (
                current_upper - current_lower
            )

            lower_movement = (
                current_lower - previous_lower
            )

            upper_movement = (
                current_upper - previous_upper
            )

            motion_type = get_motion_type(
                previous_lower,
                previous_upper,
                current_lower,
                current_upper
            )

            voice_pair = (
                voices[lower_index],
                voices[upper_index]
            )

            movements[voice_pair] = {
                "previous_interval": previous_interval,
                "current_interval": current_interval,
                "previous_interval_class": (
                    previous_interval % 12
                ),
                "current_interval_class": (
                    current_interval % 12
                ),
                "lower_movement": lower_movement,
                "upper_movement": upper_movement,
                "motion_type": motion_type
            }

    return movements


def get_parallel_interval_violations(
    previous_chord,
    current_chord
):
    """
    Detect parallel perfect fifths, octaves,
    and unisons across all SATB voice pairs.

    Compound perfect intervals are included.
    """

    movements = get_voice_pair_movements(
        previous_chord,
        current_chord
    )

    violations = {}

    for voice_pair, information in movements.items():

        motion_type = information["motion_type"]

        # Both voices must move in the same direction.
        if motion_type not in ["parallel", "similar"]:

            continue

        previous_interval = (
            information["previous_interval"]
        )

        current_interval = (
            information["current_interval"]
        )

        previous_class = (
            information["previous_interval_class"]
        )

        current_class = (
            information["current_interval_class"]
        )

        violation_type = None

        # Perfect fifths and compound fifths.
        if (
            previous_class == 7
            and current_class == 7
        ):

            violation_type = "parallel_fifths"

        # Perfect unisons.
        elif (
            previous_interval == 0
            and current_interval == 0
        ):

            violation_type = "parallel_unisons"

        # Octaves, compound octaves, and
        # transitions between unisons and octaves.
        elif (
            previous_class == 0
            and current_class == 0
        ):

            violation_type = "parallel_octaves"

        if violation_type is not None:

            violations[voice_pair] = {
                **information,
                "violation_type": violation_type,
                "penalty": (
                    PARALLEL_INTERVAL_PENALTIES[
                        violation_type
                    ]
                )
            }

    return violations


def has_parallel_intervals(
    previous_chord,
    current_chord
):
    """
    Return whether the transition contains
    prohibited parallel perfect intervals.
    """

    return bool(
        get_parallel_interval_violations(
            previous_chord,
            current_chord
        )
    )


def evaluate_parallel_intervals(
    previous_chord,
    current_chord
):
    """
    Return the combined penalty for all
    prohibited parallel perfect intervals.
    """

    violations = get_parallel_interval_violations(
        previous_chord,
        current_chord
    )

    return sum(
        violation["penalty"]
        for violation in violations.values()
    )


# Direct interval penalties.

DIRECT_INTERVAL_PENALTIES = {
    "direct_fifths": 6,
    "direct_octaves": 8
}


def get_direct_interval_violations(
    previous_chord,
    current_chord
):
    """
    Detect direct perfect fifths and octaves
    between the bass and soprano.

    A violation occurs when the outer voices
    move in similar motion into a perfect
    interval and the soprano moves by leap.
    """

    movements = get_voice_pair_movements(
        previous_chord,
        current_chord
    )

    voice_pair = ("bass", "soprano")

    information = movements[voice_pair]

    # Direct intervals require similar motion.
    if information["motion_type"] != "similar":

        return {}

    previous_class = (
        information["previous_interval_class"]
    )

    current_class = (
        information["current_interval_class"]
    )

    current_interval = (
        information["current_interval"]
    )

    soprano_movement = (
        information["upper_movement"]
    )

    # Avoid counting parallel intervals twice.
    if previous_class == current_class:

        return {}

    # Allow stepwise soprano motion.
    if abs(soprano_movement) <= 2:

        return {}

    violation_type = None

    # Perfect fifths and compound fifths.
    if current_class == 7:

        violation_type = "direct_fifths"

    # Perfect octaves and compound octaves.
    elif (
        current_class == 0
        and current_interval > 0
    ):

        violation_type = "direct_octaves"

    # No prohibited direct interval.
    if violation_type is None:

        return {}

    return {
        voice_pair: {
            **information,
            "violation_type": violation_type,
            "penalty": DIRECT_INTERVAL_PENALTIES[
                violation_type
            ]
        }
    }


def has_direct_intervals(
    previous_chord,
    current_chord
):
    """
    Return whether a transition contains
    prohibited direct fifths or octaves.
    """

    return bool(
        get_direct_interval_violations(
            previous_chord,
            current_chord
        )
    )


def evaluate_direct_intervals(
    previous_chord,
    current_chord
):
    """
    Return the combined penalty for prohibited
    direct perfect intervals.
    """

    violations = get_direct_interval_violations(
        previous_chord,
        current_chord
    )

    return sum(
        violation["penalty"]
        for violation in violations.values()
    )


# ============================================================
# MELODIC MOVEMENT EVALUATION
# ============================================================

BASS_MOVEMENT_PENALTIES = {
    0: 0,
    1: 1,
    2: 1,
    3: 2,
    4: 2,
    5: 2,
    6: 6,
    7: 2,
    8: 4,
    9: 4,
    10: 8,
    11: 8,
    12: 4
}


UPPER_VOICE_MOVEMENT_PENALTIES = {
    0: 0,
    1: 1,
    2: 1,
    3: 2,
    4: 2,
    5: 3,
    6: 8,
    7: 4,
    8: 6,
    9: 6,
    10: 10,
    11: 10,
    12: 8
}


def classify_melodic_movement(semitones):
    """
    Classify melodic movement according to
    its absolute semitone distance.
    """

    if (
        not isinstance(semitones, int)
        or isinstance(semitones, bool)
        or not -127 <= semitones <= 127
    ):
        raise ValueError(
            "Movement must be an integer between "
            "-127 and 127."
        )

    distance = abs(semitones)

    if distance == 0:
        return "stationary"

    if distance <= 2:
        return "step"

    if distance <= 4:
        return "small_leap"

    if distance <= 7:
        return "moderate_leap"

    if distance <= 12:
        return "large_leap"

    return "excessive_leap"


def get_melodic_movement_penalty(
    semitones,
    voice
):
    """
    Return the penalty for a melodic movement
    in a particular SATB voice.
    """

    valid_voices = [
        "bass",
        "tenor",
        "alto",
        "soprano"
    ]

    if voice not in valid_voices:
        raise ValueError(
            f"Invalid voice: {voice}"
        )

    classify_melodic_movement(semitones)

    distance = abs(semitones)

    if voice == "bass":

        return BASS_MOVEMENT_PENALTIES.get(
            distance,
            12
        )

    return UPPER_VOICE_MOVEMENT_PENALTIES.get(
        distance,
        16
    )


def get_melodic_movements(
    previous_chord,
    current_chord
):
    """
    Analyze the melodic movement of each
    individual SATB voice.
    """

    validate_satb_transition(
        previous_chord,
        current_chord
    )

    voices = [
        "bass",
        "tenor",
        "alto",
        "soprano"
    ]

    movements = {}

    for voice, previous_note, current_note in zip(
        voices,
        previous_chord,
        current_chord
    ):

        movement = (
            current_note.pitch
            - previous_note.pitch
        )

        distance = abs(movement)

        if movement > 0:
            direction = "ascending"

        elif movement < 0:
            direction = "descending"

        else:
            direction = "stationary"

        movement_type = classify_melodic_movement(
            movement
        )

        penalty = get_melodic_movement_penalty(
            movement,
            voice
        )

        movements[voice] = {
            "previous_pitch": previous_note.pitch,
            "current_pitch": current_note.pitch,
            "movement": movement,
            "distance": distance,
            "direction": direction,
            "movement_type": movement_type,
            "penalty": penalty
        }

    return movements


def evaluate_melodic_movement(
    previous_chord,
    current_chord
):
    """
    Return the total melodic movement penalty
    across all four SATB voices.
    """

    movements = get_melodic_movements(
        previous_chord,
        current_chord
    )

    return sum(
        information["penalty"]
        for information in movements.values()
    )


# ============================================================
# COMBINED VOICE-LEADING SCORING
# ============================================================

from math import isfinite
from music.voicing import get_voice_overlaps


DEFAULT_VOICE_LEADING_WEIGHTS = {
    "melodic_movement": 1.0,
    "parallel_intervals": 1.0,
    "direct_intervals": 1.0,
    "voice_overlap": 1.0,
    "leading_tone_resolution": 1.0,
    "chordal_seventh_resolution": 1.0,
    "doubling": 1.0
}


VOICE_OVERLAP_BASE_PENALTY = 4


def get_voice_leading_weights(weights=None):
    """
    Return a validated copy of the default
    voice-leading weights, with optional overrides.
    """

    result = DEFAULT_VOICE_LEADING_WEIGHTS.copy()

    if weights is None:
        return result

    if not isinstance(weights, dict):
        raise ValueError(
            "Weights must be a dictionary."
        )

    for component, weight in weights.items():

        if component not in result:
            raise ValueError(
                f"Unknown scoring component: {component}"
            )

        if (
            not isinstance(weight, (int, float))
            or isinstance(weight, bool)
            or not isfinite(weight)
            or weight < 0
        ):
            raise ValueError(
                "Weights must be finite, "
                "nonnegative numbers."
            )

        result[component] = float(weight)

    return result


def evaluate_voice_overlap(
    previous_chord,
    current_chord
):
    """
    Evaluate overlap between adjacent voices.

    Each overlap receives a base penalty plus
    the distance of the overlap in semitones.
    """

    validate_satb_transition(
        previous_chord,
        current_chord
    )

    overlaps = get_voice_overlaps(
        previous_chord,
        current_chord
    )

    total_penalty = 0

    for violations in overlaps.values():

        for distance in violations.values():

            total_penalty += (
                VOICE_OVERLAP_BASE_PENALTY
                + distance
            )

    return total_penalty


def get_transition_score_breakdown(
    previous_chord,
    current_chord,
    leading_tone_pitch_class=None,
    seventh_pitch_class=None,
    allow_leading_tone_retention=False,
    allow_frustrated_leading_tone=False,
    allow_seventh_retention=False,
    seventh_target_pitch_class=None,
    weights=None
):
    """
    Evaluate a transition between two SATB
    voicings and return a detailed breakdown.

    Tendency-tone evaluations are optional
    and depend on the supplied harmonic context.
    """

    validate_satb_transition(
        previous_chord,
        current_chord
    )

    scoring_weights = get_voice_leading_weights(
        weights
    )

    for option in [
        allow_leading_tone_retention,
        allow_frustrated_leading_tone,
        allow_seventh_retention
    ]:

        if not isinstance(option, bool):
            raise ValueError(
                "Resolution options must be booleans."
            )

    if (
        seventh_target_pitch_class is not None
        and seventh_pitch_class is None
    ):
        raise ValueError(
            "A seventh target requires "
            "a chordal seventh pitch class."
        )

    raw_scores = {
        "melodic_movement":
            evaluate_melodic_movement(
                previous_chord,
                current_chord
            ),

        "parallel_intervals":
            evaluate_parallel_intervals(
                previous_chord,
                current_chord
            ),

        "direct_intervals":
            evaluate_direct_intervals(
                previous_chord,
                current_chord
            ),

        "voice_overlap":
            evaluate_voice_overlap(
                previous_chord,
                current_chord
            ),

        "leading_tone_resolution": 0,

        "chordal_seventh_resolution": 0
    }

    if leading_tone_pitch_class is not None:

        raw_scores["leading_tone_resolution"] = (
            evaluate_leading_tone_resolution(
                previous_chord,
                current_chord,
                leading_tone_pitch_class,
                allow_retention=(
                    allow_leading_tone_retention
                ),
                allow_frustrated=(
                    allow_frustrated_leading_tone
                )
            )
        )

    if seventh_pitch_class is not None:

        raw_scores["chordal_seventh_resolution"] = (
            evaluate_chordal_seventh_resolution(
                previous_chord,
                current_chord,
                seventh_pitch_class,
                allow_retention=(
                    allow_seventh_retention
                ),
                target_pitch_class=(
                    seventh_target_pitch_class
                )
            )
        )

    weighted_scores = {}

    for component, score in raw_scores.items():

        weighted_scores[component] = (
            score * scoring_weights[component]
        )

    total = sum(weighted_scores.values())

    return {
        "raw_scores": raw_scores,
        "weighted_scores": weighted_scores,
        "weights": scoring_weights,
        "total": total
    }


def evaluate_voice_leading(
    previous_chord,
    current_chord,
    leading_tone_pitch_class=None,
    seventh_pitch_class=None,
    allow_leading_tone_retention=False,
    allow_frustrated_leading_tone=False,
    allow_seventh_retention=False,
    seventh_target_pitch_class=None,
    weights=None
):
    """
    Return the combined weighted penalty
    for a transition between two SATB voicings.
    """

    breakdown = get_transition_score_breakdown(
        previous_chord,
        current_chord,
        leading_tone_pitch_class=(
            leading_tone_pitch_class
        ),
        seventh_pitch_class=seventh_pitch_class,
        allow_leading_tone_retention=(
            allow_leading_tone_retention
        ),
        allow_frustrated_leading_tone=(
            allow_frustrated_leading_tone
        ),
        allow_seventh_retention=(
            allow_seventh_retention
        ),
        seventh_target_pitch_class=(
            seventh_target_pitch_class
        ),
        weights=weights
    )

    return breakdown["total"]


def get_voicing_score_breakdown(
    voicing,
    root,
    chord_type,
    leading_tone_pitch_class=None,
    weights=None
):
    """
    Evaluate an individual chord voicing.

    Doubling is evaluated separately from
    transitions to prevent duplicate scoring.
    """

    scoring_weights = get_voice_leading_weights(
        weights
    )

    doubling_penalty = evaluate_doubling(
        voicing,
        root,
        chord_type,
        leading_tone_pitch_class
    )

    weighted_penalty = (
        doubling_penalty
        * scoring_weights["doubling"]
    )

    return {
        "raw_scores": {
            "doubling": doubling_penalty
        },
        "weighted_scores": {
            "doubling": weighted_penalty
        },
        "weights": scoring_weights,
        "total": weighted_penalty
    }


def evaluate_voicing(
    voicing,
    root,
    chord_type,
    leading_tone_pitch_class=None,
    weights=None
):
    """
    Return the combined weighted penalty
    for an individual chord voicing.
    """

    breakdown = get_voicing_score_breakdown(
        voicing,
        root,
        chord_type,
        leading_tone_pitch_class=(
            leading_tone_pitch_class
        ),
        weights=weights
    )

    return breakdown["total"]

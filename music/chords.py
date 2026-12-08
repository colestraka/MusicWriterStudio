
from music.notes import Note, NOTE_NAMES

from itertools import product

# Semitone intervals used to construct different chord types.


CHORD_INTERVALS = {
    # Triads
    "major": [0, 4, 7],
    "minor": [0, 3, 7],
    "diminished": [0, 3, 6],
    "augmented": [0, 4, 8],

    # Seventh chords
    "major7": [0, 4, 7, 11],
    "minor7": [0, 3, 7, 10],
    "dominant7": [0, 4, 7, 10],
    "diminished7": [0, 3, 6, 9],
    "half_diminished7": [0, 3, 6, 10]
}



def build_chord(
    root,
    chord_type,
    start_beat=0.0,
    duration=1.0,
    octave=4
):
    """
    Build a chord from a root note and chord type.

    Returns:
        A list of Note objects representing the chord.
    """

    if root not in NOTE_NAMES:
        raise ValueError(f"Invalid root note: {root}")

    if chord_type not in CHORD_INTERVALS:
        raise ValueError(f"Invalid chord type: {chord_type}")

    root_pitch = (octave + 1) * 12 + NOTE_NAMES.index(root)

    intervals = CHORD_INTERVALS[chord_type]

    chord_notes = []

    for interval in intervals:
        note = Note(
            pitch=root_pitch + interval,
            start_beat=start_beat,
            duration=duration
        )

        chord_notes.append(note)

    return chord_notes



def invert_chord(chord, inversion=1):
    """
    Create a chord inversion by moving the lowest
    note up one octave.

    Args:
        chord: A list of Note objects.
        inversion: Number of inversion steps.

    Returns:
        A new list of Note objects in the inverted position.
    """

    if not chord:
        raise ValueError("Chord cannot be empty.")

    if not isinstance(inversion, int) or isinstance(inversion, bool):
        raise ValueError("Inversion must be an integer.")

    if inversion < 0 or inversion >= len(chord):
        raise ValueError("Invalid inversion number.")

    # Sort notes from lowest pitch to highest
    inverted_chord = sorted(chord, key=lambda note: note.pitch)

    # Move the lowest note up an octave
    for _ in range(inversion):
        lowest_note = inverted_chord.pop(0)

        higher_note = lowest_note.transpose(12)

        inverted_chord.append(higher_note)

    return inverted_chord



def voice_leading_distance(chord1, chord2):
    """
    Calculate the total pitch movement between
    two chords with the same number of notes.
    """

    if len(chord1) != len(chord2):
        raise ValueError(
            "Chords must contain the same number of notes."
        )

    notes1 = sorted(chord1, key=lambda note: note.pitch)
    notes2 = sorted(chord2, key=lambda note: note.pitch)

    return sum(
        abs(note1.pitch - note2.pitch)
        for note1, note2 in zip(notes1, notes2)
    )


def fixed_voice_leading_distance(chord1, chord2):
    """
    Calculate pitch movement while preserving voice identity.

    Notes are compared by their original list positions,
    rather than being sorted by pitch.
    """

    if len(chord1) != len(chord2):
        raise ValueError(
            "Chords must contain the same number of notes."
        )

    return sum(
        abs(note1.pitch - note2.pitch)
        for note1, note2 in zip(chord1, chord2)
    )


def register_penalty(original_chord, candidate_chord):
    """
    Penalize octave arrangements that move too far
    from the original chord's overall register.
    """

    original_center = sum(
        note.pitch for note in original_chord
    ) / len(original_chord)

    candidate_center = sum(
        note.pitch for note in candidate_chord
    ) / len(candidate_chord)

    return abs(original_center - candidate_center)





def find_best_inversion(chord1, chord2):
    """
    Find the inversion of chord2 that produces
    the smallest voice-leading distance from chord1.

    Returns:
        best_chord: The best inversion of chord2.
        best_inversion: The inversion number.
        best_distance: The total pitch movement.
    """

    if len(chord1) != len(chord2):
        raise ValueError(
            "Chords must contain the same number of notes."
        )

    best_chord = None
    best_inversion = None
    best_distance = float("inf")

    # Test every possible inversion
    for inversion in range(len(chord2)):

        candidate = invert_chord(chord2, inversion)

        distance = voice_leading_distance(
            chord1,
            candidate
        )

        # Keep the inversion with the smallest distance
        if distance < best_distance:
            best_distance = distance
            best_chord = candidate
            best_inversion = inversion

    return best_chord, best_inversion, best_distance


def generate_octave_variations(chord, octave_range=1):
    """
    Generate octave variations of every note in a chord.

    Args:
        chord: A list of Note objects.
        octave_range: Number of octaves to explore
                      above and below each note.

    Returns:
        A list containing possible octave placements
        for each note.
    """

    if not chord:
        raise ValueError("Chord cannot be empty.")

    if not isinstance(octave_range, int) or isinstance(octave_range, bool):
        raise ValueError("Octave range must be an integer.")

    if octave_range < 0:
        raise ValueError("Octave range cannot be negative.")

    variations = []

    for note in chord:

        note_variations = []

        for octave in range(-octave_range, octave_range + 1):

            adjusted_note = note.transpose(octave * 12)

            note_variations.append(adjusted_note)

        variations.append(note_variations)

    return variations








def find_best_octave_arrangement(
    chord1,
    chord2,
    octave_range=1,
    register_weight=0.5,
    required_bass_pitch_class=None,
    required_soprano_pitch_class=None
):
    """
    Find the octave arrangement of chord2 that
    minimizes voice-leading distance and register
    displacement while satisfying optional bass
    and soprano constraints.
    """

    if not chord1 or not chord2:
        raise ValueError("Chords cannot be empty.")

    if len(chord1) != len(chord2):
        raise ValueError(
            "Chords must contain the same number of notes."
        )

    if register_weight < 0:
        raise ValueError(
            "Register weight cannot be negative."
        )

    chord_pitch_classes = {
        note.pitch % 12 for note in chord2
    }

    # Validate the bass constraint.
    if required_bass_pitch_class is not None:

        if (
            not isinstance(required_bass_pitch_class, int)
            or isinstance(required_bass_pitch_class, bool)
            or not 0 <= required_bass_pitch_class <= 11
        ):
            raise ValueError(
                "Required bass pitch class must be "
                "an integer between 0 and 11."
            )

        if required_bass_pitch_class not in chord_pitch_classes:
            raise ValueError(
                "Required bass pitch class is not "
                "present in the chord."
            )

    # Validate the soprano constraint.
    if required_soprano_pitch_class is not None:

        if (
            not isinstance(required_soprano_pitch_class, int)
            or isinstance(required_soprano_pitch_class, bool)
            or not 0 <= required_soprano_pitch_class <= 11
        ):
            raise ValueError(
                "Required soprano pitch class must be "
                "an integer between 0 and 11."
            )

        if required_soprano_pitch_class not in chord_pitch_classes:
            raise ValueError(
                "Required soprano pitch class is not "
                "present in the chord."
            )

    # Generate possible octave placements.
    variations = generate_octave_variations(
        chord2,
        octave_range
    )

    best_chord = None
    best_distance = float("inf")
    best_cost = float("inf")

    # Examine every possible octave arrangement.
    for combination in product(*variations):

        candidate = sorted(
            combination,
            key=lambda note: note.pitch
        )

        # Reject candidates with an incorrect bass.
        if required_bass_pitch_class is not None:

            if not has_bass_pitch_class(
                candidate,
                required_bass_pitch_class
            ):
                continue

        # Reject candidates with an incorrect soprano.
        if required_soprano_pitch_class is not None:

            if not has_soprano_pitch_class(
                candidate,
                required_soprano_pitch_class
            ):
                continue

        # Calculate voice-leading movement.
        distance = voice_leading_distance(
            chord1,
            candidate
        )

        # Calculate register displacement.
        penalty = register_penalty(
            chord2,
            candidate
        )

        # Calculate the combined cost.
        cost = distance + register_weight * penalty

        if cost < best_cost:

            best_cost = cost
            best_distance = distance
            best_chord = candidate

    if best_chord is None:
        raise ValueError(
            "No valid octave arrangement was found."
        )

    return best_chord, best_distance






def optimize_progression(
    progression,
    octave_range=1,
    register_weight=0.5,
    bass_constraints=None,
    soprano_constraints=None
):
    """
    Optimize voice leading throughout a chord progression
    while satisfying optional bass and soprano constraints.
    """

    if register_weight < 0:
        raise ValueError(
            "Register weight cannot be negative."
        )

    if bass_constraints is None:
        bass_constraints = {}

    if soprano_constraints is None:
        soprano_constraints = {}

    # Validate both types of outer-voice constraints.
    for constraint_name, constraints in [
        ("Bass", bass_constraints),
        ("Soprano", soprano_constraints)
    ]:

        if not isinstance(constraints, dict):
            raise ValueError(
                f"{constraint_name} constraints "
                "must be a dictionary."
            )

        for index, pitch_class in constraints.items():

            if (
                not isinstance(index, int)
                or isinstance(index, bool)
                or not 0 <= index < len(progression)
            ):
                raise ValueError(
                    f"{constraint_name} constraint "
                    "index is out of range."
                )

            if (
                not isinstance(pitch_class, int)
                or isinstance(pitch_class, bool)
                or not 0 <= pitch_class <= 11
            ):
                raise ValueError(
                    f"{constraint_name} pitch class "
                    "must be an integer between 0 and 11."
                )

            chord_pitch_classes = {
                note.pitch % 12
                for note in progression[index]
            }

            if pitch_class not in chord_pitch_classes:
                raise ValueError(
                    f"Required {constraint_name.lower()} "
                    f"pitch class is not present in chord {index}."
                )

    if not progression:
        return []

    # Prepare the first chord.
    first_chord = sorted(
        progression[0],
        key=lambda note: note.pitch
    )

    # Apply constraints to the first chord if necessary.
    if 0 in bass_constraints or 0 in soprano_constraints:

        first_chord, _ = find_best_octave_arrangement(
            first_chord,
            first_chord,
            octave_range=octave_range,
            register_weight=register_weight,
            required_bass_pitch_class=bass_constraints.get(0),
            required_soprano_pitch_class=soprano_constraints.get(0)
        )

    optimized = [first_chord]

    # Optimize the remaining chords.
    for index in range(1, len(progression)):

        previous_chord = optimized[-1]
        current_chord = progression[index]

        required_bass = bass_constraints.get(index)
        required_soprano = soprano_constraints.get(index)

        best_chord, distance = find_best_octave_arrangement(
            previous_chord,
            current_chord,
            octave_range=octave_range,
            register_weight=register_weight,
            required_bass_pitch_class=required_bass,
            required_soprano_pitch_class=required_soprano
        )

        optimized.append(best_chord)

    return optimized




def get_bass_pitch_class(chord):
    """
    Return the pitch class of the lowest note
    in a chord.

    Pitch classes range from 0 to 11.
    """
    if not chord:
        raise ValueError("Chord cannot be empty.")

    bass_note = min(
        chord,
        key=lambda note: note.pitch
    )

    return bass_note.pitch % 12


def has_bass_pitch_class(chord, pitch_class):
    """
    Determine whether a chord has the requested
    pitch class in the bass.
    """
    if (
        not isinstance(pitch_class, int)
        or isinstance(pitch_class, bool)
        or not 0 <= pitch_class <= 11
    ):
        raise ValueError(
            "Pitch class must be an integer between 0 and 11."
        )

    return get_bass_pitch_class(chord) == pitch_class


def get_soprano_pitch_class(chord):
    """
    Return the pitch class of the highest
    sounding note in a chord.
    """

    if not chord:
        raise ValueError("Chord cannot be empty.")

    soprano_note = max(
        chord,
        key=lambda note: note.pitch
    )

    return soprano_note.pitch % 12


def has_soprano_pitch_class(chord, pitch_class):
    """
    Determine whether a chord has the requested
    pitch class in its highest voice.
    """

    if (
        not isinstance(pitch_class, int)
        or isinstance(pitch_class, bool)
        or not 0 <= pitch_class <= 11
    ):
        raise ValueError(
            "Pitch class must be an integer "
            "between 0 and 11."
        )

    return (
        get_soprano_pitch_class(chord)
        == pitch_class
    )


def double_chord_tone(chord, pitch_class, octave_shift=1):
    """
    Return a new chord containing an additional
    instance of the requested chord tone.

    octave_shift determines the octave displacement
    of the duplicated note.
    """

    if not chord:
        raise ValueError("Chord cannot be empty.")

    if (
        not isinstance(pitch_class, int)
        or isinstance(pitch_class, bool)
        or not 0 <= pitch_class <= 11
    ):
        raise ValueError(
            "Pitch class must be an integer "
            "between 0 and 11."
        )

    if (
        not isinstance(octave_shift, int)
        or isinstance(octave_shift, bool)
    ):
        raise ValueError(
            "Octave shift must be an integer."
        )

    # Find notes matching the requested pitch class.
    matching_notes = [
        note for note in chord
        if note.pitch % 12 == pitch_class
    ]

    if not matching_notes:
        raise ValueError(
            "Requested pitch class is not "
            "present in the chord."
        )

    # Use the lowest matching note as the source.
    source_note = min(
        matching_notes,
        key=lambda note: note.pitch
    )

    # Create the duplicated note.
    doubled_note = source_note.transpose(
        octave_shift * 12
    )

    # Copy the original notes.
    expanded_chord = [
        note.transpose(0)
        for note in chord
    ]

    # Add the duplicated chord tone.
    expanded_chord.append(doubled_note)

    # Return notes ordered from lowest to highest.
    return sorted(
        expanded_chord,
        key=lambda note: note.pitch
    )


def generate_doubling_candidates(
    chord,
    octave_shift=1,
    excluded_pitch_classes=None
):
    """
    Generate possible expanded chords by doubling
    each eligible pitch class in the original chord.
    """

    if not chord:
        raise ValueError("Chord cannot be empty.")

    if (
        not isinstance(octave_shift, int)
        or isinstance(octave_shift, bool)
    ):
        raise ValueError(
            "Octave shift must be an integer."
        )

    if excluded_pitch_classes is None:
        excluded_pitch_classes = set()

    if not isinstance(
        excluded_pitch_classes,
        (list, tuple, set, frozenset)
    ):
        raise ValueError(
            "Excluded pitch classes must be a collection."
        )

    # Validate excluded pitch classes.
    for pitch_class in excluded_pitch_classes:

        if (
            not isinstance(pitch_class, int)
            or isinstance(pitch_class, bool)
            or not 0 <= pitch_class <= 11
        ):
            raise ValueError(
                "Excluded pitch classes must be "
                "integers between 0 and 11."
            )

    excluded_pitch_classes = set(
        excluded_pitch_classes
    )

    # Identify the unique chord tones.
    chord_pitch_classes = sorted({
        note.pitch % 12
        for note in chord
    })

    candidates = []

    # Generate one candidate for each eligible tone.
    for pitch_class in chord_pitch_classes:

        if pitch_class in excluded_pitch_classes:
            continue

        expanded_chord = double_chord_tone(
            chord,
            pitch_class=pitch_class,
            octave_shift=octave_shift
        )

        candidates.append(expanded_chord)

    return candidates


def find_best_doubling(
    chord1,
    chord2,
    octave_range=1,
    register_weight=0.5,
    octave_shift=1,
    excluded_pitch_classes=None,
    required_bass_pitch_class=None,
    required_soprano_pitch_class=None
):
    """
    Find the best doubling and octave arrangement
    of chord2 relative to chord1.

    Return the optimized chord, doubled pitch class,
    and voice-leading distance.
    """

    if not chord1 or not chord2:
        raise ValueError("Chords cannot be empty.")

    if len(chord1) != len(chord2) + 1:
        raise ValueError(
            "The previous chord must contain exactly "
            "one more note than the target chord."
        )

    if register_weight < 0:
        raise ValueError(
            "Register weight cannot be negative."
        )

    if (
        not isinstance(octave_range, int)
        or isinstance(octave_range, bool)
        or octave_range < 0
    ):
        raise ValueError(
            "Octave range must be a nonnegative integer."
        )

    original_pitch_classes = {
        note.pitch % 12
        for note in chord2
    }

    # Validate outer-voice constraints.
    for constraint_name, pitch_class in [
        ("Bass", required_bass_pitch_class),
        ("Soprano", required_soprano_pitch_class)
    ]:

        if pitch_class is None:
            continue

        if (
            not isinstance(pitch_class, int)
            or isinstance(pitch_class, bool)
            or not 0 <= pitch_class <= 11
        ):
            raise ValueError(
                f"{constraint_name} pitch class must be "
                "an integer between 0 and 11."
            )

        if pitch_class not in original_pitch_classes:
            raise ValueError(
                f"Required {constraint_name.lower()} "
                "pitch class is not present in the chord."
            )

    # Generate possible doubling candidates.
    candidates = generate_doubling_candidates(
        chord2,
        octave_shift=octave_shift,
        excluded_pitch_classes=excluded_pitch_classes
    )

    if not candidates:
        raise ValueError(
            "No eligible doubling candidates were found."
        )

    best_chord = None
    best_doubled_pitch_class = None
    best_distance = float("inf")
    best_cost = float("inf")

    # Evaluate each doubling candidate.
    for candidate in candidates:

        # Identify the doubled pitch class.
        doubled_pitch_class = None

        for pitch_class in original_pitch_classes:

            original_count = sum(
                note.pitch % 12 == pitch_class
                for note in chord2
            )

            candidate_count = sum(
                note.pitch % 12 == pitch_class
                for note in candidate
            )

            if candidate_count > original_count:
                doubled_pitch_class = pitch_class
                break

        # Optimize the candidate's octave arrangement.
        try:

            optimized, distance = find_best_octave_arrangement(
                chord1,
                candidate,
                octave_range=octave_range,
                register_weight=register_weight,
                required_bass_pitch_class=required_bass_pitch_class,
                required_soprano_pitch_class=required_soprano_pitch_class
            )

        except ValueError as error:

            if str(error) == "No valid octave arrangement was found.":
                continue

            raise

        # Evaluate the candidate using the same cost
        # function as the octave arrangement optimizer.
        penalty = register_penalty(
            candidate,
            optimized
        )

        cost = distance + register_weight * penalty

        if cost < best_cost:

            best_cost = cost
            best_distance = distance
            best_chord = optimized
            best_doubled_pitch_class = doubled_pitch_class

    if best_chord is None:
        raise ValueError(
            "No valid doubling arrangement was found."
        )

    return (
        best_chord,
        best_doubled_pitch_class,
        best_distance
    )


def optimize_four_part_progression(
    progression,
    octave_range=1,
    register_weight=0.5,
    octave_shift=1,
    bass_constraints=None,
    soprano_constraints=None,
    doubling_exclusions=None
):
    """
    Convert a progression of triads and seventh
    chords into an optimized four-voice progression.
    """

    if (
        not isinstance(octave_range, int)
        or isinstance(octave_range, bool)
        or octave_range < 0
    ):
        raise ValueError(
            "Octave range must be a nonnegative integer."
        )

    if register_weight < 0:
        raise ValueError(
            "Register weight cannot be negative."
        )

    if (
        not isinstance(octave_shift, int)
        or isinstance(octave_shift, bool)
    ):
        raise ValueError(
            "Octave shift must be an integer."
        )

    if bass_constraints is None:
        bass_constraints = {}

    if soprano_constraints is None:
        soprano_constraints = {}

    if doubling_exclusions is None:
        doubling_exclusions = {}

    # Validate the number of notes in each chord.
    for index, chord in enumerate(progression):

        if len(chord) not in [3, 4]:
            raise ValueError(
                f"Chord {index} must contain "
                "three or four notes."
            )

    # Validate outer-voice constraints.
    for constraint_name, constraints in [
        ("Bass", bass_constraints),
        ("Soprano", soprano_constraints)
    ]:

        if not isinstance(constraints, dict):
            raise ValueError(
                f"{constraint_name} constraints "
                "must be a dictionary."
            )

        for index, pitch_class in constraints.items():

            if (
                not isinstance(index, int)
                or isinstance(index, bool)
                or not 0 <= index < len(progression)
            ):
                raise ValueError(
                    f"{constraint_name} constraint "
                    "index is out of range."
                )

            if (
                not isinstance(pitch_class, int)
                or isinstance(pitch_class, bool)
                or not 0 <= pitch_class <= 11
            ):
                raise ValueError(
                    f"{constraint_name} pitch class "
                    "must be an integer between 0 and 11."
                )

            chord_pitch_classes = {
                note.pitch % 12
                for note in progression[index]
            }

            if pitch_class not in chord_pitch_classes:
                raise ValueError(
                    f"Required {constraint_name.lower()} "
                    f"pitch class is not present "
                    f"in chord {index}."
                )

    # Validate doubling exclusions.
    if not isinstance(doubling_exclusions, dict):
        raise ValueError(
            "Doubling exclusions must be a dictionary."
        )

    for index, exclusions in doubling_exclusions.items():

        if (
            not isinstance(index, int)
            or isinstance(index, bool)
            or not 0 <= index < len(progression)
        ):
            raise ValueError(
                "Doubling exclusion index is out of range."
            )

        if not isinstance(
            exclusions,
            (list, tuple, set, frozenset)
        ):
            raise ValueError(
                "Excluded pitch classes must be "
                "a collection."
            )

        for pitch_class in exclusions:

            if (
                not isinstance(pitch_class, int)
                or isinstance(pitch_class, bool)
                or not 0 <= pitch_class <= 11
            ):
                raise ValueError(
                    "Excluded pitch classes must be "
                    "integers between 0 and 11."
                )

    if not progression:
        return []

    optimized_progression = []

    # Prepare the first chord.
    first_chord = progression[0]

    required_bass = bass_constraints.get(0)
    required_soprano = soprano_constraints.get(0)

    if len(first_chord) == 3:

        candidates = generate_doubling_candidates(
            first_chord,
            octave_shift=octave_shift,
            excluded_pitch_classes=doubling_exclusions.get(0)
        )

        best_first_chord = None
        best_cost = float("inf")

        for candidate in candidates:

            try:

                arranged, distance = find_best_octave_arrangement(
                    candidate,
                    candidate,
                    octave_range=octave_range,
                    register_weight=register_weight,
                    required_bass_pitch_class=required_bass,
                    required_soprano_pitch_class=required_soprano
                )

            except ValueError as error:

                if str(error) == (
                    "No valid octave arrangement was found."
                ):
                    continue

                raise

            penalty = register_penalty(
                candidate,
                arranged
            )

            cost = distance + register_weight * penalty

            if cost < best_cost:

                best_cost = cost
                best_first_chord = arranged

        if best_first_chord is None:
            raise ValueError(
                "No valid arrangement was found "
                "for the first chord."
            )

        first_chord = best_first_chord

    else:

        first_chord, _ = find_best_octave_arrangement(
            first_chord,
            first_chord,
            octave_range=octave_range,
            register_weight=register_weight,
            required_bass_pitch_class=required_bass,
            required_soprano_pitch_class=required_soprano
        )

    optimized_progression.append(first_chord)

    # Optimize the remaining chords.
    for index in range(1, len(progression)):

        previous_chord = optimized_progression[-1]
        current_chord = progression[index]

        required_bass = bass_constraints.get(index)
        required_soprano = soprano_constraints.get(index)

        if len(current_chord) == 3:

            arranged, _, _ = find_best_doubling(
                previous_chord,
                current_chord,
                octave_range=octave_range,
                register_weight=register_weight,
                octave_shift=octave_shift,
                excluded_pitch_classes=doubling_exclusions.get(index),
                required_bass_pitch_class=required_bass,
                required_soprano_pitch_class=required_soprano
            )

        else:

            arranged, _ = find_best_octave_arrangement(
                previous_chord,
                current_chord,
                octave_range=octave_range,
                register_weight=register_weight,
                required_bass_pitch_class=required_bass,
                required_soprano_pitch_class=required_soprano
            )

        optimized_progression.append(arranged)

    return optimized_progression


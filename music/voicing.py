from itertools import product


# Voices ordered from lowest to highest.
VOICE_ORDER = [
    "bass",
    "tenor",
    "alto",
    "soprano"
]


# Default SATB voice ranges in MIDI pitches.
SATB_VOICE_RANGES = {
    "bass": (40, 60),
    "tenor": (48, 67),
    "alto": (55, 74),
    "soprano": (60, 79)
}


def is_pitch_in_voice_range(pitch, voice):
    """
    Return whether a MIDI pitch falls within
    the specified voice's range.
    """

    if voice not in SATB_VOICE_RANGES:
        raise ValueError(f"Invalid voice: {voice}")

    if (
        not isinstance(pitch, int)
        or isinstance(pitch, bool)
        or not 0 <= pitch <= 127
    ):
        raise ValueError(
            "Pitch must be an integer between 0 and 127."
        )

    lowest_pitch, highest_pitch = SATB_VOICE_RANGES[voice]

    return lowest_pitch <= pitch <= highest_pitch


def assign_satb_voices(chord):
    """
    Assign four notes to bass, tenor, alto,
    and soprano according to pitch order.
    """

    if len(chord) != 4:
        raise ValueError(
            "SATB voicing requires exactly four notes."
        )

    sorted_chord = sorted(
        chord,
        key=lambda note: note.pitch
    )

    return dict(zip(VOICE_ORDER, sorted_chord))


def get_voice_range_violations(chord):
    """
    Return a dictionary containing voices
    whose notes fall outside their allowed ranges.
    """

    voices = assign_satb_voices(chord)

    violations = {}

    for voice, note in voices.items():

        if not is_pitch_in_voice_range(
            note.pitch,
            voice
        ):

            violations[voice] = note

    return violations


def is_valid_satb_range(chord):
    """
    Return whether all four voices fall
    within their respective SATB ranges.
    """

    return not get_voice_range_violations(chord)



# Maximum spacing between adjacent voices.
SATB_MAX_SPACING = {
    ("bass", "tenor"): None,
    ("tenor", "alto"): 12,
    ("alto", "soprano"): 12
}


def get_voice_spacing(chord):
    """
    Return the distance in semitones between
    each pair of adjacent SATB voices.
    """

    voices = assign_satb_voices(chord)

    spacing = {}

    for lower_voice, upper_voice in zip(
        VOICE_ORDER,
        VOICE_ORDER[1:]
    ):

        lower_note = voices[lower_voice]
        upper_note = voices[upper_voice]

        distance = upper_note.pitch - lower_note.pitch

        spacing[(lower_voice, upper_voice)] = distance

    return spacing


def get_voice_spacing_violations(chord):
    """
    Return adjacent voice pairs whose spacing
    exceeds the permitted maximum.
    """

    spacing = get_voice_spacing(chord)

    violations = {}

    for voice_pair, distance in spacing.items():

        maximum = SATB_MAX_SPACING[voice_pair]

        if maximum is not None and distance > maximum:

            violations[voice_pair] = distance

    return violations


def is_valid_satb_spacing(chord):
    """
    Return whether the chord satisfies
    all SATB voice-spacing rules.
    """

    return not get_voice_spacing_violations(chord)


def is_valid_satb_voicing(chord):
    """
    Return whether the chord satisfies both
    SATB voice ranges and voice-spacing rules.
    """

    return (
        is_valid_satb_range(chord)
        and is_valid_satb_spacing(chord)
    )


def assign_ordered_satb_voices(chord):
    """
    Assign notes to SATB voices using their
    existing order without sorting.

    Expected order:
    bass, tenor, alto, soprano.
    """

    if len(chord) != 4:
        raise ValueError(
            "SATB voicing requires exactly four notes."
        )

    return dict(zip(VOICE_ORDER, chord))


def get_voice_crossings(chord):
    """
    Return voice pairs where a lower voice
    is pitched above a higher voice.

    Voice identities are preserved.
    """

    voices = assign_ordered_satb_voices(chord)

    crossings = {}

    for lower_index in range(len(VOICE_ORDER)):

        for upper_index in range(
            lower_index + 1,
            len(VOICE_ORDER)
        ):

            lower_voice = VOICE_ORDER[lower_index]
            upper_voice = VOICE_ORDER[upper_index]

            lower_note = voices[lower_voice]
            upper_note = voices[upper_voice]

            if lower_note.pitch > upper_note.pitch:

                crossings[
                    (lower_voice, upper_voice)
                ] = (
                    lower_note.pitch - upper_note.pitch
                )

    return crossings


def has_voice_crossing(chord):
    """
    Return whether the chord contains
    any voice crossings.
    """

    return bool(get_voice_crossings(chord))


def get_voice_overlaps(previous_chord, current_chord):
    """
    Return adjacent voice pairs that overlap
    between two consecutive chords.

    Each chord must preserve SATB voice order.
    """

    previous_voices = assign_ordered_satb_voices(
        previous_chord
    )

    current_voices = assign_ordered_satb_voices(
        current_chord
    )

    overlaps = {}

    for lower_voice, upper_voice in zip(
        VOICE_ORDER,
        VOICE_ORDER[1:]
    ):

        previous_lower = previous_voices[lower_voice]
        previous_upper = previous_voices[upper_voice]

        current_lower = current_voices[lower_voice]
        current_upper = current_voices[upper_voice]

        violations = {}

        # Lower voice moves above the previous
        # pitch of the upper voice.
        if current_lower.pitch > previous_upper.pitch:

            violations["lower_above_previous_upper"] = (
                current_lower.pitch
                - previous_upper.pitch
            )

        # Upper voice moves below the previous
        # pitch of the lower voice.
        if current_upper.pitch < previous_lower.pitch:

            violations["upper_below_previous_lower"] = (
                previous_lower.pitch
                - current_upper.pitch
            )

        if violations:

            overlaps[
                (lower_voice, upper_voice)
            ] = violations

    return overlaps


def has_voice_overlap(previous_chord, current_chord):
    """
    Return whether voice overlap occurs
    between two consecutive chords.
    """

    return bool(
        get_voice_overlaps(
            previous_chord,
            current_chord
        )
    )


def get_voice_pitch_candidates(pitch_class, voice):
    """
    Return all MIDI pitches belonging to a
    pitch class within the specified voice's range.
    """

    if voice not in SATB_VOICE_RANGES:
        raise ValueError(f"Invalid voice: {voice}")

    if (
        not isinstance(pitch_class, int)
        or isinstance(pitch_class, bool)
        or not 0 <= pitch_class <= 11
    ):
        raise ValueError(
            "Pitch class must be an integer "
            "between 0 and 11."
        )

    lowest_pitch, highest_pitch = (
        SATB_VOICE_RANGES[voice]
    )

    candidates = []

    for pitch in range(
        lowest_pitch,
        highest_pitch + 1
    ):

        if pitch % 12 == pitch_class:

            candidates.append(pitch)

    return candidates


def get_voice_note_candidates(note, voice):
    """
    Return all possible octave placements of
    a Note within the specified voice's range.

    Preserve timing, duration, and velocity.
    """

    pitch_class = note.pitch % 12

    pitches = get_voice_pitch_candidates(
        pitch_class,
        voice
    )

    candidates = []

    for pitch in pitches:

        semitones = pitch - note.pitch

        candidate = note.transpose(semitones)

        candidates.append(candidate)

    return candidates


def get_chord_voice_candidates(chord, voice):
    """
    Return all available chord-tone placements
    within the specified voice's range.
    """

    if not chord:
        raise ValueError("Chord cannot be empty.")

    candidates = {}

    for note in chord:

        note_candidates = get_voice_note_candidates(
            note,
            voice
        )

        for candidate in note_candidates:

            if candidate.pitch not in candidates:

                candidates[candidate.pitch] = candidate

    return sorted(
        candidates.values(),
        key=lambda note: note.pitch
    )


def get_pitch_class_counts(chord):
    """
    Return the number of occurrences of each
    pitch class within a chord.
    """

    counts = {}

    for note in chord:

        pitch_class = note.pitch % 12

        counts[pitch_class] = (
            counts.get(pitch_class, 0) + 1
        )

    return counts


def is_complete_chord_voicing(original_chord, voicing):
    """
    Return whether a voicing contains exactly
    the pitch classes of the original chord.

    Octave placement and doubling do not affect
    chord completeness.
    """

    original_pitch_classes = {
        note.pitch % 12
        for note in original_chord
    }

    voicing_pitch_classes = {
        note.pitch % 12
        for note in voicing
    }

    return (
        original_pitch_classes
        == voicing_pitch_classes
    )


def get_doubled_pitch_classes(chord):
    """
    Return the pitch classes appearing more
    than once within a chord.
    """

    counts = get_pitch_class_counts(chord)

    return {
        pitch_class
        for pitch_class, count in counts.items()
        if count > 1
    }


def generate_satb_voicings(
    chord,
    required_bass_pitch_class=None,
    required_soprano_pitch_class=None,
    excluded_doubling_pitch_classes=None
):
    """
    Generate all valid four-part SATB voicings
    for a triad or seventh chord.

    Returned voicings preserve the order:
    bass, tenor, alto, soprano.
    """

    if not chord:
        raise ValueError("Chord cannot be empty.")

    chord_pitch_classes = {
        note.pitch % 12
        for note in chord
    }

    if len(chord_pitch_classes) not in [3, 4]:

        raise ValueError(
            "SATB generation requires three "
            "or four distinct pitch classes."
        )

    # Validate bass and soprano constraints.
    for voice, pitch_class in [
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
                f"{voice} pitch class must be "
                "an integer between 0 and 11."
            )

        if pitch_class not in chord_pitch_classes:

            raise ValueError(
                f"Required {voice.lower()} pitch "
                "class is not present in the chord."
            )

    # Validate doubling exclusions.
    if excluded_doubling_pitch_classes is None:

        excluded_doubling_pitch_classes = set()

    if not isinstance(
        excluded_doubling_pitch_classes,
        (list, tuple, set, frozenset)
    ):

        raise ValueError(
            "Doubling exclusions must be "
            "a collection of pitch classes."
        )

    for pitch_class in excluded_doubling_pitch_classes:

        if (
            not isinstance(pitch_class, int)
            or isinstance(pitch_class, bool)
            or not 0 <= pitch_class <= 11
        ):

            raise ValueError(
                "Excluded pitch classes must be "
                "integers between 0 and 11."
            )

    excluded_doubling_pitch_classes = set(
        excluded_doubling_pitch_classes
    )

    # Generate individual voice candidates.
    voice_candidates = {}

    for voice in VOICE_ORDER:

        voice_candidates[voice] = (
            get_chord_voice_candidates(
                chord,
                voice
            )
        )

    # Apply the required bass pitch class.
    if required_bass_pitch_class is not None:

        voice_candidates["bass"] = [
            note
            for note in voice_candidates["bass"]
            if note.pitch % 12
            == required_bass_pitch_class
        ]

    # Apply the required soprano pitch class.
    if required_soprano_pitch_class is not None:

        voice_candidates["soprano"] = [
            note
            for note in voice_candidates["soprano"]
            if note.pitch % 12
            == required_soprano_pitch_class
        ]

    valid_voicings = []

    # Generate every possible combination.
    for combination in product(
        *[
            voice_candidates[voice]
            for voice in VOICE_ORDER
        ]
    ):

        candidate = list(combination)

        # Reject voice crossings.
        if has_voice_crossing(candidate):
            continue

        # Reject invalid ranges or spacing.
        if not is_valid_satb_voicing(candidate):
            continue

        # Require every original chord tone.
        if not is_complete_chord_voicing(
            chord,
            candidate
        ):
            continue

        # Reject prohibited doublings.
        doubled_pitch_classes = (
            get_doubled_pitch_classes(candidate)
        )

        if (
            doubled_pitch_classes
            & excluded_doubling_pitch_classes
        ):
            continue

        # Create independent Note objects.
        valid_voicing = [
            note.transpose(0)
            for note in candidate
        ]

        valid_voicings.append(valid_voicing)

    return valid_voicings

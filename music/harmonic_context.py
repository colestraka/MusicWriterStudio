
from music.notes import NOTE_NAMES
from music.scales import major_scale, natural_minor_scale


# ============================================================
# KEY CONTEXT
# ============================================================

def get_key_context(tonic, mode="major"):
    """
    Return the fundamental pitch-class information
    associated with a major or minor key.
    """

    if tonic not in NOTE_NAMES:
        raise ValueError(f"Invalid tonic: {tonic}")

    if mode not in ["major", "minor"]:
        raise ValueError(f"Invalid mode: {mode}")

    tonic_pitch_class = NOTE_NAMES.index(tonic)

    if mode == "major":
        scale = major_scale(tonic)
    else:
        scale = natural_minor_scale(tonic)

    scale_pitch_classes = [
        NOTE_NAMES.index(note)
        for note in scale.get_notes()
    ]

    return {
        "tonic": tonic,
        "mode": mode,

        "tonic_pitch_class": tonic_pitch_class,

        "dominant_pitch_class": (
            tonic_pitch_class + 7
        ) % 12,

        "leading_tone_pitch_class": (
            tonic_pitch_class - 1
        ) % 12,

        "scale_pitch_classes": scale_pitch_classes
    }


from music.scales import harmonic_minor_scale

from music.voice_leading import (
    get_chord_tone_pitch_classes,
    get_chordal_seventh_pitch_class
)


# ============================================================
# CHORD CONTEXT
# ============================================================

def analyze_chord_context(
    root,
    chord_type,
    tonic,
    mode="major"
):
    """
    Analyze a known chord within a major or minor key.

    Identifies:
        - Chord tones
        - Scale degree
        - Diatonic membership
        - Harmonic minor membership
        - Leading-tone presence
        - Chordal seventh
        - Potential primary dominant function
    """

    key_context = get_key_context(
        tonic,
        mode
    )

    chord_tones = get_chord_tone_pitch_classes(
        root,
        chord_type
    )

    root_pitch_class = NOTE_NAMES.index(root)

    scale_pitch_classes = (
        key_context["scale_pitch_classes"]
    )

    leading_tone = (
        key_context["leading_tone_pitch_class"]
    )

    dominant = (
        key_context["dominant_pitch_class"]
    )

    # --------------------------------------------------------
    # SCALE DEGREE
    # --------------------------------------------------------

    scale_degree = None
    scale_degree_alteration = None

    if root_pitch_class in scale_pitch_classes:

        scale_degree = (
            scale_pitch_classes.index(
                root_pitch_class
            ) + 1
        )

        scale_degree_alteration = 0

    elif (
        mode == "minor"
        and root_pitch_class == leading_tone
    ):

        scale_degree = 7
        scale_degree_alteration = 1

    # --------------------------------------------------------
    # DIATONIC MEMBERSHIP
    # --------------------------------------------------------

    is_diatonic = set(chord_tones).issubset(
        scale_pitch_classes
    )

    # --------------------------------------------------------
    # HARMONIC MINOR MEMBERSHIP
    # --------------------------------------------------------

    is_harmonic_minor = False

    if mode == "minor":

        harmonic_scale = harmonic_minor_scale(
            tonic
        )

        harmonic_pitch_classes = [

            NOTE_NAMES.index(note)

            for note in harmonic_scale.get_notes()
        ]

        is_harmonic_minor = set(
            chord_tones
        ).issubset(
            harmonic_pitch_classes
        )

    # --------------------------------------------------------
    # CHROMATIC CHORD TONES
    # --------------------------------------------------------

    chromatic_pitch_classes = [

        pitch_class

        for pitch_class in chord_tones

        if pitch_class not in scale_pitch_classes
    ]

    # --------------------------------------------------------
    # LEADING TONE
    # --------------------------------------------------------

    contains_leading_tone = (
        leading_tone in chord_tones
    )

    # --------------------------------------------------------
    # CHORDAL SEVENTH
    # --------------------------------------------------------

    seventh_pitch_class = (
        get_chordal_seventh_pitch_class(
            root,
            chord_type
        )
    )

    # --------------------------------------------------------
    # PRIMARY DOMINANT RECOGNITION
    # --------------------------------------------------------

    is_primary_dominant = (

        root_pitch_class == dominant

        and chord_type in [
            "major",
            "dominant7"
        ]
    )

    is_primary_leading_tone_chord = (

        root_pitch_class == leading_tone

        and chord_type in [
            "diminished",
            "diminished7",
            "half_diminished7"
        ]
    )

    has_primary_dominant_function = (

        is_primary_dominant

        or is_primary_leading_tone_chord
    )

    # --------------------------------------------------------
    # RETURN CHORD CONTEXT
    # --------------------------------------------------------

    return {
        "root": root,
        "chord_type": chord_type,

        "tonic": tonic,
        "mode": mode,

        "root_pitch_class": root_pitch_class,
        "chord_pitch_classes": chord_tones,

        "scale_degree": scale_degree,
        "scale_degree_alteration": (
            scale_degree_alteration
        ),

        "is_diatonic": is_diatonic,
        "is_harmonic_minor": is_harmonic_minor,

        "chromatic_pitch_classes": (
            chromatic_pitch_classes
        ),

        "contains_leading_tone": (
            contains_leading_tone
        ),

        "leading_tone_pitch_class": (
            leading_tone
            if contains_leading_tone
            else None
        ),

        "contains_seventh": (
            seventh_pitch_class is not None
        ),

        "seventh_pitch_class": (
            seventh_pitch_class
        ),

        "is_primary_dominant": (
            is_primary_dominant
        ),

        "is_primary_leading_tone_chord": (
            is_primary_leading_tone_chord
        ),

        "has_primary_dominant_function": (
            has_primary_dominant_function
        )
    }


# ============================================================
# SECONDARY DOMINANT ANALYSIS
# ============================================================

def get_tonicization_targets(tonic, mode="major"):
    """
    Identify diatonic major and minor triads that
    can serve as temporary tonicization targets.

    Excludes the primary tonic and diminished triads.
    """

    key_context = get_key_context(
        tonic,
        mode
    )

    scale = key_context["scale_pitch_classes"]

    targets = {}

    for index, root_pc in enumerate(scale):

        degree = index + 1

        # Exclude the primary tonic.

        if degree == 1:
            continue

        # Construct the diatonic triad by
        # stacking thirds within the scale.

        third_pc = scale[(index + 2) % 7]

        fifth_pc = scale[(index + 4) % 7]

        third_interval = (
            third_pc - root_pc
        ) % 12

        fifth_interval = (
            fifth_pc - root_pc
        ) % 12

        # Only major and minor triads are
        # conventional tonicization targets.

        if fifth_interval != 7:
            continue

        if third_interval == 4:
            chord_type = "major"

        elif third_interval == 3:
            chord_type = "minor"

        else:
            continue

        targets[root_pc] = {
            "root": NOTE_NAMES[root_pc],
            "root_pitch_class": root_pc,
            "scale_degree": degree,
            "chord_type": chord_type
        }

    return targets


def analyze_secondary_dominant(
    root,
    chord_type,
    tonic,
    mode="major",
    next_chord=None
):
    """
    Analyze a potential secondary dominant.

    next_chord:
        Optional tuple containing the following
        chord's root and quality.

    Returns:
        A dictionary describing the secondary
        dominant relationship, or None if no
        conventional relationship exists.
    """

    chord_context = analyze_chord_context(
        root,
        chord_type,
        tonic,
        mode
    )

    next_context = None

    if next_chord is not None:

        if (
            not isinstance(next_chord, (tuple, list))
            or len(next_chord) != 2
        ):
            raise ValueError(
                "Next chord must contain a root "
                "and chord quality."
            )

        next_root, next_type = next_chord

        next_context = analyze_chord_context(
            next_root,
            next_type,
            tonic,
            mode
        )

    # Secondary dominants must be major triads
    # or dominant seventh chords.

    if chord_type not in [
        "major",
        "dominant7"
    ]:
        return None

    root_pc = chord_context["root_pitch_class"]

    # The target lies a perfect fourth above
    # the dominant root.

    target_pc = (root_pc + 5) % 12

    targets = get_tonicization_targets(
        tonic,
        mode
    )

    if target_pc not in targets:
        return None

    target = targets[target_pc]

    # The local leading tone lies one semitone
    # below the temporary tonic.

    local_leading_tone = (
        target_pc - 1
    ) % 12

    # --------------------------------------------------------
    # CONTEXTUAL CONFIRMATION
    # --------------------------------------------------------

    resolves_to_target = None

    if next_context is not None:

        next_root_pc = (
            next_context["root_pitch_class"]
        )

        next_quality = (
            next_context["chord_type"]
        )

        if target["chord_type"] == "major":

            compatible_qualities = [
                "major",
                "major7",
                "dominant7"
            ]

        else:

            compatible_qualities = [
                "minor",
                "minor7"
            ]

        resolves_to_target = (

            next_root_pc == target_pc

            and next_quality in compatible_qualities
        )

    # --------------------------------------------------------
    # RETURN SECONDARY DOMINANT CONTEXT
    # --------------------------------------------------------

    return {
        "root": root,
        "chord_type": chord_type,

        "tonic": tonic,
        "mode": mode,

        "root_pitch_class": root_pc,

        "target_root": target["root"],

        "target_pitch_class": target_pc,

        "target_scale_degree": (
            target["scale_degree"]
        ),

        "target_chord_type": (
            target["chord_type"]
        ),

        "local_leading_tone_pitch_class": (
            local_leading_tone
        ),

        "seventh_pitch_class": (
            chord_context["seventh_pitch_class"]
        ),

        "is_potential_secondary_dominant": True,

        "resolves_to_target": resolves_to_target
    }


# ============================================================
# SECONDARY LEADING-TONE CHORD ANALYSIS
# ============================================================

def analyze_secondary_leading_tone(
    root,
    chord_type,
    tonic,
    mode="major",
    next_chord=None
):
    """
    Analyze a potential secondary leading-tone chord.

    Supported chord types:
        - diminished
        - diminished7
        - half_diminished7

    next_chord:
        Optional tuple containing the following
        chord's root and quality.

    Returns:
        A dictionary describing the secondary
        leading-tone relationship, or None if
        no conventional relationship exists.
    """

    chord_context = analyze_chord_context(
        root,
        chord_type,
        tonic,
        mode
    )

    # --------------------------------------------------------
    # VALIDATE FOLLOWING CHORD
    # --------------------------------------------------------

    next_context = None

    if next_chord is not None:

        if (
            not isinstance(next_chord, (tuple, list))
            or len(next_chord) != 2
        ):

            raise ValueError(
                "Next chord must contain a root "
                "and chord quality."
            )

        next_root, next_type = next_chord

        next_context = analyze_chord_context(
            next_root,
            next_type,
            tonic,
            mode
        )

    # --------------------------------------------------------
    # SUPPORTED CHORD QUALITIES
    # --------------------------------------------------------

    if chord_type not in [
        "diminished",
        "diminished7",
        "half_diminished7"
    ]:

        return None

    root_pc = chord_context["root_pitch_class"]

    # --------------------------------------------------------
    # IDENTIFY TEMPORARY TONIC
    # --------------------------------------------------------

    # A leading-tone chord is built one semitone
    # below its temporary tonic.

    target_pc = (root_pc + 1) % 12

    targets = get_tonicization_targets(
        tonic,
        mode
    )

    if target_pc not in targets:

        return None

    target = targets[target_pc]

    # --------------------------------------------------------
    # CONTEXTUAL CONFIRMATION
    # --------------------------------------------------------

    resolves_to_target = None

    if next_context is not None:

        if target["chord_type"] == "major":

            compatible_qualities = [
                "major",
                "major7",
                "dominant7"
            ]

        else:

            compatible_qualities = [
                "minor",
                "minor7"
            ]

        resolves_to_target = (

            next_context["root_pitch_class"]
            == target_pc

            and next_context["chord_type"]
            in compatible_qualities
        )

    # --------------------------------------------------------
    # RETURN SECONDARY LEADING-TONE CONTEXT
    # --------------------------------------------------------

    return {
        "root": root,
        "chord_type": chord_type,

        "tonic": tonic,
        "mode": mode,

        "root_pitch_class": root_pc,

        "target_root": target["root"],

        "target_pitch_class": target_pc,

        "target_scale_degree": (
            target["scale_degree"]
        ),

        "target_chord_type": (
            target["chord_type"]
        ),

        "local_leading_tone_pitch_class": root_pc,

        "seventh_pitch_class": (
            chord_context["seventh_pitch_class"]
        ),

        "is_potential_secondary_leading_tone_chord": True,

        "resolves_to_target": resolves_to_target
    }


# ============================================================
# AUTOMATIC TENDENCY-TONE ANALYSIS
# ============================================================

def analyze_tendency_tones(
    root,
    chord_type,
    tonic,
    mode="major",
    next_chord=None
):
    """
    Identify the active tendency tones of a chord
    within its harmonic context.

    Supports:
        - Primary dominant chords
        - Primary leading-tone chords
        - Secondary dominant chords
        - Secondary leading-tone chords
        - Chordal sevenths
        - Retention during repeated harmony
    """

    context = analyze_chord_context(
        root,
        chord_type,
        tonic,
        mode
    )

    next_context = None

    if next_chord is not None:

        if (
            not isinstance(next_chord, (tuple, list))
            or len(next_chord) != 2
        ):
            raise ValueError(
                "Next chord must contain a root "
                "and chord quality."
            )

        next_context = analyze_chord_context(
            next_chord[0],
            next_chord[1],
            tonic,
            mode
        )

    leading_tone = None

    seventh = context["seventh_pitch_class"]

    resolution_target = None

    harmonic_role = "unclassified"

    allow_leading_tone_retention = False

    allow_seventh_retention = False

    # --------------------------------------------------------
    # PRIMARY DOMINANT FUNCTION
    # --------------------------------------------------------

    if context["has_primary_dominant_function"]:

        leading_tone = context[
            "leading_tone_pitch_class"
        ]

        resolution_target = NOTE_NAMES.index(tonic)

        if context["is_primary_dominant"]:

            harmonic_role = "primary_dominant"

        else:

            harmonic_role = "primary_leading_tone"

    # --------------------------------------------------------
    # SECONDARY DOMINANT FUNCTION
    # --------------------------------------------------------

    else:

        secondary = analyze_secondary_dominant(
            root,
            chord_type,
            tonic,
            mode,
            next_chord
        )

        if secondary is not None:

            if (
                secondary["resolves_to_target"] is True
                and not context["is_diatonic"]
            ):

                leading_tone = secondary[
                    "local_leading_tone_pitch_class"
                ]

                resolution_target = secondary[
                    "target_pitch_class"
                ]

                harmonic_role = "secondary_dominant"

        # ----------------------------------------------------
        # SECONDARY LEADING-TONE FUNCTION
        # ----------------------------------------------------

        secondary_lt = analyze_secondary_leading_tone(
            root,
            chord_type,
            tonic,
            mode,
            next_chord
        )

        if secondary_lt is not None:

            if (
                secondary_lt["resolves_to_target"] is True
                and not context["is_diatonic"]
            ):

                leading_tone = secondary_lt[
                    "local_leading_tone_pitch_class"
                ]

                resolution_target = secondary_lt[
                    "target_pitch_class"
                ]

                harmonic_role = "secondary_leading_tone"

    # --------------------------------------------------------
    # TENDENCY-TONE RETENTION
    # --------------------------------------------------------

    if next_context is not None:

        same_harmony = (

            context["root_pitch_class"]
            == next_context["root_pitch_class"]

            and context["chord_type"]
            == next_context["chord_type"]
        )

        if same_harmony:

            if leading_tone is not None:

                allow_leading_tone_retention = True

            if seventh is not None:

                allow_seventh_retention = True

    # --------------------------------------------------------
    # CHORDAL SEVENTH RESOLUTION TARGET
    # --------------------------------------------------------

    seventh_target = None

    if seventh is not None and next_context is not None:

        next_tones = next_context[
            "chord_pitch_classes"
        ]

        possible_targets = [

            (seventh - distance) % 12

            for distance in [1, 2]

            if (seventh - distance) % 12 in next_tones
        ]

        if len(possible_targets) == 1:

            seventh_target = possible_targets[0]

    # --------------------------------------------------------
    # RETURN TENDENCY-TONE CONTEXT
    # --------------------------------------------------------

    return {
        "root": root,
        "chord_type": chord_type,

        "tonic": tonic,
        "mode": mode,

        "harmonic_role": harmonic_role,

        "leading_tone_pitch_class": leading_tone,

        "seventh_pitch_class": seventh,

        "resolution_target_pitch_class": (
            resolution_target
        ),

        "seventh_target_pitch_class": seventh_target,

        "allow_leading_tone_retention": (
            allow_leading_tone_retention
        ),

        "allow_seventh_retention": (
            allow_seventh_retention
        )
    }


# ============================================================
# AUTOMATIC PROGRESSION CONTEXT
# ============================================================

def build_progression_context(
    chord_identities,
    tonic,
    mode="major"
):
    """
    Analyze an entire chord progression and prepare
    contextual information for the SATB optimizer.

    Returns:
        chord_analyses:
            Harmonic analysis for each chord.

        voicing_leading_tones:
            Active leading tones used during
            voicing and doubling evaluation.

        transition_contexts:
            Tendency-tone resolution information
            for each chord transition.
    """

    # --------------------------------------------------------
    # VALIDATE INPUTS
    # --------------------------------------------------------

    get_key_context(tonic, mode)

    if not isinstance(chord_identities, (list, tuple)):

        raise ValueError(
            "Chord identities must be a list or tuple."
        )

    for identity in chord_identities:

        if (
            not isinstance(identity, (list, tuple))
            or len(identity) != 2
        ):

            raise ValueError(
                "Each chord identity must contain "
                "a root and chord quality."
            )

    # --------------------------------------------------------
    # INITIALIZE CONTEXT
    # --------------------------------------------------------

    analyses = []

    voicing_leading_tones = {}

    transition_contexts = {}

    # --------------------------------------------------------
    # ANALYZE EACH CHORD
    # --------------------------------------------------------

    for index, (root, chord_type) in enumerate(
        chord_identities
    ):

        if index + 1 < len(chord_identities):

            next_chord = chord_identities[index + 1]

        else:

            next_chord = None

        analysis = analyze_tendency_tones(
            root,
            chord_type,
            tonic,
            mode,
            next_chord
        )

        analyses.append(analysis)

        # ----------------------------------------------------
        # VOICING CONTEXT
        # ----------------------------------------------------

        leading_tone = analysis[
            "leading_tone_pitch_class"
        ]

        if leading_tone is not None:

            voicing_leading_tones[index] = leading_tone

        # ----------------------------------------------------
        # TRANSITION CONTEXT
        # ----------------------------------------------------

        if next_chord is not None:

            transition_contexts[index] = {

                "leading_tone_pitch_class": analysis[
                    "leading_tone_pitch_class"
                ],

                "seventh_pitch_class": analysis[
                    "seventh_pitch_class"
                ],

                "seventh_target_pitch_class": analysis[
                    "seventh_target_pitch_class"
                ],

                "allow_leading_tone_retention": analysis[
                    "allow_leading_tone_retention"
                ],

                "allow_seventh_retention": analysis[
                    "allow_seventh_retention"
                ]
            }

    # --------------------------------------------------------
    # RETURN COMPLETE PROGRESSION CONTEXT
    # --------------------------------------------------------

    return {
        "chord_analyses": analyses,

        "voicing_leading_tones": voicing_leading_tones,

        "transition_contexts": transition_contexts
    }

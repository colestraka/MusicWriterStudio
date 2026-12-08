
# ============================================================
# GLOBAL VOICE-LEADING OPTIMIZATION
# ============================================================

from music.harmonic_context import build_progression_context

def find_optimal_voicing_path(
    candidate_layers,
    voicing_cost,
    transition_cost
):
    """
    Find the lowest-cost path through consecutive
    layers of voicing candidates.

    Parameters:
        candidate_layers:
            A list of candidate voicings for each chord.

        voicing_cost:
            A function that evaluates an individual
            candidate at a particular chord index.

        transition_cost:
            A function that evaluates the transition
            between two consecutive candidates.

    Returns:
        optimal_path, total_cost
    """

    if not candidate_layers:
        return [], 0.0

    if any(not layer for layer in candidate_layers):
        raise ValueError(
            "Every chord must have at least one candidate."
        )

    # Initialize the costs of the first chord.

    costs = [
        voicing_cost(0, candidate)
        for candidate in candidate_layers[0]
    ]

    parents = []

    # Evaluate each subsequent chord.

    for i in range(1, len(candidate_layers)):

        next_costs = []
        layer_parents = []

        previous_layer = candidate_layers[i - 1]
        current_layer = candidate_layers[i]

        for current in current_layer:

            # Find the cheapest way to reach
            # this particular candidate.

            best_index = min(
                range(len(costs)),
                key=lambda j: (
                    costs[j]
                    + transition_cost(
                        i - 1,
                        previous_layer[j],
                        current
                    )
                )
            )

            best_cost = (
                costs[best_index]
                + transition_cost(
                    i - 1,
                    previous_layer[best_index],
                    current
                )
            )

            # Include the current chord's
            # individual voicing cost.

            total_cost = (
                best_cost
                + voicing_cost(i, current)
            )

            next_costs.append(total_cost)

            layer_parents.append(best_index)

        parents.append(layer_parents)

        costs = next_costs

    # Find the cheapest final voicing.

    index = min(
        range(len(costs)),
        key=costs.__getitem__
    )

    total_cost = costs[index]

    optimal_path = [
        candidate_layers[-1][index]
    ]

    # Backtrack to reconstruct the optimal path.

    for i in range(
        len(candidate_layers) - 1,
        0,
        -1
    ):

        index = parents[i - 1][index]

        optimal_path.append(
            candidate_layers[i - 1][index]
        )

    optimal_path.reverse()

    return optimal_path, total_cost



# ============================================================
# SATB PROGRESSION OPTIMIZATION
# ============================================================

from music.voicing import generate_satb_voicings

from music.voice_leading import (
    get_chord_tone_pitch_classes,
    get_voice_leading_weights,
    evaluate_voicing,
    evaluate_voice_leading
)


def validate_index_mapping(mapping, length, name):
    """
    Validate a dictionary whose keys represent
    chord or transition indices.
    """

    if mapping is None:
        return {}

    if not isinstance(mapping, dict):
        raise ValueError(
            f"{name} must be a dictionary."
        )

    for index in mapping:

        if (
            not isinstance(index, int)
            or isinstance(index, bool)
            or not 0 <= index < length
        ):
            raise ValueError(
                f"Invalid index in {name}: {index}"
            )

    return mapping.copy()


def optimize_satb_progression(
    progression,
    chord_identities,
    bass_constraints=None,
    soprano_constraints=None,
    doubling_exclusions=None,
    voicing_leading_tones=None,
    transition_contexts=None,
    weights=None
):
    """
    Find the globally optimal SATB realization
    of a chord progression.

    Returns:
        optimized_progression, total_cost
    """

    if len(progression) != len(chord_identities):
        raise ValueError(
            "Every chord must have a chord identity."
        )

    length = len(progression)

    # --------------------------------------------------------
    # VALIDATE CONSTRAINTS
    # --------------------------------------------------------

    bass_constraints = validate_index_mapping(
        bass_constraints,
        length,
        "Bass constraints"
    )

    soprano_constraints = validate_index_mapping(
        soprano_constraints,
        length,
        "Soprano constraints"
    )

    doubling_exclusions = validate_index_mapping(
        doubling_exclusions,
        length,
        "Doubling exclusions"
    )

    voicing_leading_tones = validate_index_mapping(
        voicing_leading_tones,
        length,
        "Voicing leading tones"
    )

    transition_contexts = validate_index_mapping(
        transition_contexts,
        length - 1,
        "Transition contexts"
    )

    scoring_weights = get_voice_leading_weights(
        weights
    )

    # --------------------------------------------------------
    # VALIDATE HARMONIC CONTEXT
    # --------------------------------------------------------

    valid_context_options = {
        "leading_tone_pitch_class",
        "seventh_pitch_class",
        "allow_leading_tone_retention",
        "allow_frustrated_leading_tone",
        "allow_seventh_retention",
        "seventh_target_pitch_class"
    }

    for index, context in transition_contexts.items():

        if not isinstance(context, dict):
            raise ValueError(
                f"Transition context {index} "
                "must be a dictionary."
            )

        unknown_options = (
            set(context) - valid_context_options
        )

        if unknown_options:
            raise ValueError(
                f"Unknown transition options: "
                f"{unknown_options}"
            )

    # --------------------------------------------------------
    # GENERATE SATB CANDIDATES
    # --------------------------------------------------------

    candidate_layers = []

    for i, chord in enumerate(progression):

        root, chord_type = chord_identities[i]

        expected_pitch_classes = set(
            get_chord_tone_pitch_classes(
                root,
                chord_type
            )
        )

        actual_pitch_classes = {
            note.pitch % 12
            for note in chord
        }

        if actual_pitch_classes != expected_pitch_classes:

            raise ValueError(
                f"Chord {i} does not match "
                f"its identity: {root} {chord_type}"
            )

        candidates = generate_satb_voicings(
            chord,

            required_bass_pitch_class=(
                bass_constraints.get(i)
            ),

            required_soprano_pitch_class=(
                soprano_constraints.get(i)
            ),

            excluded_doubling_pitch_classes=(
                doubling_exclusions.get(i)
            )
        )

        if not candidates:
            raise ValueError(
                f"No valid SATB voicings for chord {i}: "
                f"{root} {chord_type}"
            )

        candidate_layers.append(candidates)

    # --------------------------------------------------------
    # INDIVIDUAL VOICING COST
    # --------------------------------------------------------

    def voicing_cost(index, candidate):

        root, chord_type = chord_identities[index]

        return evaluate_voicing(
            candidate,
            root,
            chord_type,

            leading_tone_pitch_class=(
                voicing_leading_tones.get(index)
            ),

            weights=scoring_weights
        )

    # --------------------------------------------------------
    # TRANSITION COST
    # --------------------------------------------------------

    def transition_cost(
        index,
        previous,
        current
    ):

        context = transition_contexts.get(
            index,
            {}
        )

        return evaluate_voice_leading(
            previous,
            current,
            weights=scoring_weights,
            **context
        )

    # --------------------------------------------------------
    # GLOBAL OPTIMIZATION
    # --------------------------------------------------------

    optimal_path, total_cost = (
        find_optimal_voicing_path(
            candidate_layers,
            voicing_cost,
            transition_cost
        )
    )

    # Return independent copies of the notes.

    optimized_progression = [

        [
            note.transpose(0)
            for note in chord
        ]

        for chord in optimal_path
    ]

    return optimized_progression, total_cost


# ============================================================
# CONTEXT-AWARE HARMONIC OPTIMIZATION
# ============================================================

def optimize_harmonic_progression(
    progression,
    chord_identities,
    tonic,
    mode="major",
    bass_constraints=None,
    soprano_constraints=None,
    doubling_exclusions=None,
    weights=None
):
    """
    Optimize a chord progression using automatic
    harmonic and tendency-tone analysis.

    Returns:
        optimized_progression:
            The globally optimized SATB voicings.

        total_cost:
            The total weighted voice-leading cost.
    """

    # --------------------------------------------------------
    # AUTOMATIC HARMONIC CONTEXT
    # --------------------------------------------------------

    context = build_progression_context(
        chord_identities,
        tonic,
        mode
    )

    # --------------------------------------------------------
    # CONTEXT-AWARE SATB OPTIMIZATION
    # --------------------------------------------------------

    return optimize_satb_progression(
        progression,
        chord_identities,

        bass_constraints=bass_constraints,

        soprano_constraints=soprano_constraints,

        doubling_exclusions=doubling_exclusions,

        voicing_leading_tones=context[
            "voicing_leading_tones"
        ],

        transition_contexts=context[
            "transition_contexts"
        ],

        weights=weights
    )

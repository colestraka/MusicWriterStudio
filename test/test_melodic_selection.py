
import random

from music.melody import (
    get_melodic_pitch_weights,
    choose_melodic_pitch
)


def test_pitch_weights():

    scores = {
        60: 0,
        62: 2,
        64: 6
    }

    low = get_melodic_pitch_weights(scores, 0.0)
    high = get_melodic_pitch_weights(scores, 1.0)

    assert low[60] > low[62] > low[64]
    assert high[60] > high[62] > high[64]

    assert low[60] == 1.0
    assert high[60] == 1.0

    assert high[62] > low[62]
    assert high[64] > low[64]

    print("Pitch weight ordering: Passed")
    print("Complexity adjustment: Passed")


def test_pitch_selection():

    candidates = [60, 62, 64, 65, 67, 69, 71, 72]

    chord = {0, 4, 7}
    scale = {0, 2, 4, 5, 7, 9, 11}

    def generate_sequence(seed):

        rng = random.Random(seed)

        return [
            choose_melodic_pitch(
                candidates=candidates,
                previous_pitch=64,
                chord_pitch_classes=chord,
                scale_pitch_classes=scale,
                strong_beat=True,
                melodic_complexity=0.5,
                rng=rng
            )
            for _ in range(100)
        ]

    first = generate_sequence(42)
    second = generate_sequence(42)

    assert first == second
    assert all(pitch in candidates for pitch in first)
    assert len(set(first)) > 1

    print("Valid pitch selection: Passed")
    print("Seed reproducibility: Passed")
    print("Melodic variety: Passed")


def test_invalid_inputs():

    for scores, complexity in [
        ({}, 0.5),
        ({60: 0}, -0.1),
        ({60: 0}, 1.1)
    ]:

        try:
            get_melodic_pitch_weights(
                scores,
                complexity
            )

        except ValueError:
            continue

        raise AssertionError(
            "Expected ValueError."
        )

    print("Invalid input handling: Passed")


if __name__ == "__main__":

    print("MELODIC SELECTION TESTS")
    print("=" * 45)

    test_pitch_weights()
    test_pitch_selection()
    test_invalid_inputs()

    print("\nAll tests passed!")

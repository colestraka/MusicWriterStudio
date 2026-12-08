
import random

from music.rhythm import (
    TimeSignature,
    get_duration_candidates,
    get_duration_weights,
    choose_rhythmic_duration
)


def test_duration_candidates():

    assert get_duration_candidates(4) == [
        4.0, 3.0, 2.0, 1.5, 1.0, 0.5, 0.25
    ]

    assert get_duration_candidates(0.75) == [
        0.5, 0.25
    ]

    assert get_duration_candidates(0.25) == [0.25]
    assert get_duration_candidates(0) == []

    print("Duration candidates: Passed")


def test_rhythmic_complexity():

    meter = TimeSignature(4, 4)
    candidates = get_duration_candidates(4)

    low = get_duration_weights(
        candidates, meter, 0.0
    )

    high = get_duration_weights(
        candidates, meter, 1.0
    )

    assert low[2.0] > low[0.25]
    assert high[0.25] > high[2.0]

    print("Rhythmic complexity: Passed")


def test_duration_selection():

    rng = random.Random(42)

    for meter in [
        TimeSignature(4, 4),
        TimeSignature(6, 8)
    ]:

        for remaining in [
            0.25, 0.5, 0.75, 1.0, 1.5, 3.0, 4.0
        ]:

            for _ in range(100):

                duration = choose_rhythmic_duration(
                    remaining_beats=remaining,
                    time_signature=meter,
                    rhythmic_complexity=0.5,
                    rng=rng
                )

                assert 0 < duration <= remaining

    print("Duration selection: Passed")
    print("Measure boundary protection: Passed")


if __name__ == "__main__":

    print("RHYTHMIC SELECTION TESTS")
    print("=" * 45)

    test_duration_candidates()
    test_rhythmic_complexity()
    test_duration_selection()

    print("\nAll tests passed!")

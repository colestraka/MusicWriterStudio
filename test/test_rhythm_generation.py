
import random

from music.rhythm import (
    TimeSignature,
    generate_measure_rhythm,
    generate_rhythm
)


def test_rhythm_generation():

    meters = [
        (2, 4), (3, 4), (4, 4), (5, 4),
        (6, 8), (7, 8), (9, 8), (12, 8),
        (3, 16)
    ]

    for numerator, denominator in meters:

        meter = TimeSignature(numerator, denominator)

        for complexity in [0.0, 0.5, 1.0]:

            for seed in range(10):

                rhythm = generate_rhythm(
                    time_signature=meter,
                    measures=8,
                    rhythmic_complexity=complexity,
                    rng=random.Random(seed)
                )

                position = 0.0
                measure_length = meter.beats_per_measure

                for start, duration in rhythm:

                    assert start == position
                    assert duration > 0

                    remaining = (
                        measure_length
                        - start % measure_length
                    )

                    assert duration <= remaining

                    position += duration

                assert position == 8 * measure_length

        print(f"{meter}: Passed!")


def test_reproducibility():

    meter = TimeSignature(4, 4)

    first = generate_rhythm(
        meter, rng=random.Random(42)
    )

    second = generate_rhythm(
        meter, rng=random.Random(42)
    )

    assert first == second

    print("Seed reproducibility: Passed!")


def test_start_beat():

    rhythm = generate_measure_rhythm(
        time_signature=TimeSignature(4, 4),
        start_beat=8.0,
        rng=random.Random(42)
    )

    assert rhythm[0][0] == 8.0

    start, duration = rhythm[-1]

    assert start + duration == 12.0

    print("Custom start beat: Passed!")


if __name__ == "__main__":

    print("RHYTHM GENERATION TESTS")
    print("=" * 45)

    test_rhythm_generation()
    test_reproducibility()
    test_start_beat()

    print("\nAll tests passed!")

import random

from music.rhythm import (
    TimeSignature,
    generate_measure_rhythm,
    generate_rhythm
)


def test_rhythm_generation():

    meters = [
        (2, 4), (3, 4), (4, 4), (5, 4),
        (6, 8), (7, 8), (9, 8), (12, 8),
        (3, 16)
    ]

    for numerator, denominator in meters:

        meter = TimeSignature(numerator, denominator)

        for complexity in [0.0, 0.5, 1.0]:

            for seed in range(10):

                rhythm = generate_rhythm(
                    time_signature=meter,
                    measures=8,
                    rhythmic_complexity=complexity,
                    rng=random.Random(seed)
                )

                position = 0.0
                measure_length = meter.beats_per_measure

                for start, duration in rhythm:

                    assert start == position
                    assert duration > 0

                    remaining = (
                        measure_length
                        - start % measure_length
                    )

                    assert duration <= remaining

                    position += duration

                assert position == 8 * measure_length

        print(f"{meter}: Passed!")


def test_reproducibility():

    meter = TimeSignature(4, 4)

    first = generate_rhythm(
        meter, rng=random.Random(42)
    )

    second = generate_rhythm(
        meter, rng=random.Random(42)
    )

    assert first == second

    print("Seed reproducibility: Passed!")


def test_start_beat():

    rhythm = generate_measure_rhythm(
        time_signature=TimeSignature(4, 4),
        start_beat=8.0,
        rng=random.Random(42)
    )

    assert rhythm[0][0] == 8.0

    start, duration = rhythm[-1]

    assert start + duration == 12.0

    print("Custom start beat: Passed!")


if __name__ == "__main__":

    print("RHYTHM GENERATION TESTS")
    print("=" * 45)

    test_rhythm_generation()
    test_reproducibility()
    test_start_beat()

    print("\nAll tests passed!")

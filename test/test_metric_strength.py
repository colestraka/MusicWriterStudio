
from music.rhythm import TimeSignature


def test_metric_strength():

    cases = [
        (4, 4, [3, 0, 1, 0, 2, 0, 1, 0]),
        (3, 4, [3, 0, 1, 0, 1, 0]),
        (6, 8, [3, 0, 0, 2, 0, 0]),
        (9, 8, [3, 0, 0, 2, 0, 0, 2, 0, 0]),
        (12, 8, [3, 0, 0, 2, 0, 0, 2, 0, 0, 2, 0, 0])
    ]

    for numerator, denominator, expected in cases:

        meter = TimeSignature(numerator, denominator)

        actual = [
            meter.get_metric_strength(index * 0.5)
            for index in range(len(expected))
        ]

        assert actual == expected

        print(f"\n{meter}")
        print(f"Compound: {meter.is_compound}")
        print(f"Pulse duration: {meter.pulse_duration}")
        print(f"Pulses: {meter.pulses_per_measure}")
        print(f"Metric strengths: {actual}")
        print("Passed!")


def test_measure_boundaries():

    meter = TimeSignature(4, 4)

    assert meter.get_metric_strength(0) == 3
    assert meter.get_metric_strength(4) == 3
    assert meter.get_metric_strength(8) == 3
    assert meter.get_metric_strength(10) == 2

    assert meter.is_strong_beat(0)
    assert meter.is_strong_beat(2)
    assert not meter.is_strong_beat(1)
    assert not meter.is_strong_beat(0.5)

    print("\nMeasure boundaries: Passed!")
    print("Strong beat detection: Passed!")


if __name__ == "__main__":

    print("METRIC STRENGTH TESTS")
    print("=" * 45)

    test_metric_strength()
    test_measure_boundaries()

    print("\nAll tests passed!")

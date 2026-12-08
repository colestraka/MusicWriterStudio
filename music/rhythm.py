
from dataclasses import dataclass
from math import isclose
import random
from math import exp


@dataclass
class TimeSignature:
    numerator: int
    denominator: int

    def __post_init__(self):
        if self.numerator <= 0:
            raise ValueError("Numerator must be positive.")

        if (
            self.denominator <= 0
            or self.denominator & (self.denominator - 1) != 0
        ):
            raise ValueError("Denominator must be a power of two.")

    @property
    def beats_per_measure(self):
        return self.numerator * (4 / self.denominator)

    def __str__(self):
        return f"{self.numerator}/{self.denominator}"


    @property
    def beat_unit(self):
        """
        Duration of one denominator unit,
        measured in quarter-note beats.
        """
        return 4 / self.denominator

    @property
    def is_compound(self):
        """
        Determine whether the meter is compound.
        """
        return (
            self.numerator >= 6
            and self.numerator % 3 == 0
        )

    @property
    def pulse_duration(self):
        """
        Duration of the primary conducting pulse.
        """
        if self.is_compound:
            return self.beat_unit * 3

        return self.beat_unit

    @property
    def pulses_per_measure(self):
        """
        Number of primary pulses per measure.
        """
        if self.is_compound:
            return self.numerator // 3

        return self.numerator

    def get_metric_strength(self, beat):
        """
        Return the metric strength of a position.

        3 = primary accent
        2 = secondary accent
        1 = weak beat
        0 = subdivision
        """

        if beat < 0:
            raise ValueError(
                "Beat position cannot be negative."
            )

        position = beat % self.beats_per_measure

        if (
            isclose(position, 0, abs_tol=1e-9)
            or isclose(
                position,
                self.beats_per_measure,
                abs_tol=1e-9
            )
        ):
            return 3

        pulse_position = position / self.pulse_duration

        if not isclose(
            pulse_position,
            round(pulse_position),
            abs_tol=1e-9
        ):
            return 0

        pulse_index = round(pulse_position)

        if self.is_compound:
            return 2

        if self.numerator == 4 and pulse_index == 2:
            return 2

        return 1

    def is_strong_beat(self, beat):
        """
        Determine whether a position has a
        primary or secondary metric accent.
        """
        return self.get_metric_strength(beat) >= 2


def measure_duration(time_signature):
    return time_signature.beats_per_measure


def get_duration_candidates(remaining_beats):
    """
    Return note durations that fit within the
    remaining available beats.
    """

    if remaining_beats <= 0:
        return []

    durations = [
        4.0, 3.0, 2.0, 1.5,
        1.0, 0.5, 0.25
    ]

    return [
        duration
        for duration in durations
        if duration <= remaining_beats
    ]


def get_duration_weights(
    candidates,
    time_signature,
    rhythmic_complexity=0.5
):
    """
    Assign duration weights based on rhythmic
    complexity and the meter's primary pulse.
    """

    if not 0 <= rhythmic_complexity <= 1:
        raise ValueError(
            "Rhythmic complexity must be between 0 and 1."
        )

    if not candidates:
        raise ValueError("No duration candidates available.")

    target_duration = (
        time_signature.pulse_duration
        * (2.0 - 1.75 * rhythmic_complexity)
    )

    return {
        duration: exp(
            -abs(duration - target_duration)
            / time_signature.pulse_duration
        )
        for duration in candidates
    }


def choose_rhythmic_duration(
    remaining_beats,
    time_signature,
    rhythmic_complexity=0.5,
    rng=None
):
    """
    Select a weighted random duration that
    fits within the remaining measure.
    """

    if rng is None:
        rng = random

    candidates = get_duration_candidates(
        remaining_beats
    )

    weights = get_duration_weights(
        candidates,
        time_signature,
        rhythmic_complexity
    )

    return rng.choices(
        list(weights.keys()),
        weights=list(weights.values()),
        k=1
    )[0]


def generate_measure_rhythm(
    time_signature,
    rhythmic_complexity=0.5,
    start_beat=0.0,
    rng=None
):
    """
    Generate rhythmic events that exactly fill
    one measure.
    """

    if not 0 <= rhythmic_complexity <= 1:
        raise ValueError(
            "Rhythmic complexity must be between 0 and 1."
        )

    if start_beat < 0:
        raise ValueError(
            "Start beat cannot be negative."
        )

    if rng is None:
        rng = random

    measure_length = time_signature.beats_per_measure

    # Our smallest supported duration is 0.25 beats.
    if not isclose(
        measure_length / 0.25,
        round(measure_length / 0.25),
        abs_tol=1e-9
    ):
        raise ValueError(
            "Measure length requires unsupported subdivisions."
        )

    rhythm = []
    position = 0.0

    while position < measure_length:

        remaining = measure_length - position

        duration = choose_rhythmic_duration(
            remaining_beats=remaining,
            time_signature=time_signature,
            rhythmic_complexity=rhythmic_complexity,
            rng=rng
        )

        rhythm.append(
            (start_beat + position, duration)
        )

        position += duration

    return rhythm


def generate_rhythm(
    time_signature,
    measures=4,
    rhythmic_complexity=0.5,
    start_beat=0.0,
    rng=None
):
    """
    Generate a complete rhythmic sequence
    across multiple measures.
    """

    if (
        not isinstance(measures, int)
        or isinstance(measures, bool)
        or measures < 1
    ):
        raise ValueError(
            "Measures must be a positive integer."
        )

    if rng is None:
        rng = random

    rhythm = []

    measure_length = time_signature.beats_per_measure

    for measure in range(measures):

        measure_start = (
            start_beat + measure * measure_length
        )

        measure_rhythm = generate_measure_rhythm(
            time_signature=time_signature,
            rhythmic_complexity=rhythmic_complexity,
            start_beat=measure_start,
            rng=rng
        )

        rhythm.extend(measure_rhythm)

    return rhythm

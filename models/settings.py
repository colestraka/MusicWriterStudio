
from dataclasses import dataclass
from math import isfinite

from music.notes import NOTE_NAMES


@dataclass
class CompositionSettings:
    tonic: str = "C"
    mode: str = "major"
    tempo: float = 120.0
    time_signature: tuple[int, int] = (4, 4)
    measures: int = 8

    melody_range: tuple[int, int] = (60, 79)
    melodic_complexity: float = 0.5
    rhythmic_complexity: float = 0.5

    cadence_type: str = "authentic"
    allow_chromatic_harmony: bool = False
    generate_accompaniment: bool = True

    random_seed: int | None = None

    def __post_init__(self):
        self.validate()

    def validate(self):
        if self.tonic not in NOTE_NAMES:
            raise ValueError("Invalid tonic.")

        if self.mode not in ("major", "minor"):
            raise ValueError("Invalid mode.")

        if (
            type(self.tempo) not in (int, float)
            or not isfinite(self.tempo)
            or self.tempo <= 0
        ):
            raise ValueError(
                "Tempo must be positive and finite."
            )

        if (
            not isinstance(self.time_signature, tuple)
            or len(self.time_signature) != 2
        ):
            raise ValueError("Invalid time signature.")

        numerator, denominator = self.time_signature

        if (
            type(numerator) is not int
            or numerator <= 0
            or type(denominator) is not int
            or denominator not in (1, 2, 4, 8, 16, 32)
        ):
            raise ValueError("Invalid time signature.")

        if type(self.measures) is not int or self.measures <= 0:
            raise ValueError(
                "Measures must be a positive integer."
            )

        if (
            not isinstance(self.melody_range, tuple)
            or len(self.melody_range) != 2
        ):
            raise ValueError("Invalid melody range.")

        low, high = self.melody_range

        if (
            type(low) is not int
            or type(high) is not int
            or not 0 <= low <= high <= 127
        ):
            raise ValueError("Invalid melody range.")

        for value in (
            self.melodic_complexity,
            self.rhythmic_complexity
        ):
            if (
                type(value) not in (int, float)
                or not 0 <= value <= 1
            ):
                raise ValueError(
                    "Complexity must be between 0 and 1."
                )

        if self.cadence_type not in (
            "authentic",
            "half",
            "plagal",
            "deceptive"
        ):
            raise ValueError("Invalid cadence type.")

        if (
            type(self.allow_chromatic_harmony) is not bool
            or type(self.generate_accompaniment) is not bool
        ):
            raise ValueError(
                "Generation flags must be booleans."
            )

        if (
            self.random_seed is not None
            and type(self.random_seed) is not int
        ):
            raise ValueError(
                "Random seed must be an integer or None."
            )

    @property
    def beats_per_measure(self):
        numerator, denominator = self.time_signature

        return numerator * 4 / denominator

    @property
    def total_beats(self):
        return self.measures * self.beats_per_measure

    @property
    def duration_seconds(self):
        return self.total_beats * 60 / self.tempo

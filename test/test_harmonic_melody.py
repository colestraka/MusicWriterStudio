
import random

from music.generator import generate_harmonic_melody
from music.rhythm import TimeSignature
from music.melody import get_scale_pitch_classes
from music.voice_leading import get_chord_tone_pitch_classes


def test_harmonic_melody():

    cases = [
        ("C", "major", [
            ("C", "major"),
            ("F", "major"),
            ("G", "major"),
            ("C", "major")
        ]),

        ("A", "minor", [
            ("A", "minor"),
            ("D", "minor"),
            ("E", "major"),
            ("A", "minor")
        ])
    ]

    for root, mode, identities in cases:

        for meter in [
            TimeSignature(4, 4),
            TimeSignature(6, 8),
            TimeSignature(7, 8)
        ]:

            melody = generate_harmonic_melody(
                root=root,
                time_signature=meter,
                chord_identities=identities,
                scale_type=mode,
                pitch_range=(60, 79),
                rng=random.Random(42)
            )

            scale = get_scale_pitch_classes(root, mode)

            position = 0.0

            for note in melody.notes:

                assert 60 <= note.pitch <= 79
                assert note.start_beat == position
                assert note.duration > 0

                index = int(
                    note.start_beat
                    / meter.beats_per_measure
                )

                chord_root, quality = identities[index]

                chord = set(
                    get_chord_tone_pitch_classes(
                        chord_root, quality
                    )
                )

                assert note.pitch % 12 in scale | chord

                assert note.end_beat <= (
                    (index + 1) * meter.beats_per_measure
                )

                position = note.end_beat

            assert melody.duration == (
                len(identities) * meter.beats_per_measure
            )

            print(
                f"{root} {mode} | {meter}: "
                f"{melody.note_count} notes - Passed!"
            )


def test_reproducibility():

    def generate(seed):

        return generate_harmonic_melody(
            root="C",
            time_signature=TimeSignature(4, 4),
            chord_identities=[
                ("C", "major"),
                ("G", "major")
            ],
            rng=random.Random(seed)
        )

    first = generate(42)
    second = generate(42)

    assert first.notes == second.notes

    print("Seed reproducibility: Passed!")


if __name__ == "__main__":

    print("HARMONIC MELODY TESTS")
    print("=" * 45)

    test_harmonic_melody()
    test_reproducibility()

    print("\nAll tests passed!")

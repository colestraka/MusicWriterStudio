
from music.harmony import (
    get_diatonic_chord_identity,
    get_diatonic_chord
)

from music.notes import NOTE_NAMES


def test_chord_identities():
    cases = [
        ("C", 1, "major", ("C", "major")),
        ("C", 2, "major", ("D", "minor")),
        ("C", 7, "major", ("B", "diminished")),
        ("D", 5, "major", ("A", "major")),
        ("A", 1, "minor", ("A", "minor")),
        ("A", 5, "minor", ("E", "minor")),
        ("A", 5, "harmonic_minor", ("E", "major")),
        ("A", 7, "harmonic_minor", ("G#", "diminished")),
        ("A", 3, "harmonic_minor", ("C", "augmented"))
    ]

    print("CHORD IDENTITY TESTS")
    print("=" * 45)

    for root, degree, mode, expected in cases:
        result = get_diatonic_chord_identity(
            root, degree, mode
        )

        assert result == expected

        print(
            f"{root} {mode}, degree {degree}: "
            f"{result[0]} {result[1]} - Passed"
        )


def test_chord_construction():
    count = 0

    for root in NOTE_NAMES:
        for mode in ["major", "minor", "harmonic_minor"]:
            for degree in range(1, 8):

                identity = get_diatonic_chord_identity(
                    root, degree, mode
                )

                chord = get_diatonic_chord(
                    root=root,
                    degree=degree,
                    scale_type=mode,
                    start_beat=2,
                    duration=3
                )

                assert len(chord) == 3
                assert chord[0].pitch % 12 == (
                    NOTE_NAMES.index(identity[0])
                )

                assert all(
                    note.start_beat == 2
                    and note.duration == 3
                    for note in chord
                )

                count += 1

    print(f"\n{count} chord construction tests passed!")


if __name__ == "__main__":
    test_chord_identities()
    test_chord_construction()

    print("\nAll tests passed!")

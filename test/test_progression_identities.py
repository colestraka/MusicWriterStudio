
from music.progressions import build_progression_from_degrees
from music.chords import CHORD_INTERVALS
from music.notes import NOTE_NAMES


def test_progression_identities():
    cases = [
        (
            "C", "major",
            [("C", "major"), ("F", "major"),
             ("G", "major"), ("C", "major")]
        ),
        (
            "A", "minor",
            [("A", "minor"), ("D", "minor"),
             ("E", "major"), ("A", "minor")]
        )
    ]

    for root, mode, expected in cases:

        progression, identities = build_progression_from_degrees(
            root=root,
            degrees=[1, 4, 5, 1],
            scale_type=mode,
            cadence_type="authentic",
            return_identities=True
        )

        assert identities == expected

        print(f"\n{root} {mode.upper()}")
        print("=" * 45)

        for index, (chord, identity) in enumerate(
            zip(progression, identities)
        ):
            chord_root, chord_type = identity

            expected_pitches = {
                (NOTE_NAMES.index(chord_root) + interval) % 12
                for interval in CHORD_INTERVALS[chord_type]
            }

            actual_pitches = {
                note.pitch % 12 for note in chord
            }

            assert actual_pitches == expected_pitches

            assert all(
                note.start_beat == index * 4
                and note.duration == 4
                for note in chord
            )

            print(
                f"{chord_root} {chord_type}: "
                f"{[note.name for note in chord]}"
            )

        print("Passed!")


def test_backward_compatibility():
    progression = build_progression_from_degrees(
        root="C",
        degrees=[1, 4, 5, 1]
    )

    assert isinstance(progression, list)
    assert len(progression) == 4
    assert all(len(chord) == 3 for chord in progression)

    print("\nBackward compatibility: Passed!")


if __name__ == "__main__":
    test_progression_identities()
    test_backward_compatibility()

    print("\nAll tests passed!")

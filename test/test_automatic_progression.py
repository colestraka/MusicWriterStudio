
from music.progressions import generate_automatic_progression
from music.voicing import is_valid_satb_voicing
from music.chords import CHORD_INTERVALS
from music.notes import NOTE_NAMES


def test_satb_generation():

    for root, mode in [("C", "major"), ("A", "minor")]:

        degrees, progression, identities = (
            generate_automatic_progression(
                root=root,
                length=4,
                scale_type=mode,
                cadence_type="authentic",
                optimization_method="satb",
                return_identities=True
            )
        )

        print(f"\n{root} {mode.upper()}")
        print("=" * 50)

        assert len(degrees) == 4
        assert len(progression) == 4
        assert len(identities) == 4
        assert degrees[-2:] == [5, 1]

        for index, (chord, identity) in enumerate(
            zip(progression, identities)
        ):
            chord_root, chord_type = identity

            assert len(chord) == 4
            assert is_valid_satb_voicing(chord)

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
                f"Degree {degrees[index]} | "
                f"{chord_root} {chord_type} | "
                f"{[note.name for note in chord]}"
            )

        # Verify root-position cadential chords.
        for index in [-2, -1]:

            bass = min(
                progression[index],
                key=lambda note: note.pitch
            )

            expected_root = NOTE_NAMES.index(
                identities[index][0]
            )

            assert bass.pitch % 12 == expected_root

        # Minor cadences must use a major dominant.
        if mode == "minor":
            assert identities[-2] == ("E", "major")

        print("SATB generation: Passed!")
        print("Cadential constraints: Passed!")


def test_backward_compatibility():

    degrees, progression = generate_automatic_progression(
        root="C",
        length=4
    )

    assert len(degrees) == 4
    assert len(progression) == 4

    print("\nBackward compatibility: Passed!")


if __name__ == "__main__":
    test_satb_generation()
    test_backward_compatibility()

    print("\nAll tests passed!")

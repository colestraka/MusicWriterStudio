
from music.melody import (
    get_melodic_pitch_candidates,
    get_pitch_candidates
)

from music.notes import Note


def test_melodic_candidates():

    cases = [
        ("C", "major", "C", "major",
         [60, 64, 67, 72], [62, 65, 69, 71]),

        ("C", "major", "G", "dominant7",
         [62, 65, 67, 71], [60, 64, 69, 72]),

        ("A", "minor", "E", "major",
         [64, 68, 71], [60, 62, 65, 67, 69, 72])
    ]

    for root, mode, chord_root, quality, tones, others in cases:

        candidates = get_melodic_pitch_candidates(
            root=root,
            chord_root=chord_root,
            chord_type=quality,
            scale_type=mode,
            pitch_range=(60, 72)
        )

        assert candidates["chord_tones"] == tones
        assert candidates["non_chord_tones"] == others

        print(f"\n{root} {mode} | {chord_root} {quality}")

        for category, pitches in candidates.items():

            names = [
                Note(pitch, 0, 1).name
                for pitch in pitches
            ]

            print(f"{category}: {names}")

        print("Passed!")

    assert get_pitch_candidates({0}, (61, 63)) == []

    print("\nRestricted pitch range: Passed!")
    print("\nAll tests passed!")


if __name__ == "__main__":
    test_melodic_candidates()

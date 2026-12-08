
from music.melody import evaluate_melodic_pitch
from music.notes import Note


def test_melodic_scoring():

    scale = {0, 2, 4, 5, 7, 9, 11}
    chord = {0, 4, 7}

    previous_pitch = 64

    cases = [
        (60, 2),
        (62, 6),
        (64, 1),
        (65, 6),
        (67, 2),
        (72, 8),
        (66, 12)
    ]

    print("MELODIC SCORING TESTS")
    print("=" * 45)

    for pitch, expected in cases:

        score = evaluate_melodic_pitch(
            pitch=pitch,
            previous_pitch=previous_pitch,
            chord_pitch_classes=chord,
            scale_pitch_classes=scale,
            strong_beat=True
        )

        assert score == expected

        name = Note(pitch, 0, 1).name

        print(f"{name}: Cost {score} - Passed")

    # Weak-beat non-chord tone.
    assert evaluate_melodic_pitch(
        65, 64, chord, scale, False
    ) == 1

    print("\nWeak-beat scoring: Passed")

    # Raised leading tone in A minor.
    minor_scale = {9, 11, 0, 2, 4, 5, 7}
    dominant_chord = {4, 8, 11}

    assert evaluate_melodic_pitch(
        68, 67, dominant_chord, minor_scale, True
    ) == 0

    print("Chromatic chord tone: Passed")

    # First note of a melody.
    assert evaluate_melodic_pitch(
        60, None, chord, scale, True
    ) == 0

    print("Initial note scoring: Passed")

    print("\nAll tests passed!")


if __name__ == "__main__":
    test_melodic_scoring()

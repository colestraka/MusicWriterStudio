
from models.settings import CompositionSettings
from music.composition_generator import generate_composition


def test_composition_generation():

    cases = [
        ("C", "major", (4, 4)),
        ("A", "minor", (6, 8)),
        ("D", "major", (3, 4))
    ]

    for tonic, mode, meter in cases:

        settings = CompositionSettings(
            tonic=tonic,
            mode=mode,
            time_signature=meter,
            measures=4,
            tempo=100,
            random_seed=42
        )

        composition = generate_composition(
            settings,
            title="Test Composition"
        )

        assert composition.title == "Test Composition"
        assert composition.tonic == tonic
        assert composition.mode == mode
        assert composition.tempo == 100
        assert composition.time_signature == meter

        assert composition.track_count == 5
        assert composition.measure_count == 4
        assert composition.duration == settings.total_beats

        melody = composition.get_track("Melody")

        assert melody.note_count > 0

        assert all(
            settings.melody_range[0]
            <= note.pitch
            <= settings.melody_range[1]
            for note in melody.notes
        )

        for voice in [
            "Bass", "Tenor", "Alto", "Soprano"
        ]:

            track = composition.get_track(voice)

            assert track.note_count == 4
            assert track.duration == settings.total_beats

        print(f"\n{tonic} {mode} | {meter}")
        print(f"Tracks: {composition.track_count}")
        print(f"Notes: {composition.note_count}")
        print(f"Measures: {composition.measure_count}")
        print(f"Duration: {composition.duration} beats")

        for track in composition.tracks:

            print(
                f"  {track.name}: "
                f"{track.note_count} notes"
            )

        print("Passed!")


def test_melody_only():

    settings = CompositionSettings(
        measures=4,
        generate_accompaniment=False
    )

    composition = generate_composition(settings)

    assert composition.track_count == 1
    assert composition.get_track("Melody") is not None
    assert composition.duration == settings.total_beats

    print("\nMelody-only generation: Passed!")


if __name__ == "__main__":

    print("COMPOSITION GENERATION TESTS")
    print("=" * 45)

    test_composition_generation()
    test_melody_only()

    print("\nAll tests passed!")

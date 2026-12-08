
from pathlib import Path
from xml.etree import ElementTree

from models.composition import Composition
from models.track import Track
from music.notes import Note

from music.musicxml import (
    composition_to_score,
    composition_to_musicxml
)


def test_musicxml_conversion():

    composition = Composition(
        title="MusicXML Conversion Test",
        tonic="C",
        mode="major",
        tempo=100,
        time_signature=(4, 4)
    )

    melody = Track(name="Melody")

    melody.add_notes([
        Note(60, 0, 1),
        Note(62, 1, 0.5),
        Note(64, 1.5, 0.5),
        Note(65, 2, 0.25),
        Note(67, 2.25, 0.25),
        Note(69, 2.5, 0.25),
        Note(71, 2.75, 0.25),
        Note(72, 3, 1),
        Note(60, 4, 4)
    ])

    bass = Track(name="Bass")

    bass.add_notes([
        Note(48, 0, 4),
        Note(43, 4, 2),
        Note(48, 6, 2)
    ])

    composition.add_track(melody)
    composition.add_track(bass)

    score = composition_to_score(composition)

    # Verify the number of parts.
    assert len(score.parts) == 2

    # Verify note counts.
    assert len(score.parts[0].recurse().notes) == 9
    assert len(score.parts[1].recurse().notes) == 3

    # Verify pitch, position and duration.
    for source_track, part in zip(
        composition.tracks,
        score.parts
    ):

        for source, converted in zip(
            source_track.notes,
            part.notes
        ):

            assert source.pitch == converted.pitch.midi

            assert (
                source.start_beat
                == converted.offset
            )

            assert (
                source.duration
                == converted.duration.quarterLength
            )

    musicxml = composition_to_musicxml(
        composition
    )

    # Verify that the exported XML is valid.
    root = ElementTree.fromstring(musicxml)

    assert root.tag == "score-partwise"
    assert len(root.findall("part")) == 2

    output_path = (
        Path(__file__).resolve().parent
        / "conversion_test.musicxml"
    )

    output_path.write_text(
        musicxml,
        encoding="utf-8"
    )

    print("Track conversion: PASSED")
    print("Pitch preservation: PASSED")
    print("Rhythmic positioning: PASSED")
    print("Duration preservation: PASSED")
    print("MusicXML export: PASSED")

    print(f"\nSaved to: {output_path}")


if __name__ == "__main__":
    test_musicxml_conversion()

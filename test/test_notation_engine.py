
from pathlib import Path

from music21 import stream, note, meter, clef, key
from music21.musicxml.m21ToXml import GeneralObjectExporter
from music21 import beam, metadata
import verovio


def test_notation_engine():

    # Create a musical score.
    score = stream.Score()
    part = stream.Part()

    part.append(clef.TrebleClef())
    part.append(key.Key("C"))
    part.append(meter.TimeSignature("4/4"))

    # Measure 1: Quarter notes.
    for pitch in ["C4", "D4", "E4", "F4"]:
        part.append(
            note.Note(pitch, quarterLength=1.0)
        )

    # Measure 2: Eighth notes.
    for pitch in [
        "G4", "A4", "B4", "C5",
        "B4", "A4", "G4", "F4"
    ]:
        part.append(
            note.Note(pitch, quarterLength=0.5)
        )

    # Measure 3: Sixteenth and half notes.
    for pitch in [
        "E4", "F4", "G4", "A4",
        "G4", "F4", "E4", "D4"
    ]:
        part.append(
            note.Note(pitch, quarterLength=0.25)
        )

    part.append(
        note.Note("G4", quarterLength=2.0)
    )

    # Measure 4: Whole note.
    part.append(
        note.Note("C4", quarterLength=4.0)
    )

    score.append(part)

    # Prepare the score for notation.
    score = score.makeNotation(inPlace=False)

    # Set the score title.
    score.metadata = metadata.Metadata()
    score.metadata.title = "Music Writer - Notation Test"

    # Explicitly group the sixteenth notes.
    measure_three = score.parts[0].measure(3)

    sixteenth_notes = [
        n for n in measure_three.notes
        if n.duration.quarterLength == 0.25
    ]

    for start in range(0, len(sixteenth_notes), 4):

        group = sixteenth_notes[start:start + 4]

        if len(group) != 4:
            continue

        for index, current_note in enumerate(group):

            if index == 0:
                beam_type = "start"
            elif index == len(group) - 1:
                beam_type = "stop"
            else:
                beam_type = "continue"

            current_note.beams = beam.Beams()

            current_note.beams.append(beam_type)
            current_note.beams.append(beam_type)

    # Convert to MusicXML.
    exporter = GeneralObjectExporter(score)
    exporter.makeNotation = False

    musicxml = exporter.parse().decode("utf-8")

    # Initialize Verovio.
    toolkit = verovio.toolkit()

    toolkit.setOptions({
        "pageWidth": 1800,
        "pageHeight": 600,
        "scale": 50,
        "adjustPageHeight": True,
        "breaks": "none"
    })

    # Load the MusicXML score.
    if not toolkit.loadData(musicxml):
        raise RuntimeError(
            "Verovio could not load the score."
        )

    # Render the first page as SVG.
    svg = toolkit.renderToSVG(1)

    assert "<svg" in svg

    # Save the test files.
    output_directory = Path(__file__).resolve().parent

    xml_path = output_directory / "test_score.musicxml"
    svg_path = output_directory / "test_score.svg"

    xml_path.write_text(musicxml, encoding="utf-8")
    svg_path.write_text(svg, encoding="utf-8")

    print("MusicXML conversion successful!")
    print("Verovio rendering successful!")
    print(f"MusicXML saved to: {xml_path}")
    print(f"SVG saved to: {svg_path}")


if __name__ == "__main__":
    test_notation_engine()

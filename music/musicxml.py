
from music21 import (
    stream,
    note,
    meter,
    key,
    tempo,
    clef,
    metadata
)

from music21.musicxml.m21ToXml import (
    GeneralObjectExporter
)

from models.composition import Composition


def convert_note(source_note):

    converted_note = note.Note()

    converted_note.pitch.midi = source_note.pitch

    converted_note.duration.quarterLength = (
        source_note.duration
    )

    converted_note.volume.velocity = (
        source_note.velocity
    )

    return converted_note


def convert_track(track, composition):

    part = stream.Part()

    part.partName = track.name

    # Assign an initial clef based on track role.
    if track.name.lower() in ["bass", "tenor"]:
        part.insert(0, clef.BassClef())
    else:
        part.insert(0, clef.TrebleClef())

    # Add the key signature.
    part.insert(
        0,
        key.Key(
            composition.tonic,
            composition.mode
        )
    )

    # Add the time signature.
    numerator, denominator = (
        composition.time_signature
    )

    part.insert(
        0,
        meter.TimeSignature(
            f"{numerator}/{denominator}"
        )
    )

    # Convert and position every note.
    for source_note in track.notes:

        converted_note = convert_note(
            source_note
        )

        part.insert(
            source_note.start_beat,
            converted_note
        )

    return part


def composition_to_score(composition):

    if not isinstance(composition, Composition):
        raise TypeError(
            "Expected a Composition object."
        )

    score = stream.Score()

    # Add composition metadata.
    score.metadata = metadata.Metadata()

    score.metadata.title = composition.title

    if composition.composer:
        score.metadata.composer = (
            composition.composer
        )

    # Convert every track into a musical part.
    for index, track in enumerate(
        composition.tracks
    ):

        part = convert_track(
            track,
            composition
        )

        # Display tempo on the first part.
        if index == 0:
            part.insert(
                0,
                tempo.MetronomeMark(
                    number=composition.tempo
                )
            )

        score.insert(0, part)

    return score


def composition_to_musicxml(composition):

    score = composition_to_score(composition)

    exporter = GeneralObjectExporter(score)

    return exporter.parse().decode("utf-8")

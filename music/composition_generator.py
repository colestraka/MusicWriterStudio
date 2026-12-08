
import random

from models.composition import Composition
from models.settings import CompositionSettings
from models.track import Track

from music.rhythm import TimeSignature
from music.progressions import generate_automatic_progression
from music.generator import generate_harmonic_melody


def generate_composition(
    settings,
    title="Untitled",
    composer=""
):
    """
    Generate a complete composition containing
    a melody and optional SATB accompaniment.
    """

    if not isinstance(settings, CompositionSettings):
        raise TypeError(
            "Expected a CompositionSettings object."
        )

    settings.validate()

    if settings.measures < 3:
        raise ValueError(
            "Composition generation currently requires "
            "at least three measures."
        )

    rng = random.Random(settings.random_seed)

    time_signature = TimeSignature(
        *settings.time_signature
    )

    composition = Composition.from_settings(
        settings=settings,
        title=title,
        composer=composer
    )

    # Generate the harmonic progression.
    degrees, progression, identities = (
        generate_automatic_progression(
            root=settings.tonic,
            length=settings.measures,
            scale_type=settings.mode,
            chord_duration=settings.beats_per_measure,
            cadence_type=settings.cadence_type,
            optimize_voicing=settings.generate_accompaniment,
            optimization_method="satb",
            return_identities=True
        )
    )

    # Generate the melody.
    melody = generate_harmonic_melody(
        root=settings.tonic,
        time_signature=time_signature,
        chord_identities=identities,
        scale_type=settings.mode,
        pitch_range=settings.melody_range,
        melodic_complexity=settings.melodic_complexity,
        rhythmic_complexity=settings.rhythmic_complexity,
        rng=rng
    )

    # Construct the melody track.
    melody_track = Track(name="Melody")

    melody_track.add_notes(melody.notes)

    composition.add_track(melody_track)

    # Construct individual accompaniment tracks.
    if settings.generate_accompaniment:

        voice_names = [
            "Bass",
            "Tenor",
            "Alto",
            "Soprano"
        ]

        for voice_index, voice_name in enumerate(
            voice_names
        ):

            track = Track(name=voice_name)

            for chord in progression:

                note = chord[voice_index]

                track.add_note(note.transpose(0))

            composition.add_track(track)

    return composition

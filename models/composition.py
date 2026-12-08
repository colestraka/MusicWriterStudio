from models.settings import CompositionSettings
from dataclasses import dataclass, field
from math import ceil

from models.track import Track


@dataclass
class Composition:
    title: str = "Untitled"
    composer: str = ""
    tonic: str = "C"
    mode: str = "major"
    tempo: float = 120.0
    time_signature: tuple[int, int] = (4, 4)
    tracks: list[Track] = field(default_factory=list)


    @classmethod
    def from_settings(
        cls,
        settings: CompositionSettings,
        title: str = "Untitled",
        composer: str = ""
    ):
        if not isinstance(settings, CompositionSettings):
            raise TypeError(
                "Expected a CompositionSettings object."
            )

        settings.validate()

        return cls(
            title=title,
            composer=composer,
            tonic=settings.tonic,
            mode=settings.mode,
            tempo=settings.tempo,
            time_signature=settings.time_signature
        )


    def add_track(self, track: Track):
        if not isinstance(track, Track):
            raise TypeError(
                "Composition can only contain Track objects."
            )

        if any(existing is track for existing in self.tracks):
            raise ValueError("Track already exists in composition.")

        self.tracks.append(track)

    def remove_track(self, track: Track):
        for index, existing in enumerate(self.tracks):
            if existing is track:
                del self.tracks[index]
                return

        raise ValueError("Track does not exist in composition.")

    def get_track(self, name: str):
        for track in self.tracks:
            if track.name == name:
                return track

        return None

    def clear_tracks(self):
        self.tracks.clear()

    def get_all_notes(self):
        notes = [
            note
            for track in self.tracks
            for note in track.notes
        ]

        return sorted(
            notes,
            key=lambda note: (note.start_beat, note.pitch)
        )

    @property
    def track_count(self):
        return len(self.tracks)

    @property
    def note_count(self):
        return sum(
            track.note_count for track in self.tracks
        )

    @property
    def duration(self):
        return max(
            (track.duration for track in self.tracks),
            default=0.0
        )

    @property
    def beats_per_measure(self):
        numerator, denominator = self.time_signature

        return numerator * (4 / denominator)

    @property
    def measure_count(self):
        return ceil(
            self.duration / self.beats_per_measure
        )

    @property
    def duration_seconds(self):
        return self.duration * (60 / self.tempo)

    @property
    def pitch_range(self):
        notes = self.get_all_notes()

        if not notes:
            return None

        pitches = [note.pitch for note in notes]

        return min(pitches), max(pitches)

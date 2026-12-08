
from dataclasses import dataclass


NOTE_NAMES = [
    "C", "C#", "D", "D#", "E", "F",
    "F#", "G", "G#", "A", "A#", "B"
]


@dataclass
class Note:
    pitch: int
    start_beat: float
    duration: float
    velocity: int = 90

    @property
    def name(self):
        note_name = NOTE_NAMES[self.pitch % 12]
        octave = (self.pitch // 12) - 1
        return f"{note_name}{octave}"

    @property
    def end_beat(self):
        return self.start_beat + self.duration

    def transpose(self, semitones):
        return Note(
            pitch=self.pitch + semitones,
            start_beat=self.start_beat,
            duration=self.duration,
            velocity=self.velocity
        )

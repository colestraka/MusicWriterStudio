# Music Writer Studio

An algorithmic music composition application that combines computational music theory, optimization algorithms, and an interactive desktop interface to generate and visualize musical compositions.

Music Writer Studio bridges computer science and music theory through an extensible platform for intelligent music composition.

**Project Status:** Active Development

## Features

### Composition Engine

- Automatic harmonic progression generation
- Major and minor key support
- Context-aware harmonic analysis
- Configurable cadence generation
- Intelligent melody generation
- Probability-based rhythmic generation
- Configurable melodic and rhythmic complexity
- Multi-track composition generation

### Optimization and Algorithms

- Dynamic programming for voice-leading optimization
- Weighted probabilistic selection
- Harmonic constraint evaluation
- SATB voicing generation
- Melodic candidate scoring
- Metric strength analysis
- Context-aware pitch selection

### Graphical Interface

- Interactive desktop application
- Professional sheet music engraving
- Multi-track piano roll visualization
- Configurable composition settings
- Horizontal and vertical zoom controls
- Interactive workspace navigation
- Track visualization
- Dynamic composition regeneration

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core application development |
| PySide6 | Desktop graphical interface |
| Qt WebEngine | Sheet music display |
| music21 | Music processing and MusicXML conversion |
| Verovio | Professional music engraving |
| Git | Version control |

## Software Architecture

The application follows a modular architecture that separates musical algorithms, data models, notation processing, and graphical presentation.

```text
MusicWriterStudio/
├── database/
├── gui/
│   ├── app.py
│   ├── controls.py
│   ├── piano_roll.py
│   ├── staff_view.py
│   ├── track_panel.py
│   └── workspace_toolbar.py
├── models/
│   ├── composition.py
│   ├── settings.py
│   └── track.py
├── music/
│   ├── chords.py
│   ├── composition_generator.py
│   ├── engraving.py
│   ├── generator.py
│   ├── harmonic_context.py
│   ├── harmony.py
│   ├── intervals.py
│   ├── melody.py
│   ├── musicxml.py
│   ├── notes.py
│   ├── optimizer.py
│   ├── progressions.py
│   ├── rhythm.py
│   ├── scales.py
│   ├── voice_leading.py
│   └── voicing.py
├── test/
├── main.py
├── requirements.txt
└── README.md
```

## Composition Pipeline

```text
User Composition Settings
          |
          v
Harmonic Progression Generation
          |
          v
Harmonic Context Analysis
          |
          v
Voice-Leading Optimization
          |
          v
Melody and Rhythm Generation
          |
          v
Multi-Track Composition
          |
          +------------------+
          |                  |
          v                  v
   MusicXML Conversion    Piano Roll
          |
          v
   Verovio Engraving
          |
          v
     Staff Notation
```

## Installation

### 1. Clone the repository

Clone this repository using GitHub and navigate into the project directory.

### 2. Create a virtual environment

```bash
python -m venv .venv
```

### 3. Activate the virtual environment

Windows:

```powershell
.venv\Scripts\Activate.ps1
```

macOS/Linux:

```bash
source .venv/bin/activate
```

### 4. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 5. Launch the application

```bash
python main.py
```

## Testing

The project includes dedicated test modules covering:

- Chord identification
- Harmonic progression generation
- Melodic candidate generation
- Melodic scoring and selection
- Metric strength analysis
- Rhythmic generation and selection
- Composition generation
- MusicXML conversion
- Sheet music engraving

## Development Roadmap

### Completed

- [x] Core musical data models
- [x] Scale and interval systems
- [x] Chord generation
- [x] Harmonic progression generation
- [x] SATB voicing generation
- [x] Dynamic programming optimization
- [x] Harmonic context analysis
- [x] Intelligent melody generation
- [x] Rhythmic generation
- [x] Multi-track composition generation
- [x] MusicXML conversion
- [x] Professional sheet music engraving
- [x] Interactive graphical workspace

### Planned

- [ ] Real-time audio playback
- [ ] Playback transport controls
- [ ] Instrument synthesis
- [ ] Synchronized playback visualization
- [ ] Track volume and muting
- [ ] Interactive note editing
- [ ] Manual and assisted composition
- [ ] Undo and redo functionality
- [ ] SQLite project persistence
- [ ] MIDI export
- [ ] MusicXML file export
- [ ] Advanced musical intelligence
- [ ] Musical phrase and form generation
- [ ] Motif development
- [ ] Advanced orchestration

## Project Goals

Music Writer Studio aims to provide an environment where musicians can create, explore, and refine musical ideas through a combination of manual composition, algorithmic assistance, and automatic generation.

The long-term goal is to develop a comprehensive composition platform that balances computational efficiency, musical coherence, creative flexibility, and an intuitive user experience.

## Author

**Cole Straka**

Computer Science and Music Performance double major at Gustavus Adolphus College.

Developed as an independent software engineering project combining interests in algorithm design, software architecture, music theory, and creative technology.
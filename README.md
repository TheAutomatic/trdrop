# TRDrop v2

Video framerate, frametime, and screen tearing analysis tool for capture card footage.

Supports up to 4 videos side-by-side comparison. Automatically detects HDR (PQ/HLG) content and tonemaps to SDR for correct output.

## Setup

```bash
uv sync              # runtime only
uv sync --all-extras # with dev tools
```

## Run

```bash
uv run trdrop
```

## Usage

### Quick Start

1. Launch the app — you will see a left sidebar for inputs/settings and a preview area on the right
2. Click **"+ Add Video"** or drag video files into the window (up to 4 videos)
3. *(Optional)* Adjust **Duplicate Threshold**, toggle **Generate Profile** / **Generate Frametime**, and set **Select Video Output** / **Select CSV Output**
4. Click **"▶ Start"** in the bottom bar to begin processing
5. Wait for completion, or click **"⏸ Pause"** and use **Seek Frame** to inspect individual frames

### Interface Overview

**Left Sidebar**

| Control | Description |
|---------|-------------|
| **"+ Add Video"** | Add video files (MP4, MKV, AVI, MOV, WebM). Supports multiple selection, up to 4 videos |
| **"- Remove"** | Remove the last loaded video |
| **Duplicate Threshold** | Pixel difference ratio threshold (`0.001`–`0.100`, default `0.020`) |
| **Generate Profile** | Enable performance profiling (`trdrop_profile.csv` and summary on completion) |
| **Generate Frametime** | Show frametime plot overlay in preview and exported video |
| **Select CSV Output** | Set CSV export path for frame-by-frame metrics |
| **Select Video Output** | Set MP4 output path for the composited video with overlays |
| **Preset Config (.yaml)** | Load or save a YAML preset file (see [Preset Configuration](#preset-configuration)) |
| **About TRDrop** / **🌐** | Show version info / toggle UI language between English and Chinese |

**Right Panel & Bottom Bar**

| Control | Description |
|---------|-------------|
| State Indicator | Colored circle showing engine state (gray=idle, blue=ready, green=processing, orange=paused, purple=complete, red=error) |
| Progress / ETA | Shows processed frame count, completion percentage, ETA, and processing speed |
| **"▶ Start"** | Begin processing (enabled when videos are loaded) |
| **"⏸ Pause"** / **"▶ Resume"** | Pause or resume processing |
| **"⏹ Reset"** | Clear everything and return to idle state |
| **Seek Frame** + **"Go"** | Jump to a specific processed frame (enabled when paused or completed) |

### Keyboard Shortcuts

- **Ctrl+O / Cmd+O** — Add video file(s)
- **Ctrl+Q / Cmd+Q** — Exit the application

### Drag and Drop

Drag video files directly into the window to load them (when idle or ready). Supported formats: MP4, MKV, AVI, MOV, WebM.

### Workflow

1. **Load videos** — Use "+ Add Video", Ctrl+O/Cmd+O, or drag-and-drop
2. **Configure parameters & exports** — Optionally adjust threshold, frametime plot, profiling, and CSV/video output paths
3. **Load preset** — Click "Preset Config (.yaml)" to load or save a YAML preset for overlay customization (optional)
4. **Start processing** — The preview area shows composited frames in real-time with FPS/frametime overlays
5. **Inspect frames** — Pause processing, enter a frame number in "Seek Frame", and click "Go"
6. **View results** — After completion, check the exported video and/or CSV file

### Outputs

- **Video (.mp4)** — Composited video with all loaded videos arranged in a grid, FPS/frametime overlays, and optional plots
- **CSV (.csv)** — One row per frame per video, columns include: `frame_index`, `is_duplicate`, `diff_ratio`, `windowed_fps`, `smoothed_fps`, `average_fps`, `frametime_ms`, etc.

## Preset Configuration

TRDrop uses YAML preset files to control overlay appearance. Click **"Preset Config (.yaml)"** in the sidebar:

- **"Yes"** — Load an existing YAML preset
- **"No"** — Save the current preset as a YAML template to edit

See `trdrop_preset.example.yaml` for a fully commented example with all available parameters.

`export.resolution` sets the preview/export canvas size. `export.fps` resamples video frames while preserving playback speed; CSV metrics remain one row per analyzed frame per video. Set it to `null` to keep the source framerate.

### Key Concepts

- **Coordinates** are normalized 0.0–1.0 (0.5 = center of the frame)
- **Reference** can be `global` (relative to entire output frame) or `video:N` (relative to video N's region)
- **Colors** are RGBA arrays `[R, G, B, A]` with values 0–255

## HDR Support

TRDrop detects HDR using PQ/HLG transfer metadata and applies tonemapping to SDR for display and export. Bit depth or BT.2020 primaries alone do not enable HDR conversion. This includes:

- PQ EOTF decoding, or HLG decoding using the BT.2100 1000-nit reference display
- BT.2020 to BT.709 color gamut mapping
- Reinhard tonemapping
- BT.709 gamma encoding

No configuration needed — HDR detection and conversion happen automatically.

## Lint & Test

```bash
make check     # run lint + non-GUI tests
make lint      # isort, flake8, basedpyright
make test      # pytest (non-GUI tests)
make test-gui  # pytest (GUI tests; set QT_QPA_PLATFORM=offscreen for headless)
```

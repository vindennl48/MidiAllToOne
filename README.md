# MidiAllToOne

A Python application that aggregates MIDI messages from multiple input devices into a single virtual output port (`MidiAllToOne`). It includes a GUI for monitoring and managing connections.

## Features

- **Virtual Port Creation**: Creates a virtual MIDI port named "MidiAllToOne" that can be used as an input in other software (DAWs, synths, etc.).
- **Automatic Device Aggregation**: Automatically detects and connects to available MIDI input devices, forwarding their messages to the virtual port.
- **Device Management Rules**:
    - **Ignore List**: Specific devices can be configured to be ignored (e.g., "StageLight").
    - **Conditional Logic**: Supports "If-Then" rules to manage device conflicts (e.g., if "Morningstar MC6 Pro Port 1" is present, ignore "WIDI Bud Pro").
- **Hot-Plugging**: Continuously checks for new devices every 5 seconds.
- **GUI Logger**: Provides a real-time log of events (device connections, errors) in a scrollable window.

## Requirements

- Python 3.x
- `mido`
- `python-rtmidi` (Version **1.5.7** is strictly required)
- `tkinter` (Usually included with Python)

## Installation

1.  **Clone the repository:**
    ```bash
    git clone <repository_url>
    cd MidiAllToOne
    ```

2.  **Install dependencies:**
    It is critical to install the specific version of `python-rtmidi`.
    ```bash
    pip install mido "python-rtmidi==1.5.7"
    ```

## Usage

1.  **Run the application:**
    ```bash
    python main.py
    ```

2.  **Operation:**
    - The application will launch a GUI window titled "MidiAllToOne".
    - It will automatically create the "MidiAllToOne" virtual port.
    - It scans for connected MIDI devices and bridges them to the virtual port.
    - Check the GUI log for status updates (e.g., "--> Opened port: [Device Name]").

3.  **Connecting to your DAW/Software:**
    - Open your music software.
    - Look for a MIDI input device named `MidiAllToOne`.
    - Enable it to receive the aggregated MIDI data.

## Configuration

Settings can be modified directly in `main.py`:

- `IGNORE_DEVICES`: List of device names to exclude.
- `IF_THAN_DEVICES`: Logic to handle duplicate or conflicting devices.
- `RTMIDI_LIMIT`: Buffer size for MIDI messages.

## Modules

- `main.py`: Core logic for MIDI handling, device scanning, and bridging.
- `GUIApplication.py`: A reusable thread-safe `tkinter` GUI class that handles the display window and background tasks.

## License

[Add License Here]

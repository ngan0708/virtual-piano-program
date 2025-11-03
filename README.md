Hello everyone, 
This is the VIRTUAL PIANO PROGRAM written in Python using pygame and music21 libraries.

## Features:
- Play piano with keyboard or mouse
- Record and save melodies as MIDI files (press 2)
- View sheet music in MuseScore (press 3)
- Reset sheet music (press 4)

## Prerequisites
- Python 3.8 or higher
- MuseScore 4 (for MIDI functionality)

## Installation

### 1. Clone the repository
```bash
git clone https://github.com/ngan0708/virtual-piano-program.git
cd virtual-piano-program
```
### 2. Create a virtual environment (recommended)
```bash
python3 -m venv .venv
source .venv/bin/activate  # On macOS/Linux
# or
.venv\Scripts\activate     # On Windows
```
### 3. Install dependencies
```bash
pip install --upgrade pip
pip install -r requirements.txt
```

## Usage
Run the piano application:
```bash
python3 piano.py
```

## Dependencies
- `pygame==2.6.1` - For audio playback and game interface
- `music21==9.9.1` - For music theory and MuseScore integration

## Project Structure
```
virtual-piano-program/
├── piano.py              # Main piano application
├── piano_lists.py        # Piano configuration and data
├── requirements.txt      # Python dependencies
├── assets/
│   ├── *.ttf            # Font files for UI
│   └── notes/           # Audio files for piano notes
└── README.md            # This file
```

## System Requirements
- **macOS**: MuseScore 4 should be installed in `/Applications/MuseScore 4.app/`
- **Windows/Linux**: Update the MuseScore path in `piano.py` if needed

## Contributing
1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add some amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## License
This project is open source and available under the [MIT License](LICENSE).

## Troubleshooting
### Common Issues

1. **Audio not playing**: Make sure pygame is properly installed and your system audio is working
2. **MuseScore integration not working**: Verify MuseScore 4 is installed and the path in `piano.py` is correct
3. **Missing dependencies**: Run `pip install -r requirements.txt` in your virtual environment

### Support
If you encounter any issues, please open an issue on GitHub with:
- Your operating system
- Python version (`python3 --version`)
- Error message (if any)

## Author
- Inspired by plemaster01 https://github.com/plemaster01/PythonPiano.git 
- Developed by Ngan Dinh 
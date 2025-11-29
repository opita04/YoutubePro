# yt-dlp GUI

A modern graphical user interface for [yt-dlp](https://github.com/yt-dlp/yt-dlp), a powerful command-line program to download videos from YouTube and many other sites.

## Features

- **User-Friendly Interface**: Clean and intuitive PyQt6-based GUI
- **Format Selection**: Choose from available video/audio formats with detailed information
- **Playlist Support**: Download entire playlists or specific ranges
- **Real-Time Progress**: Live progress tracking with download speed and ETA
- **Audio Extraction**: Extract audio from videos in various formats
- **Subtitle Download**: Download subtitles and optionally embed them in videos
- **Customizable Options**: Configure output directory, filename templates, and more
- **Settings Persistence**: Your preferences are saved automatically

## Requirements

- Python 3.8 or higher
- PyQt6
- yt-dlp

## Installation

1. Clone this repository:
```bash
git clone https://github.com/yt-dlp/yt-dlp.git
cd YoutubePro
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

## Usage

### Running the GUI

Launch the application:
```bash
python gui/main.py
```

Or if you prefer:
```bash
python -m gui.main
```
```

### Using the Application

1. **Enter URL**: Paste a video or playlist URL in the URL input field
2. **Load Video**: Click "Load URL" or press Enter to fetch video information
3. **Select Format**: Choose your preferred format from the format selector
4. **Configure Options**: Set download directory, audio-only mode, subtitles, etc.
5. **Download**: Click the "Download" button to start downloading
6. **Monitor Progress**: Watch the progress bar and log output for real-time updates

### Features Overview

#### Format Selection
- **Quick Format**: Select from preset options (Best Quality, Best Video, Best Audio, etc.)
- **Custom Format**: Double-click any format in the table to select it
- **Format Information**: View resolution, codec, file size, and extension for each format

#### Download Options
- **Output Directory**: Choose where to save downloaded files
- **Filename Template**: Customize the output filename (default: `%(title)s.%(ext)s`)
- **Audio Only**: Extract audio from videos (MP3 format)
- **Subtitles**: Download subtitles in specified languages
- **Embed Subtitles**: Embed subtitles directly into video files
- **Playlist Options**: Download specific ranges from playlists

#### Progress Tracking
- Real-time download progress with percentage
- Download speed and ETA display
- Detailed log output showing yt-dlp messages
- Current file being downloaded indicator

## Configuration

Settings are automatically saved and restored:
- Window size and position
- Default download directory
- Format preferences
- Subtitle language preferences

Access settings via **Settings > Preferences** in the menu bar.

## Troubleshooting

### Common Issues

1. **"Failed to load video information"**
   - Check your internet connection
   - Verify the URL is correct and accessible
   - Some videos may be region-restricted or require authentication

2. **Download fails**
   - Ensure you have write permissions to the output directory
   - Check available disk space
   - Some formats may not be available for certain videos

3. **Format selection shows no formats**
   - Wait for the video information to load completely
   - Try clicking "Refresh Formats"
   - Some videos may have limited format options

### Getting Help

- Check the [yt-dlp documentation](https://github.com/yt-dlp/yt-dlp#readme)
- Review the log output in the application for detailed error messages
- Ensure yt-dlp is up to date: `pip install --upgrade yt-dlp`

## Development

### Project Structure

```
.
├── gui/
│   ├── components/      # UI components (URL input, format selector, etc.)
│   ├── core/           # Core functionality (downloader, settings)
│   ├── windows/        # Window classes
│   └── main.py         # Application entry point
├── yt_dlp/             # yt-dlp library
├── requirements.txt    # Python dependencies
└── README.md          # This file
```

### Contributing

This GUI is built on top of the yt-dlp project. For issues related to:
- **yt-dlp functionality**: Report to [yt-dlp issues](https://github.com/yt-dlp/yt-dlp/issues)
- **GUI-specific issues**: Report to this repository

## License

This project uses the yt-dlp library, which is released into the public domain under the [Unlicense](LICENSE).

## Acknowledgments

- [yt-dlp](https://github.com/yt-dlp/yt-dlp) - The powerful downloader this GUI is built on
- [PyQt6](https://www.riverbankcomputing.com/software/pyqt/) - The GUI framework

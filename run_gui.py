"""Launcher script for yt-dlp GUI."""
import sys
from pathlib import Path

# Ensure we can import gui package
sys.path.insert(0, str(Path(__file__).parent))

from PyQt6.QtWidgets import QApplication
from gui.windows.main_window import MainWindow


def main():
    """Launch the GUI application."""
    app = QApplication(sys.argv)
    app.setApplicationName("yt-dlp GUI")
    app.setOrganizationName("YoutubePro")
    
    # Create and show main window
    window = MainWindow()
    window.show()
    
    # Run application
    sys.exit(app.exec())


if __name__ == "__main__":
    main()


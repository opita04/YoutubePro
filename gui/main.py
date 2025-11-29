"""Main entry point for the yt-dlp GUI application."""
import sys
import traceback
from pathlib import Path

# Add parent directory to path so we can import gui package
parent_dir = Path(__file__).parent.parent
sys.path.insert(0, str(parent_dir))

from PyQt6.QtWidgets import QApplication, QMessageBox
from PyQt6.QtCore import Qt, qInstallMessageHandler
from gui.windows.main_window import MainWindow


def exception_handler(exc_type, exc_value, exc_traceback):
    """Global exception handler."""
    if issubclass(exc_type, KeyboardInterrupt):
        sys.__excepthook__(exc_type, exc_value, exc_traceback)
        return
    
    error_msg = ''.join(traceback.format_exception(exc_type, exc_value, exc_traceback))
    print(f"Unhandled exception: {error_msg}", file=sys.stderr)
    
    # Try to show error in GUI if app is running
    try:
        app = QApplication.instance()
        if app:
            QMessageBox.critical(
                None,
                "Application Error",
                f"An unexpected error occurred:\n\n{error_msg}\n\nThe application will continue, but this error should be reported."
            )
    except:
        pass


def main():
    """Launch the GUI application."""
    # Install global exception handler
    sys.excepthook = exception_handler
    
    try:
        app = QApplication(sys.argv)
        app.setApplicationName("yt-dlp GUI")
        app.setOrganizationName("YoutubePro")
        
        # Create and show main window
        window = MainWindow()
        window.show()
        
        # Run application
        sys.exit(app.exec())
    except Exception as e:
        error_msg = ''.join(traceback.format_exception(type(e), e, e.__traceback__))
        print(f"Fatal error: {error_msg}", file=sys.stderr)
        try:
            QMessageBox.critical(
                None,
                "Fatal Error",
                f"The application encountered a fatal error:\n\n{error_msg}\n\nThe application will now exit."
            )
        except:
            pass
        sys.exit(1)


if __name__ == "__main__":
    main()


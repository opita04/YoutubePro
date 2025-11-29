"""URL input component for video/playlist URLs."""
from PyQt6.QtWidgets import QWidget, QVBoxLayout, QLineEdit, QLabel, QPushButton
from PyQt6.QtCore import pyqtSignal
import re


class URLInput(QWidget):
    """Widget for entering video or playlist URLs."""
    
    url_submitted = pyqtSignal(str)
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.init_ui()
    
    def init_ui(self):
        """Initialize the UI components."""
        layout = QVBoxLayout()
        layout.setSpacing(5)
        
        # Label
        label = QLabel("Video or Playlist URL:")
        layout.addWidget(label)
        
        # URL input field
        self.url_input = QLineEdit()
        self.url_input.setPlaceholderText("https://www.youtube.com/watch?v=... or https://www.youtube.com/playlist?list=...")
        self.url_input.returnPressed.connect(self.on_submit)
        layout.addWidget(self.url_input)
        
        # Submit button
        self.submit_button = QPushButton("Load URL")
        self.submit_button.clicked.connect(self.on_submit)
        layout.addWidget(self.submit_button)
        
        self.setLayout(layout)
    
    def on_submit(self):
        """Handle URL submission."""
        url = self.url_input.text().strip()
        if self.is_valid_url(url):
            self.url_submitted.emit(url)
        else:
            self.url_input.setStyleSheet("border: 2px solid red;")
            # Reset style after a moment
            from PyQt6.QtCore import QTimer
            QTimer.singleShot(2000, lambda: self.url_input.setStyleSheet(""))
    
    def is_valid_url(self, url: str) -> bool:
        """Validate if the URL is a valid video/playlist URL."""
        if not url:
            return False
        
        # Basic URL pattern check
        url_pattern = re.compile(
            r'^https?://'  # http:// or https://
            r'(?:www\.)?'  # optional www.
            r'(?:youtube\.com|youtu\.be|'  # YouTube domains
            r'vimeo\.com|'  # Vimeo
            r'dailymotion\.com|'  # Dailymotion
            r'twitch\.tv)'  # Twitch
            r'.*',  # rest of URL
            re.IGNORECASE
        )
        
        return bool(url_pattern.match(url))
    
    def get_url(self) -> str:
        """Get the current URL from the input field."""
        return self.url_input.text().strip()
    
    def set_url(self, url: str):
        """Set the URL in the input field."""
        self.url_input.setText(url)
    
    def clear(self):
        """Clear the URL input field."""
        self.url_input.clear()
        self.url_input.setStyleSheet("")


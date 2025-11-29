"""Settings management for the GUI application."""
from PyQt6.QtCore import QSettings
from pathlib import Path
import os


class Settings:
    """Manages application settings using QSettings."""
    
    def __init__(self):
        self.qsettings = QSettings("YoutubePro", "yt-dlp-gui")
        self._ensure_defaults()
    
    def _ensure_defaults(self):
        """Set default values if they don't exist."""
        if not self.qsettings.contains("download_directory"):
            default_dir = str(Path.home() / "Downloads")
            self.qsettings.setValue("download_directory", default_dir)
        
        if not self.qsettings.contains("default_format"):
            self.qsettings.setValue("default_format", "best")
        
        if not self.qsettings.contains("audio_only"):
            self.qsettings.setValue("audio_only", False)
        
        if not self.qsettings.contains("download_subtitles"):
            self.qsettings.setValue("download_subtitles", False)
        
        if not self.qsettings.contains("subtitle_languages"):
            self.qsettings.setValue("subtitle_languages", "en")
        
        if not self.qsettings.contains("window_geometry"):
            self.qsettings.setValue("window_geometry", None)
        
        if not self.qsettings.contains("window_state"):
            self.qsettings.setValue("window_state", None)
        
        if not self.qsettings.contains("download_history"):
            self.qsettings.setValue("download_history", [])
    
    def get_download_directory(self) -> str:
        """Get the default download directory."""
        return self.qsettings.value("download_directory", str(Path.home() / "Downloads"))
    
    def set_download_directory(self, directory: str):
        """Set the default download directory."""
        self.qsettings.setValue("download_directory", directory)
    
    def get_default_format(self) -> str:
        """Get the default format preference."""
        return self.qsettings.value("default_format", "best")
    
    def set_default_format(self, format_str: str):
        """Set the default format preference."""
        self.qsettings.setValue("default_format", format_str)
    
    def get_audio_only(self) -> bool:
        """Get whether audio-only mode is enabled by default."""
        return self.qsettings.value("audio_only", False, type=bool)
    
    def set_audio_only(self, enabled: bool):
        """Set whether audio-only mode is enabled by default."""
        self.qsettings.setValue("audio_only", enabled)
    
    def get_download_subtitles(self) -> bool:
        """Get whether subtitles should be downloaded by default."""
        return self.qsettings.value("download_subtitles", False, type=bool)
    
    def set_download_subtitles(self, enabled: bool):
        """Set whether subtitles should be downloaded by default."""
        self.qsettings.setValue("download_subtitles", enabled)
    
    def get_subtitle_languages(self) -> str:
        """Get the default subtitle languages."""
        return self.qsettings.value("subtitle_languages", "en")
    
    def set_subtitle_languages(self, languages: str):
        """Set the default subtitle languages."""
        self.qsettings.setValue("subtitle_languages", languages)
    
    def get_window_geometry(self):
        """Get the saved window geometry."""
        return self.qsettings.value("window_geometry")
    
    def set_window_geometry(self, geometry):
        """Save the window geometry."""
        self.qsettings.setValue("window_geometry", geometry)
    
    def get_window_state(self):
        """Get the saved window state."""
        return self.qsettings.value("window_state")
    
    def set_window_state(self, state):
        """Save the window state."""
        self.qsettings.setValue("window_state", state)
    
    def get_download_history(self) -> list:
        """Get the download history."""
        return self.qsettings.value("download_history", [], type=list)
    
    def set_download_history(self, history: list):
        """Set the download history."""
        self.qsettings.setValue("download_history", history)
    
    def sync(self):
        """Sync settings to disk."""
        self.qsettings.sync()


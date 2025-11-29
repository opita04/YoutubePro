"""Options panel for download settings."""
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                             QLineEdit, QPushButton, QCheckBox, QGroupBox,
                             QFileDialog, QSpinBox)
from PyQt6.QtCore import pyqtSignal
from pathlib import Path


class OptionsPanel(QWidget):
    """Widget for configuring download options."""
    
    options_changed = pyqtSignal(dict)
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.init_ui()
    
    def init_ui(self):
        """Initialize the UI components."""
        layout = QVBoxLayout()
        layout.setSpacing(10)
        
        # Output directory group
        output_group = QGroupBox("Output Settings")
        output_layout = QVBoxLayout()
        
        dir_layout = QHBoxLayout()
        dir_label = QLabel("Download Directory:")
        self.dir_input = QLineEdit()
        self.dir_input.setPlaceholderText("Select download directory...")
        self.browse_button = QPushButton("Browse...")
        self.browse_button.clicked.connect(self.browse_directory)
        dir_layout.addWidget(dir_label)
        dir_layout.addWidget(self.dir_input)
        dir_layout.addWidget(self.browse_button)
        output_layout.addLayout(dir_layout)
        
        # Filename template
        filename_layout = QHBoxLayout()
        filename_label = QLabel("Filename Template:")
        self.filename_input = QLineEdit()
        self.filename_input.setPlaceholderText("%(title)s.%(ext)s")
        self.filename_input.setText("%(title)s.%(ext)s")
        filename_layout.addWidget(filename_label)
        filename_layout.addWidget(self.filename_input)
        output_layout.addLayout(filename_layout)
        
        output_group.setLayout(output_layout)
        layout.addWidget(output_group)
        
        # Download options group
        options_group = QGroupBox("Download Options")
        options_layout = QVBoxLayout()
        
        self.audio_only_checkbox = QCheckBox("Extract audio only")
        self.audio_only_checkbox.toggled.connect(self.on_options_changed)
        options_layout.addWidget(self.audio_only_checkbox)
        
        self.subtitles_checkbox = QCheckBox("Download subtitles")
        self.subtitles_checkbox.toggled.connect(self.on_options_changed)
        options_layout.addWidget(self.subtitles_checkbox)
        
        # Subtitle languages
        subtitle_lang_layout = QHBoxLayout()
        subtitle_lang_label = QLabel("Subtitle Languages:")
        self.subtitle_lang_input = QLineEdit()
        self.subtitle_lang_input.setPlaceholderText("en,es,fr")
        self.subtitle_lang_input.setText("en")
        self.subtitle_lang_input.setEnabled(False)
        self.subtitles_checkbox.toggled.connect(self.subtitle_lang_input.setEnabled)
        subtitle_lang_layout.addWidget(subtitle_lang_label)
        subtitle_lang_layout.addWidget(self.subtitle_lang_input)
        options_layout.addLayout(subtitle_lang_layout)
        
        self.embed_subs_checkbox = QCheckBox("Embed subtitles in video")
        self.embed_subs_checkbox.setEnabled(False)
        self.subtitles_checkbox.toggled.connect(self.embed_subs_checkbox.setEnabled)
        options_layout.addWidget(self.embed_subs_checkbox)
        
        options_group.setLayout(options_layout)
        layout.addWidget(options_group)
        
        # Advanced options group
        advanced_group = QGroupBox("Advanced Options")
        advanced_layout = QVBoxLayout()
        
        # Playlist options
        playlist_layout = QHBoxLayout()
        playlist_label = QLabel("Playlist Items:")
        self.playlist_start = QSpinBox()
        self.playlist_start.setMinimum(1)
        self.playlist_start.setMaximum(999999)
        self.playlist_start.setSpecialValueText("Start")
        playlist_to_label = QLabel("to")
        self.playlist_end = QSpinBox()
        self.playlist_end.setMinimum(1)
        self.playlist_end.setMaximum(999999)
        self.playlist_end.setSpecialValueText("End")
        playlist_layout.addWidget(playlist_label)
        playlist_layout.addWidget(self.playlist_start)
        playlist_layout.addWidget(playlist_to_label)
        playlist_layout.addWidget(self.playlist_end)
        playlist_layout.addStretch()
        advanced_layout.addLayout(playlist_layout)
        
        self.skip_unavailable_checkbox = QCheckBox("Skip unavailable videos in playlists")
        advanced_layout.addWidget(self.skip_unavailable_checkbox)
        
        advanced_group.setLayout(advanced_layout)
        layout.addWidget(advanced_group)
        
        layout.addStretch()
        self.setLayout(layout)
    
    def browse_directory(self):
        """Open directory browser dialog."""
        current_dir = self.dir_input.text() or str(Path.home() / "Downloads")
        directory = QFileDialog.getExistingDirectory(
            self, "Select Download Directory", current_dir
        )
        if directory:
            self.dir_input.setText(directory)
            self.on_options_changed()
    
    def on_options_changed(self):
        """Emit signal when options change."""
        self.options_changed.emit(self.get_options())
    
    def get_options(self) -> dict:
        """Get current options as a dictionary."""
        options = {
            'outtmpl': self.filename_input.text() or "%(title)s.%(ext)s",
            'noplaylist': False,
        }
        
        # Output directory
        if self.dir_input.text():
            options['outtmpl'] = str(Path(self.dir_input.text()) / options['outtmpl'])
        
        # Audio only
        if self.audio_only_checkbox.isChecked():
            options['format'] = 'bestaudio/best'
            options['postprocessors'] = [{
                'key': 'FFmpegExtractAudio',
                'preferredcodec': 'mp3',
                'preferredquality': '192',
            }]
        
        # Subtitles
        if self.subtitles_checkbox.isChecked():
            options['writesubtitles'] = True
            options['writeautomaticsub'] = True
            if self.subtitle_lang_input.text():
                options['subtitleslangs'] = [lang.strip() for lang in self.subtitle_lang_input.text().split(',')]
            if self.embed_subs_checkbox.isChecked():
                options['embedsubs'] = True
        
        # Playlist options
        if self.playlist_start.value() > 1:
            options['playliststart'] = self.playlist_start.value()
        if self.playlist_end.value() > 1:
            options['playlistend'] = self.playlist_end.value()
        
        if self.skip_unavailable_checkbox.isChecked():
            options['ignoreerrors'] = True
        
        return options
    
    def set_output_directory(self, directory: str):
        """Set the output directory."""
        self.dir_input.setText(directory)
    
    def get_output_directory(self) -> str:
        """Get the output directory."""
        return self.dir_input.text()
    
    def set_audio_only(self, enabled: bool):
        """Set audio-only mode."""
        self.audio_only_checkbox.setChecked(enabled)
    
    def set_download_subtitles(self, enabled: bool):
        """Set subtitle download option."""
        self.subtitles_checkbox.setChecked(enabled)
    
    def set_subtitle_languages(self, languages: str):
        """Set subtitle languages."""
        self.subtitle_lang_input.setText(languages)


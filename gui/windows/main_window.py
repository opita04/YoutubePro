"""Main window for the yt-dlp GUI application."""
from PyQt6.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
                             QPushButton, QMenuBar, QStatusBar, QMessageBox,
                             QSplitter, QApplication, QLineEdit, QFileDialog,
                             QDialog, QDialogButtonBox, QLabel, QTabWidget)
from PyQt6.QtCore import Qt, pyqtSignal, QThread
from PyQt6.QtGui import QAction

from gui.components.url_input import URLInput
from gui.components.format_selector import FormatSelector
from gui.components.options_panel import OptionsPanel
from gui.components.progress_display import ProgressDisplay
from gui.components.history_panel import HistoryPanel
from gui.components.img_to_video_tab import ImgToVideoTab
from gui.core.downloader import Downloader
from gui.core.settings import Settings
from gui.core.info_worker import InfoWorker


class MainWindow(QMainWindow):
    """Main application window."""
    
    def __init__(self):
        super().__init__()
        self.settings = Settings()
        self.downloader = Downloader()
        self.current_url = None
        self.video_info = None
        self.info_worker = None
        self.init_ui()
        self.load_settings()
    
    def init_ui(self):
        """Initialize the UI."""
        self.setWindowTitle("yt-dlp GUI - YouTube Downloader")
        self.setMinimumSize(900, 700)
        
        # Create tab widget
        tab_widget = QTabWidget()
        self.setCentralWidget(tab_widget)
        
        # Main download tab
        main_tab = QWidget()
        tab_widget.addTab(main_tab, "Download")
        
        # Main layout
        main_layout = QVBoxLayout()
        main_layout.setSpacing(10)
        main_layout.setContentsMargins(10, 10, 10, 10)
        
        # URL input section
        self.url_input = URLInput()
        self.url_input.url_submitted.connect(self.on_url_submitted)
        main_layout.addWidget(self.url_input)
        
        # Quick download buttons
        quick_download_layout = QHBoxLayout()
        quick_download_label = QLabel("Quick Download:")
        quick_download_layout.addWidget(quick_download_label)
        
        self.quick_360_button = QPushButton("MP4 360p")
        self.quick_360_button.setStyleSheet("background-color: #4CAF50; color: white; font-weight: bold; padding: 5px;")
        self.quick_360_button.clicked.connect(lambda: self.quick_download(360))
        quick_download_layout.addWidget(self.quick_360_button)
        
        self.quick_720_button = QPushButton("MP4 720p")
        self.quick_720_button.setStyleSheet("background-color: #2196F3; color: white; font-weight: bold; padding: 5px;")
        self.quick_720_button.clicked.connect(lambda: self.quick_download(720))
        quick_download_layout.addWidget(self.quick_720_button)
        
        self.quick_1080_button = QPushButton("MP4 1080p")
        self.quick_1080_button.setStyleSheet("background-color: #FF9800; color: white; font-weight: bold; padding: 5px;")
        self.quick_1080_button.clicked.connect(lambda: self.quick_download(1080))
        quick_download_layout.addWidget(self.quick_1080_button)
        
        self.channel_transcripts_button = QPushButton("Channel Transcripts")
        self.channel_transcripts_button.setStyleSheet("background-color: #9C27B0; color: white; font-weight: bold; padding: 5px;")
        self.channel_transcripts_button.clicked.connect(self.download_channel_transcripts)
        quick_download_layout.addWidget(self.channel_transcripts_button)
        
        quick_download_layout.addStretch()
        main_layout.addLayout(quick_download_layout)
        
        # Splitter for format selector and options
        splitter = QSplitter(Qt.Orientation.Horizontal)
        
        # Format selector
        self.format_selector = FormatSelector()
        self.format_selector.format_selected.connect(self.on_format_selected)
        splitter.addWidget(self.format_selector)
        
        # Options panel
        self.options_panel = OptionsPanel()
        self.options_panel.options_changed.connect(self.on_options_changed)
        splitter.addWidget(self.options_panel)
        
        splitter.setStretchFactor(0, 2)
        splitter.setStretchFactor(1, 1)
        main_layout.addWidget(splitter)
        
        # Progress display
        self.progress_display = ProgressDisplay()
        main_layout.addWidget(self.progress_display)
        
        # Control buttons
        button_layout = QHBoxLayout()
        
        self.download_button = QPushButton("Download")
        self.download_button.setEnabled(False)
        self.download_button.clicked.connect(self.start_download)
        button_layout.addWidget(self.download_button)
        
        self.cancel_button = QPushButton("Cancel")
        self.cancel_button.setEnabled(False)
        self.cancel_button.clicked.connect(self.cancel_download)
        button_layout.addWidget(self.cancel_button)
        
        button_layout.addStretch()
        
        main_layout.addLayout(button_layout)
        
        main_tab.setLayout(main_layout)
        
        # History tab
        history_tab = QWidget()
        history_layout = QVBoxLayout()
        history_layout.setContentsMargins(10, 10, 10, 10)
        
        self.history_panel = HistoryPanel()
        self.history_panel.url_selected.connect(self.on_history_url_selected)
        history_layout.addWidget(self.history_panel)
        
        history_tab.setLayout(history_layout)
        tab_widget.addTab(history_tab, "History")

        # Img to Video tab
        self.img_to_video_tab = ImgToVideoTab()
        tab_widget.addTab(self.img_to_video_tab, "Img to Video")
        
        # Menu bar
        self.create_menu_bar()
        
        # Status bar
        self.statusBar().showMessage("Ready")
    
    def create_menu_bar(self):
        """Create the menu bar."""
        menubar = self.menuBar()
        
        # File menu
        file_menu = menubar.addMenu("File")
        
        exit_action = QAction("Exit", self)
        exit_action.setShortcut("Ctrl+Q")
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)
        
        # Settings menu
        settings_menu = menubar.addMenu("Settings")
        
        settings_action = QAction("Preferences...", self)
        settings_action.triggered.connect(self.show_settings)
        settings_menu.addAction(settings_action)
        
        # Help menu
        help_menu = menubar.addMenu("Help")
        
        about_action = QAction("About", self)
        about_action.triggered.connect(self.show_about)
        help_menu.addAction(about_action)
    
    def on_url_submitted(self, url: str):
        """Handle URL submission."""
        self.current_url = url
        self.progress_display.add_status(f"Loading URL: {url}")
        self.download_button.setEnabled(False)
        
        # Cancel any existing info worker
        if self.info_worker and self.info_worker.isRunning():
            self.info_worker.terminate()
            self.info_worker.wait()
        
        # Extract video info in a separate thread
        self.info_worker = InfoWorker(url)
        self.info_worker.info_ready.connect(self.on_info_loaded)
        self.info_worker.error.connect(self.on_info_error)
        self.info_worker.start()
    
    def on_info_loaded(self, info: dict, formats: list):
        """Handle successful info loading."""
        self.video_info = info
        self.format_selector.set_formats(formats, info)
        
        # Update title
        title = info.get('title', 'Unknown')
        self.progress_display.add_status(f"Loaded: {title}")
        self.statusBar().showMessage(f"Loaded: {title}")
        self.download_button.setEnabled(True)
        
        # Add to history
        if self.current_url:
            self.history_panel.add_url(self.current_url, title)
            self.save_history()
    
    def on_info_error(self, error_msg: str):
        """Handle info loading error."""
        self.progress_display.add_error(f"Failed to load video information: {error_msg}")
        QMessageBox.warning(self, "Error", f"Failed to load video information.\n\n{error_msg}")
        self.download_button.setEnabled(False)
    
    def on_format_selected(self, format_str: str):
        """Handle format selection."""
        pass  # Format is used when downloading
    
    def on_options_changed(self, options: dict):
        """Handle options change."""
        pass  # Options are used when downloading
    
    def start_download(self):
        """Start the download."""
        if not self.current_url:
            QMessageBox.warning(self, "Error", "Please enter a URL first.")
            return
        
        if self.downloader.is_downloading():
            QMessageBox.warning(self, "Error", "A download is already in progress.")
            return
        
        # Get options
        options = self.options_panel.get_options()
        
        # Get selected format (only if not audio-only, as audio-only sets its own format)
        if 'format' not in options:  # Audio-only mode sets format in options
            selected_format = self.format_selector.get_selected_format()
            if selected_format:
                options['format'] = selected_format
        
        # Reset progress
        self.progress_display.reset()
        self.progress_display.add_status("Starting download...")
        
        # Enable/disable buttons
        self.download_button.setEnabled(False)
        self.cancel_button.setEnabled(True)
        self.quick_360_button.setEnabled(False)
        self.quick_720_button.setEnabled(False)
        self.quick_1080_button.setEnabled(False)
        self.channel_transcripts_button.setEnabled(False)
        
        # Start download with error-wrapped callbacks
        def safe_progress_callback(data):
            try:
                self.progress_display.update_progress(data)
            except Exception as e:
                print(f"Error in progress callback: {e}")
        
        def safe_status_callback(msg):
            try:
                self.progress_display.add_status(msg)
            except Exception as e:
                print(f"Error in status callback: {e}")
        
        def safe_error_callback(msg):
            try:
                self.progress_display.add_error(msg)
                QMessageBox.warning(self, "Download Error", msg)
            except Exception as e:
                print(f"Error in error callback: {e}")
        
        def safe_finished_callback(success, msg):
            try:
                self.on_download_finished(success, msg)
            except Exception as e:
                print(f"Error in finished callback: {e}")
                import traceback
                traceback.print_exc()
        
        success = self.downloader.download(
            self.current_url,
            options,
            progress_callback=safe_progress_callback,
            status_callback=safe_status_callback,
            error_callback=safe_error_callback,
            finished_callback=safe_finished_callback
        )
        
        if not success:
            self.progress_display.add_error("Failed to start download")
            self.download_button.setEnabled(True)
            self.cancel_button.setEnabled(False)
            self.quick_360_button.setEnabled(True)
            self.quick_720_button.setEnabled(True)
            self.quick_1080_button.setEnabled(True)
            self.channel_transcripts_button.setEnabled(True)
    
    def cancel_download(self):
        """Cancel the current download."""
        if self.downloader.cancel_download():
            self.progress_display.add_status("Download cancelled")
            self.download_button.setEnabled(True)
            self.cancel_button.setEnabled(False)
            self.quick_360_button.setEnabled(True)
            self.quick_720_button.setEnabled(True)
            self.quick_1080_button.setEnabled(True)
            self.channel_transcripts_button.setEnabled(True)
    
    def quick_download(self, height: int):
        """Quick download with specified resolution."""
        # Get URL from input field
        url = self.url_input.get_url()
        if not url:
            QMessageBox.warning(self, "Error", "Please enter a URL first.")
            return
        
        if self.downloader.is_downloading():
            QMessageBox.warning(self, "Error", "A download is already in progress.")
            return
        
        # Set current URL if not set
        if not self.current_url:
            self.current_url = url
        
        # Add to history (will be updated with title after download if available)
        self.history_panel.add_url(url)
        self.save_history()
        
        # Create options for quick download - ensure MP4 output
        from pathlib import Path
        output_dir = Path(self.settings.get_download_directory())
        output_template = str(output_dir / '%(title)s.%(ext)s')
        
        # Format selector: prioritize MP4 formats at the specified height
        # Try: mp4 video+audio, then any video+audio (will be converted to mp4)
        format_selector = f'bestvideo[height<={height}][ext=mp4]+bestaudio[ext=m4a]/bestvideo[height<={height}][ext=mp4]+bestaudio/bestvideo[height<={height}]+bestaudio/best[height<={height}]'
        
        options = {
            'format': format_selector,
            'outtmpl': output_template.replace('.%(ext)s', '.mp4'),  # Force .mp4 extension
            'merge_output_format': 'mp4',
            'postprocessors': [{
                'key': 'FFmpegVideoConvertor',
                'preferedformat': 'mp4',  # Convert to MP4 if not already
            }],
        }
        
        # Reset progress
        self.progress_display.reset()
        self.progress_display.add_status(f"Starting quick download: MP4 {height}p...")
        
        # Enable/disable buttons
        self.download_button.setEnabled(False)
        self.cancel_button.setEnabled(True)
        self.quick_360_button.setEnabled(False)
        self.quick_720_button.setEnabled(False)
        self.quick_1080_button.setEnabled(False)
        self.channel_transcripts_button.setEnabled(False)
        
        # Start download with error-wrapped callbacks
        def safe_progress_callback(data):
            try:
                self.progress_display.update_progress(data)
            except Exception as e:
                print(f"Error in progress callback: {e}")
        
        def safe_status_callback(msg):
            try:
                self.progress_display.add_status(msg)
            except Exception as e:
                print(f"Error in status callback: {e}")
        
        def safe_error_callback(msg):
            try:
                self.progress_display.add_error(msg)
                QMessageBox.warning(self, "Download Error", msg)
            except Exception as e:
                print(f"Error in error callback: {e}")
        
        def safe_finished_callback(success, msg):
            try:
                self.on_quick_download_finished(success, msg, height)
            except Exception as e:
                print(f"Error in finished callback: {e}")
                import traceback
                traceback.print_exc()
        
        success = self.downloader.download(
            url,
            options,
            progress_callback=safe_progress_callback,
            status_callback=safe_status_callback,
            error_callback=safe_error_callback,
            finished_callback=safe_finished_callback
        )
        
        if not success:
            self.progress_display.add_error("Failed to start download")
            self.download_button.setEnabled(True)
            self.cancel_button.setEnabled(False)
            self.quick_360_button.setEnabled(True)
            self.quick_720_button.setEnabled(True)
            self.quick_1080_button.setEnabled(True)
            self.channel_transcripts_button.setEnabled(True)
    
    def on_quick_download_finished(self, success: bool, message: str, height: int):
        """Handle quick download completion."""
        self.download_button.setEnabled(True)
        self.cancel_button.setEnabled(False)
        self.quick_360_button.setEnabled(True)
        self.quick_720_button.setEnabled(True)
        self.quick_1080_button.setEnabled(True)
        self.channel_transcripts_button.setEnabled(True)
        
        if success:
            self.progress_display.add_status(f"MP4 {height}p download completed successfully!")
            self.statusBar().showMessage(f"MP4 {height}p download completed", 5000)
            QMessageBox.information(self, "Success", f"MP4 {height}p download completed successfully!")
            # Try to get video info and update history with title
            if self.current_url:
                try:
                    info = self.downloader.get_video_info(self.current_url)
                    if info:
                        title = info.get('title', 'Unknown')
                        self.history_panel.add_url(self.current_url, title)
                    else:
                        self.history_panel.add_url(self.current_url)
                    self.save_history()
                except:
                    # If we can't get info, just add URL
                    self.history_panel.add_url(self.current_url)
                    self.save_history()
        else:
            if "cancelled" not in message.lower():
                self.statusBar().showMessage("Download failed", 5000)
                
    def download_channel_transcripts(self):
        """Download all transcripts from a channel."""
        url = self.url_input.get_url()
        if not url:
            QMessageBox.warning(self, "Error", "Please enter a channel URL first.")
            return
        
        if self.downloader.is_downloading():
            QMessageBox.warning(self, "Error", "A download is already in progress.")
            return
            
        if not self.current_url:
            self.current_url = url
            
        self.history_panel.add_url(url)
        self.save_history()

        from pathlib import Path
        output_dir = Path(self.settings.get_download_directory())
        # create a distinct folder based on uploader
        output_template = str(output_dir / '%(uploader)s_transcripts' / '%(title)s.%(ext)s')

        # the key is writeautomaticsub and writesubtitles
        options = {
            'skip_download': True,
            'writeautomaticsub': True,
            'writesubtitles': True,
            'subtitleslangs': ['en'],
            'outtmpl': output_template,
        }

        self.progress_display.reset()
        self.progress_display.add_status(f"Starting channel transcripts download...")
        
        self.download_button.setEnabled(False)
        self.cancel_button.setEnabled(True)
        self.quick_360_button.setEnabled(False)
        self.quick_720_button.setEnabled(False)
        self.quick_1080_button.setEnabled(False)
        self.channel_transcripts_button.setEnabled(False)
        
        # Real-time background sweeping timer to clean transcripts as they download
        from PyQt6.QtCore import QTimer
        self.sweeper_timer = QTimer(self)
        
        def sweep_transcripts():
            try:
                import os, re
                output_base = Path(self.settings.get_download_directory())
                for vtt_file in output_base.rglob('*.vtt'):
                    parent_str = str(vtt_file.parent).lower()
                    if 'transcript' not in parent_str:
                        continue
                    
                    # Ignore active yt-dlp partial files
                    if str(vtt_file).endswith('.part') or str(vtt_file).endswith('.ytdl'):
                        continue
                    
                    if str(vtt_file).endswith('orig.vtt'):
                        try: os.remove(vtt_file)
                        except: pass
                        continue
                        
                    txt_path = str(vtt_file).replace('.en.vtt', '.txt').replace('.vtt', '.txt')
                    
                    try:
                        with open(vtt_file, 'r', encoding='utf-8') as f:
                            content = f.read()
                        
                        content = re.sub(r'^(WEBVTT|Kind:|Language:|Style:|Region:).*\n?', '', content, flags=re.MULTILINE)
                        content = re.sub(r'^\d{2}:\d{2}:\d{2}\.\d{3} -->.*$', '', content, flags=re.MULTILINE)
                        content = re.sub(r'^\d{2}:\d{2}\.\d{3} -->.*$', '', content, flags=re.MULTILINE)
                        content = re.sub(r'<[^>]+>', '', content)
                        
                        # Strip standard and HTML-encoded speaker arrows, and spaces
                        content = re.sub(r'^(>>|&gt;&gt;)\s*', '', content, flags=re.MULTILINE)
                        content = content.replace('&nbsp;', ' ')
                        content = content.replace('&amp;', '&')
                        content = content.replace('[ __ ]', '___')
                        
                        lines = [line.strip() for line in content.split('\n') if line.strip()]
                        final_lines = []
                        for i in range(len(lines)):
                            current = lines[i]
                            if i + 1 < len(lines) and lines[i+1].startswith(current) and current != lines[i+1]:
                                continue
                            if not final_lines or final_lines[-1] != current:
                                final_lines.append(current)
                                
                        with open(txt_path, 'w', encoding='utf-8') as f:
                            f.write('\n'.join(final_lines))
                        
                        os.remove(vtt_file)
                        self.progress_display.add_status(f"Real-time cleaned: {Path(txt_path).name}")
                    except Exception:
                        pass # File likely locked by yt-dlp still downloading it
            except Exception:
                pass
                
        self.sweeper_timer.timeout.connect(sweep_transcripts)
        self.sweeper_timer.start(2000)

        success = self.downloader.download(
            url,
            options,
            progress_callback=self._safe_channel_progress_callback,
            status_callback=self._safe_channel_status_callback,
            error_callback=self._safe_channel_error_callback,
            finished_callback=self._safe_channel_finished_callback
        )
        
        if not success:
            self.sweeper_timer.stop()
            self.progress_display.add_error("Failed to start download")
            self.download_button.setEnabled(True)
            self.cancel_button.setEnabled(False)
            self.quick_360_button.setEnabled(True)
            self.quick_720_button.setEnabled(True)
            self.quick_1080_button.setEnabled(True)
            self.channel_transcripts_button.setEnabled(True)

    # --- Strongly bound callbacks to prevent PyQt closure Garbage Collection ---
    def _safe_channel_progress_callback(self, data):
        try:
            self.progress_display.update_progress(data)
        except Exception: pass

    def _safe_channel_status_callback(self, msg):
        try:
            self.progress_display.add_status(msg)
        except Exception: pass

    def _safe_channel_error_callback(self, msg):
        try:
            self.progress_display.add_error(msg)
            QMessageBox.warning(self, "Download Error", msg)
        except Exception: pass

    def _safe_channel_finished_callback(self, success, msg):
        try:
            if hasattr(self, 'sweeper_timer'):
                self.sweeper_timer.stop()
            
            self.progress_display.add_status("Finished channel download.")
            self.on_channel_transcripts_finished(success, msg)
        except Exception as e:
            self.progress_display.add_error(f"Finish crash: {e}")
            self.on_channel_transcripts_finished(success, msg)
        
        # Method refactored out.

    def on_channel_transcripts_finished(self, success: bool, message: str):
        """Handle channel transcripts download completion."""
        self.download_button.setEnabled(True)
        self.cancel_button.setEnabled(False)
        self.quick_360_button.setEnabled(True)
        self.quick_720_button.setEnabled(True)
        self.quick_1080_button.setEnabled(True)
        self.channel_transcripts_button.setEnabled(True)
        
        if success:
            self.progress_display.add_status("Channel transcripts download completed successfully!")
            self.statusBar().showMessage("Channel transcripts download completed", 5000)
            QMessageBox.information(self, "Success", "Channel transcripts download completed successfully!")
            if self.current_url:
                try:
                    info = self.downloader.get_video_info(self.current_url)
                    if info:
                        title = info.get('title', 'Unknown')
                        self.history_panel.add_url(self.current_url, title)
                    else:
                        self.history_panel.add_url(self.current_url)
                    self.save_history()
                except:
                    self.history_panel.add_url(self.current_url)
                    self.save_history()
        else:
            if "cancelled" not in message.lower():
                self.statusBar().showMessage("Download failed", 5000)
    
    def on_download_finished(self, success: bool, message: str):
        """Handle download completion."""
        self.download_button.setEnabled(True)
        self.cancel_button.setEnabled(False)
        self.quick_360_button.setEnabled(True)
        self.quick_720_button.setEnabled(True)
        self.quick_1080_button.setEnabled(True)
        self.channel_transcripts_button.setEnabled(True)
        
        if success:
            self.progress_display.add_status("Download completed successfully!")
            self.statusBar().showMessage("Download completed", 5000)
            QMessageBox.information(self, "Success", "Download completed successfully!")
        else:
            if "cancelled" not in message.lower():
                self.statusBar().showMessage("Download failed", 5000)
    
    def show_settings(self):
        """Show settings dialog."""
        # Simple settings dialog
        from PyQt6.QtWidgets import QDialog, QDialogButtonBox
        
        dialog = QDialog(self)
        dialog.setWindowTitle("Preferences")
        dialog.setMinimumWidth(400)
        
        layout = QVBoxLayout()
        
        # Download directory
        dir_layout = QHBoxLayout()
        dir_label = QLabel("Default Download Directory:")
        dir_input = QLineEdit()
        dir_input.setText(self.settings.get_download_directory())
        browse_btn = QPushButton("Browse...")
        
        def browse_dir():
            directory = QFileDialog.getExistingDirectory(
                dialog, "Select Download Directory", dir_input.text()
            )
            if directory:
                dir_input.setText(directory)
        
        browse_btn.clicked.connect(browse_dir)
        dir_layout.addWidget(dir_label)
        dir_layout.addWidget(dir_input)
        dir_layout.addWidget(browse_btn)
        layout.addLayout(dir_layout)
        
        # Buttons
        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(dialog.accept)
        buttons.rejected.connect(dialog.reject)
        layout.addWidget(buttons)
        
        dialog.setLayout(layout)
        
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.settings.set_download_directory(dir_input.text())
            self.options_panel.set_output_directory(dir_input.text())
            self.settings.sync()
    
    def show_about(self):
        """Show about dialog."""
        QMessageBox.about(
            self,
            "About yt-dlp GUI",
            "yt-dlp GUI\n\n"
            "A graphical user interface for yt-dlp\n"
            "YouTube and video downloader\n\n"
            "Built with PyQt6"
        )
    
    def on_history_url_selected(self, url: str):
        """Handle URL selection from history."""
        # Set URL in input field
        self.url_input.set_url(url)
        # Trigger URL submission
        self.on_url_submitted(url)
    
    def save_history(self):
        """Save history to settings."""
        history = self.history_panel.save_history()
        self.settings.set_download_history(history)
        self.settings.sync()
    
    def load_settings(self):
        """Load saved settings."""
        # Load window geometry
        geometry = self.settings.get_window_geometry()
        if geometry:
            self.restoreGeometry(geometry)
        
        state = self.settings.get_window_state()
        if state:
            self.restoreState(state)
        
        # Load default download directory
        default_dir = self.settings.get_download_directory()
        self.options_panel.set_output_directory(default_dir)
        
        # Load other preferences
        if self.settings.get_audio_only():
            self.options_panel.set_audio_only(True)
        if self.settings.get_download_subtitles():
            self.options_panel.set_download_subtitles(True)
        self.options_panel.set_subtitle_languages(self.settings.get_subtitle_languages())
        
        # Load history
        history = self.settings.get_download_history()
        if history:
            self.history_panel.load_history(history)
    
    def closeEvent(self, event):
        """Handle window close event."""
        # Save window geometry
        self.settings.set_window_geometry(self.saveGeometry())
        self.settings.set_window_state(self.saveState())
        
        # Save history
        self.save_history()
        
        # Cancel any ongoing downloads
        if self.downloader.is_downloading():
            reply = QMessageBox.question(
                self,
                "Download in Progress",
                "A download is in progress. Do you want to cancel it and exit?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No
            )
            if reply == QMessageBox.StandardButton.Yes:
                self.downloader.cancel_download()
                event.accept()
            else:
                event.ignore()
        else:
            event.accept()


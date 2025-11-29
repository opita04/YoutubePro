"""Progress display component for download status."""
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QLabel, QProgressBar, 
                             QTextEdit, QGroupBox, QHBoxLayout)
from PyQt6.QtCore import Qt
from datetime import timedelta


class ProgressDisplay(QWidget):
    """Widget for displaying download progress and logs."""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.init_ui()
        self.reset()
    
    def init_ui(self):
        """Initialize the UI components."""
        layout = QVBoxLayout()
        layout.setSpacing(10)
        
        # Progress group
        progress_group = QGroupBox("Download Progress")
        progress_layout = QVBoxLayout()
        
        # Current file label
        self.current_file_label = QLabel("Ready")
        progress_layout.addWidget(self.current_file_label)
        
        # Progress bar
        self.progress_bar = QProgressBar()
        self.progress_bar.setMinimum(0)
        self.progress_bar.setMaximum(100)
        self.progress_bar.setValue(0)
        progress_layout.addWidget(self.progress_bar)
        
        # Status info
        status_layout = QHBoxLayout()
        self.status_label = QLabel("Status: Idle")
        self.speed_label = QLabel("Speed: -")
        self.eta_label = QLabel("ETA: -")
        status_layout.addWidget(self.status_label)
        status_layout.addWidget(self.speed_label)
        status_layout.addStretch()
        status_layout.addWidget(self.eta_label)
        progress_layout.addLayout(status_layout)
        
        progress_group.setLayout(progress_layout)
        layout.addWidget(progress_group)
        
        # Log output
        log_group = QGroupBox("Download Log")
        log_layout = QVBoxLayout()
        
        self.log_output = QTextEdit()
        self.log_output.setReadOnly(True)
        self.log_output.setMaximumHeight(150)
        log_layout.addWidget(self.log_output)
        
        log_group.setLayout(log_layout)
        layout.addWidget(log_group)
        
        self.setLayout(layout)
    
    def update_progress(self, progress_data: dict):
        """Update progress display with new data."""
        try:
            status = progress_data.get('status', 'unknown')
            
            if status == 'downloading':
                total = progress_data.get('total', 0)
                downloaded = progress_data.get('downloaded', 0)
                speed = progress_data.get('speed', 0)
                eta = progress_data.get('eta', 0)
                percent = progress_data.get('percent', 0)
                filename = progress_data.get('filename', '')
                
                # Update progress bar
                try:
                    self.progress_bar.setValue(int(percent))
                except (ValueError, TypeError):
                    pass
                
                # Update labels
                try:
                    if filename:
                        self.current_file_label.setText(f"Downloading: {filename}")
                    self.status_label.setText(f"Status: Downloading ({self.format_size(downloaded)} / {self.format_size(total)})")
                    self.speed_label.setText(f"Speed: {self.format_speed(speed)}")
                    if eta > 0:
                        self.eta_label.setText(f"ETA: {self.format_time(eta)}")
                    else:
                        self.eta_label.setText("ETA: Calculating...")
                except Exception as e:
                    print(f"Error updating progress labels: {e}")
            
            elif status == 'finished':
                filename = progress_data.get('filename', '')
                try:
                    self.progress_bar.setValue(100)
                    self.current_file_label.setText(f"Completed: {filename}")
                    self.status_label.setText("Status: Completed")
                    self.speed_label.setText("Speed: -")
                    self.eta_label.setText("ETA: -")
                    self.add_log(f"✓ Completed: {filename}")
                except Exception as e:
                    print(f"Error updating finished status: {e}")
        except Exception as e:
            print(f"Error in update_progress: {e}")
            import traceback
            traceback.print_exc()
    
    def add_log(self, message: str):
        """Add a message to the log output."""
        self.log_output.append(message)
        # Auto-scroll to bottom
        scrollbar = self.log_output.verticalScrollBar()
        scrollbar.setValue(scrollbar.maximum())
    
    def add_status(self, message: str):
        """Add a status message."""
        self.status_label.setText(f"Status: {message}")
        self.add_log(message)
    
    def add_error(self, error_message: str):
        """Add an error message."""
        self.status_label.setText(f"Status: Error - {error_message}")
        self.add_log(f"✗ Error: {error_message}")
        self.progress_bar.setValue(0)
    
    def reset(self):
        """Reset the progress display."""
        self.progress_bar.setValue(0)
        self.current_file_label.setText("Ready")
        self.status_label.setText("Status: Idle")
        self.speed_label.setText("Speed: -")
        self.eta_label.setText("ETA: -")
        self.log_output.clear()
    
    def format_size(self, size_bytes: int) -> str:
        """Format file size in human-readable format."""
        if size_bytes == 0:
            return "0 B"
        for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
            if size_bytes < 1024.0:
                return f"{size_bytes:.2f} {unit}"
            size_bytes /= 1024.0
        return f"{size_bytes:.2f} PB"
    
    def format_speed(self, speed_bytes: float) -> str:
        """Format download speed in human-readable format."""
        if speed_bytes == 0:
            return "0 B/s"
        return f"{self.format_size(int(speed_bytes))}/s"
    
    def format_time(self, seconds: int) -> str:
        """Format time in human-readable format."""
        if seconds < 0:
            return "Unknown"
        delta = timedelta(seconds=seconds)
        hours, remainder = divmod(delta.seconds, 3600)
        minutes, seconds = divmod(remainder, 60)
        
        if hours > 0:
            return f"{hours}h {minutes}m {seconds}s"
        elif minutes > 0:
            return f"{minutes}m {seconds}s"
        else:
            return f"{seconds}s"


"""Img to Video tab component."""
import os
from pathlib import Path

from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QPushButton, 
                             QLabel, QListWidget, QSpinBox, QFileDialog, 
                             QGroupBox, QLineEdit, QMessageBox, QProgressBar,
                             QComboBox, QDoubleSpinBox, QStackedWidget)
from PyQt6.QtCore import Qt, QSize

from gui.core.video_converter import VideoConverterWorker


class ImgToVideoTab(QWidget):
    """Tab for converting images to video."""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.converter_worker = None
        self.init_ui()
        
    def init_ui(self):
        """Initialize the UI."""
        layout = QVBoxLayout()
        layout.setSpacing(10)
        
        # File selection area
        file_group = QGroupBox("Input Images")
        file_layout = QVBoxLayout()
        
        # List of files
        self.file_list = QListWidget()
        self.file_list.setSelectionMode(QListWidget.SelectionMode.ExtendedSelection)
        self.file_list.setDragDropMode(QListWidget.DragDropMode.InternalMove)
        file_layout.addWidget(self.file_list)
        
        # Help label
        help_label = QLabel("Drag and drop files here or use buttons below.\nFiles will be processed in the order shown.")
        help_label.setStyleSheet("color: gray; font-style: italic;")
        file_layout.addWidget(help_label)
        
        # Buttons for files
        btn_layout = QHBoxLayout()
        self.add_files_btn = QPushButton("Add Files")
        self.add_files_btn.clicked.connect(self.add_files)
        btn_layout.addWidget(self.add_files_btn)
        
        self.add_folder_btn = QPushButton("Add Folder")
        self.add_folder_btn.clicked.connect(self.add_folder)
        btn_layout.addWidget(self.add_folder_btn)
        
        self.clear_btn = QPushButton("Clear List")
        self.clear_btn.clicked.connect(self.clear_files)
        btn_layout.addWidget(self.clear_btn)
        
        file_layout.addLayout(btn_layout)
        file_group.setLayout(file_layout)
        layout.addWidget(file_group)
        
        # Enable dropping files onto the list/group
        self.setAcceptDrops(True)
        
        # Settings area
        settings_group = QGroupBox("Conversion Settings")
        settings_layout = QHBoxLayout()
        
        # Mode selector
        mode_layout = QVBoxLayout()
        mode_layout.addWidget(QLabel("Mode:"))
        self.mode_combo = QComboBox()
        self.mode_combo.addItems(["Video Sequence (FPS)", "Slideshow (Seconds per Image)"])
        self.mode_combo.currentIndexChanged.connect(self.on_mode_changed)
        mode_layout.addWidget(self.mode_combo)
        settings_layout.addLayout(mode_layout)

        # FPS / Duration settings
        param_layout = QVBoxLayout()
        
        # FPS Widget
        self.fps_widget = QWidget()
        fps_layout = QVBoxLayout(self.fps_widget)
        fps_layout.setContentsMargins(0, 0, 0, 0)
        fps_layout.addWidget(QLabel("Frame Rate (FPS):"))
        self.fps_spin = QSpinBox()
        self.fps_spin.setRange(1, 120)
        self.fps_spin.setValue(30)
        fps_layout.addWidget(self.fps_spin)
        
        # Duration Widget
        self.duration_widget = QWidget()
        duration_layout = QVBoxLayout(self.duration_widget)
        duration_layout.setContentsMargins(0, 0, 0, 0)
        duration_layout.addWidget(QLabel("Seconds per Image:"))
        self.duration_spin = QDoubleSpinBox()
        self.duration_spin.setRange(0.1, 60.0)
        self.duration_spin.setValue(1.0)
        self.duration_spin.setSingleStep(0.1)
        duration_layout.addWidget(self.duration_spin)
        
        # Stacked widget to flip between them
        self.param_stack = QStackedWidget()
        self.param_stack.addWidget(self.fps_widget)
        self.param_stack.addWidget(self.duration_widget)
        param_layout.addWidget(self.param_stack)
        
        settings_layout.addLayout(param_layout)
        
        # Output filename
        output_layout = QVBoxLayout()
        output_layout.addWidget(QLabel("Output Name:"))
        self.output_name = QLineEdit("output.mp4")
        output_layout.addWidget(self.output_name)
        settings_layout.addLayout(output_layout)
        
        settings_layout.addStretch()
        settings_group.setLayout(settings_layout)
        layout.addWidget(settings_group)
        
        # Action area
        action_layout = QHBoxLayout()
        
        self.convert_btn = QPushButton("Convert to Video")
        self.convert_btn.setMinimumHeight(40)
        self.convert_btn.setStyleSheet("font-weight: bold; font-size: 14px; background-color: #2196F3; color: white;")
        self.convert_btn.clicked.connect(self.start_conversion)
        action_layout.addWidget(self.convert_btn)
        
        layout.addLayout(action_layout)
        
        # Progress area
        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        layout.addWidget(self.progress_bar)
        
        self.status_label = QLabel("")
        layout.addWidget(self.status_label)
        
        self.setLayout(layout)
        
    def dragEnterEvent(self, event):
        """Handle drag enter event."""
        if event.mimeData().hasUrls():
            event.accept()
        else:
            event.ignore()
            
    def dropEvent(self, event):
        """Handle drop event."""
        files = [u.toLocalFile() for u in event.mimeData().urls()]
        self.add_file_paths(files)
        
    def add_files(self):
        """Open file dialog to add images."""
        files, _ = QFileDialog.getOpenFileNames(
            self, "Select Images", "", 
            "Images (*.png *.jpg *.jpeg *.bmp *.tiff);;All Files (*)"
        )
        if files:
            self.add_file_paths(files)
            
    def add_folder(self):
        """Open dialog to add all images from a folder."""
        folder = QFileDialog.getExistingDirectory(self, "Select Folder")
        if folder:
            files = []
            valid_exts = {'.png', '.jpg', '.jpeg', '.bmp', '.tiff'}
            for f in os.listdir(folder):
                if Path(f).suffix.lower() in valid_exts:
                    files.append(os.path.join(folder, f))
            # Sort helps if they are named sequentially
            files.sort()
            self.add_file_paths(files)
            
    def add_file_paths(self, paths):
        """Add file paths to the list widget."""
        for path in paths:
            # Check if file
            if os.path.isfile(path):
                self.file_list.addItem(path)
                
    def clear_files(self):
        """Clear the file list."""
        self.file_list.clear()
        
    def on_mode_changed(self, index):
        """Handle mode change."""
        self.param_stack.setCurrentIndex(index)
        
    def start_conversion(self):
        """Start the video conversion process."""
        if self.file_list.count() == 0:
            QMessageBox.warning(self, "No Files", "Please add images to convert.")
            return
            
        # Get output path
        output_filename = self.output_name.text()
        if not output_filename:
            output_filename = "output.mp4"
            
        save_path, _ = QFileDialog.getSaveFileName(
            self, "Save Video As", output_filename, "Video Files (*.mp4)"
        )
        
        if not save_path:
            return
            
        # Gather images
        images = []
        for i in range(self.file_list.count()):
            images.append(self.file_list.item(i).text())
            
        for i in range(self.file_list.count()):
            images.append(self.file_list.item(i).text())
            
        # Determine FPS
        if self.mode_combo.currentIndex() == 0:
            # Video Mode
            fps = float(self.fps_spin.value())
        else:
            # Slideshow Mode
            duration = self.duration_spin.value()
            if duration <= 0:
                duration = 0.1
            fps = 1.0 / duration
        
        # Setup UI for conversion
        self.convert_btn.setEnabled(False)
        self.progress_bar.setVisible(True)
        self.progress_bar.setValue(0)
        self.status_label.setText("Starting conversion...")
        
        # Start worker
        self.converter_worker = VideoConverterWorker(images, save_path, fps)
        self.converter_worker.progress.connect(self.on_progress)
        self.converter_worker.finished.connect(self.on_finished)
        self.converter_worker.error.connect(self.on_error)
        self.converter_worker.start()
        
    def on_progress(self, data):
        """Handle progress updates."""
        status = data.get('status')
        msg = data.get('message', '')
        percent = data.get('percent', 0)
        
        self.status_label.setText(msg)
        self.progress_bar.setValue(int(percent))
        
    def on_finished(self, success, result):
        """Handle conversion completion."""
        self.convert_btn.setEnabled(True)
        self.progress_bar.setVisible(False)
        self.converter_worker = None
        
        if success:
            self.status_label.setText(f"Saved to: {result}")
            QMessageBox.information(self, "Success", f"Video created successfully!\n\nSaved to:\n{result}")
        else:
            self.status_label.setText("Conversion failed or cancelled")
            
    def on_error(self, error_msg):
        """Handle error."""
        self.status_label.setText(f"Error: {error_msg}")
        QMessageBox.critical(self, "Error", f"An error occurred:\n{error_msg}")

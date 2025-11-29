"""Format selection component for video/audio formats."""
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                             QComboBox, QTableWidget, QTableWidgetItem, 
                             QHeaderView, QPushButton)
from PyQt6.QtCore import Qt, pyqtSignal


class FormatSelector(QWidget):
    """Widget for selecting video/audio format."""
    
    format_selected = pyqtSignal(str)
    refresh_requested = pyqtSignal()
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.formats = []
        self.init_ui()
    
    def init_ui(self):
        """Initialize the UI components."""
        layout = QVBoxLayout()
        layout.setSpacing(5)
        
        # Header
        header_layout = QHBoxLayout()
        label = QLabel("Select Format:")
        header_layout.addWidget(label)
        
        # Quick format selector
        self.quick_format = QComboBox()
        self.quick_format.addItems([
            "Best Quality",
            "Best Video",
            "Best Audio",
            "Worst Quality",
            "Custom Format"
        ])
        self.quick_format.currentTextChanged.connect(self.on_quick_format_changed)
        header_layout.addWidget(self.quick_format)
        header_layout.addStretch()
        
        layout.addLayout(header_layout)
        
        # Format table
        self.format_table = QTableWidget()
        self.format_table.setColumnCount(5)
        self.format_table.setHorizontalHeaderLabels([
            "Format ID", "Extension", "Resolution", "Codec", "Size"
        ])
        self.format_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.format_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.format_table.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        self.format_table.itemDoubleClicked.connect(self.on_format_double_clicked)
        self.format_table.setMaximumHeight(200)
        layout.addWidget(self.format_table)
        
        # Selected format display
        self.selected_label = QLabel("Selected: None")
        layout.addWidget(self.selected_label)
        
        # Refresh button
        refresh_btn = QPushButton("Refresh Formats")
        refresh_btn.clicked.connect(self.refresh_formats)
        layout.addWidget(refresh_btn)
        
        self.setLayout(layout)
    
    def set_formats(self, formats: list, video_info: dict = None):
        """Set the available formats."""
        self.formats = formats
        self.video_info = video_info
        self.populate_table()
    
    def populate_table(self):
        """Populate the format table with available formats."""
        self.format_table.setRowCount(0)
        
        if not self.formats:
            return
        
        for format_item in self.formats:
            row = self.format_table.rowCount()
            self.format_table.insertRow(row)
            
            # Format ID
            format_id = format_item.get('format_id', 'N/A')
            self.format_table.setItem(row, 0, QTableWidgetItem(format_id))
            
            # Extension
            ext = format_item.get('ext', 'N/A')
            self.format_table.setItem(row, 1, QTableWidgetItem(ext))
            
            # Resolution
            resolution = format_item.get('resolution', 'N/A')
            if resolution == 'N/A':
                width = format_item.get('width')
                height = format_item.get('height')
                if width and height:
                    resolution = f"{width}x{height}"
            self.format_table.setItem(row, 2, QTableWidgetItem(str(resolution)))
            
            # Codec
            vcodec = format_item.get('vcodec', 'none')
            acodec = format_item.get('acodec', 'none')
            if vcodec != 'none' and acodec != 'none':
                codec = f"{vcodec}/{acodec}"
            elif vcodec != 'none':
                codec = vcodec
            elif acodec != 'none':
                codec = acodec
            else:
                codec = 'N/A'
            self.format_table.setItem(row, 3, QTableWidgetItem(codec))
            
            # Size
            filesize = format_item.get('filesize') or format_item.get('filesize_approx')
            if filesize:
                size_str = self.format_size(filesize)
            else:
                size_str = 'N/A'
            self.format_table.setItem(row, 4, QTableWidgetItem(size_str))
    
    def format_size(self, size_bytes: int) -> str:
        """Format file size in human-readable format."""
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size_bytes < 1024.0:
                return f"{size_bytes:.2f} {unit}"
            size_bytes /= 1024.0
        return f"{size_bytes:.2f} TB"
    
    def on_quick_format_changed(self, text: str):
        """Handle quick format selection change."""
        format_map = {
            "Best Quality": "best",
            "Best Video": "bestvideo",
            "Best Audio": "bestaudio",
            "Worst Quality": "worst",
            "Custom Format": None
        }
        
        selected_format = format_map.get(text)
        if selected_format:
            self.selected_label.setText(f"Selected: {text} ({selected_format})")
            self.format_selected.emit(selected_format)
        else:
            self.selected_label.setText("Selected: Custom (select from table)")
    
    def on_format_double_clicked(self, item: QTableWidgetItem):
        """Handle double-click on format table."""
        row = item.row()
        format_id_item = self.format_table.item(row, 0)
        if format_id_item:
            format_id = format_id_item.text()
            self.selected_label.setText(f"Selected: Format {format_id}")
            self.format_selected.emit(format_id)
            self.quick_format.setCurrentText("Custom Format")
    
    def get_selected_format(self) -> str:
        """Get the currently selected format."""
        selected_items = self.format_table.selectedItems()
        if selected_items:
            format_id_item = self.format_table.item(selected_items[0].row(), 0)
            if format_id_item:
                return format_id_item.text()
        
        # Fall back to quick format
        format_map = {
            "Best Quality": "best",
            "Best Video": "bestvideo",
            "Best Audio": "bestaudio",
            "Worst Quality": "worst"
        }
        current_text = self.quick_format.currentText()
        return format_map.get(current_text, "best")
    
    def refresh_formats(self):
        """Refresh the format list (emits signal for parent to handle)."""
        self.refresh_requested.emit()


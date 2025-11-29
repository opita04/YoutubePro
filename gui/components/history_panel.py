"""History panel for previously downloaded URLs."""
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QListWidget, QLabel, 
                             QPushButton, QHBoxLayout, QListWidgetItem)
from PyQt6.QtCore import pyqtSignal, Qt
from datetime import datetime


class HistoryPanel(QWidget):
    """Widget for displaying download history."""
    
    url_selected = pyqtSignal(str)
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.history = []
        self.init_ui()
    
    def init_ui(self):
        """Initialize the UI components."""
        layout = QVBoxLayout()
        layout.setSpacing(5)
        
        # Header
        header_layout = QHBoxLayout()
        label = QLabel("Download History:")
        header_layout.addWidget(label)
        
        clear_button = QPushButton("Clear")
        clear_button.setMaximumWidth(60)
        clear_button.clicked.connect(self.clear_history)
        header_layout.addStretch()
        header_layout.addWidget(clear_button)
        layout.addLayout(header_layout)
        
        # History list
        self.history_list = QListWidget()
        self.history_list.itemDoubleClicked.connect(self.on_item_double_clicked)
        self.history_list.itemClicked.connect(self.on_item_clicked)
        layout.addWidget(self.history_list)
        
        # Info label
        self.info_label = QLabel("Double-click a URL to download it again")
        self.info_label.setStyleSheet("color: gray; font-size: 10px;")
        layout.addWidget(self.info_label)
        
        self.setLayout(layout)
    
    def add_url(self, url: str, title: str = None):
        """Add a URL to the history."""
        # Remove if already exists (to move to top)
        for i in range(self.history_list.count()):
            item = self.history_list.item(i)
            if item.data(Qt.ItemDataRole.UserRole) == url:
                self.history_list.takeItem(i)
                break
        
        # Add to top
        display_text = title if title else url
        if len(display_text) > 60:
            display_text = display_text[:57] + "..."
        
        item = QListWidgetItem(display_text)
        item.setData(Qt.ItemDataRole.UserRole, url)  # Store URL in UserRole
        item.setToolTip(url)
        self.history_list.insertItem(0, item)
        
        # Keep only last 50 items
        while self.history_list.count() > 50:
            self.history_list.takeItem(self.history_list.count() - 1)
    
    def on_item_double_clicked(self, item: QListWidgetItem):
        """Handle double-click on history item."""
        url = item.data(Qt.ItemDataRole.UserRole)  # Get URL from UserRole
        if url:
            self.url_selected.emit(url)
    
    def on_item_clicked(self, item: QListWidgetItem):
        """Handle single click on history item."""
        url = item.data(Qt.ItemDataRole.UserRole)
        if url:
            self.info_label.setText(f"Double-click to download: {url}")
    
    def clear_history(self):
        """Clear all history."""
        self.history_list.clear()
        self.info_label.setText("History cleared")
    
    def get_history(self) -> list:
        """Get list of all URLs in history."""
        urls = []
        for i in range(self.history_list.count()):
            item = self.history_list.item(i)
            url = item.data(Qt.ItemDataRole.UserRole)
            if url:
                urls.append(url)
        return urls
    
    def load_history(self, urls: list):
        """Load history from a list of URLs."""
        self.history_list.clear()
        for url in urls:
            item = QListWidgetItem(url)
            item.setData(Qt.ItemDataRole.UserRole, url)
            item.setToolTip(url)
            self.history_list.addItem(item)
    
    def save_history(self) -> list:
        """Get history as a list for saving."""
        return self.get_history()


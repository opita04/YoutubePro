"""Worker thread for extracting video information."""
from PyQt6.QtCore import QThread, pyqtSignal
import yt_dlp
from typing import Optional, Dict, Any


class InfoWorker(QThread):
    """Worker thread for extracting video information."""
    
    info_ready = pyqtSignal(dict, list)  # video_info, formats
    error = pyqtSignal(str)
    
    def __init__(self, url: str):
        super().__init__()
        self.url = url
    
    def run(self):
        """Extract video information."""
        try:
            ydl_opts = {
                'quiet': True,
                'no_warnings': True,
            }
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(self.url, download=False)
                formats = info.get('formats', [])
                try:
                    self.info_ready.emit(info, formats)
                except Exception as e:
                    print(f"Error emitting info_ready signal: {e}")
                    self.error.emit(f"Error processing video info: {str(e)}")
        except KeyboardInterrupt:
            self.error.emit("Operation cancelled")
        except Exception as e:
            import traceback
            error_msg = str(e)
            tb = traceback.format_exc()
            print(f"Info extraction error: {error_msg}\n{tb}")
            try:
                self.error.emit(error_msg)
            except:
                pass


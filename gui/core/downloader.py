"""yt-dlp integration with progress tracking."""
from PyQt6.QtCore import QThread, pyqtSignal, QObject
import yt_dlp
import sys
from typing import Optional, Dict, Any


class DownloadProgressHook(QObject):
    """Progress hook for yt-dlp downloads."""
    
    progress = pyqtSignal(dict)
    status = pyqtSignal(str)
    error = pyqtSignal(str)
    finished = pyqtSignal(bool, str)
    
    def __init__(self):
        super().__init__()
        self._cancelled = False
    
    def hook(self, d: Dict[str, Any]):
        """Progress hook called by yt-dlp."""
        try:
            if self._cancelled:
                raise Exception("Download cancelled")
            
            status = d.get('status', 'unknown')
            
            if status == 'downloading':
                total = d.get('total_bytes') or d.get('total_bytes_estimate', 0)
                downloaded = d.get('downloaded_bytes', 0)
                speed = d.get('speed', 0)
                eta = d.get('eta', 0)
                
                try:
                    self.progress.emit({
                        'status': 'downloading',
                        'total': total,
                        'downloaded': downloaded,
                        'speed': speed,
                        'eta': eta,
                        'filename': d.get('filename', ''),
                        'percent': (downloaded / total * 100) if total > 0 else 0
                    })
                except Exception as e:
                    print(f"Error emitting progress signal: {e}")
            elif status == 'finished':
                try:
                    self.progress.emit({
                        'status': 'finished',
                        'filename': d.get('filename', ''),
                        'total': d.get('total_bytes', 0)
                    })
                    self.status.emit(f"Downloaded: {d.get('filename', 'Unknown')}")
                except Exception as e:
                    print(f"Error emitting finished signal: {e}")
            elif status == 'error':
                try:
                    self.error.emit(f"Error: {d.get('error', 'Unknown error')}")
                except Exception as e:
                    print(f"Error emitting error signal: {e}")
        except Exception as e:
            # Don't let hook exceptions crash the download
            print(f"Error in progress hook: {e}")
            try:
                self.error.emit(f"Progress hook error: {str(e)}")
            except:
                pass
    
    def cancel(self):
        """Cancel the download."""
        self._cancelled = True


class DownloadWorker(QThread):
    """Worker thread for downloading videos."""
    
    progress_signal = pyqtSignal(dict)
    status_signal = pyqtSignal(str)
    error_signal = pyqtSignal(str)
    finished_signal = pyqtSignal(bool, str)
    
    def __init__(self, url: str, options: Dict[str, Any], progress_hook: DownloadProgressHook):
        super().__init__()
        self.url = url
        self.options = options.copy()  # Make a copy to avoid modifying original
        self.progress_hook = progress_hook
        
        # Move progress hook to this thread
        self.progress_hook.moveToThread(self)
        
        # Connect progress hook signals
        self.progress_hook.progress.connect(self.progress_signal.emit)
        self.progress_hook.status.connect(self.status_signal.emit)
        self.progress_hook.error.connect(self.error_signal.emit)
    
    def run(self):
        """Execute the download."""
        try:
            # Add progress hook to options
            options_copy = self.options.copy()
            options_copy['progress_hooks'] = [self.progress_hook.hook]
            
            with yt_dlp.YoutubeDL(options_copy) as ydl:
                try:
                    self.status_signal.emit(f"Extracting info for: {self.url}")
                    ydl.download([self.url])
                    self.finished_signal.emit(True, "Download completed successfully")
                except KeyboardInterrupt:
                    self.finished_signal.emit(False, "Download cancelled by user")
                except Exception as e:
                    error_msg = str(e)
                    import traceback
                    tb = traceback.format_exc()
                    print(f"Download error: {error_msg}\n{tb}")
                    if "cancelled" not in error_msg.lower():
                        self.error_signal.emit(f"Download error: {error_msg}")
                    self.finished_signal.emit(False, error_msg)
        except Exception as e:
            error_msg = str(e)
            import traceback
            tb = traceback.format_exc()
            print(f"Fatal download error: {error_msg}\n{tb}")
            try:
                if "cancelled" not in error_msg.lower():
                    self.error_signal.emit(f"Fatal download error: {error_msg}")
                self.finished_signal.emit(False, error_msg)
            except:
                pass
    
    def cancel(self):
        """Cancel the download."""
        self.progress_hook.cancel()
        self.terminate()


class Downloader:
    """Wrapper class for yt-dlp functionality."""
    
    def __init__(self):
        self.current_worker: Optional[DownloadWorker] = None
        self.progress_hook: Optional[DownloadProgressHook] = None
    
    def get_video_info(self, url: str) -> Optional[Dict[str, Any]]:
        """Extract video information without downloading."""
        try:
            ydl_opts = {
                'quiet': True,
                'no_warnings': True,
            }
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=False)
                return info
        except Exception as e:
            return None
    
    def get_formats(self, url: str) -> list:
        """Get available formats for a video."""
        try:
            ydl_opts = {
                'quiet': True,
                'no_warnings': True,
                'listformats': True,
            }
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=False)
                formats = info.get('formats', [])
                return formats
        except Exception as e:
            return []
    
    def download(self, url: str, options: Dict[str, Any], 
                 progress_callback=None, status_callback=None, 
                 error_callback=None, finished_callback=None):
        """Start a download in a separate thread."""
        if self.current_worker and self.current_worker.isRunning():
            return False  # Already downloading
        
        self.progress_hook = DownloadProgressHook()
        self.current_worker = DownloadWorker(url, options, self.progress_hook)
        
        if progress_callback:
            self.current_worker.progress_signal.connect(progress_callback)
        if status_callback:
            self.current_worker.status_signal.connect(status_callback)
        if error_callback:
            self.current_worker.error_signal.connect(error_callback)
        if finished_callback:
            self.current_worker.finished_signal.connect(finished_callback)
        
        self.current_worker.start()
        return True
    
    def cancel_download(self):
        """Cancel the current download."""
        if self.current_worker and self.current_worker.isRunning():
            self.current_worker.cancel()
            self.current_worker.wait()
            return True
        return False
    
    def is_downloading(self) -> bool:
        """Check if a download is in progress."""
        return self.current_worker is not None and self.current_worker.isRunning()


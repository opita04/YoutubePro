"""Video conversion logic using ffmpeg."""
import os
import shutil
import subprocess
import tempfile
from pathlib import Path
from typing import List, Optional

from PyQt6.QtCore import QThread, pyqtSignal


class VideoConverterWorker(QThread):
    """Worker thread for converting images to video."""
    
    progress = pyqtSignal(dict)
    finished = pyqtSignal(bool, str)
    error = pyqtSignal(str)
    
    def __init__(self, key_images: List[str], output_path: str, fps: int = 30, resolution: Optional[str] = None):
        super().__init__()
        self.images = key_images
        self.output_path = output_path
        self.fps = fps
        self.resolution = resolution
        self._is_cancelled = False
        
    def run(self):
        """Execute the conversion."""
        temp_dir = None
        try:
            if not self.images:
                raise ValueError("No images provided")
                
            # Create temporary directory for sequential images
            temp_dir = tempfile.mkdtemp(prefix="yt_dlp_gui_img2vid_")
            
            self.progress.emit({'status': 'preparing', 'message': 'Preparing images...'})
            
            # Link or copy images to temp dir with sequential names (00001.png, etc.)
            # We assume input images could be any format, but ffmpeg image2 muxer likes same extension.
            # Convert or just rename if they are same type? 
            # Safest is to symlink/copy and let ffmpeg handle it if we ensure extension is consistent.
            # If mixed extensions, we might have issues. For now assume safe ext from first file?
            # Or just normalize extension to .png or .jpg?
            
            # Let's check first image extension
            ext = Path(self.images[0]).suffix
            
            for i, img_path in enumerate(self.images):
                if self._is_cancelled:
                    raise InterruptedError("Cancelled")
                
                src = Path(img_path)
                dst = Path(temp_dir) / f"img_{i:05d}{src.suffix}"
                
                # Copy file (safer than symlink on Windows sometimes due to perms)
                shutil.copy2(src, dst)
                
                percent = (i / len(self.images)) * 10
                self.progress.emit({
                    'status': 'preparing', 
                    'percent': percent,
                    'message': f'Preparing image {i+1}/{len(self.images)}'
                })
            
            # Construct ffmpeg command
            # ffmpeg -framerate 30 -i img_%05d.png -c:v libx264 -pix_fmt yuv420p output.mp4
            
            # Find the extension we used
            # If we just copied, we need to handle if extensions are mixed.
            # For this simple v1, let's assume valid inputs or handled by glob pattern.
            # Actually, using a glob pattern input for ffmpeg might be easier if we renamed them consistently.
            # But `img_%05d.ext` pattern requires consistent extension.
            # If users drag mixed png/jpg, this fails.
            # Let's force rename to have original extension but if mixed, we might need to convert?
            # Let's look for the most common extension or just use the glob pattern from the temp dir?
            # ffmpeg -pattern_type glob -i "*.png" ...? Glob is not available on Windows native ffmpeg sometimes.
            # Best sequence: rename all to sequence with same extension if possible. 
            # If converting, that takes time.
            # Let's assume for now user provides consistent files or we assume key extension.
            
            # Robust approach: Renaming only works if same format. 
            # If different formats, we might fail. 
            # Let's assume the user drags similar type files. 
            # We will use the extension of the first file for the pattern.
            
            input_pattern = str(Path(temp_dir) / f"img_%05d{ext}")
            
            cmd = [
                'ffmpeg',
                '-y',  # Overwrite output
                '-framerate', str(self.fps),
                '-i', input_pattern,
                '-c:v', 'libx264',
                '-pix_fmt', 'yuv420p',
            ]
            
            if self.resolution:
                # -vf scale=1920:1080
                cmd.extend(['-vf', f'scale={self.resolution}'])
                
            cmd.append(self.output_path)
            
            self.progress.emit({'status': 'converting', 'message': 'Running FFmpeg...'})
            
            # Use temp files for output to avoid pipe deadlocks
            with tempfile.TemporaryFile(mode='w+') as stdout_file, \
                 tempfile.TemporaryFile(mode='w+') as stderr_file:
                
                process = subprocess.Popen(
                    cmd,
                    stdout=stdout_file,
                    stderr=stderr_file,
                    universal_newlines=True
                )
                
                while True:
                    if self._is_cancelled:
                        process.terminate()
                        raise InterruptedError("Cancelled")
                    
                    ret = process.poll()
                    if ret is not None:
                        break
                    
                    self.msleep(100)
                
                # Read outputs after finish
                stdout_file.seek(0)
                stderr_file.seek(0)
                stderr = stderr_file.read()
                
                if ret != 0:
                    raise RuntimeError(f"FFmpeg failed with exit code {ret}: {stderr}")
                    
            self.progress.emit({'status': 'finished', 'percent': 100, 'message': 'Done'})
            self.finished.emit(True, self.output_path)
            
        except InterruptedError:
            self.finished.emit(False, "Conversion cancelled")
        except Exception as e:
            self.error.emit(str(e))
            self.finished.emit(False, str(e))
        finally:
            # Cleanup temp dir
            if temp_dir and os.path.exists(temp_dir):
                shutil.rmtree(temp_dir)

    def cancel(self):
        """Cancel the conversion."""
        self._is_cancelled = True

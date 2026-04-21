import sys
import os
import time
import re
from pathlib import Path

# Add the project path to sys to allow importing gui.core.downloader
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from gui.core.downloader import Downloader

def test():
    downloader = Downloader()
    
    url = "https://www.youtube.com/@ArtofAccomplishment/videos"
    output_dir = Path("C:/Users/Jaime Bohl/Downloads")
    output_template = str(output_dir / '%(uploader)s_transcripts' / '%(title)s.%(ext)s')
    
    options = {
        'skip_download': True,
        'writeautomaticsub': True,
        'writesubtitles': True,
        'subtitleslangs': ['en'],
        'outtmpl': output_template,
        'playlistend': 2, # only download 2 for fast test
    }
    
    def on_progress(data):
        print(f"Progress: {data.get('status')}")
    
    def on_status(msg):
        print(f"Status: {msg}")
        
    def on_error(msg):
        print(f"Error: {msg}")

    def safe_finished_callback(success, msg):
        print(f"Finished called! Success={success}, msg={msg}")
        try:
            cleaned_count = 0
            for attempt in range(2):
                time.sleep(1.0)
                for vtt_file in output_dir.rglob('*.vtt'):
                    try:
                        parent_str = str(vtt_file.parent).lower()
                        if 'transcript' not in parent_str:
                            continue
                            
                        if str(vtt_file).endswith('orig.vtt'):
                            try: os.remove(vtt_file)
                            except: pass
                            continue
                            
                        txt_path = str(vtt_file).replace('.en.vtt', '.txt').replace('.vtt', '.txt')
                        
                        print(f"Found vtt: {vtt_file}")
                        with open(vtt_file, 'r', encoding='utf-8') as f:
                            content = f.read()
                        
                        content = re.sub(r'^(WEBVTT|Kind:|Language:|Style:|Region:).*\n?', '', content, flags=re.MULTILINE)
                        content = re.sub(r'^\d{2}:\d{2}:\d{2}\.\d{3} -->.*$', '', content, flags=re.MULTILINE)
                        content = re.sub(r'^\d{2}:\d{2}\.\d{3} -->.*$', '', content, flags=re.MULTILINE)
                        content = re.sub(r'<[^>]+>', '', content)
                        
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
                        
                        try: os.remove(vtt_file)
                        except: pass
                        
                        cleaned_count += 1
                        print(f"Cleaned {vtt_file}")
                    except Exception as e:
                        print(f"Failed cleaning {vtt_file.name}: {e}")
                
                if cleaned_count > 0:
                    break
                    
            print(f"Cleaned {cleaned_count} files total.")
        except Exception as e:
            import traceback
            traceback.print_exc()

    print("Starting download...")
    from PyQt6.QtWidgets import QApplication
    app = QApplication(sys.argv)
    
    success = downloader.download(
        url,
        options,
        progress_callback=on_progress,
        status_callback=on_status,
        error_callback=on_error,
        finished_callback=safe_finished_callback
    )
    
    app.exec()

if __name__ == "__main__":
    test()

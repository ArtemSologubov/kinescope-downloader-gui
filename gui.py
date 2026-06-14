import tkinter as tk
from tkinter import filedialog, messagebox
import tkinter.ttk as ttk
import requests
import re
import subprocess
import json
from urllib.parse import unquote
import threading
import os
import sys

def get_absolute_path(relative_path):
    # Get absolute path to resource, works for dev and for PyInstaller
    try:
        # PyInstaller creates a temp folder and stores path in _MEIPASS
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(base_path, relative_path)

def download_video(link, save_dir, status_label, download_btn):
    try:
        status_label.config(text="Status: Fetching video info...")
        headers = {
            'authority': 'kinescope.io',
            'user-agent': 'Mozilla/5.0 (Windows NT 10.0; WOW64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/102.0.0.0 Safari/537.36',
        }
        
        resp = requests.get(link, headers=headers).text

        try:
            title = re.findall(r'<title>(.*?)</title>', resp)[0].strip()
        except IndexError:
            title = 'video'

        js_obj_match = re.search(r'var\s+playerOptions\s*=\s*(\{.*?\});\s*\n', resp, re.DOTALL)
        final_url = None

        if js_obj_match:
            player_options_json_str = js_obj_match.group(1).strip()
            try:
                cleaned_json_str = player_options_json_str.replace('\\u0026', '&')
                player_options = json.loads(cleaned_json_str)
                sources = player_options.get("playlist", [{}])[0].get("sources", {})
                final_url = sources.get("hls", {}).get("src") or sources.get("shakahls", {}).get("src")
            except (json.JSONDecodeError, IndexError, KeyError, TypeError):
                pass

        if not final_url:
            ld_json_match = re.search(r'<script type="application/ld\+json">\s*(.*?)\s*</script>', resp, re.DOTALL)
            if ld_json_match:
                ld_json_str = ld_json_match.group(1).strip()
                try:
                    ld_json_data = json.loads(ld_json_str)
                    final_url = ld_json_data.get("contentUrl")
                except json.JSONDecodeError:
                    pass

        if not final_url:
            status_label.config(text="Error: Could not extract stream URL. Are you sure it's a valid link?")
            download_btn.config(state="normal")
            return

        final_url = unquote(final_url)
        status_label.config(text="Status: Downloading and multiplexing (Check console for progress)...")

        m3u8DL_RE_path = get_absolute_path('N_m3u8DL-RE.exe')
        
        if not os.path.exists(m3u8DL_RE_path):
            status_label.config(text="Error: N_m3u8DL-RE.exe not found in the same folder!")
            download_btn.config(state="normal")
            return

        run_args = [
            m3u8DL_RE_path,
            '--concurrent-download',
            '-H', f'referer: {link}',
            '--log-level', 'INFO',
            '--del-after-done',
            '-M', 'format=mp4:muxer=ffmpeg',
            '--save-name', title,
            '--save-dir', save_dir,
            '--auto-select',
            final_url
        ]

        # Use creationflags to hide console window if we don't want it, 
        # but for now we leave it so the user can see download progress.
        process = subprocess.Popen(run_args, cwd=get_absolute_path('.'))
        process.wait()
        
        if process.returncode == 0:
            status_label.config(text="Status: Download completed successfully!")
        else:
            status_label.config(text=f"Status: Download failed with code {process.returncode}")

    except Exception as e:
        status_label.config(text=f"Error: {str(e)}")
    finally:
        download_btn.config(state="normal")

def start_download():
    link = link_var.get().strip()
    save_dir = dir_var.get().strip()
    
    if not link:
        messagebox.showerror("Error", "Please enter a valid link.")
        return
    if not save_dir:
        messagebox.showerror("Error", "Please select a download location.")
        return
        
    download_btn.config(state="disabled")
    status_label.config(text="Status: Starting download...")
    threading.Thread(target=download_video, args=(link, save_dir, status_label, download_btn), daemon=True).start()

def browse_dir():
    folder = filedialog.askdirectory()
    if folder:
        dir_var.set(folder)

app = tk.Tk()
app.title("Kinescope Video Downloader")
app.geometry("500x200")
app.resizable(False, False)

padding_frame = ttk.Frame(app, padding="15")
padding_frame.pack(fill="both", expand=True)

ttk.Label(padding_frame, text="Kinescope Link:").grid(row=0, column=0, sticky="w", pady=5)
link_var = tk.StringVar()
ttk.Entry(padding_frame, textvariable=link_var, width=50).grid(row=0, column=1, columnspan=2, sticky="ew", pady=5, padx=5)

ttk.Label(padding_frame, text="Save Location:").grid(row=1, column=0, sticky="w", pady=5)
dir_var = tk.StringVar()
ttk.Entry(padding_frame, textvariable=dir_var, width=40).grid(row=1, column=1, sticky="ew", pady=5, padx=5)
ttk.Button(padding_frame, text="Browse...", command=browse_dir).grid(row=1, column=2, padx=5)

download_btn = ttk.Button(padding_frame, text="Download Video", command=start_download)
download_btn.grid(row=2, column=0, columnspan=3, pady=15)

status_label = ttk.Label(padding_frame, text="Status: Ready", foreground="gray")
status_label.grid(row=3, column=0, columnspan=3, sticky="w")

# Make column 1 expandable
padding_frame.columnconfigure(1, weight=1)

app.mainloop()

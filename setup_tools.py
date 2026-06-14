import urllib.request
import zipfile
import os
import shutil

print("Downloading N_m3u8DL-RE...")
urllib.request.urlretrieve("https://github.com/nilaoda/N_m3u8DL-RE/releases/download/v0.5.1-beta/N_m3u8DL-RE_v0.5.1-beta_win-x64_20251029.zip", "N_m3u8DL-RE.zip")
print("Extracting N_m3u8DL-RE...")
with zipfile.ZipFile("N_m3u8DL-RE.zip", 'r') as zip_ref:
    zip_ref.extractall("N_m3u8DL-RE")
    
for root, dirs, files in os.walk("N_m3u8DL-RE"):
    for file in files:
        if file.endswith("N_m3u8DL-RE.exe"):
            shutil.copy(os.path.join(root, file), "N_m3u8DL-RE.exe")
            
print("Downloading ffmpeg...")
urllib.request.urlretrieve("https://github.com/BtbN/FFmpeg-Builds/releases/download/latest/ffmpeg-master-latest-win64-gpl.zip", "ffmpeg.zip")
print("Extracting ffmpeg...")
with zipfile.ZipFile("ffmpeg.zip", 'r') as zip_ref:
    zip_ref.extractall("ffmpeg")

for root, dirs, files in os.walk("ffmpeg"):
    for file in files:
        if file == "ffmpeg.exe":
            shutil.copy(os.path.join(root, file), "ffmpeg.exe")

print("Cleaning up...")
try:
    os.remove("N_m3u8DL-RE.zip")
    os.remove("ffmpeg.zip")
    shutil.rmtree("N_m3u8DL-RE")
    shutil.rmtree("ffmpeg")
except Exception as e:
    print("Cleanup error:", e)

print("Done!")

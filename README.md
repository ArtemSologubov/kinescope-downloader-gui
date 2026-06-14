# Kinescope Video Downloader

A simple GUI application written in Python (Tkinter) to download uncompressed video streams from Kinescope.io.

## Features
- Paste a Kinescope direct link or embed link.
- Automatically fetches the best quality stream (`m3u8`).
- Uses `N_m3u8DL-RE` to download the chunks and `ffmpeg` to multiplex them into an `mp4` file.
- Single executable version available in the Releases section.

## How to run from source
1. Ensure Python 3 is installed.
2. Install `requests`: `pip install requests`
3. Download `ffmpeg.exe` and `N_m3u8DL-RE.exe` and place them in the same directory.
4. Run `python gui.py`

## Disclaimer
This software is provided for educational purposes only. The user assumes all responsibility for its use.
Please respect copyright and terms of service of Kinescope.io. 
The standalone executable bundles [FFmpeg](https://ffmpeg.org/) (GPL License) and [N_m3u8DL-RE](https://github.com/nilaoda/N_m3u8DL-RE) (MIT License).

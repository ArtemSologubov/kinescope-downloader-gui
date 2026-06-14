import requests
import re
import subprocess
import json
from urllib.parse import unquote

m3u8DL_RE_path = 'N_m3u8DL-RE.exe'

link = input('\nkinescope embed link: ')
referrer_link = input('\nreferrer link: ')
select_best = input('\nselect best quality automatically (y/n) [hit ENTER to decline]: ')

headers = {
    'authority': 'kinescope.io',
    'referer': referrer_link,
    'user-agent': 'Mozilla/5.0 (Windows NT 10.0; WOW64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/102.0.0.0 Safari/537.36',
}

resp = requests.get(link, headers=headers).text

try:
    title = re.findall(r'<title>(.*?)</title>', resp)[0].strip()
    print(title)
except IndexError:
    title = input('video title: ')

# Поиск playerOptions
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
    print("\nError: Can't get stream URL (m3u8).")
    exit(1)

final_url = unquote(final_url)

print(f'\nm3u8 link:\n{final_url}\n')

run_args = [
    m3u8DL_RE_path,
    '--concurrent-download',
    '-H', f'referer: {link}',
    '--log-level', 'INFO',
    '--del-after-done',
    '-M', 'format=mp4:muxer=ffmpeg',
    '--save-name', title,
    final_url
]
if select_best.lower().strip() == 'y':
    run_args.append('--auto-select')

subprocess.run(run_args)

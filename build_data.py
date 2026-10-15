# -*- coding: utf-8 -*-
"""从 j51_top100_music_artists_final.xlsx 生成站点数据 data.js，并拷贝头像到 avatars/。"""
import os, re, json, shutil
from pathlib import Path
import openpyxl

BASE = Path(__file__).resolve().parent
SRC_XLSX = BASE.parent / "j51_top100_music_artists_final.xlsx"
SRC_AV = BASE.parent / "avatars"
AV_DIR = BASE / "avatars"
AV_DIR.mkdir(exist_ok=True)

wb = openpyxl.load_workbook(SRC_XLSX)
ws = wb.active
rows = list(ws.iter_rows(min_row=2, values_only=True))

avatar_map = {}
for f in SRC_AV.iterdir():
    m = re.match(r"(\d+)_.*\.(webp|jpe?g|png)$", f.name, re.I)
    if m:
        avatar_map[int(m.group(1))] = f

artists, matched = [], 0
for r in rows:
    rank = int(r[0]) if r[0] is not None else None
    name = r[2] or ""
    intro = (r[6] or "").replace("详细资料 ", "", 1).strip()
    album_raw = r[8] or ""
    song_raw = r[9] or ""
    albums = [re.sub(r"^《|》$", "", a.strip()) for a in album_raw.replace("\r", "\n").split("\n") if a.strip()]
    songs = [re.sub(r"^\d+[\.、]\s*", "", s.strip()) for s in song_raw.replace("\r", "\n").split("\n") if s.strip()]
    avatar = ""
    if rank in avatar_map:
        src = avatar_map[rank]
        dst = AV_DIR / f"r{rank}{src.suffix}"
        shutil.copy(src, dst)
        avatar = f"avatars/r{rank}{src.suffix}"
        matched += 1
    artists.append({
        "rank": rank, "name": name,
        "region": r[3] or "", "affiliation": r[4] or "", "created": r[5] or "",
        "intro": intro, "genre": r[7] or "",
        "albums": albums, "songs": songs,
        "albumCount": r[10] or "", "hymnCount": r[11] or "",
        "recommend": r[12] or "", "url": r[13] or "", "avatar": avatar,
    })

OVERRIDES = {"天韵合唱团": {"genre": "介于古典与流行"}}
for a in artists:
    if a["name"] in OVERRIDES:
        a.update(OVERRIDES[a["name"]])
artists.sort(key=lambda a: (a["rank"] is None, a["rank"]))
with open(BASE / "data.js", "w", encoding="utf-8") as f:
    f.write("window.ARTISTS=")
    json.dump(artists, f, ensure_ascii=False, indent=1)
    f.write(";")
print("artists:", len(artists), "avatars matched:", matched, "missing:", len(artists) - matched)

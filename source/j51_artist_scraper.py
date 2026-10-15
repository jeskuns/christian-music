# -*- coding: utf-8 -*-
"""爬取爱赞美音乐人Top100，并导出表格。"""
import csv
import os
import re
import sys
from pathlib import Path

from bs4 import BeautifulSoup

ROOT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT_DIR))

from config import OUTPUT_DIR
from utils import HttpClient

BASE_URL = "https://www.j51.net"
ARTIST_LIST_TEMPLATE = BASE_URL + "/artist/0_0_0_0_0_0_{}.html"
TOP_COUNT = 100
PAGE_SIZE = 20
OUTPUT_CSV = Path(OUTPUT_DIR) / "j51_top100_music_artists.csv"
OUTPUT_XLSX = Path(OUTPUT_DIR) / "j51_top100_music_artists.xlsx"

REGION_PATTERNS = [
    (r"中国台湾", "台湾"),
    (r"台湾", "台湾"),
    (r"中国香港", "香港"),
    (r"香港", "香港"),
    (r"中国大陆", "内地"),
    (r"大陆", "内地"),
    (r"内地", "内地"),
    (r"矽谷|硅谷", "美国"),
    (r"北美", "美国"),
    (r"美国", "美国"),
    (r"日本", "日本"),
    (r"韩国", "韩国"),
    (r"日韩", "日韩"),
    (r"东南亚", "东南亚"),
    (r"欧美", "欧美"),
    (r"欧洲", "欧美"),
    (r"英国", "欧美"),
    (r"澳洲|澳大利亚", "澳洲"),
]

CSV_HEADER = [
    "排名",
    "音乐团体/音乐人",
    "地区",
    "信仰派别",
    "创建时间",
    "简介",
    "流派",
    "专辑列表",
    "代表歌曲",
    "专辑",
    "诗歌",
    "推荐指数",
    "页面链接",
]


def safe_text(value):
    return "" if value is None else re.sub(r"\s+", " ", value).strip()


def extract_label(text, labels):
    for label in labels:
        pattern = re.compile(rf"{label}[:：]\s*([^；。\n]+)")
        match = pattern.search(text)
        if match:
            return safe_text(match.group(1))
    return ""


def infer_region(text):
    lower = text
    for pattern, region in REGION_PATTERNS:
        if re.search(pattern, lower, re.I):
            return region
    return ""


def parse_artist_list(html):
    soup = BeautifulSoup(html, "html.parser")
    artists = []
    for li in soup.select("div.artists ul li"):
        link = li.select_one("div a[href][title]") or li.select_one("a[href][title]") or li.select_one("a[href]")
        if not link:
            continue
        name = safe_text(link.get_text())
        if not name:
            name = safe_text(li.select_one("div a[href]:last-child") and li.select_one("div a[href]:last-child").get_text())
        detail_url = link["href"]
        if detail_url.startswith("/"):
            detail_url = BASE_URL + detail_url
        album_count = ""
        song_count = ""
        stats = li.select_one("p")
        if stats:
            text = stats.get_text(separator=" ", strip=True)
            album_match = re.search(r"(\d+)\s*张专辑", text)
            song_match = re.search(r"(\d+)\s*首歌曲", text)
            if album_match:
                album_count = album_match.group(1)
            if song_match:
                song_count = song_match.group(1)
        artists.append({
            "name": name,
            "artist_url": detail_url,
            "album_count": album_count,
            "song_count": song_count,
        })
    return artists


def parse_artist_detail(html):
    soup = BeautifulSoup(html, "html.parser")
    main = soup.select_one("div.main") or soup.select_one("div.mainbody") or soup
    paragraphs = [safe_text(p.get_text(separator=" ", strip=True)) for p in main.select("p") if safe_text(p.get_text())]
    full_text = " ".join(paragraphs)
    description = ""
    if "简介：" in full_text:
        desc_match = re.search(r"简介[:：]\s*([^；。]+)", full_text)
        if desc_match:
            description = desc_match.group(1)
        else:
            description = full_text
    else:
        description = full_text

    genre = extract_label(full_text, ["风格", "类型", "流派", "音乐风格"])
    affiliation = extract_label(full_text, ["隶属", "所属", "归属", "单位"])
    created = extract_label(full_text, ["成立", "创建", "成立时间"])
    if not affiliation and "基督教" in full_text:
        affiliation = "基督教"
    region = infer_region(full_text)
    # 尝试提取代表歌曲（页面中靠前的 song 链接或表格）
    top_songs = []
    try:
        # 找到歌曲链接并去重，取前 5 个
        song_links = []
        for a in main.select("a[href^='/song/']"):
            title = safe_text(a.get_text())
            if title:
                song_links.append(title)
        # 如果表中有歌曲行（表格内的song链接）也会被捕获
        seen = set()
        for t in song_links:
            if t not in seen:
                top_songs.append(t)
                seen.add(t)
            if len(top_songs) >= 5:
                break
    except Exception:
        top_songs = []

    return {
        "region": region,
        "affiliation": affiliation,
        "created": created,
        "description": description,
        "genre": genre,
        "top_songs": top_songs,
    }


def fetch_top_artists(client, total=TOP_COUNT):
    artists = []
    pages_needed = (total + PAGE_SIZE - 1) // PAGE_SIZE
    for page in range(1, pages_needed + 1):
        url = ARTIST_LIST_TEMPLATE.format(page)
        print(f"获取列表页 {page}: {url}")
        resp = client.get(url)
        if not resp:
            print(f"页面请求失败：{url}")
            continue
        page_artists = parse_artist_list(resp.text)
        artists.extend(page_artists)
        if len(artists) >= total:
            break
    return artists[:total]


def fetch_artist_record(client, rank, artist):
    artist_url = artist["artist_url"]
    detail_url = artist_url.replace(".html", "/detail.html")
    print(f"抓取详情 [{rank}] {artist['name']}: {detail_url}")
    resp = client.get(detail_url)
    if not resp:
        print(f"详情页面请求失败，将使用主页面信息：{artist_url}")
        resp = client.get(artist_url)
        if not resp:
            return None
    details = parse_artist_detail(resp.text)
    # 抓取专辑页，尽量提取专辑名称
    albums = []
    try:
        album_url = artist_url.replace('.html', '/album.html')
        resp_al = client.get(album_url)
        if resp_al:
            soup_al = BeautifulSoup(resp_al.text, 'html.parser')
            # 常见专辑选择器
            album_elems = soup_al.select('div.albums ul li a, div.album-list a, div.album a, a[href*="/album/"]')
            seen = set()
            for a in album_elems:
                text = safe_text(a.get_text())
                if not text:
                    # 有时链接里没有文字，尝试 title 属性
                    text = a.get('title','')
                if text and text not in seen:
                    albums.append(text)
                    seen.add(text)
                if len(albums) >= 20:
                    break
    except Exception:
        albums = []
    record = {
        "排名": rank,
        "音乐团体/音乐人": artist["name"],
        "地区": details["region"],
        "信仰派别": details["affiliation"],
        "创建时间": details["created"],
        "简介": details["description"],
        "流派": details["genre"],
        "专辑列表": "; ".join(albums),
        "代表歌曲": "; ".join(details.get("top_songs", [])),
        "专辑": artist["album_count"],
        "诗歌": artist["song_count"],
        "推荐指数": str(rank),
        "页面链接": artist_url,
    }
    return record


def save_csv(records, file_path):
    os.makedirs(file_path.parent, exist_ok=True)
    with open(file_path, mode="w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=CSV_HEADER)
        writer.writeheader()
        for row in records:
            writer.writerow(row)
    print(f"已保存 CSV: {file_path}")


def save_excel(records, file_path):
    try:
        import openpyxl
        from openpyxl.utils import get_column_letter
        from openpyxl.styles import Alignment
    except ImportError:
        print("openpyxl 未安装，跳过 Excel 导出。")
        return

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Top100音乐人"
    ws.append(CSV_HEADER)
    for row in records:
        ws.append([row.get(col, "") for col in CSV_HEADER])
    for idx, width in enumerate([6, 30, 12, 24, 60, 24, 10, 10, 14, 48], start=1):
        ws.column_dimensions[get_column_letter(idx)].width = width
    for row in ws.iter_rows(min_row=2, max_col=len(CSV_HEADER), max_row=len(records) + 1):
        for cell in row:
            cell.alignment = Alignment(wrap_text=True, vertical="top")
    wb.save(file_path)
    print(f"已保存 Excel: {file_path}")


def main():
    client = HttpClient()
    artists = fetch_top_artists(client, TOP_COUNT)
    records = []
    for idx, artist in enumerate(artists, start=1):
        record = fetch_artist_record(client, idx, artist)
        if record:
            records.append(record)
    if not records:
        print("未抓取到任何记录，请检查网络或页面结构。")
        return
    save_csv(records, OUTPUT_CSV)
    save_excel(records, OUTPUT_XLSX)


if __name__ == "__main__":
    main()

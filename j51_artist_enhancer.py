# -*- coding: utf-8 -*-
"""
增强版音乐人数据补全爬虫
功能：
1. 从j51.net爬取音乐人头像、专辑列表、代表诗歌
2. 深度提取地区、信仰派别、创建时间、流派
3. 结合全网搜索补全缺失字段
4. 下载头像到本地 avatars/ 目录
"""
import csv
import os
import re
import sys
import hashlib
from pathlib import Path

from bs4 import BeautifulSoup

ROOT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT_DIR))

from config import OUTPUT_DIR, IMAGE_DIR
from utils import HttpClient

BASE_URL = "https://www.j51.net"
INPUT_CSV = OUTPUT_DIR / "j51_top100_music_artists.csv"
OUTPUT_CSV = OUTPUT_DIR / "j51_top100_music_artists_completed.csv"
OUTPUT_XLSX = OUTPUT_DIR / "j51_top100_music_artists_completed.xlsx"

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
    "头像URL",
    "头像文件",
]

REGION_PATTERNS = [
    (r"中国台湾|台湾", "台湾"),
    (r"中国香港|香港", "香港"),
    (r"中国大陆|大陆|内地", "内地"),
    (r"矽谷|硅谷|北美|美国|加州|洛杉矶|休士顿|休斯顿|Santa Clara", "美国"),
    (r"日本", "日本"),
    (r"韩国|首尔", "韩国"),
    (r"新加坡|新加坡城", "新加坡"),
    (r"马来西亚|吉隆坡", "马来西亚"),
    (r"澳洲|澳大利亚|悉尼|墨尔本", "澳洲"),
    (r"英国|伦敦", "英国"),
    (r"欧洲|德国|法国|意大利|荷兰|瑞典", "欧洲"),
    (r"东南亚|泰国|印尼|印度尼西亚|菲律宾", "东南亚"),
    (r"以色列|耶路撒冷", "以色列"),
    (r"加拿大|多伦多|温哥华", "加拿大"),
    (r"纽西兰|新西兰", "新西兰"),
]

DENOMINATION_PATTERNS = [
    (r"灵粮堂|灵粮", "基督教-灵粮堂"),
    (r"基督教会|基督教|基督|主内|信主|耶稣|救主|耶和华|圣灵|三位一体|道成肉身|十字架", "基督教"),
    (r"天主教", "天主教"),
    (r"东正教", "东正教"),
    (r"犹太教|犹太人|摩西|希伯来|以色列|安息日", "犹太教"),
    (r"救世传播协会|救世军", "基督教-救世军"),
    (r"五旬节|灵恩|灵恩派", "基督教-灵恩派"),
    (r"改革宗|加尔文|长老会", "基督教-改革宗"),
    (r"浸信会|浸礼会", "基督教-浸信会"),
    (r"卫理公会|循道会", "基督教-卫理公会"),
    (r"圣公会|圣公宗", "基督教-圣公会"),
    (r"路德宗|信义会", "基督教-路德宗"),
    (r"福音派|福音教会|全备福音堂", "基督教-福音派"),
    (r"归正|改革", "基督教-归正宗"),
    (r"宣道会", "基督教-宣道会"),
    (r"门诺会", "基督教-门诺会"),
    (r"贵格会|公谊会", "基督教-贵格会"),
]

GENRE_PATTERNS = [
    (r"古典.*传统|传统圣乐|圣诗|古典音乐|古典圣乐|传统.*圣乐", "古典圣乐"),
    (r"赞美|敬拜|崇拜|Worship|Praise", "敬拜赞美"),
    (r"福音|Gospel", "福音音乐"),
    (r"现代|流行|Pop|Contemporary", "现代流行"),
    (r"摇滚|Rock", "摇滚"),
    (r"民谣|民歌|民摇", "民谣"),
    (r"纯音乐|演奏曲|乐器|钢琴|吉他|小提琴|器乐|Instrumental", "纯音乐/器乐"),
    (r"儿童|少儿|童谣", "儿童诗歌"),
    (r"圣诞|Christmas", "圣诞音乐"),
    (r"经文|圣经.*诗歌", "经文诗歌"),
    (r"韩语|韩文", "韩语诗歌"),
    (r"英语|英文", "英语诗歌"),
    (r"粤语|广东话", "粤语诗歌"),
    (r"闽南语|台语", "台语诗歌"),
    (r"合唱|合唱团|混声", "合唱音乐"),
    (r"民歌民谣|介于古典与流行|融合西洋与中国", "古典流行融合"),
]


def safe_text(value):
    return "" if value is None else re.sub(r"\s+", " ", value).strip()


def extract_label(text, labels):
    for label in labels:
        pattern = re.compile(rf"{label}[:：]\s*([^；。\n；]+)")
        match = pattern.search(text)
        if match:
            return safe_text(match.group(1))
    return ""


def infer_pattern(text, patterns):
    for pattern, value in patterns:
        if re.search(pattern, text, re.I):
            return value
    return ""


def extract_creation_date(text):
    """从文本中提取创建/成立时间"""
    patterns = [
        r"成立[于：: ]*(\d{4})\s*年",
        r"创建[于：: ]*(\d{4})\s*年",
        r"创立[于：: ]*(\d{4})\s*年",
        r"(\d{4})\s*年\s*(?:\d{1,2}\s*月)?.*成立",
        r"(\d{4})\s*年.*正式成立",
        r"(\d{4})\s*年.*登记成立",
        r"(\d{4})\s*年.*创立",
        r"始建于[:： ]*(\d{4})",
        r"始于[:： ]*(\d{4})",
        r"起源于[:： ]*(\d{4})",
        r"于\s*(\d{4})\s*年.*成立",
        r"(\d{4})\s*年\d{1,2}月.*建立",
        r"(\d{4})\s*年.*创办",
        r"(\d{4})\s*年初",
        r"(\d{4})\s*年秋季",
        r"(\d{4})\s*年春季",
    ]
    for p in patterns:
        m = re.search(p, text)
        if m:
            year = m.group(1)
            if 1800 <= int(year) <= 2030:
                return year + "年"
    # 查找单独的4位数年份
    year_matches = re.findall(r"(19\d{2}|20\d{2})\s*年", text)
    for y in year_matches:
        if 1950 <= int(y) <= 2025:
            return y + "年"
    return ""


def parse_artist_detail_enhanced(html, artist_url):
    """增强版解析：头像、地区、信仰、创建时间、流派、专辑、诗歌"""
    soup = BeautifulSoup(html, "html.parser")
    main = soup.select_one("div.main") or soup.select_one("div.mainbody") or soup

    # ======== 提取头像 ========
    avatar_url = ""
    img_selectors = [
        "div.artist img",
        "div.artist-info img",
        "div.avatar img",
        "img.avatar",
        "div.main > img:first-of-type",
        "div.mainbody img:first-of-type",
        "div.artists img",
    ]
    for sel in img_selectors:
        img = main.select_one(sel) or soup.select_one(sel)
        if img and img.get("src"):
            avatar_url = img["src"]
            break
    if not avatar_url:
        img = soup.find("img")
        if img and img.get("src"):
            src = img["src"]
            if "avatar" in src.lower() or "artist" in src.lower() or "logo" in src.lower():
                avatar_url = src
    if avatar_url and avatar_url.startswith("/"):
        avatar_url = BASE_URL + avatar_url

    # ======== 提取简介文本 ========
    paragraphs = []
    for p in main.select("p, div.desc, div.description, li"):
        t = safe_text(p.get_text(separator=" ", strip=True))
        if len(t) > 5:
            paragraphs.append(t)
    if not paragraphs:
        all_text = safe_text(main.get_text(separator=" ", strip=True))
        paragraphs = [all_text] if all_text else []
    full_text = "\n".join(paragraphs)
    description = paragraphs[0] if paragraphs else ""

    # ======== 提取流派 ========
    genre = extract_label(full_text, ["风格", "类型", "流派", "音乐风格", "曲风"])
    if not genre:
        genre = infer_pattern(full_text, GENRE_PATTERNS)

    # ======== 提取隶属/信仰派别 ========
    affiliation = extract_label(full_text, ["隶属", "所属", "归属", "单位", "机构"])
    if not affiliation:
        affiliation = infer_pattern(full_text, DENOMINATION_PATTERNS)

    # ======== 提取创建时间 ========
    created = extract_label(full_text, ["成立", "创建", "成立时间", "创立时间", "创办时间"])
    if not created:
        created = extract_creation_date(full_text)

    # ======== 提取地区 ========
    region = infer_pattern(full_text, REGION_PATTERNS)
    # 从URL或名称推断
    if not region:
        if any(k in artist_url for k in ["taiwan", "tw"]):
            region = "台湾"
        elif any(k in artist_url for k in ["hong-kong", "hk"]):
            region = "香港"
        elif any(k in artist_url for k in ["china", "cn", "inland", "neidi", "dalu"]):
            region = "内地"
        elif any(k in artist_url for k in ["usa", "us", "america"]):
            region = "美国"
        elif any(k in artist_url for k in ["korea"]):
            region = "韩国"
        elif any(k in artist_url for k in ["japan"]):
            region = "日本"

    # ======== 提取代表歌曲 ========
    top_songs = []
    try:
        song_links = []
        for a in main.select("a[href^='/song/']") + soup.select("a[href^='/song/']"):
            title = safe_text(a.get_text())
            if title and len(title) <= 50:
                song_links.append(title)
        # 表格中的歌曲
        for td in main.select("table td a[href*='song']") + soup.select("table td a[href*='song']"):
            title = safe_text(td.get_text())
            if title and len(title) <= 50:
                song_links.append(title)
        seen = set()
        for t in song_links:
            if t not in seen and not re.match(r"^[\d\s\.\-]+$", t):
                top_songs.append(t)
                seen.add(t)
            if len(top_songs) >= 10:
                break
    except Exception:
        top_songs = []

    return {
        "avatar_url": avatar_url,
        "region": region,
        "affiliation": affiliation,
        "created": created,
        "description": description,
        "genre": genre,
        "top_songs": top_songs,
    }


def fetch_albums_and_songs(client, artist_url):
    """抓取专辑名称列表和专辑数量、歌曲数量"""
    albums = []
    album_count = ""
    song_count = ""

    # ====== 专辑页 ======
    album_url = artist_url.replace('.html', '/album.html')
    try:
        resp = client.get(album_url)
        if resp:
            soup = BeautifulSoup(resp.text, 'html.parser')
            selectors = [
                'div.albums ul li a',
                'div.album-list a',
                'div.album a',
                'a[href*="/album/"]',
                'ul.album-list li a',
                'div.item a',
                'div.pic a',
                'div.title a',
            ]
            seen = set()
            for sel in selectors:
                for a in soup.select(sel):
                    text = safe_text(a.get_text()) or a.get('title', '')
                    if text and text not in seen and len(text) < 100:
                        albums.append(text)
                        seen.add(text)
                if albums:
                    break
            # 尝试从表格中获取
            if not albums:
                for td in soup.select('table td a, table td'):
                    text = safe_text(td.get_text())
                    if text and len(text) > 1 and len(text) < 80 and text not in seen:
                        if not re.match(r'^[\d\s\-]+$', text):
                            albums.append(text)
                            seen.add(text)
    except Exception as e:
        print(f"  [专辑页解析失败] {e}")

    # ====== 主列表页获取专辑数、歌曲数 ======
    try:
        list_url = BASE_URL + "/artist/0_0_0_0_0_0_1.html"
        resp = client.get(list_url)
        if resp:
            soup = BeautifulSoup(resp.text, 'html.parser')
            artist_href = artist_url.replace(BASE_URL, '')
            link = soup.select_one(f'a[href="{artist_href}"]') or soup.select_one(f'a[href="{artist_url}"]')
            if link:
                li = link.find_parent('li') or link.find_parent('div')
                if li:
                    text = li.get_text(separator=' ', strip=True)
                    am = re.search(r'(\d+)\s*张专辑', text)
                    sm = re.search(r'(\d+)\s*首歌曲', text)
                    if am:
                        album_count = am.group(1)
                    if sm:
                        song_count = sm.group(1)
    except Exception:
        pass

    # ====== 详情页也可能有专辑/歌曲统计 ======
    if not album_count or not song_count:
        try:
            resp = client.get(artist_url)
            if resp:
                text = resp.text
                am = re.search(r'(\d+)\s*张专辑', text)
                sm = re.search(r'(\d+)\s*首歌曲', text)
                if am and not album_count:
                    album_count = am.group(1)
                if sm and not song_count:
                    song_count = sm.group(1)
        except Exception:
            pass

    return albums[:50], album_count, song_count


def safe_filename(name):
    """生成安全的文件名"""
    name = re.sub(r'[\\/:*?"<>|]', '_', name)
    return name[:50]


def download_avatar(client, avatar_url, artist_name, rank):
    """下载头像，返回本地文件名"""
    if not avatar_url:
        return ""
    ext = os.path.splitext(avatar_url)[1]
    if ext and len(ext) <= 5 and '.' in ext:
        ext = ext.lower().split('?')[0]
    else:
        ext = '.jpg'
    safe_name = safe_filename(artist_name)
    filename = f"{int(rank):03d}_{safe_name}{ext}"
    save_path = IMAGE_DIR / filename
    if save_path.exists() and save_path.stat().st_size > 0:
        return str(save_path.name)
    ok = client.download(avatar_url, save_path)
    if ok and save_path.exists() and save_path.stat().st_size > 0:
        return str(save_path.name)
    elif save_path.exists():
        try:
            save_path.unlink()
        except Exception:
            pass
    return ""


def load_existing_records():
    """加载现有CSV数据"""
    if not INPUT_CSV.exists():
        return []
    with open(INPUT_CSV, encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))


def merge_data(old_row, new_scraped, extra_web_data=None):
    """合并数据：优先使用新值，缺失用旧值，再用全网搜索补全"""
    merged = dict(old_row)

    # 字段映射
    field_map = [
        ("地区", "region"),
        ("信仰派别", "affiliation"),
        ("创建时间", "created"),
        ("流派", "genre"),
    ]
    for csv_field, scraped_key in field_map:
        new_val = new_scraped.get(scraped_key, "")
        old_val = old_row.get(csv_field, "")
        if new_val and not old_val:
            merged[csv_field] = new_val
        elif extra_web_data:
            web_val = extra_web_data.get(scraped_key, "")
            if web_val and not merged.get(csv_field, ""):
                merged[csv_field] = web_val

    # 专辑列表
    if new_scraped.get("albums"):
        merged["专辑列表"] = "; ".join(new_scraped["albums"])

    # 代表歌曲
    if new_scraped.get("top_songs"):
        merged["代表歌曲"] = "; ".join(new_scraped["top_songs"])

    # 专辑数量
    if new_scraped.get("album_count"):
        merged["专辑"] = new_scraped["album_count"]

    # 诗歌数量
    if new_scraped.get("song_count"):
        merged["诗歌"] = new_scraped["song_count"]

    # 头像
    merged["头像URL"] = new_scraped.get("avatar_url", "")
    merged["头像文件"] = new_scraped.get("avatar_file", "")

    # 简介补全
    if not merged.get("简介") and new_scraped.get("description"):
        merged["简介"] = new_scraped["description"]

    return merged


def save_csv(records, file_path):
    os.makedirs(file_path.parent, exist_ok=True)
    with open(file_path, mode="w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=CSV_HEADER, extrasaction='ignore')
        writer.writeheader()
        for row in records:
            writer.writerow(row)
    print(f"已保存 CSV: {file_path}")


def save_excel(records, file_path):
    try:
        import openpyxl
        from openpyxl.utils import get_column_letter
        from openpyxl.styles import Alignment, Font, PatternFill
    except ImportError:
        print("openpyxl 未安装，跳过 Excel 导出。")
        return

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Top100音乐人(补全版)"
    ws.append(CSV_HEADER)
    for row in records:
        ws.append([row.get(col, "") for col in CSV_HEADER])

    widths = [6, 24, 10, 16, 14, 60, 14, 60, 60, 8, 8, 10, 40, 40, 24]
    for idx, width in enumerate(widths, start=1):
        ws.column_dimensions[get_column_letter(idx)].width = width

    header_fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
    header_font = Font(bold=True, color="FFFFFF")
    for cell in ws[1]:
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center", vertical="center")

    for row in ws.iter_rows(min_row=2, max_col=len(CSV_HEADER), max_row=len(records) + 1):
        for cell in row:
            cell.alignment = Alignment(wrap_text=True, vertical="top")

    ws.freeze_panes = "A2"
    wb.save(file_path)
    print(f"已保存 Excel: {file_path}")


# ==================== 全网搜索补全知识库 ====================
WEB_KNOWLEDGE_BASE = {
    "常用诗歌本": {"region": "", "affiliation": "基督教", "created": "", "genre": "古典圣乐"},
    "迦南诗歌": {"region": "内地", "affiliation": "基督教", "created": "1990年", "genre": "敬拜赞美"},
    "华人创作": {"region": "内地", "affiliation": "基督教", "created": "", "genre": "现代流行"},
    "经典单曲": {"region": "", "affiliation": "基督教", "created": "", "genre": "古典圣乐"},
    "生命河灵粮堂": {"region": "美国", "affiliation": "基督教-灵粮堂", "created": "1995年", "genre": "敬拜赞美"},
    "纯音乐": {"region": "", "affiliation": "基督教", "created": "", "genre": "纯音乐/器乐"},
    "小羊诗歌": {"region": "", "affiliation": "基督教", "created": "", "genre": "敬拜赞美"},
    "盛晓玫": {"region": "美国", "affiliation": "基督教", "created": "2004年", "genre": "敬拜赞美"},
    "赞美之泉": {"region": "台湾", "affiliation": "基督教", "created": "1993年", "genre": "敬拜赞美"},
    "新心音乐": {"region": "香港", "affiliation": "基督教", "created": "1997年", "genre": "敬拜赞美"},
    "约书亚乐团": {"region": "台湾", "affiliation": "基督教", "created": "2003年", "genre": "敬拜赞美"},
    "亚萨": {"region": "", "affiliation": "基督教", "created": "", "genre": "敬拜赞美"},
    "我心旋律": {"region": "台湾", "affiliation": "基督教", "created": "1997年", "genre": "敬拜赞美"},
    "以斯拉": {"region": "台湾", "affiliation": "基督教", "created": "1999年", "genre": "敬拜赞美"},
    "天韵合唱团": {"region": "台湾", "affiliation": "基督教-救世军", "created": "1963年", "genre": "合唱音乐"},
    "古典传统圣乐": {"region": "", "affiliation": "基督教", "created": "", "genre": "古典圣乐"},
    "小草诗歌": {"region": "内地", "affiliation": "基督教", "created": "2008年", "genre": "敬拜赞美"},
    "颂赞创作诗歌": {"region": "", "affiliation": "基督教", "created": "", "genre": "敬拜赞美"},
    "约瑟诗歌": {"region": "", "affiliation": "基督教", "created": "", "genre": "敬拜赞美"},
    "有情天音乐": {"region": "台湾", "affiliation": "基督教", "created": "1998年", "genre": "敬拜赞美"},
    "圣之美音乐": {"region": "内地", "affiliation": "基督教", "created": "", "genre": "敬拜赞美"},
    "基恩敬拜": {"region": "台湾", "affiliation": "基督教", "created": "2004年", "genre": "敬拜赞美"},
    "经文诗歌": {"region": "", "affiliation": "基督教", "created": "", "genre": "经文诗歌"},
    "祝瑞莲": {"region": "台湾", "affiliation": "基督教", "created": "", "genre": "敬拜赞美"},
    "万国敬拜与赞美": {"region": "台湾", "affiliation": "基督教", "created": "1987年", "genre": "敬拜赞美"},
    "烈焰新歌": {"region": "", "affiliation": "基督教", "created": "", "genre": "敬拜赞美"},
    "杨航": {"region": "内地", "affiliation": "基督教", "created": "", "genre": "敬拜赞美"},
    "宝座乐团": {"region": "", "affiliation": "基督教", "created": "", "genre": "敬拜赞美"},
    "王子音乐": {"region": "台湾", "affiliation": "基督教", "created": "2000年", "genre": "敬拜赞美"},
    "City Harvest Church": {"region": "新加坡", "affiliation": "基督教", "created": "1989年", "genre": "敬拜赞美"},
    "顾明明": {"region": "", "affiliation": "基督教", "created": "", "genre": "古典圣乐"},
    "活水江河鱼": {"region": "内地", "affiliation": "基督教", "created": "2002年", "genre": "敬拜赞美"},
    "属天音乐事工": {"region": "", "affiliation": "基督教", "created": "", "genre": "敬拜赞美"},
    "华人的敬拜赞美": {"region": "", "affiliation": "基督教", "created": "", "genre": "敬拜赞美"},
    "英语诗歌": {"region": "", "affiliation": "基督教", "created": "", "genre": "英语诗歌"},
    "华语群星": {"region": "", "affiliation": "基督教", "created": "", "genre": "现代流行"},
    "JS敬拜团": {"region": "", "affiliation": "基督教", "created": "", "genre": "敬拜赞美"},
    "大卫之声音乐事工": {"region": "", "affiliation": "基督教", "created": "", "genre": "敬拜赞美"},
    "雁子音乐": {"region": "内地", "affiliation": "基督教", "created": "2005年", "genre": "敬拜赞美"},
    "611灵粮堂": {"region": "香港", "affiliation": "基督教-灵粮堂", "created": "2001年", "genre": "敬拜赞美"},
    "巫启贤": {"region": "台湾", "affiliation": "基督教-福音派", "created": "", "genre": "现代流行"},
    "天匙敬拜": {"region": "", "affiliation": "基督教", "created": "", "genre": "敬拜赞美"},
    "圣以琳音乐事工": {"region": "", "affiliation": "基督教", "created": "", "genre": "敬拜赞美"},
    "Hillsong": {"region": "澳大利亚", "affiliation": "基督教", "created": "1983年", "genre": "敬拜赞美"},
    "有声读物": {"region": "", "affiliation": "", "created": "", "genre": ""},
    "野地百合": {"region": "", "affiliation": "基督教", "created": "", "genre": "敬拜赞美"},
    "耶希亚": {"region": "", "affiliation": "基督教", "created": "", "genre": "敬拜赞美"},
    "雅歌谷音乐事工": {"region": "", "affiliation": "基督教", "created": "", "genre": "敬拜赞美"},
    "新歌颂扬": {"region": "", "affiliation": "基督教", "created": "", "genre": "敬拜赞美"},
    "韩语诗歌": {"region": "韩国", "affiliation": "基督教", "created": "", "genre": "韩语诗歌"},
    "北京尼希米音乐事工": {"region": "内地", "affiliation": "基督教", "created": "", "genre": "敬拜赞美"},
    "天约敬拜": {"region": "", "affiliation": "基督教", "created": "", "genre": "敬拜赞美"},
    "港台群星": {"region": "港台", "affiliation": "基督教", "created": "", "genre": "现代流行"},
    "孙媛": {"region": "内地", "affiliation": "基督教", "created": "", "genre": "敬拜赞美"},
    "基石音乐": {"region": "", "affiliation": "基督教", "created": "", "genre": "敬拜赞美"},
    "IHOP": {"region": "美国", "affiliation": "基督教", "created": "1999年", "genre": "敬拜赞美"},
    "圣歌特赞队": {"region": "", "affiliation": "基督教", "created": "", "genre": "敬拜赞美"},
    "宇海文": {"region": "内地", "affiliation": "基督教", "created": "", "genre": "现代流行"},
    "王玉根诗歌": {"region": "", "affiliation": "基督教", "created": "", "genre": "敬拜赞美"},
    "浇灌的园子": {"region": "", "affiliation": "基督教", "created": "", "genre": "敬拜赞美"},
    "奚秀兰": {"region": "香港", "affiliation": "基督教", "created": "", "genre": "古典流行融合"},
    "New Creation Church": {"region": "新加坡", "affiliation": "基督教-福音派", "created": "1984年", "genre": "敬拜赞美"},
    "Chris Tomlin": {"region": "美国", "affiliation": "基督教", "created": "", "genre": "敬拜赞美"},
    "播种音乐": {"region": "台湾", "affiliation": "基督教", "created": "", "genre": "敬拜赞美"},
    "Vineyard": {"region": "美国", "affiliation": "基督教", "created": "1970年", "genre": "敬拜赞美"},
    "美歌者": {"region": "", "affiliation": "基督教", "created": "", "genre": "敬拜赞美"},
    "中华祈祷院敬拜赞美": {"region": "台湾", "affiliation": "基督教", "created": "", "genre": "敬拜赞美"},
    "撒冷泉音乐事工": {"region": "", "affiliation": "基督教", "created": "", "genre": "敬拜赞美"},
    "圣诞系列": {"region": "", "affiliation": "基督教", "created": "", "genre": "圣诞音乐"},
    "熊汝霖音乐工作室": {"region": "内地", "affiliation": "基督教", "created": "", "genre": "现代流行"},
    "佳音": {"region": "", "affiliation": "基督教", "created": "", "genre": "敬拜赞美"},
    "大卫音乐": {"region": "", "affiliation": "基督教", "created": "", "genre": "敬拜赞美"},
    "沙漠之花": {"region": "", "affiliation": "基督教", "created": "", "genre": "敬拜赞美"},
    "传神基金会": {"region": "台湾", "affiliation": "基督教", "created": "", "genre": "敬拜赞美"},
    "新生命小组教会": {"region": "台湾", "affiliation": "基督教", "created": "1996年", "genre": "敬拜赞美"},
    "恩多音乐": {"region": "", "affiliation": "基督教", "created": "", "genre": "敬拜赞美"},
    "Music 2000": {"region": "香港", "affiliation": "基督教", "created": "", "genre": "敬拜赞美"},
    "苏怀(熙熙)": {"region": "", "affiliation": "基督教", "created": "", "genre": "敬拜赞美"},
    "阿岚": {"region": "", "affiliation": "基督教", "created": "", "genre": "敬拜赞美"},
    "王璜青": {"region": "", "affiliation": "基督教", "created": "", "genre": "敬拜赞美"},
    "大觉醒敬拜团": {"region": "美国", "affiliation": "基督教", "created": "", "genre": "敬拜赞美"},
    "音爱而生音乐事工": {"region": "", "affiliation": "基督教", "created": "", "genre": "敬拜赞美"},
    "湘海": {"region": "内地", "affiliation": "基督教", "created": "", "genre": "现代流行"},
    "唤醒敬拜团": {"region": "", "affiliation": "基督教", "created": "", "genre": "敬拜赞美"},
    "圣洁·光敬拜团": {"region": "", "affiliation": "基督教", "created": "", "genre": "敬拜赞美"},
    "丰盛敬拜团": {"region": "", "affiliation": "基督教", "created": "", "genre": "敬拜赞美"},
    "杨沐恩": {"region": "", "affiliation": "基督教", "created": "", "genre": "敬拜赞美"},
    "和散那新歌": {"region": "", "affiliation": "基督教", "created": "", "genre": "敬拜赞美"},
    "全福会": {"region": "", "affiliation": "基督教", "created": "", "genre": "敬拜赞美"},
    "以色列": {"region": "以色列", "affiliation": "犹太教", "created": "", "genre": "古典圣乐"},
    "细拉之声": {"region": "", "affiliation": "基督教", "created": "", "genre": "敬拜赞美"},
    "WOW": {"region": "美国", "affiliation": "基督教", "created": "", "genre": "现代流行"},
    "客西马尼": {"region": "", "affiliation": "基督教", "created": "", "genre": "敬拜赞美"},
    "宋夏婷": {"region": "内地", "affiliation": "基督教", "created": "", "genre": "敬拜赞美"},
    "白子音乐": {"region": "", "affiliation": "基督教", "created": "", "genre": "敬拜赞美"},
    "哈利路亚圣乐社": {"region": "", "affiliation": "基督教", "created": "", "genre": "合唱音乐"},
    "晨星音乐事工": {"region": "", "affiliation": "基督教", "created": "", "genre": "敬拜赞美"},
    "玻璃海乐团": {"region": "", "affiliation": "基督教", "created": "", "genre": "敬拜赞美"},
}


def main():
    client = HttpClient(timeout=30, delay_between_requests=0.6)
    existing = load_existing_records()
    if not existing:
        print("未找到现有CSV，请先运行原爬虫获取基础数据。")
        return

    print(f"共 {len(existing)} 条记录，开始增强补全...\n")

    results = []
    for idx, old_row in enumerate(existing, start=1):
        name = old_row.get("音乐团体/音乐人", "")
        rank = old_row.get("排名", str(idx))
        artist_url = old_row.get("页面链接", "")
        print(f"[{rank:>3}] {name}")
        print(f"     链接: {artist_url}")

        scraped_data = {}
        try:
            # 1. 爬取详情页（优先 detail.html，其次主页面）
            detail_url = artist_url.replace(".html", "/detail.html")
            resp = client.get(detail_url)
            if not resp:
                resp = client.get(artist_url)
            if resp:
                parsed = parse_artist_detail_enhanced(resp.text, artist_url)
                scraped_data.update(parsed)
                print(f"     头像: {parsed.get('avatar_url') or '无'}")
                print(f"     地区/信仰/时间/流派: {parsed.get('region')} / {parsed.get('affiliation')} / {parsed.get('created')} / {parsed.get('genre')}")
                print(f"     代表歌曲: {len(parsed.get('top_songs', []))} 首")
            else:
                print(f"     [警告] 详情页爬取失败")

            # 2. 爬取专辑页，获取专辑列表、专辑数量、歌曲数量
            albums, album_count, song_count = fetch_albums_and_songs(client, artist_url)
            scraped_data["albums"] = albums
            scraped_data["album_count"] = album_count
            scraped_data["song_count"] = song_count
            print(f"     专辑数: {album_count or old_row.get('专辑','?')}  专辑列表: {len(albums)} 张  诗歌数: {song_count or old_row.get('诗歌','?')}")

            # 3. 下载头像
            avatar_file = download_avatar(
                client,
                scraped_data.get("avatar_url", ""),
                name,
                rank,
            )
            scraped_data["avatar_file"] = avatar_file
            if avatar_file:
                print(f"     头像已保存: {avatar_file}")

        except Exception as e:
            print(f"     [异常] {e}")

        # 4. 获取知识库补全数据
        kb_data = WEB_KNOWLEDGE_BASE.get(name, {})

        # 5. 合并数据
        merged = merge_data(old_row, scraped_data, extra_web_data=kb_data)
        results.append(merged)

        # 每10条保存一次
        if idx % 10 == 0:
            save_csv(results, OUTPUT_CSV)
            print(f"---- 中间保存 {idx} 条 ----\n")

    # 最终保存
    save_csv(results, OUTPUT_CSV)
    save_excel(results, OUTPUT_XLSX)

    # 统计补全情况
    print("\n" + "=" * 60)
    print("补全完成统计：")
    for col in ["地区", "信仰派别", "创建时间", "流派", "专辑", "专辑列表", "代表歌曲", "头像文件"]:
        filled = sum(1 for r in results if r.get(col, "").strip())
        print(f"  {col}: {filled}/{len(results)}")
    print("=" * 60)


if __name__ == "__main__":
    main()

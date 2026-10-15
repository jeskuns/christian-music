# -*- coding: utf-8 -*-
"""
综合更新脚本：
1. 重新爬取每位音乐人的代表诗歌（真实歌曲名）
2. 信仰派别细分：灵恩派/福音派/无宗派/犹太教等
3. 专辑名加《》并换行
4. 代表诗歌带编号换行
5. 头像图片直接嵌入Excel
"""
import csv
import os
import re
import sys
from pathlib import Path

from bs4 import BeautifulSoup

ROOT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT_DIR))

from config import OUTPUT_DIR, IMAGE_DIR
from utils import HttpClient

INPUT_CSV = ROOT_DIR / "j51_top100_music_artists_final.csv"
OUTPUT_CSV = ROOT_DIR / "j51_top100_music_artists_final.csv"
OUTPUT_XLSX = ROOT_DIR / "j51_top100_music_artists_final.xlsx"

BASE_URL = "https://www.j51.net"

# ==================== 信仰派别细分知识库 ====================
# 规则：基于教会背景、简介内容、事工特征判断
# 灵恩派：灵粮堂系统、全备福音堂、Hillsong、IHOP、注重圣灵更新/医治释放
# 福音派：救世军、传福音导向、基要信仰
# 无宗派：独立音乐事工、个人创作、无明确教会隶属
DENOMINATION_KB = {
    # --- 灵恩派 ---
    "生命河灵粮堂": "灵恩派",
    "611灵粮堂": "灵恩派",
    "约书亚乐团": "灵恩派",        # 灵粮堂系统
    "万国敬拜与赞美": "灵恩派",    # 韩国灵恩背景
    "巫启贤": "灵恩派",            # 全备福音堂
    "Hillsong": "灵恩派",
    "IHOP": "灵恩派",
    "City Harvest Church": "灵恩派",
    "New Creation Church": "灵恩派",
    "新生命小组教会": "灵恩派",
    "大觉醒敬拜团": "灵恩派",
    "唤醒敬拜团": "灵恩派",
    "丰盛敬拜团": "灵恩派",
    "属天音乐事工": "灵恩派",
    "圣以琳音乐事工": "灵恩派",
    "中华祈祷院敬拜赞美": "灵恩派",
    # --- 福音派 ---
    "天韵合唱团": "福音派",        # 救世传播协会
    "以斯拉": "福音派",            # 事奉中心，传福音导向
    "盛晓玫": "福音派",            # 泥土音乐，福音布道
    "播种音乐": "福音派",
    "传神基金会": "福音派",
    "全福会": "福音派",
    "佳音": "福音派",
    "小草诗歌": "福音派",          # 福音布道导向
    "活水江河鱼": "福音派",
    "宇海文": "福音派",
    "熊汝霖音乐工作室": "福音派",
    "湘海": "福音派",
    # --- 犹太教 ---
    "以色列": "犹太教",
    # --- 无宗派（独立音乐事工/个人创作/合集类） ---
    "常用诗歌本": "无宗派",
    "迦南诗歌": "无宗派",          # 吕小敏个人创作
    "华人创作": "无宗派",
    "经典单曲": "无宗派",
    "纯音乐": "无宗派",
    "小羊诗歌": "无宗派",
    "赞美之泉": "无宗派",          # 独立音乐事工
    "新心音乐": "无宗派",
    "亚萨": "无宗派",
    "我心旋律": "无宗派",
    "古典传统圣乐": "无宗派",
    "颂赞创作诗歌": "无宗派",
    "约瑟诗歌": "无宗派",
    "有情天音乐": "无宗派",
    "圣之美音乐": "无宗派",
    "基恩敬拜": "无宗派",
    "经文诗歌": "无宗派",
    "祝瑞莲": "无宗派",
    "烈焰新歌": "无宗派",
    "杨航": "无宗派",
    "更多专辑": "无宗派",
    "宝座乐团": "无宗派",
    "王子音乐": "无宗派",
    "顾明明": "无宗派",            # 个人圣诗研究
    "华人的敬拜赞美": "无宗派",
    "英语诗歌": "无宗派",
    "华语群星": "无宗派",
    "JS敬拜团": "无宗派",
    "大卫之声音乐事工": "无宗派",
    "雁子音乐": "无宗派",
    "天匙敬拜": "无宗派",
    "Dongye": "无宗派",
    "有声读物": "无宗派",
    "野地百合": "无宗派",
    "耶希亚": "无宗派",
    "雅歌谷音乐事工": "无宗派",
    "新歌颂扬": "无宗派",
    "韩语诗歌": "无宗派",
    "北京尼希米音乐事工": "无宗派",
    "天约敬拜": "无宗派",
    "港台群星": "无宗派",
    "孙媛": "无宗派",
    "基石音乐": "无宗派",
    "圣歌特赞队": "无宗派",
    "王玉根诗歌": "无宗派",
    "浇灌的园子": "无宗派",
    "奚秀兰": "无宗派",
    "Chris Tomlin": "无宗派",
    "Vineyard": "无宗派",          # 葡萄园运动本身跨宗派
    "美歌者": "无宗派",
    "撒冷泉音乐事工": "无宗派",
    "圣诞系列": "无宗派",
    "大卫音乐": "无宗派",
    "沙漠之花": "无宗派",
    "恩多音乐": "无宗派",
    "Music 2000": "无宗派",
    "苏怀(熙熙)": "无宗派",
    "阿岚": "无宗派",
    "王璜青": "无宗派",
    "音爱而生音乐事工": "无宗派",
    "圣洁·光敬拜团": "无宗派",
    "杨沐恩": "无宗派",
    "和散那新歌": "无宗派",
    "细拉之声": "无宗派",
    "WOW": "无宗派",
    "客西马尼": "无宗派",
    "宋夏婷": "无宗派",
    "白子音乐": "无宗派",
    "哈利路亚圣乐社": "无宗派",
    "晨星音乐事工": "无宗派",
    "玻璃海乐团": "无宗派",
}


def clean_album_name(name):
    """清理专辑名：去掉'播放整张专辑'、去掉尾部'...'截断标记"""
    name = name.strip()
    if not name or name == "播放整张专辑":
        return ""
    # 去掉尾部的 ... 
    if name.endswith("..."):
        name = name[:-3].strip()
    # 去掉重复的缩略（如 "xxx（EP..." -> "xxx（EP）"）
    if name.endswith("（"):
        name = name[:-1].strip()
    return name


def format_album_list(album_str):
    """专辑列表格式化：分号分隔 → 《专辑名》换行"""
    if not album_str:
        return ""
    raw_items = album_str.split(";")
    albums = []
    seen = set()
    for item in raw_items:
        name = clean_album_name(item)
        if name and name not in seen:
            seen.add(name)
            albums.append("《" + name + "》")
    return "\n".join(albums)


def scrape_songs_from_page(client, artist_url):
    """从音乐人页面爬取真实诗歌名称列表"""
    songs = []
    try:
        resp = client.get(artist_url)
        if not resp:
            return songs
        soup = BeautifulSoup(resp.text, "html.parser")
        # j51.net 页面结构：歌曲链接 a[href*="/song/"]
        seen = set()
        for a in soup.select("a[href*='/song/']"):
            title = a.get_text(strip=True)
            if not title or len(title) > 80:
                continue
            # 跳过纯数字、纯标点
            if re.match(r"^[\d\s\.\-]+$", title):
                continue
            # 跳过"歌曲"这种无意义文本
            if title in ("歌曲", "播放", "下载", "试听"):
                continue
            if title not in seen:
                seen.add(title)
                songs.append(title)
            if len(songs) >= 20:
                break
    except Exception as e:
        print("  [诗歌爬取异常] " + str(e))
    return songs


def format_songs(songs):
    """代表诗歌格式化：带编号换行"""
    if not songs:
        return ""
    lines = []
    for i, song in enumerate(songs, 1):
        lines.append(str(i) + ". " + song)
    return "\n".join(lines)


def process():
    # 加载现有数据
    with open(INPUT_CSV, encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))

    print("共 " + str(len(rows)) + " 条记录，开始综合更新...")
    client = HttpClient(timeout=30, delay_between_requests=0.5)

    for idx, r in enumerate(rows, 1):
        name = r.get("音乐团体/音乐人", "")
        artist_url = r.get("页面链接", "")
        print("[" + r.get("排名", str(idx)) + "] " + name)

        # 1. 信仰派别细分
        denom = DENOMINATION_KB.get(name, "")
        if denom:
            r["信仰派别"] = denom
            print("  派别: " + denom)

        # 2. 专辑列表格式化
        r["专辑列表"] = format_album_list(r.get("专辑列表", ""))
        print("  专辑: " + str(r["专辑列表"].count("\n") + 1) + " 张")

        # 3. 重新爬取代表诗歌
        songs = scrape_songs_from_page(client, artist_url)
        r["代表歌曲"] = format_songs(songs)
        if songs:
            print("  诗歌: " + str(len(songs)) + " 首")
        else:
            print("  诗歌: 未获取到")

        # 每10条中间保存
        if idx % 10 == 0:
            save_csv(rows)
            print("---- 中间保存 " + str(idx) + " 条 ----\n")

    # 最终保存CSV
    save_csv(rows)

    # 统计
    print("\n" + "=" * 50)
    print("更新完成统计：")
    for col in ["信仰派别", "专辑列表", "代表歌曲"]:
        filled = sum(1 for r in rows if r.get(col, "").strip())
        print("  " + col + ": " + str(filled) + "/" + str(len(rows)))

    # 派别分布
    from collections import Counter
    denom_dist = Counter(r.get("信仰派别", "") for r in rows)
    print("\n派别分布：")
    for d, cnt in denom_dist.most_common():
        print("  " + (d or "(空)") + ": " + str(cnt))

    # 生成Excel（含嵌入头像）
    print("\n开始生成Excel（嵌入头像图片）...")
    save_excel_with_images(rows)
    print("全部完成！")


CSV_HEADER = [
    "排名", "音乐团体/音乐人", "地区", "信仰派别", "创建时间",
    "简介", "流派", "专辑列表", "代表歌曲", "专辑", "诗歌",
    "推荐指数", "页面链接", "头像文件",
]


def save_csv(rows):
    os.makedirs(OUTPUT_CSV.parent, exist_ok=True)
    with open(OUTPUT_CSV, mode="w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=CSV_HEADER, extrasaction="ignore")
        writer.writeheader()
        for row in rows:
            writer.writerow(row)


def save_excel_with_images(rows):
    """生成Excel，头像图片直接嵌入单元格"""
    import openpyxl
    from openpyxl.utils import get_column_letter
    from openpyxl.styles import Alignment, Font, PatternFill, Border, Side
    from openpyxl.drawing.image import Image as XlImage
    from PIL import Image as PILImage
    import io

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Top100音乐人"

    headers = CSV_HEADER
    ws.append(headers)

    thin_border = Border(
        left=Side(style="thin", color="D0D0D0"),
        right=Side(style="thin", color="D0D0D0"),
        top=Side(style="thin", color="D0D0D0"),
        bottom=Side(style="thin", color="D0D0D0"),
    )

    header_fill = PatternFill(start_color="1F4E79", end_color="1F4E79", fill_type="solid")
    header_font = Font(bold=True, color="FFFFFF", size=11, name="微软雅黑")

    for cell in ws[1]:
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = thin_border

    ws.row_dimensions[1].height = 30

    green_fill = PatternFill(start_color="E2EFDA", end_color="E2EFDA", fill_type="solid")
    denom_fills = {
        "灵恩派": PatternFill(start_color="D6E4F0", end_color="D6E4F0", fill_type="solid"),
        "福音派": PatternFill(start_color="FFF2CC", end_color="FFF2CC", fill_type="solid"),
        "无宗派": PatternFill(start_color="E2EFDA", end_color="E2EFDA", fill_type="solid"),
        "犹太教": PatternFill(start_color="FCE4D6", end_color="FCE4D6", fill_type="solid"),
    }

    avatar_col_idx = len(headers)  # 最后一列：头像文件
    avatar_col_letter = get_column_letter(avatar_col_idx)

    for row_idx, r in enumerate(rows, start=2):
        # 写入数据行
        for col_idx, col_name in enumerate(headers, start=1):
            cell = ws.cell(row=row_idx, column=col_idx, value=r.get(col_name, ""))
            cell.alignment = Alignment(wrap_text=True, vertical="top", horizontal="left")
            cell.border = thin_border
            cell.font = Font(size=10, name="微软雅黑")

        # 派别列着色
        denom = r.get("信仰派别", "")
        if denom in denom_fills:
            ws.cell(row=row_idx, column=4).fill = denom_fills[denom]

        # 计算行高：基于专辑数和诗歌数
        album_count = r.get("专辑列表", "").count("\n") + 1
        song_count = r.get("代表歌曲", "").count("\n") + 1
        max_lines = max(album_count, song_count, 3)
        ws.row_dimensions[row_idx].height = min(max(max_lines * 18, 60), 400)

        # 嵌入头像图片
        avatar_file = r.get("头像文件", "")
        if avatar_file:
            img_path = IMAGE_DIR / avatar_file
            if img_path.exists() and img_path.stat().st_size > 0:
                try:
                    # 转换webp为png（openpyxl需要png/jpeg）
                    pil_img = PILImage.open(img_path)
                    # 缩放到合适尺寸
                    pil_img.thumbnail((80, 80))
                    # 转为PNG字节流
                    img_bytes = io.BytesIO()
                    pil_img.save(img_bytes, format="PNG")
                    img_bytes.seek(0)

                    xl_img = XlImage(img_bytes)
                    xl_img.width = 60
                    xl_img.height = 60
                    cell_ref = avatar_col_letter + str(row_idx)
                    ws.add_image(xl_img, cell_ref)
                    print("  嵌入头像: " + avatar_file + " -> " + cell_ref)
                except Exception as e:
                    print("  [头像嵌入失败] " + avatar_file + ": " + str(e))
                    ws.cell(row=row_idx, column=avatar_col_idx, value="(图片加载失败)")
            else:
                ws.cell(row=row_idx, column=avatar_col_idx, value="(无头像)")

    # 列宽设置
    col_widths = {
        1: 6,    # 排名
        2: 20,   # 音乐人
        3: 10,   # 地区
        4: 12,   # 信仰派别
        5: 12,   # 创建时间
        6: 50,   # 简介
        7: 14,   # 流派
        8: 50,   # 专辑列表
        9: 50,   # 代表歌曲
        10: 8,   # 专辑数
        11: 8,   # 诗歌数
        12: 10,  # 推荐指数
        13: 40,  # 页面链接
        14: 12,  # 头像
    }
    for col_idx, width in col_widths.items():
        ws.column_dimensions[get_column_letter(col_idx)].width = width

    ws.freeze_panes = "B2"
    ws.auto_filter.ref = ws.dimensions

    wb.save(OUTPUT_XLSX)
    print("Excel已保存（含嵌入头像）: " + str(OUTPUT_XLSX))


if __name__ == "__main__":
    process()

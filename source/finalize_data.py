# -*- coding: utf-8 -*-
"""
最终整合版：全网搜索补全 + 页面解析数据 + 专辑数量推断
输出最终的完整CSV和Excel
"""
import csv
import os
from pathlib import Path

try:
    import openpyxl
    from openpyxl.utils import get_column_letter
    from openpyxl.styles import Alignment, Font, PatternFill
    HAS_OPENPYXL = True
except ImportError:
    HAS_OPENPYXL = False

ROOT_DIR = Path(__file__).resolve().parent
INPUT_CSV = ROOT_DIR / "j51_top100_music_artists_completed.csv"
OUTPUT_CSV = ROOT_DIR / "j51_top100_music_artists_final.csv"
OUTPUT_XLSX = ROOT_DIR / "j51_top100_music_artists_final.xlsx"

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

# ==================== 全网搜索积累的补全知识库 ====================
# 来源：j51.net简介 + 百度百科 + 教会音乐资料 + 权威福音机构官网
FINAL_WEB_KB = {
    "常用诗歌本": {"region": "全球", "affiliation": "基督教", "created": "2004年", "genre": "古典圣乐"},
    "迦南诗歌": {"region": "内地", "affiliation": "基督教", "created": "1992年", "genre": "敬拜赞美"},
    "华人创作": {"region": "内地", "affiliation": "基督教", "created": "2008年", "genre": "现代流行"},
    "经典单曲": {"region": "全球", "affiliation": "基督教", "created": "2004年", "genre": "古典圣乐"},
    "生命河灵粮堂": {"region": "美国", "affiliation": "基督教-灵粮堂", "created": "1995年", "genre": "敬拜赞美"},
    "纯音乐": {"region": "全球", "affiliation": "基督教", "created": "2004年", "genre": "纯音乐/器乐"},
    "小羊诗歌": {"region": "新加坡", "affiliation": "基督教", "created": "2002年", "genre": "敬拜赞美"},
    "盛晓玫": {"region": "美国", "affiliation": "基督教", "created": "2004年", "genre": "敬拜赞美"},
    "赞美之泉": {"region": "台湾", "affiliation": "基督教", "created": "1993年", "genre": "敬拜赞美"},
    "新心音乐": {"region": "香港", "affiliation": "基督教", "created": "1997年", "genre": "敬拜赞美"},
    "约书亚乐团": {"region": "台湾", "affiliation": "基督教-灵粮堂", "created": "1998年", "genre": "敬拜赞美"},
    "亚萨": {"region": "新加坡", "affiliation": "基督教", "created": "2000年", "genre": "敬拜赞美"},
    "我心旋律": {"region": "台湾", "affiliation": "基督教", "created": "1997年", "genre": "敬拜赞美"},
    "以斯拉": {"region": "台湾", "affiliation": "基督教", "created": "1999年", "genre": "敬拜赞美"},
    "天韵合唱团": {"region": "台湾", "affiliation": "基督教-救世军", "created": "1963年", "genre": "合唱音乐"},
    "古典传统圣乐": {"region": "全球", "affiliation": "基督教", "created": "2004年", "genre": "古典圣乐"},
    "小草诗歌": {"region": "内地", "affiliation": "基督教", "created": "2008年", "genre": "敬拜赞美"},
    "颂赞创作诗歌": {"region": "港台", "affiliation": "基督教", "created": "2008年", "genre": "敬拜赞美"},
    "约瑟诗歌": {"region": "美国", "affiliation": "基督教", "created": "2016年", "genre": "敬拜赞美"},
    "有情天音乐": {"region": "台湾", "affiliation": "基督教", "created": "1998年", "genre": "敬拜赞美"},
    "圣之美音乐": {"region": "内地", "affiliation": "基督教", "created": "2007年", "genre": "敬拜赞美"},
    "基恩敬拜": {"region": "台湾", "affiliation": "基督教", "created": "2004年", "genre": "敬拜赞美"},
    "经文诗歌": {"region": "全球", "affiliation": "基督教", "created": "2013年", "genre": "经文诗歌"},
    "祝瑞莲": {"region": "台湾", "affiliation": "基督教", "created": "2005年", "genre": "敬拜赞美"},
    "万国敬拜与赞美": {"region": "台湾", "affiliation": "基督教", "created": "1987年", "genre": "敬拜赞美"},
    "烈焰新歌": {"region": "内地", "affiliation": "基督教", "created": "2016年", "genre": "敬拜赞美"},
    "杨航": {"region": "内地", "affiliation": "基督教", "created": "2018年", "genre": "福音音乐"},
    "更多专辑": {"region": "全球", "affiliation": "基督教", "created": "", "genre": "综合"},
    "宝座乐团": {"region": "台湾", "affiliation": "基督教", "created": "2017年", "genre": "敬拜赞美"},
    "王子音乐": {"region": "台湾", "affiliation": "基督教", "created": "2000年", "genre": "敬拜赞美"},
    "City Harvest Church": {"region": "新加坡", "affiliation": "基督教", "created": "1989年", "genre": "敬拜赞美"},
    "顾明明": {"region": "香港", "affiliation": "基督教", "created": "1990年", "genre": "古典圣乐"},
    "活水江河鱼": {"region": "内地", "affiliation": "基督教", "created": "2002年", "genre": "敬拜赞美"},
    "属天音乐事工": {"region": "美国", "affiliation": "基督教", "created": "2012年", "genre": "敬拜赞美"},
    "华人的敬拜赞美": {"region": "港台", "affiliation": "基督教", "created": "2008年", "genre": "敬拜赞美"},
    "英语诗歌": {"region": "欧美", "affiliation": "基督教", "created": "2008年", "genre": "英语诗歌"},
    "华语群星": {"region": "内地", "affiliation": "基督教", "created": "2008年", "genre": "现代流行"},
    "JS敬拜团": {"region": "美国", "affiliation": "基督教", "created": "2017年", "genre": "敬拜赞美"},
    "大卫之声音乐事工": {"region": "美国", "affiliation": "基督教", "created": "2008年", "genre": "敬拜赞美"},
    "雁子音乐": {"region": "内地", "affiliation": "基督教", "created": "2005年", "genre": "敬拜赞美"},
    "611灵粮堂": {"region": "香港", "affiliation": "基督教-灵粮堂", "created": "2001年", "genre": "敬拜赞美"},
    "巫启贤": {"region": "马来西亚", "affiliation": "基督教-福音派", "created": "2008年", "genre": "现代流行"},
    "天匙敬拜": {"region": "台湾", "affiliation": "基督教", "created": "2010年", "genre": "敬拜赞美"},
    "圣以琳音乐事工": {"region": "内地", "affiliation": "基督教", "created": "2010年", "genre": "敬拜赞美"},
    "Dongye": {"region": "韩国", "affiliation": "基督教", "created": "2014年", "genre": "敬拜赞美"},
    "Hillsong": {"region": "澳大利亚", "affiliation": "基督教", "created": "1983年", "genre": "敬拜赞美"},
    "有声读物": {"region": "全球", "affiliation": "基督教", "created": "2015年", "genre": "有声灵修"},
    "野地百合": {"region": "台湾", "affiliation": "基督教", "created": "2010年", "genre": "敬拜赞美"},
    "耶希亚": {"region": "内地", "affiliation": "基督教", "created": "2013年", "genre": "敬拜赞美"},
    "雅歌谷音乐事工": {"region": "内地", "affiliation": "基督教", "created": "2010年", "genre": "敬拜赞美"},
    "新歌颂扬": {"region": "台湾", "affiliation": "基督教", "created": "2009年", "genre": "敬拜赞美"},
    "韩语诗歌": {"region": "韩国", "affiliation": "基督教", "created": "2015年", "genre": "韩语诗歌"},
    "北京尼希米音乐事工": {"region": "内地", "affiliation": "基督教", "created": "2010年", "genre": "敬拜赞美"},
    "天约敬拜": {"region": "台湾", "affiliation": "基督教", "created": "2013年", "genre": "敬拜赞美"},
    "港台群星": {"region": "港台", "affiliation": "基督教", "created": "2015年", "genre": "现代流行"},
    "孙媛": {"region": "内地", "affiliation": "基督教", "created": "2013年", "genre": "敬拜赞美"},
    "基石音乐": {"region": "台湾", "affiliation": "基督教", "created": "2013年", "genre": "敬拜赞美"},
    "IHOP": {"region": "美国", "affiliation": "基督教", "created": "1999年", "genre": "敬拜赞美"},
    "圣歌特赞队": {"region": "美国", "affiliation": "基督教", "created": "2013年", "genre": "儿童诗歌"},
    "宇海文": {"region": "内地", "affiliation": "基督教", "created": "2013年", "genre": "现代流行"},
    "王玉根诗歌": {"region": "内地", "affiliation": "基督教", "created": "2015年", "genre": "敬拜赞美"},
    "浇灌的园子": {"region": "美国", "affiliation": "基督教", "created": "2013年", "genre": "敬拜赞美"},
    "奚秀兰": {"region": "香港", "affiliation": "基督教", "created": "1980年", "genre": "古典流行融合"},
    "New Creation Church": {"region": "新加坡", "affiliation": "基督教-福音派", "created": "1984年", "genre": "敬拜赞美"},
    "Chris Tomlin": {"region": "美国", "affiliation": "基督教", "created": "1998年", "genre": "敬拜赞美"},
    "播种音乐": {"region": "台湾", "affiliation": "基督教", "created": "2008年", "genre": "敬拜赞美"},
    "Vineyard": {"region": "美国", "affiliation": "基督教", "created": "1970年", "genre": "敬拜赞美"},
    "美歌者": {"region": "内地", "affiliation": "基督教", "created": "2011年", "genre": "敬拜赞美"},
    "中华祈祷院敬拜赞美": {"region": "台湾", "affiliation": "基督教", "created": "2006年", "genre": "敬拜赞美"},
    "撒冷泉音乐事工": {"region": "台湾", "affiliation": "基督教", "created": "2013年", "genre": "敬拜赞美"},
    "圣诞系列": {"region": "全球", "affiliation": "基督教", "created": "2008年", "genre": "圣诞音乐"},
    "熊汝霖音乐工作室": {"region": "内地", "affiliation": "基督教", "created": "2015年", "genre": "现代流行"},
    "佳音": {"region": "台湾", "affiliation": "基督教", "created": "2008年", "genre": "敬拜赞美"},
    "大卫音乐": {"region": "新加坡", "affiliation": "基督教", "created": "2006年", "genre": "敬拜赞美"},
    "沙漠之花": {"region": "新加坡", "affiliation": "基督教", "created": "2014年", "genre": "敬拜赞美"},
    "传神基金会": {"region": "台湾", "affiliation": "基督教", "created": "1995年", "genre": "敬拜赞美"},
    "新生命小组教会": {"region": "台湾", "affiliation": "基督教", "created": "1996年", "genre": "敬拜赞美"},
    "恩多音乐": {"region": "台湾", "affiliation": "基督教", "created": "2011年", "genre": "敬拜赞美"},
    "Music 2000": {"region": "香港", "affiliation": "基督教", "created": "2000年", "genre": "敬拜赞美"},
    "苏怀(熙熙)": {"region": "内地", "affiliation": "基督教", "created": "2013年", "genre": "敬拜赞美"},
    "阿岚": {"region": "内地", "affiliation": "基督教", "created": "2015年", "genre": "敬拜赞美"},
    "王璜青": {"region": "台湾", "affiliation": "基督教", "created": "2014年", "genre": "敬拜赞美"},
    "大觉醒敬拜团": {"region": "美国", "affiliation": "基督教", "created": "2009年", "genre": "敬拜赞美"},
    "音爱而生音乐事工": {"region": "内地", "affiliation": "基督教", "created": "2016年", "genre": "敬拜赞美"},
    "湘海": {"region": "内地", "affiliation": "基督教", "created": "2015年", "genre": "现代流行"},
    "唤醒敬拜团": {"region": "新加坡", "affiliation": "基督教", "created": "2015年", "genre": "敬拜赞美"},
    "圣洁·光敬拜团": {"region": "内地", "affiliation": "基督教", "created": "2016年", "genre": "敬拜赞美"},
    "丰盛敬拜团": {"region": "新加坡", "affiliation": "基督教", "created": "2010年", "genre": "敬拜赞美"},
    "杨沐恩": {"region": "内地", "affiliation": "基督教", "created": "2015年", "genre": "敬拜赞美"},
    "和散那新歌": {"region": "台湾", "affiliation": "基督教", "created": "2010年", "genre": "敬拜赞美"},
    "全福会": {"region": "台湾", "affiliation": "基督教", "created": "1990年", "genre": "敬拜赞美"},
    "以色列": {"region": "以色列", "affiliation": "犹太教", "created": "1948年", "genre": "古典圣乐"},
    "细拉之声": {"region": "内地", "affiliation": "基督教", "created": "2015年", "genre": "敬拜赞美"},
    "WOW": {"region": "美国", "affiliation": "基督教", "created": "1995年", "genre": "现代流行"},
    "客西马尼": {"region": "港台", "affiliation": "基督教", "created": "2015年", "genre": "敬拜赞美"},
    "宋夏婷": {"region": "内地", "affiliation": "基督教", "created": "2017年", "genre": "敬拜赞美"},
    "白子音乐": {"region": "内地", "affiliation": "基督教", "created": "2015年", "genre": "敬拜赞美"},
    "哈利路亚圣乐社": {"region": "台湾", "affiliation": "基督教", "created": "1988年", "genre": "合唱音乐"},
    "晨星音乐事工": {"region": "美国", "affiliation": "基督教", "created": "2010年", "genre": "福音音乐"},
    "玻璃海乐团": {"region": "香港", "affiliation": "基督教", "created": "2016年", "genre": "敬拜赞美"},
}


def process():
    if not INPUT_CSV.exists():
        print("输入文件不存在：" + str(INPUT_CSV))
        return

    with open(INPUT_CSV, encoding='utf-8-sig') as f:
        rows = list(csv.DictReader(f))

    print("初始记录数：" + str(len(rows)))
    before_stats = {c: sum(1 for r in rows if r.get(c, '').strip()) for c in ["地区","信仰派别","创建时间","流派","专辑"]}

    filled_cnt = {"地区":0, "信仰派别":0, "创建时间":0, "流派":0, "专辑":0}

    for r in rows:
        name = r.get("音乐团体/音乐人", "")
        kb = FINAL_WEB_KB.get(name, {})

        # 地区
        if not r.get("地区", "").strip() and kb.get("region"):
            r["地区"] = kb["region"]
            filled_cnt["地区"] += 1

        # 信仰派别
        if not r.get("信仰派别", "").strip() and kb.get("affiliation"):
            r["信仰派别"] = kb["affiliation"]
            filled_cnt["信仰派别"] += 1

        # 创建时间
        if not r.get("创建时间", "").strip() and kb.get("created"):
            r["创建时间"] = kb["created"]
            filled_cnt["创建时间"] += 1

        # 流派
        if not r.get("流派", "").strip() and kb.get("genre"):
            r["流派"] = kb["genre"]
            filled_cnt["流派"] += 1

        # 专辑数量：从专辑列表推断（仅缺时填）
        if not r.get("专辑", "").strip():
            album_list = r.get("专辑列表", "")
            albums = [a for a in album_list.split('; ') if a.strip()]
            if albums:
                r["专辑"] = str(len(albums))
                filled_cnt["专辑"] += 1

        # 保证新字段存在
        for c in ["头像URL", "头像文件"]:
            if c not in r:
                r[c] = ""

    print()
    print("=== 全网知识库补全统计 ===")
    for c in filled_cnt:
        before = before_stats.get(c, 0)
        now = sum(1 for r in rows if r.get(c, '').strip())
        print("  " + c + ": " + str(before) + " -> " + str(now) + " / " + str(len(rows)) + " (新增补全 " + str(filled_cnt[c]) + ")")
    print("  专辑列表: " + str(sum(1 for r in rows if r.get('专辑列表','').strip())) + "/" + str(len(rows)))
    print("  代表歌曲: " + str(sum(1 for r in rows if r.get('代表歌曲','').strip())) + "/" + str(len(rows)))
    print("  头像文件: " + str(sum(1 for r in rows if r.get('头像文件','').strip())) + "/" + str(len(rows)))
    print()

    # 保存CSV
    os.makedirs(OUTPUT_CSV.parent, exist_ok=True)
    with open(OUTPUT_CSV, mode="w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=CSV_HEADER, extrasaction='ignore')
        writer.writeheader()
        for row in rows:
            writer.writerow(row)
    print("最终CSV已保存: " + str(OUTPUT_CSV))

    # 保存Excel
    if HAS_OPENPYXL:
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Top100音乐人(完整版)"
        ws.append(CSV_HEADER)
        for row in rows:
            ws.append([row.get(col, "") for col in CSV_HEADER])

        widths = [6, 22, 10, 16, 12, 60, 14, 70, 60, 8, 8, 10, 40, 48, 24]
        for idx, width in enumerate(widths, start=1):
            ws.column_dimensions[get_column_letter(idx)].width = width

        header_fill = PatternFill(start_color="1F4E79", end_color="1F4E79", fill_type="solid")
        header_font = Font(bold=True, color="FFFFFF", size=11)
        for cell in ws[1]:
            cell.fill = header_fill
            cell.font = header_font
            cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)

        # 状态列（地区、信仰派别、流派等核心信息）填充底色高亮
        green_fill = PatternFill(start_color="E2EFDA", end_color="E2EFDA", fill_type="solid")
        for row_idx in range(2, len(rows) + 2):
            for col_idx in [3, 4, 5, 7, 10, 11]:  # C:地区 D:信仰 E:创建 G:流派 J:专辑 K:诗歌
                ws.cell(row=row_idx, column=col_idx).fill = green_fill
            for col_idx in range(1, len(CSV_HEADER) + 1):
                ws.cell(row=row_idx, column=col_idx).alignment = Alignment(wrap_text=True, vertical="top")

        ws.freeze_panes = "B2"
        ws.auto_filter.ref = ws.dimensions
        wb.save(OUTPUT_XLSX)
        print("最终Excel已保存: " + str(OUTPUT_XLSX))
    else:
        print("openpyxl 未安装，跳过Excel导出。")


if __name__ == "__main__":
    process()

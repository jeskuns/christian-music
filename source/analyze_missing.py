# -*- coding: utf-8 -*-
"""分析缺失情况并输出报告"""
import csv

path = 'j51_top100_music_artists_completed.csv'
with open(path, encoding='utf-8-sig') as f:
    rows = list(csv.DictReader(f))

print('=== 缺失项明细 ===')
cols = ['地区','信仰派别','创建时间','流派','专辑']
for col in cols:
    missing = []
    for r in rows:
        if not r.get(col,'').strip():
            missing.append(r['排名'] + '.' + r['音乐团体/音乐人'])
    if missing:
        print(col + ' 缺 ' + str(len(missing)) + ' 个:')
        for m in missing:
            print('  - ' + m)
        print()

print('=== 专辑数量从列表推断 ===')
cnt_fixed = 0
for r in rows:
    album_list = r.get('专辑列表','')
    albums = [a for a in album_list.split('; ') if a.strip()]
    if not r.get('专辑','').strip() and albums:
        r['专辑'] = str(len(albums))
        cnt_fixed += 1
print('从专辑列表推断修复了 ' + str(cnt_fixed) + ' 个专辑数量')

print()
print('=== 需要全网搜索的音乐人（缺地区或缺创建时间） ===')
need_search = []
for r in rows:
    if not r.get('地区','').strip() or not r.get('创建时间','').strip():
        name = r['音乐团体/音乐人']
        url = r['页面链接']
        miss = []
        if not r.get('地区','').strip(): miss.append('地区')
        if not r.get('创建时间','').strip(): miss.append('创建时间')
        if not r.get('信仰派别','').strip(): miss.append('信仰派别')
        if not r.get('流派','').strip(): miss.append('流派')
        print(r['排名'] + '. ' + name + ' - 缺: ' + ', '.join(miss) + ' | ' + url)
        need_search.append({
            'rank': r['排名'],
            'name': name,
            'missing': miss,
            'url': url
        })

# 保存到临时文件供后续处理
import json
with open('need_search.json', 'w', encoding='utf-8') as f:
    json.dump(need_search, f, ensure_ascii=False, indent=2)

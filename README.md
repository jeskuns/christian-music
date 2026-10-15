# 林前基督教音乐 · Top 100

华语与全球基督教音乐人排行榜静态站点，纯前端、零依赖，托管于 Cloudflare Pages。

线上地址：**https://jeskuns-christian-music.pages.dev**（首次部署后生效）

## 目录结构

```
Christian-Music/
├── 林前基督教音乐/          # ← 可部署站点本体（Cloudflare Pages 部署的就是这个目录）
│   ├── index.html            # 首页（Hero + 搜索 + 排行榜）
│   ├── app.js                # 渲染 / 搜索 / 流派地区筛选
│   ├── data.js               # Top 100 音乐人数据
│   ├── style.css             # 样式
│   └── avatars/              # 音乐人头像（webp/jpg）
├── j51_artist_scraper.py     # 抓取 j51.net 榜单的爬虫
├── j51_artist_enhancer.py    # 数据补全/增强
├── finalize_data.py          # 汇总生成 data.js
├── update_all.py             # 一键更新数据
├── analyze_missing.py        # 缺失数据体检
├── config.py / utils.py      # 爬虫配置与工具
└── j51_top100_music_artists_final.xlsx
```

## 本地预览

站内用的是相对路径，**必须通过 HTTP 打开**，不要双击 `index.html`：

```powershell
cd 林前基督教音乐
npx --yes serve . -l 8000
# 浏览器打开 http://localhost:8000
```

## 部署（Cloudflare Pages）

推送到 `main` 分支即自动部署（GitHub Actions → `wrangler pages deploy`）：

```powershell
git add .
git commit -m "更新数据"
git push
```

- 部署目录：`林前基督教音乐`
- Pages 项目名：`jeskuns-christian-music`
- 仓库 Secrets：`CLOUDFLARE_API_TOKEN`、`CLOUDFLARE_ACCOUNT_ID`

> 大视频不入库（见 `.gitignore`），头像与数据文件均为小体积静态资源。

## 数据来源

资料整理自 j51.net 基督教音乐榜单，**仅供学习与欣赏**。

# 林前基督教音乐 · Top 100

华语与全球基督教音乐人排行榜静态站点，纯前端、零依赖，托管于 Cloudflare Pages。

线上地址：**https://christian-music.pages.dev**（GitHub Actions 当前部署的 Pages 项目；旧域名 `jeskuns-christian-music.pages.dev` 仍可访问，2026-11-20 实测两个都是 200）

## 目录结构

站点文件在**仓库根目录**，Cloudflare Pages 部署的就是根目录：

```
Christian-Music/
├── index.html            # 首页（Hero + 搜索 + 排行榜）—— 站点入口
├── app.js                # 渲染 / 搜索 / 流派地区筛选
├── data.js               # Top 100 音乐人数据
├── style.css             # 样式
├── avatars/              # 音乐人头像（webp / jpg）
├── build_data.py         # 由 source/ 的数据生成 data.js
├── _headers              # Cloudflare 响应头
├── source/               # 抓取与数据处理脚本（不部署到站点）
│   ├── j51_artist_scraper.py
│   ├── j51_artist_enhancer.py
│   ├── finalize_data.py
│   ├── update_all.py
│   ├── analyze_missing.py
│   ├── config.py
│   ├── utils.py
│   ├── need_search.json
│   └── j51_top100_music_artists_final.xlsx
└── .github/workflows/deploy.yml   # 推送 main 自动部署到 Cloudflare Pages
```

## 本地预览

站内用的是相对路径，**必须通过 HTTP 打开**，不要双击 `index.html`：

```powershell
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

- 部署目录：仓库根目录 `.`
- Pages 项目名：`christian-music`（旧项目 `jeskuns-christian-music` 仍在线）
- 仓库 Secrets：`CLOUDFLARE_EMAIL` / `CLOUDFLARE_API_KEY` / `CLOUDFLARE_ACCOUNT_ID`
- 运行环境：Node 22（wrangler 要求 Node ≥ 22）

> 大视频不入库（见 `.gitignore`）；头像与数据均为小体积静态资源。

## 数据来源

资料整理自 j51.net 基督教音乐榜单，**仅供学习与欣赏**。

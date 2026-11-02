"""
最新信息生成器：读取采集库，输出 latest.json 与 latest.html
（category 字段即内容类型：book 新书 / lecture 讲座 / album 专辑 / song 歌曲）
"""
import os
import json
import logging
from jinja2 import Environment, FileSystemLoader

from ..utils import now_hk

logger = logging.getLogger(__name__)

KIND_LABELS = {"book": "新书", "lecture": "讲座", "album": "专辑", "song": "歌曲"}


class LatestGenerator:
    def __init__(self, db_dir: str, out_dir: str, template_dir: str):
        self.db_dir = db_dir
        self.out_dir = out_dir
        self.env = Environment(loader=FileSystemLoader(template_dir), autoescape=True)

    @staticmethod
    def _article_date(a: dict) -> str:
        d = (a.get("published") or "")[:10]
        if not d or d == "None":
            d = (a.get("fetched_at") or "")[:10]
        return d

    def generate(self, limit: int = 80):
        path = os.path.join(self.db_dir, "articles.json")
        if not os.path.exists(path):
            logger.warning("未找到采集库，跳过 latest 生成")
            return
        with open(path, encoding="utf-8") as f:
            db = json.load(f)
        articles = db.get("articles", [])

        items = []
        for a in articles:
            date = self._article_date(a)
            if not date:
                continue
            kind = a.get("category", "")
            content = (a.get("content_zh") or a.get("content") or "")
            summary = a.get("summary_zh") or a.get("summary") or ""
            items.append({
                "kind": kind,
                "kind_label": KIND_LABELS.get(kind, kind),
                "title": a.get("title_zh") or a.get("title") or "",
                "title_original": a.get("title") if a.get("title_zh") else "",
                "summary": summary,
                "content": content[:700],
                "image": a.get("image") or "",
                "source": a.get("source") or "",
                "author": a.get("author") or "",
                "url": a.get("url") or "",
                "published": date,
                "tags": a.get("tags") or [],
            })

        items.sort(key=lambda x: x["published"], reverse=True)
        updated_at = db.get("updated_at") or now_hk()

        # 最新信息（首页信息流，取最近 limit 条）
        latest_items = items[:limit]
        out = {"updated_at": updated_at, "total": len(latest_items), "items": latest_items}
        with open(os.path.join(self.out_dir, "latest.json"), "w", encoding="utf-8") as f:
            json.dump(out, f, ensure_ascii=False, indent=1)
        html = self.env.get_template("latest.html").render(
            items=latest_items, updated_at=updated_at, kind_labels=KIND_LABELS,
        )
        with open(os.path.join(self.out_dir, "latest.html"), "w", encoding="utf-8") as f:
            f.write(html)
        logger.info(f"latest 生成完成：{len(latest_items)} 条 -> latest.json / latest.html")

        # 全部音乐（完整累积目录，按时间倒序，供「全部音乐」页使用）
        all_out = {"updated_at": updated_at, "total": len(items), "items": items}
        with open(os.path.join(self.out_dir, "all-music.json"), "w", encoding="utf-8") as f:
            json.dump(all_out, f, ensure_ascii=False, indent=1)
        all_html = self.env.get_template("all_music.html").render(
            items=items, updated_at=updated_at, kind_labels=KIND_LABELS,
        )
        with open(os.path.join(self.out_dir, "all-music.html"), "w", encoding="utf-8") as f:
            f.write(all_html)
        logger.info(f"all-music 生成完成：{len(items)} 条 -> all-music.json / all-music.html")

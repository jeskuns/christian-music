#!/usr/bin/env python3
"""林前基督教音乐 / 林前家庭教育 · 自动采集入口（复用 Christian-story 管线）

用法:
  python run.py full        # 采集 + 生成 latest.json / latest.html（默认）
  python run.py collect     # 仅采集
  python run.py generate    # 仅基于已有库生成
"""
import os
import sys
import argparse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.collector import Collector
from src.generators.latest import LatestGenerator
from src.utils import setup_logging

BASE = os.path.dirname(os.path.abspath(__file__))
CONFIG_PATH = os.path.join(BASE, "config", "sources.yaml")
DATA_DIR = os.path.join(BASE, "..", "data")          # 项目根/data
ROOT_DIR = os.path.join(BASE, "..")                  # 项目根（输出 latest.json/html）
TMPL_DIR = os.path.join(BASE, "src", "generators", "templates")
LOG_DIR = os.path.join(BASE, "logs")


def main():
    parser = argparse.ArgumentParser(description="自动采集与最新信息生成")
    parser.add_argument("command", choices=["collect", "generate", "full"], default="full", nargs="?")
    parser.add_argument("--workers", type=int, default=8)
    args = parser.parse_args()

    setup_logging(log_dir=LOG_DIR)

    if args.command in ("collect", "full"):
        collector = Collector(CONFIG_PATH, DATA_DIR, workers=args.workers)
        collector.collect()
        collector.save_raw()
        collector.build_database()
        collector.snapshot()

    if args.command in ("generate", "full"):
        generator = LatestGenerator(
            db_dir=os.path.join(DATA_DIR, "db"),
            out_dir=ROOT_DIR,
            template_dir=TMPL_DIR,
        )
        generator.generate()


if __name__ == "__main__":
    main()

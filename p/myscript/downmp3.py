#!/usr/bin/env python3
"""批量下载 MP3 文件（共 99 个）
用法：pip install requests，然后运行 python download_mp3.py
支持断点续传：中断后重新运行会接着下载。
"""

import os
import re
import time
import requests
from concurrent.futures import ThreadPoolExecutor, as_completed

# ========== 配置 ==========
OUTPUT_DIR = "./mp3_downloads"  # 下载目录
THREADS = 4                     # 并发数
RETRIES = 3                     # 失败重试次数
TIMEOUT = 60                    # 单个请求超时（秒）
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                  "AppleWebKit/537.36 (KHTML, like Gecko) "
                  "Chrome/120.0 Safari/537.36"
}
# ===========================

URLS = [
    "https://boryswu.github.io/audio/wl0100.mp3",              
    "https://boryswu.github.io/audio/wl0101.mp3",              
    "https://boryswu.github.io/audio/wl0102.mp3",              
    "https://boryswu.github.io/audio/wl0103.mp3",              
    "https://boryswu.github.io/audio/wl0104.mp3",              
    "https://boryswu.github.io/audio/wl0105.mp3",              
    "https://boryswu.github.io/audio/wl0106.mp3",              
    "https://boryswu.github.io/audio/wl0107.mp3",              
    "https://boryswu.github.io/audio/wl0108.mp3",              
    "https://boryswu.github.io/audio/wl0109.mp3",              
    "https://boryswu.github.io/audio/wl0110.mp3",              
    "https://boryswu.github.io/audio/wl0200.mp3",              
    "https://boryswu.github.io/audio/wl0201.mp3",              
    "https://boryswu.github.io/audio/wl0202.mp3",              
    "https://boryswu.github.io/audio/wl0203.mp3",              
    "https://boryswu.github.io/audio/wl0204.mp3",              
    "https://boryswu.github.io/audio/wl0205.mp3",              
    "https://boryswu.github.io/audio/wl0206.mp3",
]


def filename_from_url(url):
    """从 URL 提取文件名，并清洗非法字符"""
    name = url.split("?")[0].rstrip("/").split("/")[-1] or "audio.mp3"
    if not name.lower().endswith(".mp3"):
        name += ".mp3"
    return re.sub(r'[\\/*?:"<>|]', "_", name)


def download_one(url, index, total):
    fname = filename_from_url(url)
    path = os.path.join(OUTPUT_DIR, fname)

    # 已存在且大小>0 则跳过/续传
    resume_pos = os.path.getsize(path) if os.path.exists(path) else 0

    for attempt in range(1, RETRIES + 1):
        try:
            headers = dict(HEADERS)
            if resume_pos:
                headers["Range"] = f"bytes={resume_pos}-"

            with requests.get(url, headers=headers, stream=True,
                              timeout=TIMEOUT, allow_redirects=True) as r:
                if resume_pos and r.status_code == 416:  # 已下载完成
                    print(f"[{index}/{total}] 已完成，跳过: {fname}")
                    return True
                r.raise_for_status()

                mode = "ab" if (resume_pos and r.status_code == 206) else "wb"
                if mode == "wb":
                    resume_pos = 0

                with open(path, mode) as f:
                    for chunk in r.iter_content(chunk_size=1 << 16):
                        f.write(chunk)

            size = os.path.getsize(path)
            if size == 0:
                raise IOError("空文件")
            print(f"[{index}/{total}] 成功: {fname} ({size / 1024 / 1024:.1f} MB)")
            return True

        except Exception as e:
            print(f"[{index}/{total}] 第{attempt}次失败: {fname} ({e})")
            time.sleep(2 * attempt)
            resume_pos = os.path.getsize(path) if os.path.exists(path) else 0

    print(f"[{index}/{total}] 放弃: {url}")
    return False


def main():
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    urls = list(dict.fromkeys(URLS))  # 去重
    print(f"共 {len(urls)} 个文件，保存到 {OUTPUT_DIR}/")

    ok = fail = 0
    with ThreadPoolExecutor(max_workers=THREADS) as ex:
        futures = {ex.submit(download_one, u, i + 1, len(urls)): u
                   for i, u in enumerate(urls)}
        for fut in as_completed(futures):
            if fut.result():
                ok += 1
            else:
                fail += 1

    print(f"\n完成：成功 {ok}，失败 {fail}")


if __name__ == "__main__":
    main()

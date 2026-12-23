#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-or-later
# Copyright (C) 2026 Abhishek Sengar

import functools
import os
import re
import shutil
import subprocess
import tempfile
import threading
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from build_site import REPO_ROOT, STATIC_SOURCE, build_site

CHROME_CANDIDATES = (
    os.environ.get("CHROME_PATH", ""),
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    shutil.which("google-chrome") or "",
    shutil.which("chromium") or "",
)
SCREENSHOTS = (
    ("site-src/media-src/social-card.html", STATIC_SOURCE / "media" / "social-card.png", (1200, 630)),
    ("site-src/media-src/icon.html", STATIC_SOURCE / "apple-touch-icon.png", (512, 512)),
    ("site-src/media-src/org-icon.html", REPO_ROOT / "org-icon.png", (1024, 1024)),
)
PAPER_PDF = STATIC_SOURCE / "paper" / "rwep-paper.pdf"
RENDER_TIMEOUT_SECONDS = 60
FONT_LOADING_MILLISECONDS = 4000
PDF_DATE_PATTERN = re.compile(rb"\(D:(\d{6})[^)]*\)")


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *_arguments):
        return


def render_media():
    build_site(check_files=False)
    server = ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(QuietHandler, directory=REPO_ROOT))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    origin = f"http://127.0.0.1:{server.server_port}"
    for source, target, (width, height) in SCREENSHOTS:
        run_chrome([f"--screenshot={target}", f"--window-size={width},{height}", f"{origin}/{source}"], target)
    run_chrome([f"--print-to-pdf={PAPER_PDF}", "--no-pdf-header-footer", f"{origin}/site/paper/"], PAPER_PDF)
    keep_only_month_in_pdf_dates(PAPER_PDF)
    server.shutdown()
    build_site()


def keep_only_month_in_pdf_dates(pdf_path):
    def shorten(match):
        return (b"(D:" + match.group(1) + b")").ljust(len(match.group(0)))
    pdf_path.write_bytes(PDF_DATE_PATTERN.sub(shorten, pdf_path.read_bytes()))


def run_chrome(arguments, target):
    target.parent.mkdir(parents=True, exist_ok=True)
    target.unlink(missing_ok=True)
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as profile_directory:
        subprocess.run(
            [find_chrome(), "--headless=new", "--hide-scrollbars", "--force-device-scale-factor=1",
             f"--user-data-dir={profile_directory}", "--no-first-run",
             f"--virtual-time-budget={FONT_LOADING_MILLISECONDS}", *arguments],
            check=True, capture_output=True, timeout=RENDER_TIMEOUT_SECONDS,
        )
    if not target.is_file():
        raise SystemExit(f"Chrome did not write {target}")
    print(f"rendered {target.relative_to(REPO_ROOT)}")


def find_chrome():
    for candidate in CHROME_CANDIDATES:
        if candidate and Path(candidate).is_file():
            return candidate
    raise SystemExit("Chrome or Chromium is needed: set CHROME_PATH to its executable")


if __name__ == "__main__":
    render_media()

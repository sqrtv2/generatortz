#!/usr/bin/env python3
from pathlib import Path
import os
import subprocess
import threading
import time
import sqlite3
from flask import Flask, render_template, request, redirect, url_for, jsonify

BASE_DIR = Path(__file__).resolve().parent
URLS_FILE = BASE_DIR / "urls.txt"
KEYWORDS_FILE = BASE_DIR / "keywords.txt"
OUTPUT_TZ = BASE_DIR / "CONTENT_STRUCTURE.txt"
DB_PATH = BASE_DIR / "tasks.db"

PIPELINE = [
    ["python3", "parse_clean_improved.py", "--no-headings"],
    ["python3", "analyze_texts.py"],
    ["python3", "analyze_ngrams.py"],
    ["python3", "analyze_entities_google_api.py"],
    ["python3", "extract_entities_vertex.py"],
    ["python3", "generate_content_structure.py"],
]

app = Flask(__name__)


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db()
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS jobs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            urls TEXT NOT NULL,
            keywords TEXT NOT NULL,
            status TEXT NOT NULL,
            progress INTEGER NOT NULL,
            log TEXT NOT NULL,
            result TEXT NOT NULL,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL
        )
        """
    )
    conn.commit()
    conn.close()


def create_job(name: str, urls: str, keywords: str) -> int:
    now = time.strftime("%Y-%m-%d %H:%M:%S")
    conn = get_db()
    cur = conn.execute(
        """
        INSERT INTO jobs (name, urls, keywords, status, progress, log, result, created_at, updated_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (name, urls, keywords, "queued", 0, "", "", now, now),
    )
    job_id = cur.lastrowid
    conn.commit()
    conn.close()
    return job_id


def update_job(job_id: int, **fields):
    if not fields:
        return
    fields["updated_at"] = time.strftime("%Y-%m-%d %H:%M:%S")
    keys = ", ".join([f"{k} = ?" for k in fields.keys()])
    values = list(fields.values()) + [job_id]
    conn = get_db()
    conn.execute(f"UPDATE jobs SET {keys} WHERE id = ?", values)
    conn.commit()
    conn.close()


def get_job(job_id: int):
    conn = get_db()
    cur = conn.execute("SELECT * FROM jobs WHERE id = ?", (job_id,))
    row = cur.fetchone()
    conn.close()
    return row


def read_text(path: Path) -> str:
    if path.exists():
        return path.read_text(encoding="utf-8")
    return ""


def write_lines(path: Path, raw: str) -> None:
    lines = [line.strip() for line in raw.splitlines() if line.strip()]
    path.write_text("\n".join(lines) + ("\n" if lines else ""), encoding="utf-8")


def run_pipeline(job_id: int) -> None:
    log_chunks = []
    total = len(PIPELINE)
    update_job(job_id, status="running", progress=0)

    job = get_job(job_id)
    if not job:
        update_job(job_id, status="failed", log="Job not found")
        return

    # Источник данных — БД
    write_lines(URLS_FILE, job["urls"])
    write_lines(KEYWORDS_FILE, job["keywords"])

    for idx, cmd in enumerate(PIPELINE, 1):
        result = subprocess.run(
            cmd,
            cwd=BASE_DIR,
            capture_output=True,
            text=True,
            timeout=1200
        )
        header = f"$ {' '.join(cmd)}\n"
        log_chunks.append(header + (result.stdout or "") + (result.stderr or ""))
        progress = int((idx / total) * 100)
        update_job(job_id, progress=progress, log="\n".join(log_chunks))

        if result.returncode != 0:
            update_job(job_id, status="failed", log="\n".join(log_chunks))
            return

    tz_text = read_text(OUTPUT_TZ)
    update_job(job_id, status="done", progress=100, result=tz_text, log="\n".join(log_chunks))


@app.route("/", methods=["GET", "POST"])
def index():
    urls_text = read_text(URLS_FILE)
    keywords_text = read_text(KEYWORDS_FILE)
    name_text = ""
    jobs = []

    if request.method == "POST":
        name_text = request.form.get("name", "").strip() or "Без названия"
        urls_text = request.form.get("urls", "")
        keywords_text = request.form.get("keywords", "")
        job_id = create_job(name_text, urls_text, keywords_text)
        thread = threading.Thread(target=run_pipeline, args=(job_id,), daemon=True)
        thread.start()
        return redirect(url_for("job", job_id=job_id))

    conn = get_db()
    jobs = conn.execute(
        "SELECT id, name, status, progress, created_at, updated_at FROM jobs ORDER BY id DESC LIMIT 20"
    ).fetchall()
    conn.close()

    return render_template(
        "index.html",
        urls=urls_text,
        keywords=keywords_text,
        name=name_text,
        jobs=jobs,
    )


@app.route("/job/<int:job_id>")
def job(job_id: int):
    row = get_job(job_id)
    if not row:
        return "Not found", 404
    return render_template("job.html", job=row)


@app.route("/progress/<int:job_id>")
def progress(job_id: int):
    row = get_job(job_id)
    if not row:
        return jsonify({"ok": False}), 404
    return jsonify({
        "ok": True,
        "status": row["status"],
        "progress": row["progress"],
        "log": row["log"],
        "result": row["result"],
        "updated_at": row["updated_at"],
        "name": row["name"],
    })


if __name__ == "__main__":
    init_db()
    port = int(os.environ.get("PORT", "5000"))
    app.run(host="0.0.0.0", port=port, debug=False)

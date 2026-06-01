from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from uuid import uuid4

from jarvis.config import ROOT

JOBS_FILE = ROOT / "automations" / "jobs.json"


def _load_jobs() -> list[dict]:
    if not JOBS_FILE.exists():
        return []
    return json.loads(JOBS_FILE.read_text(encoding="utf-8"))


def _save_jobs(jobs: list[dict]) -> None:
    JOBS_FILE.parent.mkdir(parents=True, exist_ok=True)
    JOBS_FILE.write_text(json.dumps(jobs, indent=2), encoding="utf-8")


def list_scheduled_jobs() -> str:
    jobs = _load_jobs()
    if not jobs:
        return "No scheduled jobs."
    lines = []
    for j in jobs:
        lines.append(
            f"- {j['id']}: every {j.get('interval_minutes', '?')} min — {j['prompt'][:80]}"
        )
    return "\n".join(lines)


def add_scheduled_job(prompt: str, interval_minutes: int = 60) -> str:
    jobs = _load_jobs()
    job_id = str(uuid4())[:8]
    jobs.append(
        {
            "id": job_id,
            "prompt": prompt,
            "interval_minutes": interval_minutes,
            "created": datetime.utcnow().isoformat() + "Z",
            "enabled": True,
        }
    )
    _save_jobs(jobs)
    return f"Scheduled job {job_id}: every {interval_minutes} min — {prompt}"


def remove_scheduled_job(job_id: str) -> str:
    jobs = _load_jobs()
    new_jobs = [j for j in jobs if j["id"] != job_id]
    if len(new_jobs) == len(jobs):
        return f"No job with id {job_id}"
    _save_jobs(new_jobs)
    return f"Removed job {job_id}"

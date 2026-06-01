from __future__ import annotations

import json
from pathlib import Path

from apscheduler.schedulers.background import BackgroundScheduler

from jarvis.config import ROOT
from jarvis.core.brain import JarvisBrain

JOBS_FILE = ROOT / "automations" / "jobs.json"


class JobRunner:
    def __init__(self) -> None:
        self.scheduler = BackgroundScheduler()
        self._brains: dict[str, JarvisBrain] = {}

    def start(self) -> None:
        self._sync_jobs()
        self.scheduler.start()

    def _brain_for(self, job_id: str) -> JarvisBrain:
        if job_id not in self._brains:
            self._brains[job_id] = JarvisBrain()
        return self._brains[job_id]

    def _run_job(self, job_id: str, prompt: str) -> None:
        brain = self._brain_for(job_id)
        print(f"\n[Jarvis scheduled {job_id}] Running: {prompt[:60]}...")
        reply = brain.chat(prompt)
        print(f"[Jarvis {job_id}] {reply}\n")

    def _sync_jobs(self) -> None:
        if not JOBS_FILE.exists():
            return
        jobs = json.loads(JOBS_FILE.read_text(encoding="utf-8"))
        self.scheduler.remove_all_jobs()
        for job in jobs:
            if not job.get("enabled", True):
                continue
            mins = int(job.get("interval_minutes", 60))
            self.scheduler.add_job(
                self._run_job,
                "interval",
                minutes=mins,
                id=job["id"],
                args=[job["id"], job["prompt"]],
                replace_existing=True,
            )

    def reload(self) -> None:
        self._sync_jobs()

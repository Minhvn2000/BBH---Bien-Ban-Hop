from __future__ import annotations

import subprocess
import sys
import uuid
from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class Job:
    id: str
    status: str  # running|done|error
    log_path: Path
    raw_json: Path
    error: str | None = None
    process: subprocess.Popen[str] | None = None

    def log_tail(self, max_chars: int = 4000) -> str:
        if not self.log_path.exists():
            return ""
        text = self.log_path.read_text(encoding="utf-8", errors="replace")
        return text[-max_chars:]


def build_transcribe_command(
    audio_path: Path,
    model: str,
    output_dir: Path,
    project_root: Path,
    *,
    frozen: bool | None = None,
    executable: str | None = None,
) -> list[str]:
    """Lệnh gọi STT local: script khi dev, ``BBH.exe --transcribe`` khi đã đóng gói."""
    use_frozen = bool(getattr(sys, "frozen", False)) if frozen is None else frozen
    exe = executable or sys.executable
    if use_frozen:
        return [
            exe,
            "--transcribe",
            str(audio_path),
            "--model",
            model,
            "--output-dir",
            str(output_dir),
        ]
    return [
        exe,
        str(Path(project_root) / "scripts" / "transcribe.py"),
        str(audio_path),
        "--model",
        model,
        "--output-dir",
        str(output_dir),
    ]


class JobManager:
    def __init__(self) -> None:
        self._jobs: dict[str, Job] = {}
        self._current_id: str | None = None

    def _current(self) -> Job | None:
        if self._current_id is None:
            return None
        return self._jobs.get(self._current_id)

    def is_running(self) -> bool:
        current = self._current()
        return current is not None and current.status == "running"

    def _is_running(self) -> bool:
        return self.is_running()

    def start_transcribe(self, audio_path: Path, model: str, output_dir: Path, project_root: Path) -> str:
        if self._is_running():
            raise RuntimeError("Đang có phiên nhận dạng chạy.")

        output_dir.mkdir(parents=True, exist_ok=True)
        project_root.mkdir(parents=True, exist_ok=True)
        job_id = uuid.uuid4().hex
        log_path = output_dir / f"_job_{job_id}.log"
        stem = audio_path.stem
        raw_json = output_dir / f"{stem}.raw.json"
        cmd = build_transcribe_command(audio_path, model, output_dir, project_root)
        log_file = log_path.open("w", encoding="utf-8")
        try:
            process = subprocess.Popen(cmd, cwd=str(project_root), stdout=log_file, stderr=subprocess.STDOUT, text=True)
        except Exception:
            log_file.close()
            raise
        # keep file handle attached via process; close in poll when done
        process._job_log_file = log_file  # type: ignore[attr-defined]
        job = Job(id=job_id, status="running", log_path=log_path, raw_json=raw_json, process=process)
        self._jobs[job_id] = job
        self._current_id = job_id
        return job_id

    def get_status(self, job_id: str) -> dict[str, object] | None:
        job = self._jobs.get(job_id)
        if job is None:
            return None
        self._poll(job)
        return {
            "status": job.status,
            "log_tail": job.log_tail(),
            "raw_json": str(job.raw_json) if job.raw_json.exists() else None,
            "error": job.error,
        }

    def _poll(self, job: Job) -> None:
        if job.status != "running" or job.process is None:
            return
        code = job.process.poll()
        if code is None:
            return
        log_file = getattr(job.process, "_job_log_file", None)
        if log_file is not None:
            try:
                log_file.close()
            except Exception:
                pass
        if code == 0 and job.raw_json.exists():
            job.status = "done"
        else:
            job.status = "error"
            job.error = f"Tiến trình kết thúc với mã {code}."

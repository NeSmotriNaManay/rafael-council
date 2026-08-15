from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
from typing import Any
import json
import os
import uuid


class RunStore:
    def __init__(self, audit_root: Path, report_root: Path, run_id: str | None = None) -> None:
        self.audit_root = audit_root
        self.report_root = report_root
        self.run_id = run_id or self.new_run_id()
        self.run_dir = audit_root / self.run_id
        self.run_dir.mkdir(parents=True, exist_ok=False)
        self.report_root.mkdir(parents=True, exist_ok=True)

    @staticmethod
    def new_run_id() -> str:
        stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        return f"{stamp}-{uuid.uuid4().hex[:8]}"

    def write_json(self, name: str, payload: Any) -> Path:
        path = self.run_dir / name
        temporary = path.with_suffix(path.suffix + ".tmp")
        temporary.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        os.replace(temporary, path)
        return path

    def write_report(self, content: str) -> tuple[Path, Path]:
        audit_path = self.run_dir / "report.md"
        report_path = self.report_root / f"{self.run_id}.md"
        audit_path.write_text(content, encoding="utf-8")
        report_path.write_text(content, encoding="utf-8")
        return audit_path, report_path

from dataclasses import dataclass, field
from enum import Enum
from datetime import datetime
from typing import Optional


class FixStatus(Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"


@dataclass
class SecurityFix:
    id: str
    title: str
    severity: str  # CRITICAL, HIGH, MEDIUM
    file_path: str
    current_version: str
    target_version: str
    cve_id: str
    status: FixStatus = FixStatus.PENDING
    devin_session_id: Optional[str] = None
    pr_url: Optional[str] = None
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    completed_at: Optional[str] = None
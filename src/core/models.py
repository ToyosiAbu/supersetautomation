from dataclasses import dataclass, field
from enum import Enum
from datetime import datetime
from typing import Optional


class FixStatus(Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    SKIPPED = "skipped"


class FixType(Enum):
    SECURITY = "security"
    TECH_DEBT = "tech_debt"
    BUG = "bug"
    ENHANCEMENT = "enhancement"


@dataclass
class SecurityFix:
    id: str
    title: str
    severity: str  # CRITICAL, HIGH, MEDIUM, LOW
    file_path: str
    current_version: str
    target_version: str
    cve_id: str
    fix_type: FixType = FixType.SECURITY
    status: FixStatus = FixStatus.PENDING
    devin_session_id: Optional[str] = None
    pr_url: Optional[str] = None
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    completed_at: Optional[str] = None
    skipped_reason: Optional[str] = None
    osv_checked: bool = False
    safe_version: Optional[str] = None
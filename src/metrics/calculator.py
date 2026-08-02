from typing import List, Dict
from datetime import datetime
from ..core.models import SecurityFix, FixStatus, FixType


def calculate_metrics(fixes: List[SecurityFix]) -> Dict:
    """Calculate comprehensive metrics from list of fixes."""

    # Count by status
    status_counts = {}
    for status in FixStatus:
        status_counts[status.value] = sum(1 for f in fixes if f.status == status)

    # Count by type
    type_counts = {}
    for fix_type in FixType:
        type_counts[fix_type.value] = sum(1 for f in fixes if f.fix_type == fix_type)

    # Count by severity
    severity_counts = {}
    for fix in fixes:
        severity_counts[fix.severity] = severity_counts.get(fix.severity, 0) + 1

    # Calculate average time to closure
    completed_fixes = [f for f in fixes if f.status == FixStatus.COMPLETED and f.completed_at]
    avg_closure_time_seconds = 0
    if completed_fixes:
        total_time = 0
        for fix in completed_fixes:
            created = datetime.fromisoformat(fix.created_at)
            completed = datetime.fromisoformat(fix.completed_at)
            total_time += (completed - created).total_seconds()
        avg_closure_time_seconds = total_time / len(completed_fixes)

    # Calculate expected hours saved (4 hours per completed fix)
    hours_per_fix = 4
    hours_saved = len(completed_fixes) * hours_per_fix

    return {
        "total_fixes": len(fixes),
        "status_counts": status_counts,
        "type_counts": type_counts,
        "severity_counts": severity_counts,
        "avg_closure_time_seconds": avg_closure_time_seconds,
        "avg_closure_time_minutes": avg_closure_time_seconds / 60 if avg_closure_time_seconds > 0 else 0,
        "completion_rate": len(completed_fixes) / len(fixes) if fixes else 0,
        "hours_saved": hours_saved
    }
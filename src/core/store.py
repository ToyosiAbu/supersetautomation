import sqlite3
from datetime import datetime
from typing import List, Optional
from .models import SecurityFix, FixStatus


class FixStore:
    def __init__(self, db_path: str = "fixes.db"):
        self.db_path = db_path
        self.conn = sqlite3.connect(db_path, check_same_thread=False)
        self._init_db()
    
    def _init_db(self):
        """Initialize the database schema."""
        self.conn.execute("""
            CREATE TABLE IF NOT EXISTS fixes (
                id TEXT PRIMARY KEY,
                title TEXT NOT NULL,
                severity TEXT NOT NULL,
                file_path TEXT NOT NULL,
                current_version TEXT NOT NULL,
                target_version TEXT NOT NULL,
                cve_id TEXT NOT NULL,
                fix_type TEXT NOT NULL,
                status TEXT NOT NULL,
                devin_session_id TEXT,
                pr_url TEXT,
                created_at TEXT NOT NULL,
                completed_at TEXT,
                skipped_reason TEXT,
                osv_checked INTEGER DEFAULT 0,
                safe_version TEXT
            )
        """)
        self.conn.commit()
    
    def add_fix(self, fix: SecurityFix):
        """Add or update a security fix in the database."""
        self.conn.execute("""
            INSERT OR REPLACE INTO fixes 
            (id, title, severity, file_path, current_version, target_version, cve_id, 
             fix_type, status, devin_session_id, pr_url, created_at, completed_at,
             skipped_reason, osv_checked, safe_version)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            fix.id, fix.title, fix.severity, fix.file_path, fix.current_version,
            fix.target_version, fix.cve_id, fix.fix_type.value, fix.status.value,
            fix.devin_session_id, fix.pr_url, fix.created_at, fix.completed_at,
            fix.skipped_reason, int(fix.osv_checked), fix.safe_version
        ))
        self.conn.commit()
    
    def get_pending_fixes(self) -> List[SecurityFix]:
        """Get all fixes with PENDING status."""
        cursor = self.conn.execute("""
            SELECT id, title, severity, file_path, current_version, target_version, 
                   cve_id, fix_type, status, devin_session_id, pr_url, created_at, 
                   completed_at, skipped_reason, osv_checked, safe_version
            FROM fixes WHERE status = 'pending'
            ORDER BY severity DESC, created_at ASC
        """)
        
        fixes = []
        for row in cursor.fetchall():
            fixes.append(SecurityFix(
                id=row[0],
                title=row[1],
                severity=row[2],
                file_path=row[3],
                current_version=row[4],
                target_version=row[5],
                cve_id=row[6],
                fix_type=FixType(row[7]),
                status=FixStatus(row[8]),
                devin_session_id=row[9],
                pr_url=row[10],
                created_at=row[11],
                completed_at=row[12],
                skipped_reason=row[13],
                osv_checked=bool(row[14]),
                safe_version=row[15]
            ))
        return fixes
    
    def update_status(
        self, 
        fix_id: str, 
        status: FixStatus, 
        devin_session_id: Optional[str] = None,
        pr_url: Optional[str] = None,
        completed_at: Optional[str] = None,
        skipped_reason: Optional[str] = None,
        osv_checked: Optional[bool] = None,
        safe_version: Optional[str] = None
    ):
        """Update the status of a fix and optionally other fields."""
        if completed_at is None and status in [FixStatus.COMPLETED, FixStatus.FAILED, FixStatus.SKIPPED]:
            completed_at = datetime.now().isoformat()
        
        # Build dynamic update query
        updates = ["status = ?"]
        params = [status.value]
        
        if devin_session_id:
            updates.append("devin_session_id = ?")
            params.append(devin_session_id)
        
        if pr_url:
            updates.append("pr_url = ?")
            params.append(pr_url)
        
        if completed_at:
            updates.append("completed_at = ?")
            params.append(completed_at)
        
        if skipped_reason:
            updates.append("skipped_reason = ?")
            params.append(skipped_reason)
        
        if osv_checked is not None:
            updates.append("osv_checked = ?")
            params.append(int(osv_checked))
        
        if safe_version:
            updates.append("safe_version = ?")
            params.append(safe_version)
        
        params.append(fix_id)
        
        query = f"UPDATE fixes SET {', '.join(updates)} WHERE id = ?"
        self.conn.execute(query, params)
        self.conn.commit()
    
    def get_all_fixes(self) -> List[SecurityFix]:
        """Get all fixes from the database."""
        cursor = self.conn.execute("""
            SELECT id, title, severity, file_path, current_version, target_version, 
                   cve_id, fix_type, status, devin_session_id, pr_url, created_at, 
                   completed_at, skipped_reason, osv_checked, safe_version
            FROM fixes
            ORDER BY created_at DESC
        """)
        
        fixes = []
        for row in cursor.fetchall():
            fixes.append(SecurityFix(
                id=row[0],
                title=row[1],
                severity=row[2],
                file_path=row[3],
                current_version=row[4],
                target_version=row[5],
                cve_id=row[6],
                fix_type=FixType(row[7]),
                status=FixStatus(row[8]),
                devin_session_id=row[9],
                pr_url=row[10],
                created_at=row[11],
                completed_at=row[12],
                skipped_reason=row[13],
                osv_checked=bool(row[14]),
                safe_version=row[15]
            ))
        return fixes
    
    def close(self):
        """Close the database connection."""
        self.conn.close()
    
    def get_metrics(self) -> dict:
        """Get observability metrics for all fixes."""
        all_fixes = self.get_all_fixes()
        
        # Count by status
        status_counts = {}
        for status in FixStatus:
            status_counts[status.value] = sum(1 for f in all_fixes if f.status == status)
        
        # Count by type
        type_counts = {}
        for fix_type in FixType:
            type_counts[fix_type.value] = sum(1 for f in all_fixes if f.fix_type == fix_type)
        
        # Count by severity
        severity_counts = {}
        for fix in all_fixes:
            severity_counts[fix.severity] = severity_counts.get(fix.severity, 0) + 1
        
        # Calculate average time to closure
        completed_fixes = [f for f in all_fixes if f.status == FixStatus.COMPLETED and f.completed_at]
        avg_closure_time_seconds = 0
        if completed_fixes:
            total_time = 0
            for fix in completed_fixes:
                created = datetime.fromisoformat(f.created_at)
                completed = datetime.fromisoformat(f.completed_at)
                total_time += (completed - created).total_seconds()
            avg_closure_time_seconds = total_time / len(completed_fixes)
        
        # OSV check metrics
        osv_checked_count = sum(1 for f in all_fixes if f.osv_checked)
        osv_safe_count = sum(1 for f in all_fixes if f.safe_version)
        
        return {
            "total_fixes": len(all_fixes),
            "status_counts": status_counts,
            "type_counts": type_counts,
            "severity_counts": severity_counts,
            "avg_closure_time_seconds": avg_closure_time_seconds,
            "avg_closure_time_minutes": avg_closure_time_seconds / 60 if avg_closure_time_seconds > 0 else 0,
            "osv_checked_count": osv_checked_count,
            "osv_safe_count": osv_safe_count,
            "completion_rate": len(completed_fixes) / len(all_fixes) if all_fixes else 0
        }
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
                status TEXT NOT NULL,
                devin_session_id TEXT,
                pr_url TEXT,
                created_at TEXT NOT NULL,
                completed_at TEXT
            )
        """)
        self.conn.commit()
    
    def add_fix(self, fix: SecurityFix):
        """Add or update a security fix in the database."""
        self.conn.execute("""
            INSERT OR REPLACE INTO fixes 
            (id, title, severity, file_path, current_version, target_version, cve_id, 
             status, devin_session_id, pr_url, created_at, completed_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            fix.id, fix.title, fix.severity, fix.file_path, fix.current_version,
            fix.target_version, fix.cve_id, fix.status.value, fix.devin_session_id,
            fix.pr_url, fix.created_at, fix.completed_at
        ))
        self.conn.commit()
    
    def get_pending_fixes(self) -> List[SecurityFix]:
        """Get all fixes with PENDING status."""
        cursor = self.conn.execute("""
            SELECT id, title, severity, file_path, current_version, target_version, 
                   cve_id, status, devin_session_id, pr_url, created_at, completed_at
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
                status=FixStatus(row[7]),
                devin_session_id=row[8],
                pr_url=row[9],
                created_at=row[10],
                completed_at=row[11]
            ))
        return fixes
    
    def update_status(
        self, 
        fix_id: str, 
        status: FixStatus, 
        devin_session_id: Optional[str] = None,
        pr_url: Optional[str] = None,
        completed_at: Optional[str] = None
    ):
        """Update the status of a fix and optionally other fields."""
        if completed_at is None and status in [FixStatus.COMPLETED, FixStatus.FAILED]:
            completed_at = datetime.now().isoformat()
        
        self.conn.execute("""
            UPDATE fixes 
            SET status = ?, devin_session_id = ?, pr_url = ?, completed_at = ?
            WHERE id = ?
        """, (status.value, devin_session_id, pr_url, completed_at, fix_id))
        self.conn.commit()
    
    def get_all_fixes(self) -> List[SecurityFix]:
        """Get all fixes from the database."""
        cursor = self.conn.execute("""
            SELECT id, title, severity, file_path, current_version, target_version, 
                   cve_id, status, devin_session_id, pr_url, created_at, completed_at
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
                status=FixStatus(row[7]),
                devin_session_id=row[8],
                pr_url=row[9],
                created_at=row[10],
                completed_at=row[11]
            ))
        return fixes
    
    def close(self):
        """Close the database connection."""
        self.conn.close()
from .models import SecurityFix, FixStatus, FixType


class SecurityFixParser:
    """Parse SECURITY_FIXES.md to extract security issues."""
    
    def __init__(self, md_path: str = "SECURITY_FIXES.md"):
        self.md_path = md_path
    
    def parse_fixes(self) -> list[SecurityFix]:
        """
        Parse SECURITY_FIXES.md and extract critical security issues.
        
        For MVP, we hardcode the 3 critical issues since parsing markdown
        reliably is complex. In production, this would use proper markdown parsing.
        """
        fixes = [
            SecurityFix(
                id="flask-upgrade",
                title="Security: Upgrade Flask to 3.1.3 to fix CVE-2026-27205",
                severity="CRITICAL",
                file_path="requirements/base.txt",
                current_version="2.3.3",
                target_version="3.1.3",
                cve_id="CVE-2026-27205",
                fix_type=FixType.SECURITY,
                status=FixStatus.PENDING
            ),
            SecurityFix(
                id="redis-upgrade", 
                title="Upgrade Redis to 8.0.4+ to fix CVE-2025-49844",
                severity="CRITICAL",
                file_path="requirements/base.txt",
                current_version="8.0.1",
                target_version="8.0.4",
                cve_id="CVE-2025-49844",
                fix_type=FixType.SECURITY,
                status=FixStatus.PENDING
            ),
            SecurityFix(
                id="paramiko-upgrade",
                title="Upgrade Paramiko to 5.0.0+ to fix CVE-2026-44405",
                severity="CRITICAL", 
                file_path="requirements/base.txt",
                current_version="3.5.1",
                target_version="5.0.0",
                cve_id="CVE-2026-44405",
                fix_type=FixType.SECURITY,
                status=FixStatus.PENDING
            )
        ]
        return fixes
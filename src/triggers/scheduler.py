from apscheduler.schedulers.blocking import BlockingScheduler
from datetime import datetime
from typing import Optional
from ..core.store import FixStore
from ..core.models import FixStatus, FixType
from ..devin.client import DevinClient
from ..github.client import GitHubClient
from ..osv.client import OSVClient


class FixScheduler:
    """Scheduler for processing security fixes on a regular interval."""
    
    def __init__(
        self, 
        store: FixStore, 
        devin_client: DevinClient, 
        github_client: Optional[GitHubClient] = None,
        osv_client: Optional[OSVClient] = None,
        repo_url: str = ""
    ):
        self.store = store
        self.devin_client = devin_client
        self.github_client = github_client
        self.osv_client = osv_client
        self.repo_url = repo_url
        self.scheduler = BlockingScheduler()
    
    def check_osv_safety(self, fix):
        """Check if target version is safe using OSV.dev API."""
        if not self.osv_client or fix.fix_type != FixType.SECURITY:
            return True, None
        
        print(f"  Checking OSV.dev for vulnerabilities in target version...")
        
        # Extract package name from file path (simplified)
        # In production, this would parse the actual dependency file
        package_name = fix.id.split("-")[0]  # e.g., "flask-upgrade" -> "flask"
        
        # Check if target version has vulnerabilities
        vulns = self.osv_client.check_package_version(
            package_name, 
            fix.target_version
        )
        
        if vulns:
            print(f"  ⚠ Target version {fix.target_version} has {len(vulns)} known vulnerabilities")
            
            # Try to find a safe version
            safe_version = self.osv_client.find_safe_version(
                package_name,
                fix.current_version,
                fix.target_version
            )
            
            if safe_version:
                print(f"  ✓ Found safe version: {safe_version}")
                return True, safe_version
            else:
                print(f"  ✗ No safe version found >= {fix.target_version}")
                return False, None
        else:
            print(f"  ✓ Target version {fix.target_version} has no known vulnerabilities")
            return True, fix.target_version
    
    def check_existing_prs(self, fix):
        """Check if there are existing PRs related to this fix."""
        if not self.github_client:
            return None
        
        search_terms = [fix.cve_id, fix.id, fix.current_version, fix.target_version]
        related_prs = self.github_client.find_related_prs(search_terms)
        
        if related_prs:
            print(f"  Found {len(related_prs)} related PR(s):")
            for pr in related_prs:
                print(f"    - PR #{pr['number']}: {pr['title']}")
                print(f"      URL: {pr['html_url']}")
                ci_passing = self.github_client.is_pr_ci_passing(pr['number'])
                print(f"      CI Status: {'✓ Passing' if ci_passing else '✗ Failing/Unknown'}")
            return related_prs
        
        return None
    
    def process_pending_fixes(self):
        """Process all pending security fixes."""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        print(f"\n[{timestamp}] Processing pending fixes...")
        print("=" * 60)
        
        pending_fixes = self.store.get_pending_fixes()
        
        if not pending_fixes:
            print("No pending fixes found.")
            return
        
        print(f"Found {len(pending_fixes)} pending fix(es)")
        print()
        
        for i, fix in enumerate(pending_fixes, 1):
            print(f"[{i}/{len(pending_fixes)}] Processing fix: {fix.id}")
            print(f"  Title: {fix.title}")
            print(f"  CVE: {fix.cve_id}")
            print(f"  Severity: {fix.severity}")
            print(f"  Type: {fix.fix_type.value}")
            
            # Check OSV safety for security fixes
            is_safe, safe_version = self.check_osv_safety(fix)
            
            if not is_safe:
                print(f"  Skipping fix - no safe version available")
                self.store.update_status(
                    fix.id, 
                    FixStatus.SKIPPED,
                    skipped_reason="No safe version found via OSV.dev",
                    osv_checked=True,
                    completed_at=datetime.now().isoformat()
                )
                print()
                continue
            
            # Update safe version if different from target
            if safe_version and safe_version != fix.target_version:
                print(f"  Updating target version: {fix.target_version} → {safe_version}")
                fix.target_version = safe_version
            
            # Check for existing PRs
            existing_prs = self.check_existing_prs(fix)
            
            if existing_prs:
                print(f"  Skipping fix - existing PR(s) found")
                self.store.update_status(
                    fix.id, 
                    FixStatus.SKIPPED,
                    skipped_reason="Existing PR found in repository",
                    osv_checked=fix.osv_checked,
                    completed_at=datetime.now().isoformat()
                )
                print()
                continue
            
            # Update status to running
            self.store.update_status(fix.id, FixStatus.RUNNING, osv_checked=fix.osv_checked)
            
            try:
                # Execute via Devin
                print(f"  Starting Devin session...")
                result = self.devin_client.execute_fix(fix, self.repo_url)
                
                # Update with results
                self.store.update_status(
                    fix.id,
                    FixStatus.COMPLETED,
                    devin_session_id=result["session_id"],
                    pr_url=result.get("pr_url"),
                    osv_checked=fix.osv_checked,
                    safe_version=fix.safe_version,
                    completed_at=datetime.now().isoformat()
                )
                
                print(f"  ✓ Fix completed successfully")
                print(f"    Outcome: {result['outcome']}")
                print(f"    Confidence: {result['confidence']}")
                if result.get("pr_url"):
                    print(f"    PR: {result['pr_url']}")
                print(f"    Summary: {result.get('summary', 'N/A')}")
                
            except Exception as e:
                print(f"  ✗ Fix failed: {e}")
                self.store.update_status(
                    fix.id, 
                    FixStatus.FAILED,
                    osv_checked=fix.osv_checked,
                    completed_at=datetime.now().isoformat()
                )
            
            print()
        
        print("=" * 60)
        print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] Processing complete\n")
    
    def print_status(self):
        """Print current status of all fixes with observability metrics."""
        print(f"\n[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] Current Status:")
        print("=" * 60)
        
        # Print metrics first
        metrics = self.store.get_metrics()
        print("📊 Observability Metrics:")
        print(f"  Total Fixes: {metrics['total_fixes']}")
        print(f"  Completion Rate: {metrics['completion_rate']:.1%}")
        print(f"  Avg Closure Time: {metrics['avg_closure_time_minutes']:.1f} minutes")
        print(f"  OSV Checked: {metrics['osv_checked_count']}/{metrics['total_fixes']}")
        print(f"  OSV Safe Versions: {metrics['osv_safe_count']}")
        print()
        
        print("📈 Status Breakdown:")
        for status, count in metrics['status_counts'].items():
            if count > 0:
                emoji = {
                    "pending": "⏳",
                    "running": "🔄", 
                    "completed": "✅",
                    "failed": "❌",
                    "skipped": "⏭️"
                }.get(status, "❓")
                print(f"  {emoji} {status.title()}: {count}")
        print()
        
        print("🏷️ Type Breakdown:")
        for fix_type, count in metrics['type_counts'].items():
            if count > 0:
                print(f"  {fix_type.title()}: {count}")
        print()
        
        print("🎯 Severity Breakdown:")
        for severity, count in metrics['severity_counts'].items():
            print(f"  {severity}: {count}")
        print()
        
        print("📋 Individual Fix Status:")
        all_fixes = self.store.get_all_fixes()
        
        if not all_fixes:
            print("No fixes in database.")
            return
        
        for fix in all_fixes:
            status_emoji = {
                FixStatus.PENDING: "⏳",
                FixStatus.RUNNING: "🔄",
                FixStatus.COMPLETED: "✅",
                FixStatus.FAILED: "❌",
                FixStatus.SKIPPED: "⏭️"
            }.get(fix.status, "❓")
            
            type_emoji = {
                FixType.SECURITY: "🔒",
                FixType.TECH_DEBT: "🧹",
                FixType.BUG: "🐛",
                FixType.ENHANCEMENT: "✨"
            }.get(fix.fix_type, "📋")
            
            print(f"{status_emoji} {type_emoji} {fix.id} [{fix.status.value}]")
            print(f"   {fix.title}")
            print(f"   Type: {fix.fix_type.value} | Severity: {fix.severity}")
            if fix.pr_url:
                print(f"   PR: {fix.pr_url}")
            if fix.skipped_reason:
                print(f"   Skipped: {fix.skipped_reason}")
            if fix.osv_checked:
                print(f"   OSV Checked: ✓ | Safe Version: {fix.safe_version or 'N/A'}")
            if fix.devin_session_id:
                print(f"   Session: {fix.devin_session_id}")
            print()
        
        print("=" * 60)
    
    def start(self, interval_minutes: int = 60, run_immediately: bool = True):
        """
        Start the scheduler.
        
        Args:
            interval_minutes: How often to process fixes (default: 60 minutes)
            run_immediately: Whether to run once on startup (default: True)
        """
        # Add scheduled job
        self.scheduler.add_job(
            self.process_pending_fixes,
            'interval',
            minutes=interval_minutes,
            id='process_fixes',
            name='Process Security Fixes'
        )
        
        # Print initial status
        self.print_status()
        
        # Run immediately on startup
        if run_immediately:
            print("Running initial scan...")
            self.process_pending_fixes()
        
        print(f"\nScheduler started (interval: {interval_minutes} minutes)")
        print("Press Ctrl+C to stop\n")
        
        try:
            self.scheduler.start()
        except (KeyboardInterrupt, SystemExit):
            print("\nScheduler stopped.")
    
    def stop(self):
        """Stop the scheduler."""
        self.scheduler.shutdown()
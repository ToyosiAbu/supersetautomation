from apscheduler.schedulers.blocking import BlockingScheduler
from datetime import datetime
from typing import Optional
from ..core.store import FixStore
from ..core.models import FixStatus
from ..devin.client import DevinClient
from ..github.client import GitHubClient


class FixScheduler:
    """Scheduler for processing security fixes on a regular interval."""
    
    def __init__(
        self, 
        store: FixStore, 
        devin_client: DevinClient, 
        github_client: Optional[GitHubClient] = None,
        repo_url: str = ""
    ):
        self.store = store
        self.devin_client = devin_client
        self.github_client = github_client
        self.repo_url = repo_url
        self.scheduler = BlockingScheduler()
    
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
            
            # Check for existing PRs
            existing_prs = self.check_existing_prs(fix)
            
            if existing_prs:
                print(f"  Skipping fix - existing PR(s) found")
                self.store.update_status(fix.id, FixStatus.COMPLETED, completed_at=datetime.now().isoformat())
                print()
                continue
            
            # Update status to running
            self.store.update_status(fix.id, FixStatus.RUNNING)
            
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
                self.store.update_status(fix.id, FixStatus.FAILED)
            
            print()
        
        print("=" * 60)
        print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] Processing complete\n")
    
    def print_status(self):
        """Print current status of all fixes."""
        print(f"\n[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] Current Status:")
        print("=" * 60)
        
        all_fixes = self.store.get_all_fixes()
        
        if not all_fixes:
            print("No fixes in database.")
            return
        
        for fix in all_fixes:
            status_emoji = {
                FixStatus.PENDING: "⏳",
                FixStatus.RUNNING: "🔄",
                FixStatus.COMPLETED: "✅",
                FixStatus.FAILED: "❌"
            }.get(fix.status, "❓")
            
            print(f"{status_emoji} {fix.id} [{fix.status.value}]")
            print(f"   {fix.title}")
            if fix.pr_url:
                print(f"   PR: {fix.pr_url}")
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
#!/usr/bin/env python3
"""
Autonomous Remediation Control Plane

This script orchestrates security fixes using:
- Scheduled triggers (APScheduler)
- Devin API for automated fixes
- GitHub API for PR management
- SQLite for state persistence
"""

import yaml
import sys
import os

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from src.core.parser import SecurityFixParser
from src.core.store import FixStore
from src.core.models import FixStatus
from src.devin.client import DevinClient
from src.github.client import GitHubClient
from src.osv.client import OSVClient
from src.scheduler import FixScheduler
from src.reporting.generator import generate_executive_report, print_executive_report, generate_demo_historical_data


def load_config(config_path: str = "config.yaml") -> dict:
    """Load configuration from YAML file."""
    # Try config.yaml first, then config.example.yaml as template
    config_file = config_path
    if not os.path.exists(config_file):
        if os.path.exists("config.example.yaml"):
            print(f"Error: Config file '{config_file}' not found.")
            print("Please copy config.example.yaml to config.yaml and add your credentials:")
            print("  cp config.example.yaml config.yaml")
            print("Then edit config.yaml with your actual API keys.")
            sys.exit(1)
        else:
            print(f"Error: Config file '{config_file}' not found.")
            print("Please create a config.yaml file with your API credentials.")
            sys.exit(1)

    try:
        with open(config_file) as f:
            return yaml.safe_load(f)
    except yaml.YAMLError as e:
        print(f"Error parsing config file: {e}")
        sys.exit(1)


def validate_config(config: dict):
    """Validate required configuration fields."""
    required_fields = [
        "devin_api_key",
        "devin_org_id",
        "target_repo"
    ]
    
    missing = [field for field in required_fields if not config.get(field)]
    if missing:
        print(f"Error: Missing required config fields: {', '.join(missing)}")
        sys.exit(1)
    
    # Check for placeholder values
    if config["devin_api_key"] == "cog_YOUR_API_KEY_HERE":
        print("Error: Please set your actual Devin API key in config.yaml")
        sys.exit(1)
    
    if config["devin_org_id"] == "YOUR_ORG_ID":
        print("Error: Please set your actual Devin org ID in config.yaml")
        sys.exit(1)


def initialize_database(store: FixStore, parser: SecurityFixParser):
    """Initialize the database with security fixes from SECURITY_FIXES.md."""
    print("Initializing database with security fixes...")
    
    fixes = parser.parse_fixes()
    
    for fix in fixes:
        store.add_fix(fix)
        print(f"  ✓ Added: {fix.id}")
    
    print(f"Database initialized with {len(fixes)} security fixes\n")


def main():
    """Main entry point for the control plane."""
    import argparse
    
    parser = argparse.ArgumentParser(description="Autonomous Remediation Control Plane")
    parser.add_argument("--reset", action="store_true", help="Reset database and start fresh")
    parser.add_argument("--once", action="store_true", help="Run once and exit (no continuous scheduling)")
    parser.add_argument("--dry-run", action="store_true", help="Simulate without calling Devin API")
    parser.add_argument("--interval", type=int, help="Override schedule interval in seconds (for demo)")
    parser.add_argument("--runs", type=int, default=1, help="Number of scheduled runs to execute (for demo)")
    parser.add_argument("--demo-data", action="store_true", help="Load demo historical data for executive report")
    args = parser.parse_args()
    
    print("=" * 60)
    print("Autonomous Remediation Control Plane")
    print("=" * 60)
    print()
    
    # Load configuration
    config = load_config()
    validate_config(config)
    
    # Handle reset
    db_path = config.get("db_path", "fixes.db")
    if args.reset:
        import os
        if os.path.exists(db_path):
            os.remove(db_path)
            print("Database reset complete")
        print()
    
    # Initialize components
    print("Initializing components...")
    
    parser_obj = SecurityFixParser()
    store = FixStore(db_path=db_path)
    
    devin_client = DevinClient(
        api_key=config["devin_api_key"],
        org_id=config["devin_org_id"]
    )
    
    # Initialize GitHub client if credentials provided
    github_client = None
    if config.get("github_token") and config.get("github_token") != "YOUR_GITHUB_TOKEN_HERE":
        github_client = GitHubClient(
            token=config["github_token"],
            repo_owner=config["github_repo_owner"],
            repo_name=config["github_repo_name"]
        )
        print("  ✓ GitHub client initialized")
    else:
        print("  ⚠ GitHub client not configured (optional)")
    
    # Initialize OSV client
    osv_client = OSVClient()
    print("  ✓ OSV client initialized")
    
    print("  ✓ Devin client initialized")
    print("  ✓ Database store initialized")
    print("  ✓ Security fix parser initialized")
    
    if args.dry_run:
        print("  🎭 DRY RUN MODE - No Devin API calls")
    
    print()
    
    # Initialize database with fixes
    initialize_database(store, parser_obj)
    
    # Load demo historical data if requested
    if args.demo_data:
        print("Loading demo historical data for executive report...")
        demo_fixes = generate_demo_historical_data()
        for fix in demo_fixes:
            store.add_fix(fix)
        print(f"  ✓ Added {len(demo_fixes)} historical fixes for demo\n")
    
    # Start the scheduler
    scheduler = FixScheduler(
        store=store,
        devin_client=devin_client,
        github_client=github_client,
        osv_client=osv_client,
        repo_url=config["target_repo"],
        dry_run=args.dry_run
    )
    
    # Display executive report if demo data loaded
    if args.demo_data:
        all_fixes = store.get_all_fixes()
        report = generate_executive_report(all_fixes, days=7)
        print_executive_report(report)
        print()
    
    # Get schedule interval from config
    interval_minutes = config.get("schedule_interval_minutes", 60)
    
    # Override interval for demo if specified
    interval_seconds = args.interval if args.interval else interval_minutes * 60
    
    # Start the scheduler
    try:
        if args.once:
            print("Running single execution mode...")
            scheduler.print_status()
            scheduler.process_pending_fixes()
            scheduler.print_status()
            print("\nSingle execution complete")
        elif args.runs > 1:
            # Demo mode: run specific number of times with custom interval
            print(f"Demo scheduled mode: {args.runs} runs every {interval_seconds} seconds")
            scheduler.print_status()
            
            for run_num in range(1, args.runs + 1):
                print(f"\n=== Scheduled Run #{run_num}/{args.runs} ===")
                scheduler.process_pending_fixes()
                scheduler.print_status()
                
                if run_num < args.runs:
                    print(f"Waiting {interval_seconds} seconds for next run...")
                    import time
                    time.sleep(interval_seconds)
            
            print(f"\nCompleted {args.runs} scheduled runs")
        else:
            scheduler.start(
                interval_minutes=interval_minutes,
                run_immediately=True
            )
    except KeyboardInterrupt:
        print("\nShutting down gracefully...")
        scheduler.stop()
        store.close()
        print("Done.")


if __name__ == "__main__":
    main()
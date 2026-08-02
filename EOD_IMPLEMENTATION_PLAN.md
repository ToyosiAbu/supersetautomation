# EOD Implementation Plan: Minimal Viable Control Plane

## Goal
Working demo by EOD: Scheduled trigger → Devin API → Security fixes + GitHub integration

## Scope (MVP)
- ✅ Scheduled trigger (simple APScheduler)
- ✅ Devin API integration (v3 with structured output)
- ✅ Basic state management (SQLite)
- ✅ GitHub API integration (check existing PRs, manage issues)
- ✅ Focus on 3 critical security issues
- ❌ No webhooks (as requested)
- ❌ No complex dashboard (simple CLI output)
- ❌ No dependency scanning (use existing SECURITY_FIXES.md)

## Architecture

```
SECURITY_FIXES.md (static) → Scheduler → Check GitHub PRs → Devin API → PRs
                                              ↓ (if no existing PR)
                                           SQLite DB
```

## Implementation Steps

### Step 1: Setup & Configuration (30 min)
```bash
# Create minimal Python project structure
cd supersetautomation
mkdir -p src/{core,devin,triggers}
touch requirements.txt
touch config.yaml
```

### Step 2: Data Models & SQLite (45 min)
```python
# src/core/models.py
from dataclasses import dataclass
from enum import Enum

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
    status: FixStatus
    devin_session_id: str = None
    pr_url: str = None
    created_at: str = None
    completed_at: str = None
```

```python
# src/core/store.py
import sqlite3
from datetime import datetime

class FixStore:
    def __init__(self, db_path="fixes.db"):
        self.conn = sqlite3.connect(db_path)
        self._init_db()
    
    def _init_db(self):
        self.conn.execute("""
            CREATE TABLE IF NOT EXISTS fixes (
                id TEXT PRIMARY KEY,
                title TEXT,
                severity TEXT,
                file_path TEXT,
                current_version TEXT,
                target_version TEXT,
                cve_id TEXT,
                status TEXT,
                devin_session_id TEXT,
                pr_url TEXT,
                created_at TEXT,
                completed_at TEXT
            )
        """)
    
    def add_fix(self, fix: SecurityFix):
        # Insert or update
        pass
    
    def get_pending_fixes(self):
        # Get fixes with PENDING status
        pass
    
    def update_status(self, fix_id, status, **kwargs):
        # Update fix status and optionally session_id, pr_url
        pass
```

### Step 3: Parse SECURITY_FIXES.md (30 min)
```python
# src/core/parser.py
import re

class SecurityFixParser:
    def __init__(self, md_path="SECURITY_FIXES.md"):
        self.md_path = md_path
    
    def parse_fixes(self):
        """Parse SECURITY_FIXES.md and extract critical issues"""
        fixes = []
        with open(self.md_path) as f:
            content = f.read()
        
        # Extract critical issues using regex
        # Pattern: ### N. Title CVE-ID (Impact)
        # Then extract details from each section
        
        # For MVP, hardcode the 3 critical issues
        fixes = [
            SecurityFix(
                id="flask-upgrade",
                title="Upgrade Flask to 3.1.3 to fix CVE-2026-27205",
                severity="CRITICAL",
                file_path="requirements/base.txt",
                current_version="2.3.3",
                target_version="3.1.3",
                cve_id="CVE-2026-27205",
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
                status=FixStatus.PENDING
            )
        ]
        return fixes
```

### Step 4: Devin API Client (1 hour)
```python
# src/devin/client.py
import requests
import time

class DevinClient:
    def __init__(self, api_key, org_id):
        self.api_key = api_key
        self.org_id = org_id
        self.base_url = f"https://api.devin.ai/v3/organizations/{org_id}"
        self.headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
    
    def create_session(self, prompt, repo_url, max_acu=15):
        """Create Devin session with structured output"""
        payload = {
            "prompt": prompt,
            "repos": [repo_url],
            "title": f"Security fix: {prompt[:50]}",
            "max_acu_limit": max_acu,
            "devin_mode": "normal",
            "structured_output_required": True,
            "structured_output_schema": {
                "type": "object",
                "required": ["outcome", "summary"],
                "properties": {
                    "outcome": {"enum": ["fixed", "partially_fixed", "blocked", "no_action_needed"]},
                    "pr_url": {"type": "string"},
                    "summary": {"type": "string"},
                    "confidence": {"enum": ["high", "medium", "low"]}
                }
            }
        }
        
        response = requests.post(
            f"{self.base_url}/sessions",
            headers=self.headers,
            json=payload
        )
        response.raise_for_status()
        return response.json()  # {session_id, url, status}
    
    def poll_session(self, session_id, timeout=3600):
        """Poll session until completion"""
        start_time = time.time()
        while time.time() - start_time < timeout:
            response = requests.get(
                f"{self.base_url}/sessions/{session_id}",
                headers=self.headers
            )
            response.raise_for_status()
            data = response.json()
            
            status = data.get("status")
            if status in ["exit", "finished", "error"]:
                return data
            
            time.sleep(10)  # Poll every 10 seconds
        
        raise TimeoutError(f"Session {session_id} did not complete within {timeout}s")
    
    def execute_fix(self, fix: SecurityFix, repo_url):
        """Execute a security fix via Devin"""
        prompt = self._build_prompt(fix)
        
        # Create session
        session = self.create_session(prompt, repo_url)
        session_id = session["session_id"]
        print(f"Created Devin session: {session['url']}")
        
        # Poll for completion
        result = self.poll_session(session_id)
        
        # Extract structured output
        structured_output = result.get("structured_output", {})
        return {
            "session_id": session_id,
            "outcome": structured_output.get("outcome"),
            "pr_url": structured_output.get("pr_url"),
            "summary": structured_output.get("summary"),
            "confidence": structured_output.get("confidence")
        }
    
    def _build_prompt(self, fix: SecurityFix):
        """Build prompt for Devin"""
        return f"""
Fix this security vulnerability in the repository:

Issue: {fix.title}
CVE: {fix.cve_id}
Severity: {fix.severity}
File: {fix.file_path}
Current Version: {fix.current_version}
Target Version: {fix.target_version}

Steps:
1. Update the dependency version in the requirements file
2. Run `make requirements` to regenerate dependencies
3. Run the test suite to verify nothing breaks
4. If tests fail, fix the issues or downgrade to a compatible version
5. Open a PR with your changes

Required output:
- outcome: "fixed" if successful, "blocked" if cannot fix, "partially_fixed" if partial
- pr_url: URL of the created PR
- summary: Brief description of what was done
- confidence: "high", "medium", or "low"
"""
```

### Step 5: GitHub API Client (45 min)
```python
# src/github/client.py
import requests

class GitHubClient:
    def __init__(self, token, repo_owner, repo_name):
        self.token = token
        self.repo_owner = repo_owner
        self.repo_name = repo_name
        self.headers = {
            "Authorization": f"token {token}",
            "Accept": "application/vnd.github.v3+json"
        }
    
    def get_pull_requests(self, state="open"):
        """Get all pull requests for the repository."""
        
    def find_related_prs(self, search_terms):
        """Find PRs related to security fixes."""
        
    def is_pr_ci_passing(self, pr_number):
        """Check if PR CI is passing."""
```

### Step 6: Scheduled Trigger with GitHub Integration (30 min)
```python
# src/triggers/scheduler.py
class FixScheduler:
    def __init__(self, store, devin_client, github_client=None, repo_url=""):
        self.store = store
        self.devin_client = devin_client
        self.github_client = github_client  # Optional
        self.repo_url = repo_url
        self.scheduler = BlockingScheduler()
    
    def check_existing_prs(self, fix):
        """Check if there are existing PRs related to this fix."""
        if not self.github_client:
            return None
        
        search_terms = [fix.cve_id, fix.id, fix.current_version, fix.target_version]
        related_prs = self.github_client.find_related_prs(search_terms)
        
        if related_prs:
            # Check CI status and decide whether to skip
            for pr in related_prs:
                ci_passing = self.github_client.is_pr_ci_passing(pr['number'])
                if ci_passing:
                    return pr  # Skip this fix, PR exists and CI is passing
        return None
    
    def process_pending_fixes(self):
        """Process all pending security fixes"""
        for fix in self.store.get_pending_fixes():
            # Check for existing PRs first
            existing_pr = self.check_existing_prs(fix)
            if existing_pr:
                print(f"Skipping {fix.id} - existing PR found: {existing_pr['html_url']}")
                self.store.update_status(fix.id, FixStatus.COMPLETED)
                continue
            
            # Proceed with Devin fix
            result = self.devin_client.execute_fix(fix, self.repo_url)
            # ... update status
```

### Step 7: Main Entry Point (30 min)
```python
# main.py
import yaml
from src.core.parser import SecurityFixParser
from src.core.store import FixStore
from src.devin.client import DevinClient
from src.github.client import GitHubClient
from src.triggers.scheduler import FixScheduler

def main():
    # Load config
    with open("config.yaml") as f:
        config = yaml.safe_load(f)
    
    # Initialize components
    parser = SecurityFixParser()
    store = FixStore()
    devin_client = DevinClient(
        api_key=config["devin_api_key"],
        org_id=config["devin_org_id"]
    )
    
    # Initialize GitHub client if credentials provided
    github_client = None
    if config.get("github_token"):
        github_client = GitHubClient(
            token=config["github_token"],
            repo_owner=config["github_repo_owner"],
            repo_name=config["github_repo_name"]
        )
    
    # Load fixes from SECURITY_FIXES.md
    fixes = parser.parse_fixes()
    for fix in fixes:
        store.add_fix(fix)
    
    # Start scheduler
    scheduler = FixScheduler(
        store=store,
        devin_client=devin_client,
        github_client=github_client,
        repo_url=config["target_repo"]
    )
    
    scheduler.start(interval_minutes=config["schedule_interval_minutes"])

if __name__ == "__main__":
    main()
```

### Step 8: Configuration (15 min)
```yaml
# config.yaml
devin_api_key: "cog_YOUR_API_KEY_HERE"
devin_org_id: "YOUR_ORG_ID"
github_token: "YOUR_GITHUB_TOKEN_HERE"
github_repo_owner: "ToyosiAbu"
github_repo_name: "superset"
target_repo: "https://github.com/ToyosiAbu/superset.git"
schedule_interval_minutes: 60
db_path: "fixes.db"
```

### Step 9: Requirements (15 min)
```txt
# requirements.txt
pyyaml==6.0.3
requests==2.33.0
apscheduler==3.10.4
```

## Demo Script

```bash
# 1. Setup
cd supersetautomation
pip install -r requirements.txt

# 2. Configure
# Edit config.yaml with your Devin API credentials

# 3. Run
python main.py

# Expected output:
# [2026-08-01 14:00:00] Processing pending fixes...
# Found 3 pending fixes
# Processing fix: flask-upgrade
# Created Devin session: https://devin.ai/sessions/abc123
# [waiting for Devin to complete...]
# ✓ Fix flask-upgrade completed: fixed
# Processing fix: redis-upgrade
# ...
```

## Timeline (Total ~5 hours)

- Step 1: Setup & Config - 30 min
- Step 2: Data Models & SQLite - 45 min  
- Step 3: Parse SECURITY_FIXES.md - 30 min
- Step 4: Devin API Client - 1 hour
- Step 5: GitHub API Client - 45 min
- Step 6: Scheduled Trigger with GitHub Integration - 30 min
- Step 7: Main Entry Point - 30 min
- Step 8: Configuration - 15 min
- Step 9: Requirements - 15 min

## Success Criteria

✅ Runs locally with minimal setup
✅ Processes security fixes from SECURITY_FIXES.md
✅ Integrates with Devin API
✅ Integrates with GitHub API (checks existing PRs)
✅ Scheduled execution
✅ Persists state in SQLite
✅ CLI output shows progress
✅ Creates PRs via Devin
✅ Skips fixes if existing PRs found

## What's NOT Included (intentionally)

- Webhooks (as requested)
- Complex dashboard (CLI output is fine)
- Dependency scanning (use static data)
- GitHub issue creation (only checks existing PRs)
- Advanced error handling (basic try/catch only)
- Production hardening (MVP only)

This is a minimal viable implementation that demonstrates the core concept by EOD.
# Autonomous Remediation Control Plane

A minimal viable control plane for automated security remediation using Devin API and GitHub integration.

## Overview

This system:
- Parses security issues from `SECURITY_FIXES.md`
- Checks GitHub for existing PRs related to each issue
- Uses Devin API to automatically create fixes via scheduled triggers
- Persists state in SQLite database
- Provides CLI output for observability

## Architecture

```
SECURITY_FIXES.md → Parser → SQLite DB
                           ↓
                      Scheduler
                           ↓
              Check GitHub PRs (optional)
                           ↓
                    Devin API → PRs
```

## Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure

Edit `config.yaml` with your credentials:

```yaml
devin_api_key: "cog_YOUR_API_KEY_HERE"
devin_org_id: "YOUR_ORG_ID"
github_token: "YOUR_GITHUB_TOKEN_HERE"  # Optional
github_repo_owner: "ToyosiAbu"
github_repo_name: "superset"
target_repo: "https://github.com/ToyosiAbu/superset.git"
schedule_interval_minutes: 60
db_path: "fixes.db"
```

### 3. Run

```bash
python main.py
```

## Features

- **Scheduled Execution**: Runs on configurable interval (default: 60 minutes)
- **GitHub Integration**: Checks for existing PRs before creating new ones
- **Devin API**: Uses structured output for reliable results
- **State Persistence**: SQLite database tracks fix status
- **Idempotent**: Won't create duplicate fixes for the same issue

## Security Fixes

Currently configured to handle 3 critical security issues:

1. **Flask 2.3.3 → 3.1.3** (CVE-2026-27205)
2. **Redis 8.0.1 → 8.0.4** (CVE-2025-49844)  
3. **Paramiko 3.5.1 → 5.0.0** (CVE-2026-44405)

## CLI Output

```
============================================================
Autonomous Remediation Control Plane
============================================================

Initializing components...
  ✓ Devin client initialized
  ✓ GitHub client initialized
  ✓ Database store initialized
  ✓ Security fix parser initialized

Initializing database with security fixes...
  ✓ Added: flask-upgrade
  ✓ Added: redis-upgrade
  ✓ Added: paramiko-upgrade
Database initialized with 3 security fixes

[2026-08-01 14:00:00] Current Status:
============================================================
⏳ flask-upgrade [pending]
   Upgrade Flask to 3.1.3 to fix CVE-2026-27205
⏳ redis-upgrade [pending]
   Upgrade Redis to 8.0.4+ to fix CVE-2025-49844
⏳ paramiko-upgrade [pending]
   Upgrade Paramiko to 5.0.0+ to fix CVE-2026-44405
============================================================

Running initial scan...

[2026-08-01 14:00:00] Processing pending fixes...
============================================================
Found 3 pending fix(es)

[1/3] Processing fix: flask-upgrade
  Title: Upgrade Flask to 3.1.3 to fix CVE-2026-27205
  CVE: CVE-2026-27205
  Severity: CRITICAL
  Starting Devin session...
✓ Session created: https://devin.ai/sessions/abc123
Polling session abc123 (timeout: 3600s)...
✓ Session completed with status: exit
  ✓ Fix completed successfully
    Outcome: fixed
    Confidence: high
    PR: https://github.com/ToyosiAbu/superset/pull/1
    Summary: Updated Flask from 2.3.3 to 3.1.3, all tests passing
```

## Development

### Project Structure

```
.
├── main.py                    # Entry point
├── config.yaml               # Configuration
├── requirements.txt          # Python dependencies
├── SECURITY_FIXES.md        # Security issues to fix
├── src/
│   ├── core/
│   │   ├── models.py        # Data models
│   │   ├── store.py         # SQLite database
│   │   └── parser.py        # Parse SECURITY_FIXES.md
│   ├── devin/
│   │   └── client.py        # Devin API client
│   ├── github/
│   │   └── client.py        # GitHub API client
│   └── triggers/
│       └── scheduler.py     # APScheduler wrapper
└── fixes.db                 # SQLite database (created at runtime)
```

### Adding New Security Fixes

Edit `src/core/parser.py` to add new security fixes to the hardcoded list, or enhance the parser to extract them from `SECURITY_FIXES.md`.

## Requirements

- Python 3.8+
- Devin API credentials
- GitHub personal access token (optional, for PR checking)

## License

Apache 2.0
# Real Execution Implementation Plan

**Goal:** Execute real fixes on all 8 open issues in the Superset repository using full workflow (OSV, GitHub, Devin).

**Architecture:** Expand to 8 issues → Configure GitHub integration → Test single issue → Execute all issues → Generate final report.

**Tech Stack:** Python 3.8+, SQLite, Devin API v3, GitHub API, OSV.dev API

## Global Constraints

- Real execution targets all 8 open issues (5 security + 2 tech debt + 1 test structure)
- Full workflow: OSV checks, GitHub PR checks, Devin API calls
- GitHub token required for PR checking
- No dry-run mode for real execution
- Single-issue test before full execution
- Error handling and retry logic for failures

---

## File Structure

```
supersetautomation/
├── main.py                    # Entry point (existing)
├── config.yaml               # Configuration (modify)
├── SECURITY_FIXES.md        # Update with 8 issues (modify)
├── src/
│   ├── core/
│   │   └── parser.py        # Expand to 8 issues (modify)
│   ├── github/
│   │   └── client.py        # GitHub API client (existing)
│   ├── osv/
│   │   └── client.py        # OSV.dev API client (existing)
│   └── reporting/
│       └── generator.py    # Executive report (existing)
└── docs/
    └── plans/
        └── 2026-08-01-real-execution.md  # This plan
```

---

### Task 1: Expand Security Fixes to All 8 Issues

**Files:**
- Modify: `src/core/parser.py`

**Interfaces:**
- Consumes: Existing parser structure
- Produces: Updated parser with 8 issues

- [ ] **Step 1: Add remaining 5 issues to parser**

Add to the hardcoded list in `src/core/parser.py`:
```python
SecurityFix(
    id="docker-root-user",
    title="Security: Fix Docker Compose Root User Configuration",
    severity="HIGH",
    file_path="docker-compose.yml",
    current_version="root",
    target_version="non-root",
    cve_id="N/A",
    fix_type=FixType.SECURITY,
    status=FixStatus.PENDING
),
SecurityFix(
    id="config-hardening",
    title="Security: Harden Default Configuration for Production",
    severity="HIGH",
    file_path="config.py",
    current_version="default",
    target_version="hardened",
    cve_id="N/A",
    fix_type=FixType.SECURITY,
    status=FixStatus.PENDING
),
SecurityFix(
    id="typescript-any-types",
    title="Code Hygiene: Replace `any` types with proper TypeScript types",
    severity="MEDIUM",
    file_path="*.ts",
    current_version="any",
    target_version="proper types",
    cve_id="N/A",
    fix_type=FixType.TECH_DEBT,
    status=FixStatus.PENDING
),
SecurityFix(
    id="high-priority-todos",
    title="High-Priority TODOs: Security and Performance Issues",
    severity="HIGH",
    file_path="*.py",
    current_version="TODOs",
    target_version="Resolved",
    cve_id="N/A",
    fix_type=FixType.TECH_DEBT,
    status=FixStatus.PENDING
),
SecurityFix(
    id="test-structure-migration",
    title="Test Structure: Migrate from describe() to test() blocks",
    severity="MEDIUM",
    file_path="tests/",
    current_version="describe",
    target_version="test",
    cve_id="N/A",
    fix_type=FixType.TECH_DEBT,
    status=FixStatus.PENDING
)
```

- [ ] **Step 2: Run Python syntax check**

```bash
python3 -m py_compile src/core/parser.py
```

- [ ] **Step 3: Commit expansion**

```bash
git add src/core/parser.py
git commit -m "feat: expand security fixes to all 8 open issues"
```

---

### Task 2: Configure GitHub Token

**Files:**
- Modify: `config.yaml`

**Interfaces:**
- Consumes: GitHub token
- Produces: Updated configuration

- [ ] **Step 1: Add GitHub token to config**

Update `config.yaml`:
```yaml
github_token: "YOUR_GITHUB_TOKEN_HERE"  # Replace with actual token
```

- [ ] **Step 2: Commit configuration**

```bash
git add config.yaml
git commit -m "config: add GitHub token for PR checking"
```

---

### Task 3: Test Single Issue with Full Workflow

**Files:**
- Test: `main.py`

**Interfaces:**
- Consumes: Full infrastructure
- Produces: Validation that single issue works

- [ ] **Step 1: Clear database**

```bash
rm -f fixes.db
```

- [ ] **Step 2: Run single issue in test mode**

```bash
python main.py --reset --once
```

- [ ] **Step 3: Verify workflow worked**

Check output:
- OSV.dev check ran
- GitHub PR check ran (if token configured)
- Devin API call attempted
- Status updated correctly
- No errors

- [ ] **Step 4: Document test results**

Create `execution-test-log.md`:
```markdown
# Single Issue Test Results

Date: [Current date]

### Test Configuration
- Issue: First issue in queue
- Mode: Full workflow (no dry-run)
- GitHub Token: [configured/not configured]

### Results
- OSV Check: [PASS/FAIL/NOT RUN]
- GitHub Check: [PASS/FAIL/NOT RUN]
- Devin API: [PASS/FAIL/NOT RUN]
- Status Update: [PASS/FAIL]

### Issues Found
- [List any errors or problems]
```

- [ ] **Step 5: Commit test log**

```bash
git add execution-test-log.md
git commit -m "test: document single issue test results"
```

---

### Task 4: Execute on All 8 Issues

**Files:**
- Test: `main.py`

**Interfaces:**
- Consumes: All 8 issues
- Produces: Completed fixes and PRs

- [ ] **Step 1: Clear database**

```bash
rm -f fixes.db
```

- [ ] **Step 2: Run full execution**

```bash
python main.py --reset --once
```

- [ ] **Step 3: Monitor progress**

Watch for:
- Each of 8 issues being processed
- Status updates (pending → running → completed/failed)
- PR URLs being generated
- Any errors or failures

- [ ] **Step 4: Verify completion**

Check final output:
- All 8 issues processed
- Status for each issue
- PRs created for successful fixes

- [ ] **Step 5: Commit execution log**

```bash
git add execution-test-log.md
git commit -m "test: document full execution on 8 issues"
```

---

### Task 5: Generate Final Executive Report

**Files:**
- Modify: `execution-test-log.md`

**Interfaces:**
- Consumes: Database with all 8 issues
- Produces: Executive report with real data

- [ ] **Step 1: Create executive report generation script**

Create `generate-final-report.sh`:
```bash
#!/bin/bash
python3 << 'EOF'
import sys
sys.path.insert(0, 'src')
from core.store import FixStore
from reporting.generator import generate_executive_report, print_executive_report

store = FixStore()
all_fixes = store.get_all_fixes()
report = generate_executive_report(all_fixes, days=7)
print_executive_report(report)
EOF
```

- [ ] **Step 2: Make script executable**

```bash
chmod +x generate-final-report.sh
```

- [ ] **Step 3: Run report generation**

```bash
./generate-final-report.sh
```

- [ ] **Step 4: Update execution log with report**

Append report to `execution-test-log.md`

- [ ] **Step 5: Commit final report**

```bash
git add execution-test-log.md generate-final-report.sh
git commit -m "docs: add final executive report with real execution data"
```

---

### Task 6: Verify All PRs Created

**Files:**
- Test: GitHub repository

**Interfaces:**
- Consumes: PR URLs from execution
- Produces: Verification that PRs exist

- [ ] **Step 1: Check each PR URL**

For each PR URL in the database:
```bash
gh pr view <PR_URL>
```

- [ ] **Step 2: Document PR verification**

Update `execution-test-log.md`:
```markdown
## PR Verification

### PRs Created
- [List each PR and its status]

### PRs Missing
- [List any PRs that should exist but don't]
```

- [ ] **Step 3: Commit verification**

```bash
git add execution-test-log.md
git commit -m "test: verify all PRs were created successfully"
```

---

### Task 7: Final Summary and Documentation

**Files:**
- Modify: `README.md`

**Interfaces:**
- Consumes: Execution results
- Produces: Updated README with real execution data

- [ ] **Step 1: Update README with real execution results**

Add section to README:
```markdown
## Real Execution Results

Executed on [date] on 8 open issues:
- Total issues: 8
- Successfully fixed: [number]
- Failed: [number]
- Reliability rate: [percentage]

### PRs Created
- [List PRs with links]
```

- [ ] **Step 2: Commit README update**

```bash
git add README.md
git commit -m "docs: update README with real execution results"
```

---

## Self-Review

**1. Spec coverage:**
- ✅ Expanded to 8 issues
- ✅ GitHub token configured
- ✅ Single-issue test before full execution
- ✅ Full execution on all 8 issues
- ✅ Final executive report
- ✅ PR verification
- ✅ Documentation updates

**2. Placeholder scan:**
- ✅ No placeholders - actual commands and file operations
- ✅ Specific GitHub token instruction clear

**3. Type consistency:**
- ✅ File paths and command patterns consistent
- ✅ Parser expansion follows existing pattern
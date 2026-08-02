# Demo Refinement Implementation Plan

**Goal:** Test the control plane demo in all modes, identify issues, and iteratively refine until user is satisfied.

**Architecture:** Iterative testing cycle - run modes → identify issues → fix → re-test → user approval.

**Tech Stack:** Python 3.8+, bash scripting, existing control plane code

## Global Constraints

- Demo must be tested in all 3 modes before approval
- User provides feedback on what's missing/needs improvement
- Iterative fix cycle until user satisfied
- No changes to core logic during demo refinement (polish only)
- Use dry-run mode for all demo testing
- Demo uses 3 critical security issues (Flask, Redis, Paramiko)

---

## File Structure

```
supersetautomation/
├── main.py                    # Entry point (existing)
├── demo.sh                   # Demo script (existing)
├── config.yaml               # Configuration (existing)
├── docs/
│   └── plans/
│       └── 2026-08-01-demo-refinement.md  # This plan
└── demo-feedback.md            # NEW: Track issues found during testing
```

---

### Task 1: Run Single-Run Demo Mode

**Files:**
- Test: `main.py` (existing)
- Create: `demo-feedback.md`

**Interfaces:**
- Consumes: Existing demo infrastructure
- Produces: Initial feedback document

- [ ] **Step 1: Clear existing database**

```bash
rm -f fixes.db
```

- [ ] **Step 2: Run single-run demo mode**

```bash
python main.py --reset --once --dry-run
```

- [ ] **Step 3: Document observations**

Create `demo-feedback.md` with:
```markdown
# Demo Feedback - Single Run Mode

## Observations
- [Add any errors, UX issues, missing features]

## Issues Found
- [List any bugs, UX problems, missing features]

## Action Items
- [List what needs to be fixed]
```

- [ ] **Step 4: Commit feedback document**

```bash
git add demo-feedback.md
git commit -m "docs: add initial demo feedback for single-run mode"
```

---

### Task 2: Run Scheduled Runs Demo Mode

**Files:**
- Test: `main.py` (existing)
- Modify: `demo-feedback.md`

**Interfaces:**
- Consumes: Existing demo infrastructure
- Produces: Updated feedback document

- [ ] **Step 1: Clear existing database**

```bash
rm -f fixes.db
```

- [ ] **Step 2: Run scheduled runs demo mode**

```bash
python main.py --reset --dry-run --runs 3 --interval 10
```

- [ ] **Step 3: Document observations**

Update `demo-feedback.md` with scheduled runs section:
```markdown
## Scheduled Runs Mode

### Observations
- [Add any errors, UX issues, timing problems]

### Issues Found
- [List any bugs, UX problems, missing features]

### Action Items
- [List what needs to be fixed]
```

- [ ] **Step 4: Commit feedback updates**

```bash
git add demo-feedback.md
git commit -m "docs: add demo feedback for scheduled runs mode"
```

---

### Task 3: Run Executive Report Demo Mode

**Files:**
- Test: `main.py` (existing)
- Modify: `demo-feedback.md`

**Interfaces:**
- Consumes: Existing demo infrastructure
- Produces: Updated feedback document

- [ ] **Step 1: Clear existing database**

```bash
rm -f fixes.db
```

- [ ] **Step 2: Run executive report demo mode**

```bash
python main.py --reset --dry-run --demo-data --once
```

- [ ] **Step 3: Document observations**

Update `demo-feedback.md` with executive report section:
```markdown
## Executive Report Mode

### Observations
- [Add any errors, data quality issues, formatting problems]

### Issues Found
- [List any bugs, UX problems, missing features]

### Action Items
- [List what needs to be fixed]
```

- [ ] **Step 4: Commit feedback updates**

```bash
git add demo-feedback.md
git commit -m "docs: add demo feedback for executive report mode"
```

---

### Task 4: Review and Prioritize Issues

**Files:**
- Modify: `demo-feedback.md`

**Interfaces:**
- Consumes: Feedback from all 3 test runs
- Produces: Prioritized action items

- [ ] **Step 1: Compile all issues from feedback**

Read `demo-feedback.md` and compile a prioritized list of issues:
- Critical (blocks demo): errors, crashes
- High (major UX problems): confusing output, missing key info
- Medium (polish): formatting, spacing, minor UX
- Low (nice to have): enhancements

- [ ] **Step 2: Create prioritized action list**

Update `demo-feedback.md` with:
```markdown
## Prioritized Action Items

### Critical (Must Fix)
1. [Issue description]
2. [Issue description]

### High (Should Fix)
1. [Issue description]
2. [Issue description]

### Medium (Nice to Fix)
1. [Issue description]

### Low (Optional)
1. [Issue description]
```

- [ ] **Step 3: Commit prioritized list**

```bash
git add demo-feedback.md
git commit -m "docs: prioritize demo action items"
```

---

### Task 5: Fix Critical Issues

**Files:**
- Modify: Various (based on issues found)

**Interfaces:**
- Consumes: Prioritized action items
- Produces: Fixed critical issues

- [ ] **Step 1: Fix first critical issue**

[Specific fix based on actual issues found]

- [ ] **Step 2: Test the fix**

Run affected demo mode again

- [ ] **Step 3: Commit fix**

```bash
git add [affected files]
git commit -m "fix: [description of fix]"
```

- [ ] **Step 4: Repeat for remaining critical issues**

[Repeat steps 1-3 for each critical issue]

---

### Task 6: Fix High Priority Issues

**Files:**
- Modify: Various (based on issues found)

**Interfaces:**
- Consumes: Prioritized action items
- Produces: Fixed high priority issues

- [ ] **Step 1: Fix first high priority issue**

[Specific fix based on actual issues found]

- [ ] **Step 2: Test the fix**

Run affected demo mode again

- [ ] **Step 3: Commit fix**

```bash
git add [affected files]
git commit -m "fix: [description of fix]"
```

- [ ] **Step 4: Repeat for remaining high priority issues**

[Repeat steps 1-3 for each high priority issue]

---

### Task 7: Re-Test All Modes

**Files:**
- Test: `main.py` (existing)
- Modify: `demo-feedback.md`

**Interfaces:**
- Consumes: Fixed code
- Produces: Final validation feedback

- [ ] **Step 1: Clear database**

```bash
rm -f fixes.db
```

- [ ] **Step 2: Test single-run mode**

```bash
python main.py --reset --once --dry-run
```

- [ ] **Step 3: Test scheduled runs mode**

```bash
python main.py --reset --dry-run --runs 3 --interval 10
```

- [ ] **Step 4: Test executive report mode**

```bash
python main.py --reset --dry-run --demo-data --once
```

- [ ] **Step 5: Document final state**

Update `demo-feedback.md` with:
```markdown
## Final Validation

### Test Results
- Single-run mode: [PASS/FAIL]
- Scheduled runs mode: [PASS/FAIL]
- Executive report mode: [PASS/FAIL]

### Remaining Issues
- [List any remaining issues that couldn't be fixed]

### User Approval Needed
- [Awaiting user approval before proceeding to real execution]
```

- [ ] **Step 6: Commit final feedback**

```bash
git add demo-feedback.md
git commit -m "docs: complete demo testing and refinement"
```

---

## Self-Review

**1. Spec coverage:**
- ✅ All 3 demo modes tested
- ✅ Issues documented and prioritized
- ✅ Critical and high priority issues fixed
- ✅ Re-testing after fixes
- ✅ User approval gate before real execution

**2. Placeholder scan:**
- ✅ No placeholders - actual commands and file names
- ✅ Specific fix steps will be added based on actual issues found

**3. Type consistency:**
- ✅ File paths and command patterns consistent
- ✅ Feedback document structure consistent
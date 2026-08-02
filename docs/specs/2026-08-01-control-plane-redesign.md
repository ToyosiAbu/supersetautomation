# Control Plane Redesign - Simplified Core + Metrics Focus

**Goal:** Refactor the autonomous remediation control plane for EOD demo success - prioritizing simplicity, reliability, and comprehensive metrics while demonstrating both end-to-end functionality and technical capabilities.

**Architecture:** Linear flow with optional pre-checks → metrics calculated on-demand for performance

**Tech Stack:** Python 3.8+, SQLite, APScheduler, requests, pyyaml

## Global Constraints

- Must be demo-ready by EOD today
- Prioritize simplicity and reliability over feature completeness
- End-to-end flow AND technical capabilities equally important
- Metrics dashboard is critical for demo success
- Remove over-engineering while maintaining technical showcase

---

## Design Overview

### Core Philosophy

**Simplify the core, keep the showcase:**
- Remove over-engineered data models and dynamic SQL
- Separate concerns: core state management vs. optional pre-checks vs. metrics
- Focus on reliability: linear flow, clear error handling, predictable behavior
- Maintain impressive technical capabilities (OSV, GitHub, metrics) but as optional/simplified components

### Architecture

```
SECURITY_FIXES.md → Simple Parser → SQLite (essential fields)
                                    ↓
                              Scheduler (simple loop)
                                    ↓
                    Optional Pre-checks (OSV, GitHub)
                                    ↓
                            Devin API → PR → Update Status
                                    ↓
                            Metrics Service (calculate on demand)
```

### Key Simplifications

1. **Data Model**: Remove OSV-specific fields from core model, move to separate metadata
2. **SQL**: Use simple UPDATE statements instead of dynamic query building
3. **Metrics**: Calculate on-demand instead of on every status update
4. **Parser**: Keep hardcoded for demo reliability, structure for easy extension
5. **Error Handling**: Simple try-catch with clear messages, no complex retry logic

---

## Components

### 1. Core Data Model (Simplified)

**Purpose:** Track essential fix state only

**Fields:**
- `id` (str): Unique identifier
- `title` (str): Human-readable description
- `cve_id` (str): CVE identifier
- `severity` (str): CRITICAL/HIGH/MEDIUM/LOW
- `fix_type` (str): security/tech_debt/bug/enhancement
- `status` (str): pending/running/completed/failed/skipped
- `file_path` (str): File to modify
- `current_version` (str): Current dependency version
- `target_version` (str): Target dependency version
- `devin_session_id` (str, optional): Devin session reference
- `pr_url` (str, optional): Created PR URL
- `created_at` (str): ISO timestamp
- `completed_at` (str, optional): ISO timestamp

**Removed from core model:**
- `osv_checked`, `safe_version`, `skipped_reason` → move to metadata table

**Rationale:** Core model should track only essential state. Optional pre-check data should be separate to keep the model clean and simple.

### 2. SQLite Store (Simplified CRUD)

**Purpose:** Persist fix state with simple, reliable operations

**Operations:**
- `add_fix(fix)`: Insert or replace (simple UPSERT)
- `get_pending_fixes()`: SELECT with WHERE status = 'pending'
- `update_status(fix_id, status, ...)`: Simple UPDATE with fixed columns
- `get_all_fixes()`: SELECT all for metrics calculation

**SQL Approach:**
- Use simple static UPDATE statements with fixed column sets
- Remove dynamic query building
- Add separate table for metadata if needed (or skip for MVP)

**Rationale:** Dynamic SQL is error-prone and over-engineered. Static queries are simpler and more reliable.

### 3. Scheduler (Simple Loop)

**Purpose:** Orchestrate the fix processing pipeline

**Flow:**
```
while running:
  for each pending fix:
    1. Update status to running
    2. OSV check (optional) → may skip fix
    3. GitHub check (optional) → may skip fix  
    4. Devin execution → may complete or fail
    5. Update status with result
  sleep(interval)
```

**Error Handling:**
- Wrap each fix processing in try-catch
- On error: update status to failed, log error, continue to next fix
- No retry logic (keep it simple for demo)
- Clear error messages in CLI output

**Rationale:** Linear flow is easier to understand and debug. Complex retry logic adds failure modes.

### 4. Metrics Service (On-Demand Calculation)

**Purpose:** Calculate comprehensive metrics for observability

**Metrics:**
- Status breakdown (pending/running/completed/failed/skipped counts)
- Type breakdown (security/tech_debt/bug/enhancement counts)
- Severity breakdown (CRITICAL/HIGH/MEDIUM/LOW counts)
- Average closure time (completed fixes only)
- Completion rate (completed / total)
- OSV check stats (if available)
- GitHub PR stats (if available)

**Calculation:**
- Calculate on-demand when `print_status()` is called
- Read all fixes from SQLite, compute in memory
- No persistence of metrics (always fresh)

**Rationale:** Calculating on every status update is inefficient. On-demand is simpler and ensures metrics are always current.

### 5. Optional Pre-Checks (OSV + GitHub)

**Purpose:** Add intelligence before Devin execution (demonstrate technical capabilities)

**OSV Integration:**
- Check if target version has known vulnerabilities
- If yes, try to find safe version
- If no safe version, skip fix with reason
- Store result in metadata or skip fix (no persistent storage for MVP)

**GitHub Integration:**
- Search for existing PRs related to the fix
- Check CI status of existing PRs
- If PR exists with passing CI, skip fix
- Store result in metadata or skip fix (no persistent storage for MVP)

**Rationale:** These are "nice to have" technical capabilities. They should be optional and not complicate the core flow.

### 6. Devin Client (Keep as-is)

**Purpose:** Execute fixes via Devin API

**Current Implementation:** Good, keep as-is
- Structured output for reliable results
- Polling with timeout
- Error handling

**Rationale:** Current implementation is solid and demonstrates technical capability.

---

## Data Flow

### Main Flow
```
1. Parse SECURITY_FIXES.md → create SecurityFix objects
2. Initialize SQLite with fixes
3. Start scheduler loop
4. For each pending fix:
   a. Update status to running
   b. OSV check (optional) → may skip
   c. GitHub check (optional) → may skip
   d. Devin execution → complete or fail
   e. Update status with result
5. On status display: calculate metrics on-demand
```

### Error Flow
```
Any step fails → catch exception → log error → update status to failed → continue to next fix
```

---

## File Structure

```
supersetautomation/
├── main.py                    # Entry point (simplified)
├── config.yaml               # Configuration
├── requirements.txt          # Dependencies
├── SECURITY_FIXES.md        # Source of truth for fixes
├── src/
│   ├── core/
│   │   ├── models.py        # Simplified data model
│   │   ├── store.py         # Simple CRUD operations
│   │   └── parser.py        # Hardcoded parser (demo reliability)
│   ├── devin/
│   │   └── client.py        # Devin API (keep as-is)
│   ├── github/
│   │   └── client.py        # GitHub API (keep as-is)
│   ├── osv/
│   │   └── client.py        # OSV API (keep as-is)
│   ├── metrics/
│   │   └── calculator.py    # New: On-demand metrics calculation
│   └── scheduler.py         # Simplified scheduler (moved from triggers/)
└── fixes.db                 # SQLite database
```

---

## Implementation Plan

### Phase 1: Simplify Core (30 min)
1. Refactor `models.py` to remove OSV-specific fields
2. Simplify `store.py` to use static SQL queries
3. Test basic CRUD operations

### Phase 2: Extract Metrics (20 min)
1. Create `metrics/calculator.py`
2. Move metrics calculation from store to dedicated service
3. Update scheduler to use metrics service

### Phase 3: Simplify Scheduler (20 min)
1. Move `triggers/scheduler.py` to `scheduler.py`
2. Simplify error handling (remove complex logic)
3. Ensure linear flow is clear and debuggable

### Phase 4: Clean Integration (20 min)
1. Update imports throughout codebase
2. Update main.py to use new structure
3. Test end-to-end flow

### Phase 5: Demo Validation (10 min)
1. Run through demo script
2. Verify metrics display correctly
3. Verify error handling works

---

## Testing Strategy

### Manual Testing (Demo-Focused)
1. Start with empty database
2. Verify fixes are loaded correctly
3. Verify metrics display with zero completions
4. Simulate Devin execution (mock or real)
5. Verify status updates work
6. Verify metrics update correctly

### Error Testing
1. Test with invalid config
2. Test with Devin API errors
3. Test with network failures
4. Verify graceful degradation

---

## Success Criteria

✅ **Must-have for demo:**
- End-to-end flow works: Parse → Check → Devin → PR → Update
- Metrics dashboard shows comprehensive breakdown
- Code is simple enough to explain in 5 minutes
- Demo runs reliably without complex failure modes
- Both technical capabilities (OSV, GitHub, metrics) demonstrated

✅ **Nice-to-have:**
- Error handling is clear and actionable
- CLI output is clean and professional
- Configuration is straightforward

---

## Risk Mitigation

**Risk:** Over-engineering creeps back in during implementation
**Mitigation:** Strict adherence to simplified design, regular review against this spec

**Risk:** Metrics calculation becomes complex
**Mitigation:** Keep metrics calculation in memory, simple aggregations only

**Risk:** Integration points break
**Mitigation:** Keep optional components truly optional - core works without them

---

## Notes

- This design prioritizes demo success over long-term maintainability
- Hardcoded parser is acceptable for demo but structured for easy extension
- Metadata storage skipped for MVP - can be added post-demo if needed
- Focus on linear flow and predictable behavior over completeness
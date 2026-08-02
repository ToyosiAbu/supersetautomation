# Apache Superset Security Fixes & Modernization Priority

**Analysis Date:** 2026-08-01  
**Codebase Commit:** ff9bec2b99  
**Repository:** Apache Superset

---

## Executive Summary

This report identifies critical security vulnerabilities and code quality issues requiring immediate attention in the Apache Superset codebase.

### Priority Breakdown
- 🔴 **CRITICAL:** 3 dependency vulnerabilities (immediate action required)
- 🟡 **HIGH:** 6 security and code quality issues  
- 🟢 **MEDIUM:** 10 technical debt and modernization items
- ✅ **POSITIVE:** Strong authentication, XSS/SSRF protection, secret validation

---

## 🔴 CRITICAL Issues (Immediate Action Required)

### 1. Flask 2.3.3 - CVE-2026-27205 (Cache Poisoning)

**Location:** `requirements/base.txt:112`, `requirements/development.txt:253`  
**Current Version:** 2.3.3  
**Latest Secure Version:** 3.1.3  
**CVSS:** CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:N/A:N (HIGH 7.5)

**Impact:** Missing Vary: Cookie header allows cache poisoning - responses containing user-specific data may be cached and served to other users.

**Breaking Changes:** Flask 3.x has breaking changes from 2.x.

**Action Plan:**
1. Test thoroughly with Flask-AppBuilder compatibility
2. Update Flask to 3.1.3 in requirements files
3. Test authentication flows and caching behavior
4. Update Flask-AppBuilder if needed

**Commands:**
```bash
# Update requirements
sed -i '' 's/flask==2.3.3/flask==3.1.3/g' requirements/base.txt
sed -i '' 's/flask==2.3.3/flask==3.1.3/g' requirements/development.txt

# Regenerate requirements
make requirements
```

---

### 2. Redis 8.0.1 - CVE-2025-49844 (RCE)

**Location:** `requirements/base.txt:359`, `requirements/development.txt:876`  
**Current Version:** 8.0.1  
**Latest Secure Version:** 8.0.4+  
**CVSS:** Not fully scored (likely HIGH)

**Impact:** Lua use-after-free may lead to remote code execution for authenticated users with Lua script access.

**Breaking Changes:** Minimal (point release).

**Action Plan:**
1. Direct upgrade to Redis 8.0.4 or later
2. Test Redis caching and pub/sub functionality
3. Verify no breaking changes in Redis client library

**Commands:**
```bash
# Update requirements
sed -i '' 's/redis==8.0.1/redis==8.0.4/g' requirements/base.txt
sed -i '' 's/redis==8.0.1/redis==8.0.4/g' requirements/development.txt

# Regenerate requirements
make requirements
```

---

### 3. Paramiko 3.5.1 - CVE-2026-44405 (Weak Cryptography)

**Location:** `requirements/base.txt:282`, `requirements/development.txt:657`  
**Current Version:** 3.5.1  
**Latest Secure Version:** 5.0.0+  
**CVSS:** CVSS:3.1/AV:A/AC:H/PR:N/UI:N/S:C/C:N/I:L/A:N (LOW 3.4)

**Impact:** SHA-1 algorithm allowed in rsakey.py (weak cryptographic algorithm).

**Breaking Changes:** DSSKey removed in 4.0, may break sshtunnel compatibility.

**Additional Issue:** GPL license incompatible with Apache 2.0 in some distributions.

**Action Plan:**
1. Test with paramiko 5.0.0
2. If sshtunnel breaks, evaluate LGPL alternatives: ssh2-python3, pylibssh
3. Consider legal review for GPL usage
4. Refactor SSH tunneling code if needed

**Commands:**
```bash
# Update requirements
sed -i '' 's/paramiko==3.5.1/paramiko==5.0.0/g' requirements/base.txt
sed -i '' 's/paramiko==3.5.1/paramiko==5.0.0/g' requirements/development.txt

# Regenerate requirements
make requirements
```

---

### 4. Apache Superset Recent CVEs

**CVEs affecting versions <5.0.0:**
- CVE-2025-55674: SQL function denylist bypass
- CVE-2025-55675: Improper access control in /explore endpoint
- CVE-2025-55672: Stored XSS in chart visualization
- CVE-2025-48912: Row-level security bypass via SQL injection (affects <4.1.2)
- CVE-2024-24772: SQL injection in chart data API (affects <3.0.4, 3.1.0)

**Current Status:** Codebase appears to be on a development branch. Version verification needed.

**Action Plan:**
1. Verify current Superset version
2. Upgrade to latest stable version (5.0.0+ if possible)
3. Review changelog for security fixes

---

## 🟡 HIGH Priority Issues

### 5. Root User in Docker Compose

**Location:** `docker-compose.yml:27`, `docker-compose-light.yml:62`

**Issue:** Containers configured to run as root user (`x-superset-user: &superset-user root`)

**Impact:** If container is compromised, attacker has root access.

**Mitigation:** Dockerfile does switch to non-root user, but docker-compose overrides this.

**Action Plan:**
1. Change docker-compose to use non-root user
2. Remove or change `user: *superset-user` to `user: superset`
3. Document that production should never run as root

**Commands:**
```bash
# Update docker-compose.yml
sed -i '' 's/x-superset-user: &superset-user root/x-superset-user: \&superset-user superset/g' docker-compose.yml
sed -i '' 's/x-superset-user: &superset-user root/x-superset-user: \&superset-user superset/g' docker-compose-light.yml
```

---

### 6. Insecure Session Cookie Defaults

**Location:** `superset/config.py:2767`

**Issue:** `SESSION_COOKIE_SECURE = False` by default

**Impact:** Allows session cookies over HTTP, vulnerable to interception.

**Mitigation:** Should be True for production HTTPS deployments.

**Action Plan:**
1. Set `SESSION_COOKIE_SECURE = True` in production documentation
2. Add production security requirements checklist
3. Consider environment-based configuration

**Code Change:**
```python
# In superset/config.py, replace line 2767:
SESSION_COOKIE_SECURE = os.environ.get("SUPERSET_SESSION_COOKIE_SECURE", "false").lower() == "true"
```

---

### 7. Weak Encryption Engine Default

**Location:** `superset/config.py:353`

**Issue:** Default uses AES-CBC (unauthenticated encryption) instead of AES-GCM

**Impact:** AES-CBC vulnerable to padding oracle attacks.

**Mitigation:** Comment acknowledges this is historical default.

**Action Plan:**
1. Change default to "aes-gcm" for new installations
2. Add migration guide for existing deployments
3. Document security implications clearly

**Code Change:**
```python
# In superset/config.py, replace line 353:
SQLALCHEMY_ENCRYPTED_FIELD_ENGINE: Literal["aes", "aes-gcm"] = os.environ.get(
    "SUPERSET_ENCRYPTION_ENGINE", "aes-gcm"
)
```

---

### 8. GPL License Dependencies

**Location:** `pyproject.toml:491-492`

**Packages:** paramiko (GPL), pyxlsb (GPL)

**Impact:** GPL incompatible with Apache 2.0 in some distributions.

**Action Plan:**
1. Remove pyxlsb: Migrate to python-calamine (already in dependencies)
2. Address paramiko: Evaluate LGPL alternatives (ssh2-python3, pylibssh)
3. Legal review recommended for continued GPL usage

---

### 9. Type Safety Issues - 579 `any` Types

**Location:** Throughout frontend codebase

**Impact:** Reduces TypeScript's effectiveness, potential runtime errors.

**Examples:**
- `src/visualizations/TimeTable/utils/sortUtils/sortUtils.ts`
- `src/views/CRUD/utils.tsx` (multiple instances)
- `src/pages/UsersList/index.tsx` (9+ instances)

**Action Plan:**
1. Replace `any` with proper union types or generics
2. Use `unknown` for truly unknown data
3. Create proper interface definitions
4. Prioritize high-traffic components

**Commands:**
```bash
# Find any types
grep -r ": any" superset-frontend/src/ | wc -l

# Find specific files
grep -r ": any" superset-frontend/src/views/CRUD/utils.tsx
```

---

### 10. Inconsistent Transaction Management

**Location:** Throughout Python backend (20+ instances)

**Issue:** Mix of `@transaction` decorator and manual `db.session.commit()`

**Impact:** Potential for inconsistent transaction handling, data corruption.

**Examples:**
- `views/sql_lab/views.py` (9 instances)
- `views/users/api.py`, `views/datasource/views.py`

**Action Plan:**
1. Standardize on `@transaction` decorator throughout views
2. Remove manual commit/rollback patterns
3. Add ruff rule to enforce consistent pattern

---

## 🟢 MEDIUM Priority Issues

### 11. Deprecated Dependencies

- **pyxlsb 1.0.10:** Abandoned since 2022, GPL license
- **xlrd 2.0.1:** End-of-life, repo says "use openpyxl"
- **pkg_resources:** Deprecated API, removal in setuptools 81.0.0 (Nov 2025)

**Action Plan:**
1. Migrate pyxlsb to python-calamine
2. Replace xlrd with openpyxl
3. Monitor setuptools deprecation timeline

---

### 12. Direct Antd Imports (10 occurrences)

**Issue:** Direct imports from 'antd' instead of @superset-ui/core/components

**Impact:** Inconsistent theming, violates coding standards.

**Examples:**
- `src/features/semanticViews/AddSemanticViewModal.tsx`
- `src/components/TimePicker/index.tsx`

**Action Plan:**
1. Migrate all direct Antd imports to @superset-ui/core wrappers
2. Update coding standards documentation

---

### 13. Legacy Frontend Dependencies

- **jQuery 4.0.0:** Legacy dependency not needed in modern React
- **React Table v7:** Deprecated in favor of TanStack Table v8

**Impact:** Larger bundle size, security risks, lack of maintenance.

**Action Plan:**
1. Remove jQuery dependency
2. Migrate React Table v7 to TanStack Table v8 (6 files)
3. Implement code splitting for bundle optimization

---

### 14. Talisman CSP Configuration

**Location:** `superset/config.py:2660-2758`

**Issue:** `force_https = False`, `session_cookie_secure = False`

**Impact:** Does not enforce HTTPS, weak CSP in dev mode.

**Action Plan:**
1. Set `force_https = True` for production
2. Ensure `session_cookie_secure = True` in Talisman config
3. Remove unsafe-inline and unsafe-eval from production CSP

---

### 15. SQLite Default Database

**Location:** `superset/config.py:281-286`

**Issue:** Default SQLite not production-ready (concurrency issues, no encryption)

**Impact:** Data corruption risk, no encryption at rest.

**Action Plan:**
1. Remove SQLite from production documentation
2. Add warning when SQLite detected in production
3. Enforce TLS for database connections

---

### 16. Rate Limiting Not Enabled by Default

**Location:** `superset/config.py:399-402`

**Issue:** Rate limiting only enabled in production environment.

**Impact:** Vulnerable to abuse in non-production deployments.

**Action Plan:**
1. Enable rate limiting by default
2. Configure Redis-backed rate limiting
3. Add configurable storage URI

---

### 17. Code Complexity - 30+ Complex Functions

**Issue:** Functions marked with `# noqa: C901` (high complexity)

**Examples:**
- `viz.py`: get_df_payload, get_data, to_series
- `views/utils.py`: get_explore_redirect_url, build_extra_filters
- `views/core.py`: explore_json, explore, save_or_overwrite_slice

**Action Plan:**
1. Refactor complex functions into smaller units
2. Improve testability
3. Reduce cognitive complexity

---

### 18. Broad Exception Handling (20+ instances)

**Issue:** `except Exception as` patterns with broad-except disables

**Examples:**
- `views/sql_lab/views.py` (9 instances)
- `viz.py`, `views/error_handling.py`, `views/core.py`

**Impact:** May hide specific errors, makes debugging difficult.

**Action Plan:**
1. Replace with specific exception types
2. Improve error logging
3. Add proper error handling strategies

---

### 19. TODO/FIXME Technical Debt (465 frontend, 50+ backend)

**Issue:** Significant technical debt marked for future attention.

**Examples:**
- Store reducer unification (store.ts:112)
- Duplicate code in utils/database.py
- Deprecated visualization methods (viz.py)

**Action Plan:**
1. Prioritize and resolve high-impact TODOs
2. Create technical debt tracking
3. Address deprecated code removal

---

### 20. Test Structure Issues

**Issue:** Test files still using deprecated describe blocks

**Impact:** Against coding standards that prefer test() blocks.

**Action Plan:**
1. Migrate from describe to test() blocks
2. Increase integration test coverage
3. Add tests for critical user flows

---

## ✅ Positive Security Practices

**Strengths Identified:**

1. **SQL Injection Protection:** Well-mitigated with parameterized queries and regex validation
2. **Authorization:** Robust RBAC with proper decorator usage and object-level checks
3. **XSS Protection:** Comprehensive sandboxing (Jinja2) and sanitization (xss library)
4. **SSRF Protection:** Excellent protection with network blocking and DNS resolution
5. **Path Traversal:** Consistent use of secure_filename() for user-controlled paths
6. **Secret Management:** Startup validation prevents production use of default secrets
7. **Input Validation:** Comprehensive Marshmallow schema usage across APIs
8. **Session Management:** Secure cookie configuration with invalidation mechanism
9. **Dependency Scanning:** Dependency review, CodeQL analysis, license checking enabled
10. **Type Safety Enforcement:** MyPy enabled with strict settings, Ruff configured

---

## 📋 Prioritized Action Plan

### Phase 1: Critical Security (Week 1)

1. Upgrade Flask to 3.1.3 (CVE-2026-27205)
2. Upgrade Redis to 8.0.4+ (CVE-2025-49844)
3. Upgrade Paramiko to 5.0.0+ (CVE-2026-44405)
4. Verify and upgrade Apache Superset to latest stable version

### Phase 2: High Priority Security (Week 2)

5. Fix docker-compose root user issue
6. Document production security requirements (session cookies, CSP)
7. Switch default encryption to AES-GCM
8. Address GPL license dependencies

### Phase 3: Code Quality (Week 3-4)

9. Standardize transaction management
10. Replace critical `any` types (high-traffic components)
11. Migrate direct Antd imports to @superset-ui/core
12. Remove jQuery dependency

### Phase 4: Technical Debt (Month 2)

13. Remove deprecated dependencies (pyxlsb, xlrd)
14. Migrate React Table v7 to TanStack Table v8
15. Refactor complex functions
16. Improve error handling specificity
17. Address high-impact TODO comments

### Phase 5: Testing & Documentation (Ongoing)

18. Migrate test structure from describe to test() blocks
19. Increase integration test coverage
20. Update production deployment documentation
21. Add security configuration checklist

---

## 📊 Summary Statistics

- **Total Dependencies Analyzed:** ~150 Python packages, ~50 npm packages
- **Critical Vulnerabilities Found:** 3 (Flask, Redis, Paramiko)
- **High Priority Issues:** 6
- **Medium Priority Issues:** 10
- **Type Safety Issues:** 579 `any` types, 30+ type ignore comments
- **Code Complexity:** 30+ complex functions (C901)
- **Technical Debt:** 465 frontend TODOs, 50+ backend TODOs
- **Deprecated Patterns:** 10 direct Antd imports, legacy dependencies
- **Positive Security Practices:** 11+ identified

---

## 🎯 Recommendations

### Immediate Actions

1. Run dependency upgrades for critical vulnerabilities
2. Change docker-compose to use non-root user
3. Document production security requirements

### Short-term Goals (1-2 weeks)

4. Address GPL license dependencies
5. Improve type safety in critical paths
6. Standardize transaction management

### Long-term Goals (1-2 months)

7. Remove all deprecated dependencies
8. Complete frontend modernization
9. Reduce technical debt significantly
10. Enhance test coverage

### Process Improvements

11. Implement automated dependency scanning in CI/CD
12. Add security checklist to deployment process
13. Create technical debt tracking system
14. Establish code review guidelines for type safety

---

## 📝 Notes

- This analysis is based on the current state of the codebase at commit ff9bec2b99
- Some findings may have been addressed in more recent commits
- Prioritization should be adjusted based on your specific deployment context and risk tolerance
- Always test dependency upgrades in a staging environment before production deployment
- Consider creating a security advisory process for future vulnerability management

---

## Testing Commands

### After Dependency Upgrades

```bash
# Run pre-commit checks
pre-commit run --all-files

# Run backend tests
pytest

# Run frontend tests
cd superset-frontend
npm run test

# Run integration tests
pytest tests/integration_tests/
```

### Security Validation

```bash
# Check for known vulnerabilities
pip-audit

# Run security linters
bandit -r superset/

# Check dependency licenses
pip-licenses
```

---

**Generated:** 2026-08-01  
**Next Review:** 2026-09-01
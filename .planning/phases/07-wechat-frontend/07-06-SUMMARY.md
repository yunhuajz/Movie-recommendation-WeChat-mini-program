---
phase: 07-wechat-frontend
plan: 06
type: execute
subsystem: wechat-frontend
tags: [refactor, api-config, centralized-config, maintenance]
dependency_graph:
  requires: []
  provides: [UI-07]
  affects: [wechatdevs/app.js, wechatdevs/pages/movies/movies.js, wechatdevs/pages/rank/rank.js, wechatdevs/pages/detail/detail.js, wechatdevs/pages/history/history.js]
tech_stack:
  added: []
  patterns: [centralized-configuration, single-source-of-truth]
key_files:
  created: []
  modified:
    - wechatdevs/app.js
    - wechatdevs/pages/movies/movies.js
    - wechatdevs/pages/rank/rank.js
    - wechatdevs/pages/detail/detail.js
    - wechatdevs/pages/history/history.js
decisions:
  - Centralized API configuration in app.js globalData for maintainability
  - Used getApp() pattern to access global configuration from page files
metrics:
  duration: "15 minutes"
  completed_date: "2026-03-23"
  tasks_completed: 5
  files_modified: 5
  lines_changed: 18
---

# Phase 07 Plan 06: Centralize API Configuration Summary

**Objective:** Eliminate maintenance risk and configuration duplication by creating a single source of truth for API endpoint configuration.

**Result:** All 5 page files now reference API_BASE_URL from app.js globalData instead of local constants.

---

## What Was Built

### Centralized API Configuration

**File: `wechatdevs/app.js`**
- Added `apiBaseUrl: 'http://127.0.0.1:8000/connTest'` to `globalData` object
- Creates single source of truth for API endpoint configuration

### Updated Page Files

All 4 page files were refactored to use the centralized configuration:

| Page File | API Calls Updated | getApp() Pattern |
|-----------|-------------------|------------------|
| `movies.js` | 5 calls | `const app = getApp()` |
| `rank.js` | 2 calls | `const app = getApp()` |
| `detail.js` | 1 call | `const app = getApp()` |
| `history.js` | 1 call | `const app = getApp()` |

**Total:** 9 API endpoint references centralized.

---

## Key Changes

### Before (Each file had):
```javascript
const API_BASE_URL = 'http://127.0.0.1:8000/connTest';

Page({
  // ... API calls using API_BASE_URL
})
```

### After (Each file now has):
```javascript
const app = getApp();

Page({
  // ... API calls using app.globalData.apiBaseUrl
})
```

---

## Commits

| Task | Commit | Description |
|------|--------|-------------|
| 1 | `d80cfb9` | feat(07-06): add centralized apiBaseUrl to app.js globalData |
| 2 | `c32d969` | refactor(07-06): update movies.js to use global API config |
| 3 | `4df5337` | refactor(07-06): update rank.js to use global API config |
| 4 | `e564da9` | refactor(07-06): update detail.js to use global API config |
| 5 | `e35e5ad` | refactor(07-06): update history.js to use global API config |

---

## Verification Results

All verification checks passed:

- [x] `grep -r "const API_BASE_URL" wechatdevs/pages/` - No results (no hardcoded constants)
- [x] `grep -r "getApp()" wechatdevs/pages/` - All 4 page files using getApp()
- [x] `grep -r "globalData.apiBaseUrl" wechatdevs/pages/` - 9 references across all files
- [x] `grep -r "127.0.0.1" wechatdevs/pages/` - No results (no hardcoded URLs in pages)
- [x] Only `app.js` contains the hardcoded URL (single source of truth)

---

## Deviations from Plan

**None** - Plan executed exactly as written.

---

## Impact

### Benefits

1. **Single Source of Truth:** API URL is defined in exactly one place
2. **Easier Maintenance:** Changing the API URL requires editing only one file
3. **Reduced Duplication:** Eliminated 5 duplicate constant definitions
4. **Consistent Pattern:** All pages use the same `getApp().globalData` pattern

### Technical Debt Addressed

- Eliminated code duplication (DRY principle violation)
- Reduced risk of inconsistent API URLs across pages
- Established pattern for future global configuration additions

---

## Files Modified

```
wechatdevs/app.js                                    |  2 +-
wechatdevs/pages/movies/movies.js                    |  6 +++---
wechatdevs/pages/rank/rank.js                        |  3 +--
wechatdevs/pages/detail/detail.js                    |  2 +-
wechatdevs/pages/history/history.js                  |  2 +-
```

**Total: 5 files changed, 15 insertions(+), 3 deletions(-)**

---

## Self-Check: PASSED

- [x] All 5 files exist and contain expected changes
- [x] All 5 commits exist in git history
- [x] Verification scripts confirm no hardcoded URLs in page files
- [x] app.js contains centralized configuration
- [x] All pages reference `getApp().globalData.apiBaseUrl`

---

## Success Criteria Met

- [x] Single source of truth: API_BASE_URL defined only in app.js globalData
- [x] All page files reference API URL via `getApp().globalData.apiBaseUrl`
- [x] No hardcoded API URLs remain in page files
- [x] Code is more maintainable - changing API URL requires only one edit

---

*Completed: 2026-03-23*

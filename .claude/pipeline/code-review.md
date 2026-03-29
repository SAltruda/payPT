# Code Review: PayPT `src/`

**Date**: 2026-03-29
**Scope**: Full system — all source files in `src/`, `main.py`, and `tests/`
**Focus**: All dimensions (Correctness, Security, Performance, Maintainability, Testing, API)

## 1. Summary

PayPT is well-structured with clean separation between models, config, storage, OCR, and UI layers. The codebase is ~1,500 lines of production code with 93 passing tests. Overall quality is solid for its scope. Most issues found are minor or relate to edge cases unlikely to occur at the target scale (~50 expenses/month).

## 2. Critical Issues

**None.** No showstoppers for the intended use case.

> Note: Receipt-first write order was flagged by automated analysis as a "race condition" — this is **intentional by design** (ADR in architecture.md). Orphaned receipts are harmless; orphaned JSON pointing to a missing receipt is worse.

## 3. Major Issues (fixed)

### M1 — OCRWorker not cancelled on rapid re-uploads ✅ FIXED
- **Location**: `src/ui/expense_form.py:222-226`
- **Dimension**: Correctness
- **Issue**: If user drops a second file while OCR is running, a second OCRWorker started without stopping the first.
- **Fix**: Added check for running worker with `quit()` + `wait(3000)` before starting new one.

### M2 — `QDate.fromString` failure silently ignored ✅ FIXED
- **Location**: `src/ui/expense_form.py:249-254`
- **Dimension**: Correctness
- **Issue**: OCR date that doesn't parse as `yyyy-MM-dd` produced no feedback.
- **Fix**: Added `logger.debug()` message when date parsing fails.

### M3 — `config["dropbox_path"]` can KeyError ✅ FIXED
- **Location**: `src/config/config_manager.py:53-55`
- **Dimension**: Correctness
- **Issue**: Manually edited config missing `dropbox_path` key caused crash.
- **Fix**: Changed to `config.get("dropbox_path", "")`.

## 4. Minor Issues / Suggestions

- **m1**: String-based date comparison in history filter is correct for `yyyy-MM-dd` (lexicographic = chronological) but fragile if format changes.
- **m2**: Full table rebuild on each filter keystroke is fine for ~600 expenses/year. `QSortFilterProxyModel` needed only at 5000+.
- **m3**: `setup_dialog.py` doesn't check write permissions on selected folder.
- **m4**: No file size validation before OCR processing of large PDFs.

## 5. Positive Observations

- Receipt-first write order is a thoughtful crash-safety design
- UUID-based identity decoupled from filenames — excellent for rename resilience
- File collision handling with incrementing suffix is robust
- Path traversal validation is a good security measure
- `Decimal` for financial amounts prevents float precision bugs
- Clean form state machine (NEW/EDITING) prevents state leaks
- 93 unit tests with good coverage of models, config, storage, and OCR
- Proper logging with RotatingFileHandler
- Subtotal exclusion in amount extraction is well-handled

## 6. Overall Verdict: **APPROVE**

No critical issues. Three major issues found and fixed. Minor issues are acceptable for the project's scale.

## 7. Top 3 Priority Fixes (all applied)

1. ✅ Cancel running OCR worker before starting a new one
2. ✅ Guard `config["dropbox_path"]` against missing key
3. ✅ Log when OCR date parsing fails

## Post-Review Test Results

93 passed, 1 skipped — all tests green after fixes.

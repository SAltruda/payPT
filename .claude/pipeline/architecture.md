# System Architecture: PayPT

## 1. Architecture Overview

PayPT is a **single-process desktop application** using a layered modular monolith pattern. All logic runs locally in one Python process with PyQt6 for the GUI. There are no servers, no APIs, no network calls. Data persistence uses individual JSON files in a Dropbox-synced folder (file-per-entry) to avoid sync conflicts. OCR runs locally via Tesseract. The architecture prioritizes simplicity, offline operation, and Dropbox-safe storage.

## 2. Architectural Style and Rationale

**Chosen: Layered Modular Monolith**

| Alternative | Rejected Because |
|------------|-----------------|
| MVC (Model-View-Controller) | Adds indirection without benefit at this scale. Controller layer would be trivial pass-through. |
| Hexagonal / Ports & Adapters | Over-engineered for an app with one UI, one storage backend, one OCR engine. No need for swappable adapters. |
| Event-driven architecture | Only one slow operation (OCR). Qt signals/slots handle the limited async needs. Full event bus is overkill. |

**Why layered monolith works:**
- Single user, single process, ~50 records/month
- Three clean layers: UI → Service Logic → Infrastructure (Storage + OCR)
- Module boundaries enforce separation without framework overhead
- Easy to test each layer independently

## 3. System Context Diagram

```
┌─────────────────────────────────────────────────┐
│                  User's Machine                  │
│                                                  │
│  ┌────────────┐     ┌──────────────────────────┐│
│  │   PayPT    │────▶│  Dropbox-Synced Folder   ││
│  │   (Python  │     │  ├── data/*.json         ││
│  │    App)    │     │  └── receipts/*.(jpg|pdf) ││
│  └─────┬──────┘     └──────────┬───────────────┘│
│        │                       │                 │
│        ▼                       ▼                 │
│  ┌────────────┐     ┌──────────────────────────┐│
│  │ Tesseract  │     │     Dropbox Sync         ││
│  │ OCR Engine │     │  (external, not our app) ││
│  └────────────┘     └──────────────────────────┘│
└─────────────────────────────────────────────────┘
                              │
                              ▼
                    ┌──────────────────┐
                    │  Other Users'    │
                    │  Machines (same  │
                    │  Dropbox folder) │
                    └──────────────────┘
```

**Actors:**
- **User**: Company employee submitting/managing expenses
- **Dropbox Sync**: External daemon (not our code) that syncs the shared folder
- **Other Users**: Access the same Dropbox folder from their own PayPT instances

## 4. Application Structure Diagram

```
┌─────────────────────────────────────────────────────────────┐
│                        main.py                               │
│                   (entry point)                               │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  UI Layer (src/ui/)                                          │
│  ┌──────────────┐ ┌─────────────┐ ┌───────────────────────┐ │
│  │ MainWindow   │ │ ExpenseForm │ │ HistoryTable          │ │
│  │              │ │ + OCRWorker │ │ + Filters             │ │
│  └──────┬───────┘ └──────┬──────┘ └───────────┬───────────┘ │
│         │                │                     │             │
├─────────┼────────────────┼─────────────────────┼─────────────┤
│         │        Service / Logic Layer          │             │
│         │                │                     │             │
│  ┌──────▼───────┐ ┌──────▼──────┐ ┌───────────▼───────────┐ │
│  │ ConfigManager│ │ OCREngine   │ │ StorageManager        │ │
│  │ (src/config/)│ │ (src/ocr/)  │ │ (src/storage/)        │ │
│  └──────┬───────┘ └──────┬──────┘ └───────────┬───────────┘ │
│         │                │                     │             │
├─────────┼────────────────┼─────────────────────┼─────────────┤
│         │        Infrastructure / OS Layer      │             │
│         │                │                     │             │
│  ┌──────▼───────┐ ┌──────▼──────┐ ┌───────────▼───────────┐ │
│  │ ~/.../PayPT/ │ │ Tesseract   │ │ Dropbox Folder        │ │
│  │ config.json  │ │ (system)    │ │ data/ + receipts/     │ │
│  └──────────────┘ └─────────────┘ └───────────────────────┘ │
│                                                              │
│  Shared: src/models/ (Expense, PaymentMethod, OCRResult)     │
└─────────────────────────────────────────────────────────────┘
```

## 5. Key Architecture Decision Records (ADRs)

### ADR-001: File-Per-Entry JSON Storage

- **Decision**: Each expense is stored as an individual `.json` file in a shared Dropbox folder.
- **Context**: Multiple users share a Dropbox folder. A single SQLite database would cause constant "conflicted copy" errors when two users write simultaneously.
- **Options Considered**:
  | Option | Pros | Cons |
  |--------|------|------|
  | SQLite | Fast queries, ACID transactions | Sync conflicts with Dropbox |
  | Single JSON file | Simple | Same conflict issue as SQLite |
  | File-per-entry JSON | No conflicts (different files per user/expense) | Slower reads (must scan directory), no queries |
  | TinyDB | Python-native, single file | Same conflict issue |
- **Rationale**: At ~50 entries/month, scanning a directory of JSON files is instant. The conflict-free property is essential for multi-user Dropbox operation.
- **Consequences**:
  - (+) Zero sync conflicts for normal usage
  - (+) Human-readable, easy to debug
  - (+) No database dependency
  - (-) No SQL queries — filtering done in Python
  - (-) Directory listing for 600 files/year is still fast, but after several years may want archival

### ADR-002: UUID-Based Expense Identity

- **Decision**: Each expense gets a UUID4 `id` field stored in the JSON, used as the stable identity for all operations.
- **Context**: JSON and receipt filenames contain mutable data (vendor, payer, date). When these change during edit, filenames change. We need a stable identifier.
- **Options Considered**:
  | Option | Pros | Cons |
  |--------|------|------|
  | Filename as identity | No extra field | Breaks on rename |
  | Auto-increment counter | Simple | Race condition across Dropbox users |
  | UUID4 | Globally unique, no coordination | 36 chars in JSON, overkill for scale |
- **Rationale**: UUID4 is simple, requires no coordination between users, and is immutable across edits.
- **Consequences**:
  - (+) Stable identity across renames
  - (+) No collision risk even with multiple users
  - (-) Slightly larger JSON files (negligible)

### ADR-003: Pillow-Only Image Pre-processing

- **Decision**: Use Pillow (PIL) exclusively for receipt image pre-processing. No OpenCV.
- **Context**: OCR accuracy improves with pre-processing (grayscale, contrast, binarization). OpenCV is the standard choice but adds ~50MB to the dependency footprint.
- **Options Considered**:
  | Option | Pros | Cons |
  |--------|------|------|
  | Pillow only | Already a dependency, lightweight | Limited advanced transforms |
  | OpenCV | Industry standard, de-skew, morphological ops | 50MB+ dependency, C++ compilation issues |
  | Pillow + OpenCV fallback | Best accuracy | Complex dependency, two code paths |
- **Rationale**: Pillow handles grayscale, auto-contrast, and point-based binarization. De-skew can be approximated. Start simple — if OCR accuracy is poor in testing, OpenCV can be added later as a targeted upgrade.
- **Consequences**:
  - (+) Minimal dependencies, fast install
  - (+) Cross-platform without C++ build issues
  - (-) May need OpenCV later if Pillow de-skew is insufficient
  - Mitigation: FieldExtractor is isolated — swapping pre-processor doesn't affect other code

### ADR-004: Platform-Specific Config Location

- **Decision**: Store `config.json` in OS-standard app data directories, not in the Dropbox folder.
- **Context**: Config contains the local Dropbox path, which is machine-specific. If stored in the Dropbox folder, it would sync and overwrite other users' paths.
- **Options Considered**:
  | Option | Pros | Cons |
  |--------|------|------|
  | OS app data dir | Standard, won't sync | Different location per OS |
  | Project directory | Easy to find | Syncs via Dropbox, overwrites |
  | Home directory dotfile | Unix convention | Not standard on Windows |
- **Rationale**: Platform-standard locations (`~/Library/Application Support/` on macOS, `%APPDATA%` on Windows) are the correct choice. Simple `sys.platform` check handles it.
- **Consequences**:
  - (+) Config is private to each machine
  - (+) Won't cause Dropbox conflicts
  - (-) Users must reconfigure on each machine (one-time setup)

### ADR-005: QThread for OCR, Main Thread for Everything Else

- **Decision**: Only OCR processing runs in a background QThread. All other operations (file I/O, filtering) run on the main thread.
- **Context**: OCR takes 2-5 seconds per page. File I/O for ~50 JSON files takes <100ms. UI must remain responsive during OCR.
- **Options Considered**:
  | Option | Pros | Cons |
  |--------|------|------|
  | QThread for OCR only | Simple, targeted | If file count grows, main thread may lag |
  | QThread for all I/O | Never blocks UI | More complex threading, race conditions |
  | asyncio + qasync | Modern async | Complex integration with PyQt6, overkill |
  | multiprocessing | True parallelism | Process communication overhead, complex |
- **Rationale**: At 50 entries/month (~600/year), scanning and parsing JSON files is instant. Only OCR is slow enough to justify threading.
- **Consequences**:
  - (+) Simple code, minimal threading complexity
  - (+) No race conditions on storage (single-threaded access)
  - (-) After ~5 years (3000+ files), directory scan may take noticeable time → can add lazy loading later

### ADR-007: Tesseract Configuration

- **Decision**: Use Tesseract with `--psm 3` (fully automatic page segmentation) and `--oem 3` (default, LSTM + legacy combined). Render PDFs at 300 DPI. Resize images so the longest side is max 3000px before OCR (store originals unchanged in `receipts/`).
- **Context**: Tesseract's accuracy depends heavily on page segmentation mode, OCR engine mode, and input image quality. Receipts vary from single-column store receipts to multi-column invoices.
- **Options Considered**:
  | Option | Pros | Cons |
  |--------|------|------|
  | `--psm 3` (auto) | Works for varied receipt layouts | May struggle with very small receipts |
  | `--psm 4` (single column) | Good for thermal receipts | Fails on invoices with multiple columns |
  | `--psm 6` (uniform block) | Simple | Assumes single block of text |
  | `--oem 3` (default) | Best accuracy, combines engines | Slightly slower |
  | `--oem 1` (LSTM only) | Faster | Slightly less accurate on some layouts |
- **Rationale**: `--psm 3` + `--oem 3` is the safest default for varied receipt formats. 300 DPI gives Tesseract enough detail. Resizing to 3000px max keeps OCR fast without losing text legibility.
- **Consequences**:
  - (+) Works across receipt types without per-receipt tuning
  - (+) 300 DPI balances quality vs. memory
  - (-) Some edge cases may need manual field correction (accepted — user can always edit)

### ADR-008: Date Parsing Strategy

- **Decision**: FieldExtractor tries multiple date patterns in priority order: `YYYY-MM-DD`, `DD/MM/YYYY`, `MM/DD/YYYY`, `DD-Mon-YYYY`, `Mon DD, YYYY`. When DD/MM vs MM/DD is ambiguous (e.g., `03/04/2025`), prefer DD/MM/YYYY (European convention). User always validates/corrects the result.
- **Context**: Receipts use wildly different date formats depending on country and vendor. OCR text may contain multiple dates (transaction date, print date, due date). We need a deterministic strategy.
- **Options Considered**:
  | Option | Pros | Cons |
  |--------|------|------|
  | Strict single format | Simple | Misses most receipts |
  | Multi-format with priority | Catches most formats | Ambiguous DD/MM vs MM/DD |
  | dateutil.parser (library) | Handles many formats | Extra dependency, sometimes guesses wrong |
- **Rationale**: Multi-format with DD/MM priority matches the company's likely European context. The user always sees and can correct the result, so occasional wrong guesses are acceptable. Use stdlib `datetime.strptime` — no extra dependency.
- **Consequences**:
  - (+) Catches most common date formats
  - (+) No extra dependency
  - (-) DD/MM vs MM/DD ambiguity will sometimes be wrong → user corrects
  - Heuristic: prefer the date closest to keywords like "Date", "Transaction", "Paid on"

### ADR-006: PyQt6 as GUI Framework

- **Decision**: Use PyQt6 for the desktop GUI.
- **Context**: Need cross-platform desktop GUI with native look, file dialogs, drag-and-drop, tables, and threading support.
- **Options Considered**:
  | Option | Pros | Cons |
  |--------|------|------|
  | PyQt6 | Mature, full-featured, native look | GPL/commercial license, heavy |
  | PySide6 | Same as PyQt6, LGPL license | Slightly behind PyQt6 in docs |
  | Tkinter | Built-in, no install | Dated look, limited widgets |
  | CustomTkinter | Modern look | Less mature, limited features |
  | Dear PyGui | Fast, modern | Less desktop-native feel |
- **Rationale**: User explicitly requested PyQt6. It provides all needed widgets (QTableWidget, QDateEdit, QFileDialog, drag-drop, QThread, signals/slots).
- **Consequences**:
  - (+) Professional native look on both macOS and Windows
  - (+) Excellent threading model (QThread + signals)
  - (+) Rich widget set covers all requirements
  - (-) Large dependency (~50MB)

## 6. Data Architecture

### Data Stores

| Store | Location | Purpose | Format |
|-------|----------|---------|--------|
| Expense data | `[dropbox]/data/*.json` | One file per expense | JSON |
| Receipt files | `[dropbox]/receipts/*` | Original receipt images | JPG/PNG/PDF |
| App config | OS app data dir | Local machine config | JSON |

### Data Flow

```
Receipt Image
    ↓
OCREngine:
    1. If PDF → render pages at 300 DPI via PyMuPDF → list[PIL.Image]
    2. Resize each image (max 3000px longest side) — for OCR only
    3. Pre-process: grayscale → auto-contrast → binarize
    4. Tesseract (--psm 3 --oem 3) → raw text per page
    5. Concatenate text → FieldExtractor → OCRResult
    ↓
User reviews/corrects OCR fields in Form
    ↓
Expense object (in-memory)
    ↓
StorageManager.save_expense():
    1. Write receipt FIRST (original, not resized) → receipts/{date}_{v}_{p}.ext
    2. Write JSON SECOND → data/{ts}_{v}_{p}.json
    (Receipt-first order: if crash happens after step 1, orphan receipt is
     harmless. If JSON written first without receipt, data references a
     missing file.)
    ↓
Dropbox syncs both files to shared folder
```

### Consistency Model

- **Local consistency**: Immediate — files are written synchronously before the UI updates.
- **Cross-user consistency**: Eventually consistent — depends on Dropbox sync latency (typically seconds to minutes).
- **Conflict handling**: File-per-entry minimizes conflicts. Dropbox's own "conflicted copy" files are detected and flagged in the UI (FR-027).

### Data Volume Projections

Assumes average receipt file size ~3MB (phone photos) and ~1KB per JSON.

| Timeframe | Expenses | JSON Files | Receipt Files | Est. Storage |
|-----------|----------|------------|---------------|-------------|
| 1 month | 50 | 50 | 50 | ~150 MB |
| 1 year | 600 | 600 | 600 | ~1.8 GB |
| 5 years | 3,000 | 3,000 | 3,000 | ~9 GB |

At 5 years, directory scanning (~3000 files) may take 200-500ms. Still acceptable, but could add yearly archive folders if needed. Storage is dominated by receipt images — Dropbox handles this fine.

## 7. API Architecture

**Not applicable.** PayPT is a standalone desktop application with no external APIs, no server, and no network communication. All "interfaces" are internal Python method calls between modules (documented in sw-design.md Section 3).

## 8. Security Architecture

### Threat Model

This is a low-risk internal tool with no authentication, no network exposure, and no sensitive data beyond expense amounts.

| Threat | Risk | Mitigation |
|--------|------|------------|
| Unauthorized expense submission | Low — trust-based by design | N/A (accepted risk) |
| Receipt file tampering via Dropbox | Low — internal company Dropbox | File naming includes date/vendor/payer for traceability |
| Path traversal in file operations | Medium — filenames from user input | Sanitize all filenames, validate paths stay within Dropbox dir |
| Malicious receipt file (crafted PDF/image) | Low | PyMuPDF and Pillow handle parsing; Tesseract operates on rasterized images |
| Config file tampering | Low | Config only contains a directory path, validated on load |

### Security Measures

1. **Filename sanitization**: All user input used in filenames is stripped of special characters, path separators, and null bytes.
2. **Path validation**: StorageManager validates that all file operations stay within the configured Dropbox directory (no `../` escapes).
3. **No network calls**: Application makes zero network requests — verified by design (no `requests`, `urllib`, `socket` imports).
4. **No secrets**: No API keys, tokens, or credentials anywhere in the app.

## 9. Deployment Architecture

### Current (Development)

```
Prerequisites:
  - Python 3.10+
  - Tesseract OCR installed (brew install tesseract / choco install tesseract)
  - Shared Dropbox folder set up

Run:
  pip install -r requirements.txt
  python main.py
```

### Future (Production — deferred)

```
PyInstaller bundle:
  - Single executable (.app / .exe)
  - Tesseract bundled inside
  - No Python installation required
```

### Directory Structure (Final)

```
PayPT/
├── main.py                    # Entry point
├── requirements.txt
├── pyproject.toml
├── .gitignore
├── paypt_requirements.txt     # Original spec
├── src/
│   ├── __init__.py
│   ├── models/
│   │   ├── __init__.py
│   │   └── expense.py         # Expense, PaymentMethod, OCRResult
│   ├── config/
│   │   ├── __init__.py
│   │   └── config_manager.py  # ConfigManager
│   ├── ocr/
│   │   ├── __init__.py
│   │   ├── engine.py          # OCREngine
│   │   ├── preprocessor.py    # ImagePreprocessor
│   │   └── extractor.py       # FieldExtractor
│   ├── storage/
│   │   ├── __init__.py
│   │   └── storage_manager.py # StorageManager
│   └── ui/
│       ├── __init__.py
│       ├── main_window.py     # MainWindow
│       ├── expense_form.py    # ExpenseForm + OCRWorker
│       ├── history_table.py   # HistoryTable + filters
│       ├── setup_dialog.py    # SetupDialog
│       └── dialogs.py         # Confirmation/warning dialogs
└── .claude/
    └── pipeline/              # Design artifacts
```

## 10. Observability Architecture

### For a Desktop App

Full observability (metrics, tracing, alerting) is not applicable. Instead:

- **Logging**: Python `logging` module with `RotatingFileHandler`. Log to `[app_data_dir]/paypt.log`.
- **Log rotation**: Keep last 5 log files, 1MB each.
- **What gets logged**:
  | Level | Events |
  |-------|--------|
  | INFO | App start/stop, expense saved/updated/deleted, OCR completed (fields extracted + confidence), config loaded, history refreshed (count) |
  | WARNING | OCR field extraction failed (which field), corrupt JSON file skipped (filename), Dropbox conflict file detected, Tesseract not found |
  | ERROR | File I/O failure (path + exception), receipt copy failed, JSON write failed, unexpected exceptions |
  | DEBUG | Raw OCR text, pre-processing steps, regex match details (useful for tuning FieldExtractor) |
- **No metrics/tracing/alerting**: Not needed for a local desktop app.

## 11. Scalability and Resilience

### Scalability

Not a concern at current scale (~50/month). The design handles up to ~3000 files before any performance consideration is needed.

**If scaling becomes needed (unlikely):**
- Yearly archive folders: `data/2025/`, `data/2026/`
- Lazy loading in history table (load most recent N, paginate)
- Index file for fast lookups (regenerated on startup)

### Resilience

| Failure Mode | Impact | Recovery |
|-------------|--------|----------|
| App crash during save | Partial write | Receipt is written first (see Data Flow). Orphan receipt without JSON is harmless — no data entry pointing to nothing. On load, only JSON files drive the history. |
| Corrupt JSON file | One expense lost from history | `load_all()` wraps each file parse in try/except. Corrupt files are skipped with a WARNING log. User sees count of skipped files in the conflict/warning bar. |
| Dropbox sync conflict | Duplicate/conflicting entries | Detect files matching `*(conflicted copy*)*` pattern and flag in UI (FR-027). |
| Tesseract not installed | OCR fails | Check for Tesseract on startup. Show clear install instructions dialog if missing. All form fields remain manually fillable. |
| Dropbox folder missing/moved | No data access | Validate path on startup. If missing, show error dialog with option to reconfigure path (re-trigger setup dialog). |

## 12. Risks and Mitigations

| # | Risk | Likelihood | Impact | Mitigation |
|---|------|-----------|--------|------------|
| 1 | Tesseract OCR accuracy insufficient for receipts | Medium | Medium | Image pre-processing pipeline + user correction. Test with real receipts early. |
| 2 | PyMuPDF PDF rendering quality varies | Low | Low | Render at high DPI (300). Fall back to lower DPI if memory issues. |
| 3 | Filename collisions (two users, same vendor/date/payer) | Low | Low | Collision suffix (_2, _3). UUID in JSON is the true identity. |
| 4 | Dropbox sync delay causes stale history | Medium | Low | Users understand this is eventually consistent. Refresh button available. |
| 5 | Large receipts (high-res photos) slow down OCR | Medium | Low | Resize to max 3000px before OCR. Store original in receipts/. |
| 6 | Tesseract not found on system | High (new installs) | High | Clear error message on startup. Document install steps. Future: bundle in executable. |

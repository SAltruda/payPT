# PayPT Roadmap

This roadmap tracks what's planned, in progress, and completed. It reflects current priorities and may shift based on user feedback.

## v0.2.0 — Distribution & Polish

- [ ] Windows PyInstaller build + CI artifact
- [ ] macOS code signing (ad-hoc at minimum)
- [ ] Tesseract bundling investigation (eliminate system dependency)
- [ ] App icon for all platforms
- [ ] Improve error messages for common failures
- [ ] Add logging guidance to troubleshooting docs

## v0.3.0 — Data & Reporting

- [ ] Multi-currency conversion with exchange rates
- [ ] Budget tracking and alerts
- [ ] Bulk receipt upload
- [ ] Receipt OCR confidence indicators in the UI
- [ ] Improved OCR accuracy for handwritten receipts

## v0.4.0 — Team & Workflow

- [ ] Bulk edit/delete operations
- [ ] Custom expense fields
- [ ] Onboarding improvements (guided first-use tour)
- [ ] Better Dropbox conflict resolution UI

## Future Considerations

These are ideas, not commitments:

- Android/iOS companion app (same Dropbox backend)
- Integration with accounting software (QuickBooks, Xero)
- Automated expense categorization via ML
- Multi-language OCR support
- Batch receipt scanning

## Maintenance Cadence

- **Bug fixes**: Merged as needed, no fixed schedule
- **Minor releases** (0.x.0): Roughly quarterly, grouped by theme
- **Issue triage**: Labels applied within 1 week of submission
- **Stale issues**: Revisited every 3 months

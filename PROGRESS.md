# Progress · 17 December 2026

## Original audit

Local and GitHub main matched f3ab8d0. The backup/original-f3ab8d0 and develop branches start there. [Technical audit](TECHNICAL_AUDIT.md) records the original environment and independent tensor checks. No original model is suitable for release.

## Branding and UI · feature/branding-and-ui

The feature branch builds on codex/initial-audit to retain the continuity documents. The original local Main.py with previously unpublished changes was copied and hash checked under .local/ before editing. That private copy and the Streamlit secrets file stay outside Git. The historical Main.py is also available in the original Git snapshot.

Implemented an original mark, animated landing and five cards. Preserved Streamlit, upload, camera selection and local follow-up. Replaced the active cloud and unsupported model routes with image property checks and keyword-based assistance. The original model and label assets remain unchanged. Classification is unavailable in all four workspaces. Nothing merged to main or publicly deployed.

Tests cover local assets, SVG namespaces, corrupt files, exposure, navigation, synthetic uploads for all four scanners, camera selection, context handoff and chat reset. Initial return-navigation failures were corrected by registering the component within the current Streamlit runtime. Chrome inspection covered 1310 × 717 and 390 × 844 layouts, intro, skip, cards, dialog, scanner and assistant. Corrected mobile sidebar placement, format wrapping, icon rendering and active-button contrast.

Pending verification includes a clean offline install, physical camera capture, reduced-motion device testing, resource profiling and field evaluation. Continue with [scope review](ROADMAP.md), vetted content and the crop data license and evaluation plan before classifier work.

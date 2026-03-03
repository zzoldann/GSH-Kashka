# Sprint2.20.48 — PASS

- Timestamp: 2026-02-28T15:11:16

## Changes

- Add product: GSH PRIZMA 1.G1 (id: gsh_prizma_1_g1) in Mission Presets / Product selector
- Add 300 MHz option for PRIZMA mission preset
- Add modulation: GFSK (PRIZMA) and ensure it is present in product_mcs_profiles.json
- Fresnel policy caps for sub-500 MHz (200→0.050; 250→0.070; 300→0.100; 350→0.200)
- PS5.1-safe deep JSON patching via Python (no ConvertTo/From-Json depth=100 dependency)
- UI sprint label fixed (Sprint 28 → Sprint 48)
- Sanity fix: remove broken QApplication.exec monkeypatch; stable import via venv .pth (kashka_active_sprint.pth)
- UI integration: app.py calls fixpack_prizma_ui_force_v5 (best-effort list injection for PRIZMA/GFSK/300)

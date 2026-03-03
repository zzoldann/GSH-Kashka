# Release notes — SuperHronuS Kashka v2.20 / Sprint2.20.02

Дата/время: 2026-02-23 02:00:00 Europe/Berlin

## Изменения
- UI/UNITS (P0): TxAmp/Ptx_PA — режимозависимые единицы (dB↔dBm) и mode-aware tooltip; применяется на переключении PA mode и на смене языка.
- UI/UNITS (P0): Pt (dBm) диапазон нормализован (-100…80).
- RU/EN (P0): синхронизировано предупреждение clearance (val_clearance_negative) + добавлен tip_ptx_pa.
- UI/STATE (P1): дефолты read_ui_state выровнены под контракт UI.

## Приёмка
- Stage C: qa_stage_c_3x = 3/3 PASS (ожидается при чистой распаковке).
- UI: переключение PA mode меняет суффикс TxAmp/Ptx_PA (dB↔dBm) и tooltip; RU↔EN не ломает подсказки.

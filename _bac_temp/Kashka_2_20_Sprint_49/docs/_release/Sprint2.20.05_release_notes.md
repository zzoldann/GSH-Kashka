# Release notes — SuperHronuS Kashka v2.20 / Sprint2.20.05

Дата/время: 2026-02-23 12:30:00 Europe/Berlin

## Изменения
- LOSSES (P0): UI→core — прокинуты `losses_*` в `core.LinkInputs` (mode/Σ/кабель/длина/разъёмы/VSWR/extra) для трассируемого экспорта (DOCX/CSV/bundle) и регрессий.
- PROFILE (P0): Save/Load профиля сохраняет и восстанавливает `losses.vswr` (mismatch loss не теряется).
- PRESETS (P1): расширены пресеты коаксиальных кабелей (engineering estimate @1 GHz).

## Приёмка
- Stage C: qa_stage_c_3x = 3/3 PASS (ожидается при чистой распаковке).
- UI: в Detailed режиме ΣL пересчитывается при изменении f/len/conn/VSWR/extra; в Simplified режиме ΣL вводится вручную.
- Export: при Detailed режиме в отчёте присутствуют Losses mode и компоненты (Cable/Connectors/VSWR/Mismatch/Extra).

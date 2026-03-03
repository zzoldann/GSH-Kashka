# MAX RANGE MATRIX REPORT (DOCX)

Назначение: сформировать инженерный DOCX‑отчёт с **матрицей максимальной практической дальности** для изделий (g2g/a2g/a2a) и таблицей используемых радиопорогов (Rx sensitivity / BW / MCS / SNR / NF / Pr_req).

## Контракт расчёта (gate)
- `margin_eff_db >= 0`
- `clear_ratio_min >= 0.60` (≥ 60% очистки зоны Френеля)

По умолчанию:
- Модель: FSPL (`FREE_SPACE`)
- Fade: 15 dB
- Losses (simple): 2.0 dB
- Earth k-factor: 1.333 (4/3)
- Fresnel k: 0.60

## Генерация DOCX (headless)

Windows:
```powershell
cd C:\PROJECTS\Kashka\Kashka_2_20_Sprint_XX
C:\PROJECTS\Kashka\.venv\Scripts\python.exe tools\export_max_range_matrix_docx.py --out-docx C:\PROJECTS\Kashka\_logs\max_range_matrix.docx
```

Linux:
```bash
cd ~/PROJECTS/Kashka/Kashka_2_20_Sprint_XX
python3 tools/export_max_range_matrix_docx.py --out-docx ~/PROJECTS/Kashka/_logs/max_range_matrix.docx
```

### Параметры
- `--prreq-mode manual|auto`
- `--taisync-mcs bpsk_1_2|qpsk_1_2|16qam_1_2`
- `--xk-mcs bpsk_1_2|...|256qam_3_4`
- `--bw-mhz` (0 = паспортный BW)
- `--nf-db`, `--snrreq-db` (для `auto`)

Примечание: расчётная матрица берётся из `tools/max_range_table.py` (одна математика, один источник правды).

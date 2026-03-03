#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""tools.export_max_range_matrix_docx

Generate a DOCX report (GOST-like formatting) with:
  - radio parameters table (Rx sensitivity / BW / MCS / SNR / NF / Pr_req)
  - 'maximum practical range' matrix for g2g / a2g / a2a scenarios

The numeric ranges are computed via tools/max_range_table.py to keep
math identical with the headless tool used in docs/_release tables.

Exit codes:
  0 OK
  2 bad args
  3 dependency error (python-docx)
  4 calc/tool error
"""

from __future__ import annotations

# Ensure repo root is on sys.path when running as a script.
import os
import sys

_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)

import argparse
import json
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Tuple


def _repo_root() -> Path:
    return Path(__file__).resolve().parent.parent


def _load_json(p: Path) -> Dict[str, Any]:
    try:
        return json.loads(p.read_text(encoding='utf-8'))
    except Exception:
        return {}


def _run_max_range_table(repo: Path, argv: List[str]) -> List[Dict[str, Any]]:
    tool = repo / 'tools' / 'max_range_table.py'
    if not tool.exists():
        raise RuntimeError(f"max_range_table.py missing: {tool}")

    cmd = [sys.executable, str(tool)] + argv
    try:
        out = subprocess.check_output(cmd, cwd=str(repo), stderr=subprocess.STDOUT)
    except subprocess.CalledProcessError as e:
        msg = (e.output or b'').decode('utf-8', errors='replace')
        raise RuntimeError(f"max_range_table failed: {e.returncode}\n{msg}")

    try:
        txt = out.decode('utf-8', errors='replace')
        rows = json.loads(txt)
    except Exception as e:
        raise RuntimeError(f"cannot parse JSON from max_range_table: {e!r}")

    if not isinstance(rows, list):
        raise RuntimeError("max_range_table returned non-list JSON")
    return rows


def _mm(val_mm: float) -> int:
    # python-docx uses English Metric Units; set margins via mm.
    return int(val_mm * 36000)  # 1 mm = 36000 EMU


def _set_gost_layout(doc) -> None:
    # ГОСТ 7.32 commonly used margins: left 30mm, right 10mm, top 20mm, bottom 20mm.
    try:
        from docx.shared import Mm
        sec = doc.sections[0]
        sec.left_margin = Mm(30)
        sec.right_margin = Mm(10)
        sec.top_margin = Mm(20)
        sec.bottom_margin = Mm(20)
    except Exception:
        return


def _set_default_font(doc) -> None:
    # Times New Roman 14, line spacing 1.5
    try:
        from docx.shared import Pt

        style = doc.styles['Normal']
        style.font.name = 'Times New Roman'
        style.font.size = Pt(14)

        pf = style.paragraph_format
        pf.line_spacing = 1.5
        pf.space_after = Pt(0)
        pf.space_before = Pt(0)
        pf.first_line_indent = Pt(0)
    except Exception:
        return


def _add_title(doc, title: str) -> None:
    p = doc.add_paragraph()
    run = p.add_run(title)
    run.bold = True
    p.alignment = 1  # CENTER


def _add_h1(doc, s: str) -> None:
    p = doc.add_paragraph()
    r = p.add_run(s)
    r.bold = True


def _add_meta_table(doc, meta: List[Tuple[str, str]]) -> None:
    t = doc.add_table(rows=1, cols=2)
    t.style = 'Table Grid'
    hdr = t.rows[0].cells
    hdr[0].text = 'Поле'
    hdr[1].text = 'Значение'
    for k, v in meta:
        row = t.add_row().cells
        row[0].text = str(k)
        row[1].text = str(v)


def _add_params_table(doc, rows: List[List[str]]) -> None:
    # rows[0] is header
    t = doc.add_table(rows=1, cols=len(rows[0]))
    t.style = 'Table Grid'
    for j, s in enumerate(rows[0]):
        t.rows[0].cells[j].text = s
    for r in rows[1:]:
        rr = t.add_row().cells
        for j, s in enumerate(r):
            rr[j].text = s


def _add_matrix_table(doc, header: List[str], body: List[List[str]]) -> None:
    t = doc.add_table(rows=1, cols=len(header))
    t.style = 'Table Grid'
    for j, s in enumerate(header):
        t.rows[0].cells[j].text = s
    for r in body:
        rr = t.add_row().cells
        for j, s in enumerate(r):
            rr[j].text = s


def _fmt_dbm(x: Any) -> str:
    try:
        return f"{float(x):.1f}"
    except Exception:
        return str(x)


def _fmt_km(x: Any) -> str:
    try:
        return f"{float(x):.1f}"
    except Exception:
        return str(x)


def _mcs_row(mcs_list: Any, mcs_id: str) -> Dict[str, Any] | None:
    if not isinstance(mcs_list, list):
        return None
    for it in mcs_list:
        if isinstance(it, dict) and str(it.get('id', '')) == str(mcs_id):
            return it
    return None


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('--out-docx', required=True, help='output DOCX path')
    ap.add_argument('--prreq-mode', default='manual', choices=['manual', 'auto'])
    ap.add_argument('--bw-mhz', type=float, default=0.0)
    ap.add_argument('--nf-db', type=float, default=6.0)
    ap.add_argument('--snrreq-db', type=float, default=10.0)
    ap.add_argument('--fade-db', type=float, default=15.0)
    ap.add_argument('--losses-db', type=float, default=2.0)
    ap.add_argument('--fresnel-k', type=float, default=0.60)
    ap.add_argument('--earth-k', type=float, default=1.333)
    ap.add_argument('--clearance-req', type=float, default=0.60)
    ap.add_argument('--model', default='FREE_SPACE')
    ap.add_argument('--taisync-mcs', default='bpsk_1_2')
    ap.add_argument('--xk-mcs', default='bpsk_1_2')
    args = ap.parse_args()

    repo = _repo_root()

    # Run max_range_table to get the authoritative computed matrix.
    mrt_args = [
        '--prreq-mode', str(args.prreq_mode),
        '--bw-mhz', str(args.bw_mhz),
        '--nf-db', str(args.nf_db),
        '--snrreq-db', str(args.snrreq_db),
        '--fade-db', str(args.fade_db),
        '--losses-db', str(args.losses_db),
        '--fresnel-k', str(args.fresnel_k),
        '--earth-k', str(args.earth_k),
        '--clearance-req', str(args.clearance_req),
        '--model', str(args.model),
        '--taisync-mcs', str(args.taisync_mcs),
        '--xk-mcs', str(args.xk_mcs),
    ]

    try:
        calc_rows = _run_max_range_table(repo, mrt_args)
    except Exception as e:
        print(f"[FAIL] {e}")
        return 4

    # Load passports + MCS profiles for the radio parameters table.
    passports = _load_json(repo / 'kashka' / 'data' / 'product_passports.json')
    mcs_profiles = _load_json(repo / 'kashka' / 'data' / 'product_mcs_profiles.json')

    # Build parameter rows.
    prod_order = [
        ('ten4_gen4', 'Тень-4.x Gen4'),
        ('taisync', 'TAISYNC LC10W'),
        ('xk_f35x', 'XK-F35x'),
    ]

    def _passport_get(pid: str, key: str, default: Any = '') -> Any:
        it = passports.get(pid, {}) if isinstance(passports, dict) else {}
        return it.get(key, default) if isinstance(it, dict) else default

    pr_mode = str(args.prreq_mode)
    params_table: List[List[str]] = [[
        'Изделие',
        'F, МГц',
        'BW, МГц',
        'MCS',
        'SNRreq, дБ',
        'NF, дБ',
        'Pr_req, dBm',
        'Источник',
    ]]

    for pid, title in prod_order:
        freq = _passport_get(pid, 'freq_mhz_default', _passport_get(pid, 'freq_mhz', ''))
        bw = _passport_get(pid, 'channel_bw_mhz', '')

        mcs_id = ''
        snr = ''
        nf = ''
        pr = _passport_get(pid, 'rx_sens_dbm', _passport_get(pid, 'min_pr_req_dbm', ''))
        src = 'passport'

        if pr_mode == 'auto':
            # Auto is common for all products.
            bw_use = float(args.bw_mhz) if args.bw_mhz > 0 else (float(bw) if str(bw) else 0.0)
            bw = f"{bw_use:.1f}" if bw_use else str(bw)
            nf = f"{float(args.nf_db):.1f}"
            snr = f"{float(args.snrreq_db):.1f}"
            mcs_id = 'AUTO'
            # Pr is reported from max_range_table for this product (any one row).
            pr_val = None
            pr_src = None
            for r in calc_rows:
                if str(r.get('product')) == pid:
                    pr_val = r.get('pr_req_dbm')
                    pr_src = r.get('pr_req_src')
                    bw = f"{float(r.get('bw_mhz')):.1f}" if r.get('bw_mhz') is not None else bw
                    break
            if pr_val is not None:
                pr = pr_val
            src = str(pr_src or 'auto_noise')
        else:
            # Manual: prefer MCS for taisync/xk.
            if pid in ('taisync', 'xk_f35x'):
                mid = str(args.taisync_mcs) if pid == 'taisync' else str(args.xk_mcs)
                prof = mcs_profiles.get(pid, {}) if isinstance(mcs_profiles, dict) else {}
                mrow = _mcs_row(prof.get('mcs', []), mid)
                if mrow:
                    mcs_id = mid
                    snr = str(mrow.get('snr_req_db', ''))
                    if pid == 'taisync':
                        nf = str(prof.get('nf_db_assumed', ''))
                        src = f"mcs_est:{mid}"
                    else:
                        nf = str(prof.get('nf_db_fit', ''))
                        src = f"mcs_ref:{mid}"
                    pr = mrow.get('pr_req_dbm_est', pr)
                else:
                    mcs_id = mid
                    src = 'mcs_missing'
            else:
                # ten4: no MCS table.
                mcs_id = '-'
                src = 'passport_rx_sens'

        params_table.append([
            title,
            str(freq),
            str(bw),
            str(mcs_id),
            str(snr),
            str(nf),
            _fmt_dbm(pr),
            str(src),
        ])

    # Build scenario matrices from calc_rows.
    def _pick_x(pid: str, sc: str, alt: int | None) -> float | None:
        for r in calc_rows:
            if str(r.get('product')) != pid:
                continue
            if str(r.get('scenario')) != sc:
                continue
            if sc == 'g2g':
                return float(r.get('xmax_km'))
            if int(r.get('alt_m') or 0) == int(alt or 0):
                return float(r.get('xmax_km'))
        return None

    alts = [20, 50, 80, 100, 150, 300]

    # Create DOCX
    try:
        from docx import Document
    except Exception as e:
        print(f"[FAIL] python-docx not installed: {e!r}")
        return 3

    doc = Document()
    _set_gost_layout(doc)
    _set_default_font(doc)

    # Title + meta
    from kashka.constants import VERSION, BUILD

    stamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

    _add_title(doc, 'Сравнительный отчёт: максимальная практическая дальность радиолиний')
    doc.add_paragraph('')

    meta = [
        ('Версия', str(VERSION)),
        ('Build', str(BUILD)),
        ('Дата/время', stamp),
        ('Модель', str(args.model)),
        ('Fade, dB', str(args.fade_db)),
        ('Fresnel clearance, min', str(args.clearance_req)),
        ('Earth k-factor', str(args.earth_k)),
        ('Losses (simple), dB', str(args.losses_db)),
        ('Prreq mode', str(args.prreq_mode)),
    ]
    _add_meta_table(doc, meta)

    doc.add_paragraph('')
    _add_h1(doc, '1 Радиопараметры (паспорт / MCS)')
    doc.add_paragraph('Таблица ниже фиксирует используемые пороги приёма (Pr_req), полосу канала (BW), а также MCS/SNR/NF там, где это задано профилем.')
    _add_params_table(doc, params_table)

    doc.add_paragraph('')
    _add_h1(doc, '2 Критерий максимальной практической дальности')
    doc.add_paragraph(
        'Определение Xmax (км) используется как gate: margin_eff ≥ 0 dB и минимум 60% очистки зоны Френеля по трассе. '
        'Расчёт выполняется на том же ядре calc_link(), что и UI/CLI.'
    )

    # Matrices
    doc.add_paragraph('')
    _add_h1(doc, '3 Сравнительные таблицы Xmax (км)')

    # g2g
    doc.add_paragraph('3.1 Земля–земля (hTx=10 м, hRx=10 м)')
    header = ['Сценарий', 'Тень-4.x Gen4', 'TAISYNC LC10W', 'XK-F35x']
    body = [[
        'g2g',
        _fmt_km(_pick_x('ten4_gen4', 'g2g', None)),
        _fmt_km(_pick_x('taisync', 'g2g', None)),
        _fmt_km(_pick_x('xk_f35x', 'g2g', None)),
    ]]
    _add_matrix_table(doc, header, body)

    # a2g
    doc.add_paragraph('')
    doc.add_paragraph('3.2 Земля–БВС (hRx=10 м, hTx=H м)')
    header = ['H, м', 'Тень-4.x Gen4', 'TAISYNC LC10W', 'XK-F35x']
    body = []
    for a in alts:
        body.append([
            str(a),
            _fmt_km(_pick_x('ten4_gen4', 'a2g', a)),
            _fmt_km(_pick_x('taisync', 'a2g', a)),
            _fmt_km(_pick_x('xk_f35x', 'a2g', a)),
        ])
    _add_matrix_table(doc, header, body)

    # a2a
    doc.add_paragraph('')
    doc.add_paragraph('3.3 БВС–БВС (hTx=H м, hRx=H м)')
    header = ['H, м', 'Тень-4.x Gen4', 'TAISYNC LC10W', 'XK-F35x']
    body = []
    for a in alts:
        body.append([
            str(a),
            _fmt_km(_pick_x('ten4_gen4', 'a2a', a)),
            _fmt_km(_pick_x('taisync', 'a2a', a)),
            _fmt_km(_pick_x('xk_f35x', 'a2a', a)),
        ])
    _add_matrix_table(doc, header, body)

    doc.add_paragraph('')
    _add_h1(doc, '4 Примечания')
    doc.add_paragraph(
        '1) Для TAISYNC и XK-F35x пороги Pr_req в manual режиме задаются через MCS профили (kashka/data/product_mcs_profiles.json).\n'
        '2) Для XK-F35x профиль помечен как reference/estimate (до получения заводского паспорта/измерений).\n'
        '3) Для Тень-4 используются паспортные данные (rx_sens_dbm и BW из product_passports.json).'
    )

    out_docx = Path(args.out_docx).expanduser().resolve()
    out_docx.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(out_docx))

    print(f"[OK] DOCX saved: {out_docx}")
    return 0


if __name__ == '__main__':
    raise SystemExit(main())

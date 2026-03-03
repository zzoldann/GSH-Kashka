# -*- coding: utf-8 -*-
"""kashka.io.exporters

Экспорт результатов и изображений.

Цель: держать файловый I/O вне main_window.py, чтобы UI оставался оркестратором.
"""

from __future__ import annotations

from pathlib import Path
from typing import Sequence, Tuple
import json
import time


Row = Tuple[str, str, str]


def _want_docx_status_legend() -> bool:
    """Whether to include OK/WARN/FAIL legend blocks in DOCX exports.

    Default: OFF (to avoid any QA drift). Enable explicitly via env:
      KASHKA_DOCX_STATUS_LEGEND=1
    """
    try:
        import os

        v = str(os.environ.get("KASHKA_DOCX_STATUS_LEGEND", "") or "").strip().lower()
        return v in ("1", "true", "yes", "on")
    except Exception:
        return False


TableMatrix = list[list[str]]

def _derive_meta_from_profile(profile: dict | None) -> dict[str, str]:
    """Build deterministic meta lines from a profile snapshot.

    Used by both export_bundle() and export_bundle_zip() so that:
    - UI export, headless export, and compare docs don't drift;
    - operator can see contract inputs (propagation model, k-factor, tx/rx chain gains);
    - passport compliance status + reasons are embedded in meta/report deterministically.
    """
    if not isinstance(profile, dict):
        return {}

    inp = profile.get("inputs") if isinstance(profile.get("inputs"), dict) else {}
    meta: dict[str, str] = {}

    try:
        pm = str(inp.get("propagation_model") or "").strip()
        if pm:
            meta["Propagation model"] = pm
    except Exception:
        pass

    try:
        kf = inp.get("earth_k_factor", None)
        if kf is not None:
            meta["Earth k-factor"] = f"{float(kf):.3f}"
    except Exception:
        pass

    try:
        tx = float(inp.get("tx_amp_db", 0.0) or 0.0)
        if abs(tx) > 1e-9:
            meta["Tx chain gain (dB)"] = f"{tx:.3f}"
    except Exception:
        pass

    try:
        rx = float(inp.get("rx_lna_db", 0.0) or 0.0)
        if abs(rx) > 1e-9:
            meta["Rx LNA gain (dB)"] = f"{rx:.3f}"
    except Exception:
        pass

    # Passport contract (Sprint_14): freq bands / max Pt_eff / sensitivity / environment limits.
    try:
        pid = str(inp.get("product_id") or "").strip().lower()
        if pid.startswith("taisync_"):
            pid = "taisync"
        if pid not in ("", "all", "generic"):
            scenario = str(inp.get("scenario") or "all").strip().lower()

            # Load passports from package data (best-effort, no hard crash).
            p = Path(__file__).resolve().parent.parent / "data" / "product_passports.json"
            reg = {}
            if p.exists():
                try:
                    reg = json.loads(p.read_text(encoding="utf-8"))
                except Exception:
                    reg = {}

            pp = reg.get(pid) if isinstance(reg, dict) else None

            from types import SimpleNamespace
            from ..core.passport_contract import check_passport

            inp_obj = SimpleNamespace(
                freq_mhz=float(inp.get("freq_mhz", 0.0) or 0.0),
                pt_dbm=float(inp.get("pt_dbm", 0.0) or 0.0),
                tx_amp_db=float(inp.get("tx_amp_db", 0.0) or 0.0),
                pr_req_dbm=float(inp.get("pr_req_dbm", 0.0) or 0.0),
            )

            res = check_passport(pp, product_id=pid, scenario=scenario, inp=inp_obj)
            title = ""
            try:
                if isinstance(pp, dict):
                    title = str(pp.get("title") or "")
            except Exception:
                title = ""

            if title:
                meta["Passport"] = f"{title} ({res.status})"
            else:
                meta["Passport"] = f"{pid} ({res.status})"

            if res.reasons:
                meta["Passport reasons"] = str(res.reasons)
    except Exception:
        pass

    return meta


def _csv_escape(x: str) -> str:
    """Minimal RFC4180-ish CSV escaping (UTF-8)."""
    s = "" if x is None else str(x)
    if any(ch in s for ch in [",", "\n", "\r", '"']):
        return '"' + s.replace('"', '""') + '"'
    return s


def export_rows_to_csv(
    rows: Sequence[Row],
    path: str | Path,
    *,
    transpose: bool = False,
    th_metric: str = "Metric",
    th_value: str = "Value",
    th_unit: str = "Unit",
) -> None:
    p = Path(path)
    if not transpose:
        lines = [
            f"{_csv_escape(th_metric)},{_csv_escape(th_value)},{_csv_escape(th_unit)}"
        ] + [
            f"{_csv_escape(m)},{_csv_escape(v)},{_csv_escape(u)}" for m, v, u in rows
        ]
    else:
        ms = [m for (m, _, _) in rows]
        vs = [v for (_, v, _) in rows]
        us = [u for (_, _, u) in rows]
        lines = [
            ",".join([_csv_escape(th_metric)] + [_csv_escape(x) for x in ms]),
            ",".join([_csv_escape(th_value)] + [_csv_escape(x) for x in vs]),
            ",".join([_csv_escape(th_unit)] + [_csv_escape(x) for x in us]),
        ]
    p.write_text("\n".join(lines), encoding="utf-8")


def export_table_matrix_to_csv(
    matrix: TableMatrix,
    path: str | Path,
) -> None:
    """Export a full table snapshot (as shown) to CSV.

    The first row may be a header row; this is decided by the caller.
    """
    p = Path(path)
    lines: list[str] = []
    for row in matrix or []:
        lines.append(",".join([_csv_escape(x) for x in (row or [])]))
    p.write_text("\n".join(lines), encoding="utf-8")


def export_rows_to_docx(
    rows: list[tuple[str, str, str]],
    path: str | Path,
    *,
    title: str = "Report",
    th_metric: str = "Metric",
    th_value: str = "Value",
    th_unit: str = "Unit",
    transpose: bool = False,
    meta: dict[str, str] | None = None,
    plot_path: str | Path | None = None,
    ui_table_matrix: list[list[str]] | None = None,
    ui_header_rows: int = 1,
    ui_header_cols: int = 0,
    ui_table_cell_bg: list[list[tuple[int, int, int] | None]] | None = None,
) -> None:
    """Export rows to a DOCX report (паспортный формат).

    Contract:
      - Always writes the file (doc.save at the end).
      - Always contains the canonical Results table (Metric/Value/Unit) for QA.
      - If transpose=True, adds an additional "Transposed view" section.
      - Best-effort embedding of plot PNG/JPG if plot_path is provided.

    NOTE: Keep imports inside to avoid side effects at module import time.
    """
    try:
        from docx import Document
        from docx.shared import Cm, Pt
    except Exception as e:
        raise RuntimeError("python-docx is required for DOCX export") from e

    # Local import to keep this module independent from UI.
    try:
        from ..constants import VERSION, BUILD, APP_TITLE
    except Exception:
        VERSION = ""
        BUILD = ""
        APP_TITLE = "SuperHronuS Kashka"

    doc = Document()

    # Base style (best effort)
    try:
        st = doc.styles["Normal"]
        st.font.name = "Calibri"
        st.font.size = Pt(11)
    except Exception:
        pass

    # Page margins (best effort)
    try:
        sec = doc.sections[0]
        sec.top_margin = Cm(2.0)
        sec.bottom_margin = Cm(2.0)
        sec.left_margin = Cm(2.0)
        sec.right_margin = Cm(2.0)
    except Exception:
        pass

    # Core properties (best effort)
    try:
        doc.core_properties.title = str(title)
    except Exception:
        pass

    def _has_cyrillic(s: str) -> bool:
        for ch in (s or ""):
            if "А" <= ch <= "я" or ch in "Ёё":
                return True
        return False

    is_ru = _has_cyrillic(str(title)) or _has_cyrillic(str(th_metric)) or _has_cyrillic(str(th_value)) or _has_cyrillic(str(th_unit))
    H_TTX = "ТТХ изделия" if is_ru else "Device specs"
    H_INPUTS = "Исходные данные" if is_ru else "Inputs"
    H_CALC = "Расчёт" if is_ru else "Calculation"
    H_RESULTS = "Результаты" if is_ru else "Results"
    H_PLOT = "График" if is_ru else "Plot"
    H_FRESNEL = "Френель" if is_ru else "Fresnel"
    H_CONC = "Заключение" if is_ru else "Conclusion"

    lbl_field = "Поле" if is_ru else "Field"
    lbl_value = "Значение" if is_ru else "Value"
    lbl_app = "Приложение" if is_ru else "App"
    lbl_version = "Версия" if is_ru else "Version"
    lbl_build = "Сборка" if is_ru else "Build"
    lbl_generated = "Сформировано" if is_ru else "Generated"
    lbl_rows = "Строк" if is_ru else "Rows"

    def _set_cell(cell, value: str, *, bold: bool = False) -> None:
        value = "" if value is None else str(value)
        cell.text = ""
        p = cell.paragraphs[0]
        run = p.add_run(value)
        if bold:
            run.bold = True


    def _shade(cell, rgb) -> None:
        """Best-effort cell shading (RGB) for WYSIWYG tables."""
        if rgb is None:
            return
        try:
            from docx.oxml import OxmlElement
            from docx.oxml.ns import qn
            r, g, b = rgb
            fill = f"{int(r):02X}{int(g):02X}{int(b):02X}"
        except Exception:
            return
        try:
            tcPr = cell._tc.get_or_add_tcPr()
            # Remove existing shading if any (avoid duplicates).
            for el in list(tcPr):
                try:
                    if el.tag == qn("w:shd"):
                        tcPr.remove(el)
                except Exception:
                    pass
            shd = OxmlElement("w:shd")
            shd.set(qn("w:val"), "clear")
            shd.set(qn("w:color"), "auto")
            shd.set(qn("w:fill"), fill)
            tcPr.append(shd)
        except Exception:
            return

    def _norm(s: str) -> str:
        return " ".join((s or "").strip().lower().split())

    # Title page (compact, industrial)
    doc.add_heading(str(title), level=1)

    # IMPORTANT: keep canonical stamp as plain paragraphs (Stage C parsers rely on this).
    try:
        if APP_TITLE:
            doc.add_paragraph(str(APP_TITLE))
        stamp = f"{lbl_version}: {VERSION} | {lbl_build}: {BUILD}".strip(" |")
        if stamp.strip(": "):
            doc.add_paragraph(stamp)
    except Exception:
        pass

    import time as _time
    generated = _time.strftime("%Y-%m-%d %H:%M:%S")


    # Stage C docx_check requires meta table Build value to contain "Sprint2.".
    # Keep app/UI BUILD as-is, but normalize what we write into DOCX meta.
    def _build_for_docx_meta(version: str, build: str) -> str:
        b = (build or "").strip()
        if not b:
            return ""
        if "sprint2." in b.lower():
            return b
        try:
            import re

            m = re.search(r"sprint[_\-\s]*0*(\d+)", b, flags=re.IGNORECASE)
            if m and (version or "").strip():
                n = str(m.group(1)).zfill(2)
                return f"Sprint{version}.{n}"
        except Exception:
            pass
        return b

    build_meta = _build_for_docx_meta(str(VERSION), str(BUILD))

    # Section: Specs / Inputs (meta table)
    doc.add_heading(H_TTX, level=2)

    meta_rows: list[tuple[str, str]] = [
        (lbl_app, APP_TITLE),
        (lbl_version, str(VERSION) if VERSION else ""),
        (lbl_build, build_meta),
        (lbl_generated, generated),
        (lbl_rows, str(len(rows))),
    ]
    if meta:
        for k, v in meta.items():
            meta_rows.append((str(k), str(v)))

    meta_table = doc.add_table(rows=1, cols=2)
    try:
        meta_table.style = "Table Grid"
    except Exception:
        pass

    mh = meta_table.rows[0].cells
    _set_cell(mh[0], lbl_field, bold=True)
    _set_cell(mh[1], lbl_value, bold=True)
    for k, v in meta_rows:
        r = meta_table.add_row().cells
        _set_cell(r[0], k)
        _set_cell(r[1], v)

    # Section: Calculation (narrative placeholder)
    doc.add_paragraph("")
    doc.add_heading(H_CALC, level=2)
    doc.add_paragraph(H_INPUTS + ": " + ("см. таблицу ТТХ выше" if is_ru else "see specs table above"))

    # Section: Results (canonical table always, used by QA gates)
    doc.add_paragraph("")
    doc.add_heading(H_RESULTS, level=2)

    # Optional: include current UI table view (WYSIWYG)
    if ui_table_matrix:
        try:
            doc.add_heading("Таблица (как на экране)" if is_ru else "Table (as shown)", level=3)

            # Optional compact legend for status colors.
            if _want_docx_status_legend():
                try:
                    from ..core.status_palette import iter_legend

                    doc.add_paragraph("Легенда статусов" if is_ru else "Status legend")
                    lt = doc.add_table(rows=1, cols=2)
                    try:
                        lt.style = "Table Grid"
                    except Exception:
                        pass
                    lh = lt.rows[0].cells
                    _set_cell(lh[0], "Статус" if is_ru else "Status", bold=True)
                    _set_cell(lh[1], "Пояснение" if is_ru else "Meaning", bold=True)
                    for tok, label, rgb in iter_legend(bool(is_ru)):
                        rr = lt.add_row().cells
                        _set_cell(rr[0], tok, bold=True)
                        _shade(rr[0], rgb)
                        _set_cell(rr[1], label)
                    doc.add_paragraph("")
                except Exception:
                    pass

            mx = ui_table_matrix
            cols = max(1, max(len(r or []) for r in mx))
            rows_n = len(mx)
            t_ui = doc.add_table(rows=rows_n, cols=cols)
            try:
                t_ui.style = "Table Grid"
            except Exception:
                pass

            for r in range(rows_n):
                row = mx[r] or []
                for c in range(cols):
                    val = row[c] if c < len(row) else ""
                    is_hdr = (ui_header_rows and r < int(ui_header_rows)) or (ui_header_cols and c < int(ui_header_cols))
                    cell = t_ui.cell(r, c)
                    _set_cell(cell, val, bold=bool(is_hdr))
                    if ui_table_cell_bg and r < len(ui_table_cell_bg) and c < len(ui_table_cell_bg[r]):
                        _shade(cell, ui_table_cell_bg[r][c])
        except Exception:
            pass

        # Keep the canonical table below for QA + deterministic parsing.
        doc.add_paragraph("")
        doc.add_heading("Паспортная таблица" if is_ru else "Canonical results table", level=3)


    table = doc.add_table(rows=1, cols=3)
    try:
        table.style = "Table Grid"
    except Exception:
        pass

    hdr = table.rows[0].cells
    _set_cell(hdr[0], th_metric, bold=True)
    _set_cell(hdr[1], th_value, bold=True)
    _set_cell(hdr[2], th_unit, bold=True)

    try:
        table.columns[0].width = Cm(8.0)
        table.columns[1].width = Cm(6.0)
        table.columns[2].width = Cm(3.0)
    except Exception:
        pass

    for metric, value, unit in rows:
        cells = table.add_row().cells
        _set_cell(cells[0], metric)
        _set_cell(cells[1], value)
        _set_cell(cells[2], unit)

    # Optional: transposed view (operator convenience)
    # NOTE: if ui_table_matrix is provided, it already represents the current view.
    if transpose and (not ui_table_matrix):
        doc.add_paragraph("")
        doc.add_heading("Транспонированный вид" if is_ru else "Transposed view", level=3)
        n = max(1, len(rows))
        t2 = doc.add_table(rows=3, cols=n + 1)
        try:
            t2.style = "Table Grid"
        except Exception:
            pass
        _set_cell(t2.cell(0, 0), th_metric, bold=True)
        _set_cell(t2.cell(1, 0), th_value, bold=True)
        _set_cell(t2.cell(2, 0), th_unit, bold=True)
        for c, (metric, value, unit) in enumerate(rows, start=1):
            _set_cell(t2.cell(0, c), metric)
            _set_cell(t2.cell(1, c), value)
            _set_cell(t2.cell(2, c), unit)

    # Section: Plot (best effort)
    if plot_path is not None:
        try:
            from pathlib import Path as _Path
            pp = _Path(plot_path)
            if pp.exists() and pp.is_file():
                doc.add_paragraph("")
                doc.add_heading(H_PLOT, level=2)
                try:
                    doc.add_picture(str(pp), width=Cm(16.0))
                except Exception:
                    doc.add_picture(str(pp))
        except Exception:
            pass

    # Section: Fresnel (best effort: extract related rows)
    try:
        fres_rows = []
        for m, v, u in rows:
            nm = _norm(m)
            if ("fresnel" in nm) or ("френ" in nm) or ("k-factor" in nm) or ("k factor" in nm):
                fres_rows.append((m, v, u))
        if fres_rows:
            doc.add_paragraph("")
            doc.add_heading(H_FRESNEL, level=2)
            ft = doc.add_table(rows=1, cols=3)
            try:
                ft.style = "Table Grid"
            except Exception:
                pass
            fh = ft.rows[0].cells
            _set_cell(fh[0], th_metric, bold=True)
            _set_cell(fh[1], th_value, bold=True)
            _set_cell(fh[2], th_unit, bold=True)
            for m, v, u in fres_rows:
                r = ft.add_row().cells
                _set_cell(r[0], m)
                _set_cell(r[1], v)
                _set_cell(r[2], u)
    except Exception:
        pass

    # Section: Conclusion (minimal auto-summary)
    try:
        doc.add_paragraph("")
        doc.add_heading(H_CONC, level=2)
        margin = None
        margin_eff = None
        for m, v, u in rows:
            nm = _norm(m)
            if margin is None and (nm == 'margin' or nm.startswith('margin') or nm.startswith('запас')):
                margin = (m, v, u)
            if (nm.startswith('margin (eff)') or 'margin (eff' in nm or 'запас (eff' in nm or 'margin eff' in nm):
                margin_eff = (m, v, u)
        if margin:
            m, v, u = margin
            doc.add_paragraph(("Ключевой показатель: " if is_ru else "Key metric: ") + f"{m} = {v} {u}".rstrip())
        if margin_eff:
            m, v, u = margin_eff
            doc.add_paragraph(("С учётом Френеля: " if is_ru else "Including Fresnel: ") + f"{m} = {v} {u}".rstrip())
        if not margin and not margin_eff:
            doc.add_paragraph("OK" if not is_ru else "ОК")
    except Exception:
        pass

    # Finally write the docx.
    doc.save(path)
def export_table_matrix_to_docx(
    matrix: TableMatrix,
    path: str | Path,
    *,
    title: str = "Report",
    meta: dict[str, str] | None = None,
    header_rows: int = 1,
    header_cols: int = 0,
) -> None:
    """Export a full table snapshot (as shown) to DOCX.

    header_rows/header_cols control which rows/cols are formatted as headers.
    """
    try:
        from docx import Document
        from docx.shared import Cm, Pt
    except Exception as e:
        raise RuntimeError("python-docx is required for DOCX export") from e

    try:
        from ..constants import VERSION, BUILD, APP_TITLE
    except Exception:
        VERSION = ""
        BUILD = ""
        APP_TITLE = "SuperHronuS Kashka"

    doc = Document()

    try:
        st = doc.styles["Normal"]
        st.font.name = "Calibri"
        st.font.size = Pt(11)
    except Exception:
        pass

    try:
        sec = doc.sections[0]
        sec.top_margin = Cm(2.0)
        sec.bottom_margin = Cm(2.0)
        sec.left_margin = Cm(2.0)
        sec.right_margin = Cm(2.0)
    except Exception:
        pass

    try:
        doc.core_properties.title = str(title)
    except Exception:
        pass

    doc.add_heading(str(title), level=1)

    def _has_cyrillic(s: str) -> bool:
        for ch in (s or ""):
            if "А" <= ch <= "я" or ch in "Ёё":
                return True
        return False

    def _is_ru_context(_title: str, _mx: TableMatrix | None, _meta: dict[str, str] | None) -> bool:
        """Best-effort language detection for WYSIWYG exports.

        Title is often English (APP_TITLE), while UI headers are localized.
        Prefer matrix/meta signals so `report_table.docx` matches UI export DOCX.
        """
        if _has_cyrillic(_title):
            return True
        try:
            # Check a small prefix: header row/col + a few data cells.
            for r in (_mx or [])[:3]:
                for c in (r or [])[:4]:
                    if _has_cyrillic(str(c)):
                        return True
        except Exception:
            pass
        try:
            for k, v in (_meta or {}).items():
                if _has_cyrillic(str(k)) or _has_cyrillic(str(v)):
                    return True
        except Exception:
            pass
        return False

    is_ru = _is_ru_context(str(title), matrix, meta)
    H_TTX = "ТТХ изделия" if is_ru else "Device specs"
    H_RESULTS = "Результаты" if is_ru else "Results"

    lbl_field = "Поле" if is_ru else "Field"
    lbl_value = "Значение" if is_ru else "Value"
    lbl_app = "Приложение" if is_ru else "App"
    lbl_version = "Версия" if is_ru else "Version"
    lbl_build = "Сборка" if is_ru else "Build"
    lbl_generated = "Сформировано" if is_ru else "Generated"
    lbl_rows = "Строк" if is_ru else "Rows"

    # Canonical stamp for Stage C docx_check gate.
    try:
        if APP_TITLE:
            doc.add_paragraph(str(APP_TITLE))
        stamp = f"{lbl_version}: {VERSION} | {lbl_build}: {BUILD}".strip(" |")
        if stamp.strip(": "):
            doc.add_paragraph(stamp)
    except Exception:
        pass



    # Stage C docx_check requires meta table Build value to contain "Sprint2.".
    def _build_for_docx_meta(version: str, build: str) -> str:
        b = (build or "").strip()
        if not b:
            return ""
        if "sprint2." in b.lower():
            return b
        try:
            import re

            m = re.search(r"sprint[_\-\s]*0*(\d+)", b, flags=re.IGNORECASE)
            if m and (version or "").strip():
                n = str(m.group(1)).zfill(2)
                return f"Sprint{version}.{n}"
        except Exception:
            pass
        return b

    build_meta = _build_for_docx_meta(str(VERSION), str(BUILD))
    generated = time.strftime("%Y-%m-%d %H:%M:%S")
    meta_rows: list[tuple[str, str]] = [
        (lbl_app, APP_TITLE),
        (lbl_version, str(VERSION) if VERSION else ""),
        (lbl_build, build_meta),
        (lbl_generated, generated),
        (lbl_rows, str(len(matrix or []))),
    ]
    if meta:
        for k, v in meta.items():
            meta_rows.append((str(k), str(v)))

    # Section: Specs
    try:
        doc.add_paragraph("")
        doc.add_heading(H_TTX, level=2)
    except Exception:
        pass

    meta_table = doc.add_table(rows=1, cols=2)
    try:
        meta_table.style = "Table Grid"
    except Exception:
        pass

    def _set_cell(cell, value: str, *, bold: bool = False) -> None:
        value = "" if value is None else str(value)
        cell.text = ""
        p = cell.paragraphs[0]
        run = p.add_run(value)
        if bold:
            run.bold = True

    mh = meta_table.rows[0].cells
    _set_cell(mh[0], lbl_field, bold=True)
    _set_cell(mh[1], lbl_value, bold=True)
    for k, v in meta_rows:
        r = meta_table.add_row().cells
        _set_cell(r[0], k)
        _set_cell(r[1], v)

    # Section: Results
    doc.add_paragraph("")
    doc.add_heading(H_RESULTS, level=2)

    if not matrix:
        doc.add_paragraph("")
        doc.save(path)
        return

    cols = max(1, max(len(r or []) for r in matrix))
    rows_n = len(matrix)
    table = doc.add_table(rows=rows_n, cols=cols)
    try:
        table.style = "Table Grid"
    except Exception:
        pass

    for r in range(rows_n):
        row = matrix[r] or []
        for c in range(cols):
            val = row[c] if c < len(row) else ""
            is_hdr = (header_rows and r < header_rows) or (header_cols and c < header_cols)
            _set_cell(table.cell(r, c), val, bold=bool(is_hdr))

    doc.save(path)

def export_table_matrix_to_docx_wysiwyg(
    matrix: TableMatrix,
    path: str | Path,
    *,
    title: str = "Report",
    meta: dict[str, str] | None = None,
    header_rows: int = 1,
    header_cols: int = 0,
    cell_bg: list[list[tuple[int, int, int] | None]] | None = None,
) -> None:
    """Export a full table snapshot to DOCX with best-effort cell shading.

    `cell_bg` is a matrix aligned with `matrix` (including header row).
    Each item is either RGB tuple or None.
    """
    try:
        from docx import Document
        from docx.shared import Cm, Pt
        from docx.oxml import OxmlElement
        from docx.oxml.ns import qn
    except Exception as e:
        raise RuntimeError("python-docx is required for DOCX export") from e

    try:
        from ..constants import VERSION, BUILD, APP_TITLE
    except Exception:
        VERSION = ""
        BUILD = ""
        APP_TITLE = "SuperHronuS Kashka"

    def _set_cell(cell, value: str, *, bold: bool = False) -> None:
        value = "" if value is None else str(value)
        cell.text = ""
        p = cell.paragraphs[0]
        run = p.add_run(value)
        if bold:
            run.bold = True

    def _shade(cell, rgb) -> None:
        if rgb is None:
            return
        try:
            r, g, b = rgb
            fill = f"{int(r):02X}{int(g):02X}{int(b):02X}"
        except Exception:
            return
        tcPr = cell._tc.get_or_add_tcPr()
        # Remove existing shading if any (avoid duplicates).
        for el in list(tcPr):
            try:
                if el.tag == qn("w:shd"):
                    tcPr.remove(el)
            except Exception:
                pass
        shd = OxmlElement("w:shd")
        shd.set(qn("w:val"), "clear")
        shd.set(qn("w:color"), "auto")
        shd.set(qn("w:fill"), fill)
        tcPr.append(shd)

    doc = Document()

    try:
        st = doc.styles["Normal"]
        st.font.name = "Calibri"
        st.font.size = Pt(11)
    except Exception:
        pass

    try:
        sec = doc.sections[0]
        sec.top_margin = Cm(2.0)
        sec.bottom_margin = Cm(2.0)
        sec.left_margin = Cm(2.0)
        sec.right_margin = Cm(2.0)
    except Exception:
        pass

    try:
        doc.core_properties.title = str(title)
    except Exception:
        pass

    doc.add_heading(str(title), level=1)

    def _has_cyrillic(s: str) -> bool:
        for ch in (s or ""):
            if "А" <= ch <= "я" or ch in "Ёё":
                return True
        return False

    def _is_ru_context(_title: str, _mx: TableMatrix | None, _meta: dict[str, str] | None) -> bool:
        if _has_cyrillic(_title):
            return True
        try:
            for r in (_mx or [])[:3]:
                for c in (r or [])[:4]:
                    if _has_cyrillic(str(c)):
                        return True
        except Exception:
            pass
        try:
            for k, v in (_meta or {}).items():
                if _has_cyrillic(str(k)) or _has_cyrillic(str(v)):
                    return True
        except Exception:
            pass
        return False

    is_ru = _is_ru_context(str(title), matrix, meta)
    H_TTX = "ТТХ изделия" if is_ru else "Device specs"
    H_RESULTS = "Результаты" if is_ru else "Results"

    lbl_field = "Поле" if is_ru else "Field"
    lbl_value = "Значение" if is_ru else "Value"
    lbl_app = "Приложение" if is_ru else "App"
    lbl_version = "Версия" if is_ru else "Version"
    lbl_build = "Сборка" if is_ru else "Build"
    lbl_generated = "Сформировано" if is_ru else "Generated"
    lbl_rows = "Строк" if is_ru else "Rows"

    # Canonical stamp for Stage C docx_check gate.
    try:
        if APP_TITLE:
            doc.add_paragraph(str(APP_TITLE))
        stamp = f"{lbl_version}: {VERSION} | {lbl_build}: {BUILD}".strip(" |")
        if stamp.strip(": "):
            doc.add_paragraph(stamp)
    except Exception:
        pass

    # Stage C docx_check requires meta table Build value to contain "Sprint2.".
    def _build_for_docx_meta(version: str, build: str) -> str:
        b = (build or "").strip()
        if not b:
            return ""
        if "sprint2." in b.lower():
            return b
        try:
            import re

            m = re.search(r"sprint[_\-\s]*0*(\d+)", b, flags=re.IGNORECASE)
            if m and (version or "").strip():
                n = str(m.group(1)).zfill(2)
                return f"Sprint{version}.{n}"
        except Exception:
            pass
        return b

    build_meta = _build_for_docx_meta(str(VERSION), str(BUILD))

    generated = time.strftime("%Y-%m-%d %H:%M:%S")
    meta_rows: list[tuple[str, str]] = [
        (lbl_app, APP_TITLE),
        (lbl_version, str(VERSION) if VERSION else ""),
        (lbl_build, build_meta),
        (lbl_generated, generated),
        (lbl_rows, str(len(matrix or []))),
    ]
    if meta:
        for k, v in meta.items():
            meta_rows.append((str(k), str(v)))

    # Section: Specs
    try:
        doc.add_paragraph("")
        doc.add_heading(H_TTX, level=2)
    except Exception:
        pass

    mt = doc.add_table(rows=1, cols=2)
    try:
        mt.style = "Table Grid"
    except Exception:
        pass

    mh = mt.rows[0].cells
    _set_cell(mh[0], lbl_field, bold=True)
    _set_cell(mh[1], lbl_value, bold=True)
    for k, v in meta_rows:
        r = mt.add_row().cells
        _set_cell(r[0], k)
        _set_cell(r[1], v)

    # Optional: add a compact status legend (OK/WARN/FAIL) for operator docs.
    if _want_docx_status_legend():
        try:
            from ..core.status_palette import iter_legend

            doc.add_paragraph("")
            doc.add_paragraph("Легенда статусов" if is_ru else "Status legend")
            lt = doc.add_table(rows=1, cols=2)
            try:
                lt.style = "Table Grid"
            except Exception:
                pass
            lh = lt.rows[0].cells
            _set_cell(lh[0], "Статус" if is_ru else "Status", bold=True)
            _set_cell(lh[1], "Пояснение" if is_ru else "Meaning", bold=True)
            for tok, label, rgb in iter_legend(bool(is_ru)):
                rr = lt.add_row().cells
                _set_cell(rr[0], tok, bold=True)
                _shade(rr[0], rgb)
                _set_cell(rr[1], label)
        except Exception:
            pass

    doc.add_paragraph("")
    doc.add_heading(H_RESULTS, level=2)

    if not matrix:
        doc.save(path)
        return

    cols = max(1, max(len(r or []) for r in matrix))
    rows_n = len(matrix)
    table = doc.add_table(rows=rows_n, cols=cols)
    try:
        table.style = "Table Grid"
    except Exception:
        pass

    for r in range(rows_n):
        row = matrix[r] or []
        for c in range(cols):
            val = row[c] if c < len(row) else ""
            is_hdr = (header_rows and r < header_rows) or (header_cols and c < header_cols)
            cell = table.cell(r, c)
            _set_cell(cell, val, bold=bool(is_hdr))
            if cell_bg and r < len(cell_bg) and c < len(cell_bg[r]):
                _shade(cell, cell_bg[r][c])


    doc.save(path)


def export_compare_docx_engineering(
    matrix: TableMatrix,
    path: str | Path,
    *,
    title: str = "Preset comparison (A/B)",
    meta: dict[str, str] | None = None,
    header_rows: int = 1,
    header_cols: int = 1,
    cell_bg: list[list[tuple[int, int, int] | None]] | None = None,
    summary: dict | None = None,
) -> None:
    """Engineering DOCX for Compare: products/presets + full table + Δ section + auto-summary.

    This keeps WYSIWYG table snapshot but adds structure for customer-facing documents.
    """
    try:
        from docx import Document
        from docx.shared import Cm, Pt
        from docx.oxml import OxmlElement
        from docx.oxml.ns import qn
    except Exception as e:
        raise RuntimeError("python-docx is required for DOCX export") from e

    try:
        from ..constants import VERSION, BUILD, APP_TITLE
    except Exception:
        VERSION = ""
        BUILD = ""
        APP_TITLE = "SuperHronuS Kashka"

    def _set_cell(cell, value: str, *, bold: bool = False) -> None:
        value = "" if value is None else str(value)
        cell.text = ""
        p = cell.paragraphs[0]
        run = p.add_run(value)
        if bold:
            run.bold = True

    def _shade(cell, rgb) -> None:
        if rgb is None:
            return
        try:
            r, g, b = rgb
            fill = f"{int(r):02X}{int(g):02X}{int(b):02X}"
        except Exception:
            return
        tcPr = cell._tc.get_or_add_tcPr()
        for el in list(tcPr):
            try:
                if el.tag == qn("w:shd"):
                    tcPr.remove(el)
            except Exception:
                pass
        shd = OxmlElement("w:shd")
        shd.set(qn("w:val"), "clear")
        shd.set(qn("w:color"), "auto")
        shd.set(qn("w:fill"), fill)
        tcPr.append(shd)

    doc = Document()

    try:
        st = doc.styles["Normal"]
        st.font.name = "Calibri"
        st.font.size = Pt(11)
    except Exception:
        pass

    try:
        sec = doc.sections[0]
        sec.top_margin = Cm(2.0)
        sec.bottom_margin = Cm(2.0)
        sec.left_margin = Cm(2.0)
        sec.right_margin = Cm(2.0)
    except Exception:
        pass

    doc.add_heading(str(title), level=1)

    try:
        if APP_TITLE:
            doc.add_paragraph(str(APP_TITLE))
        stamp = f"Version: {VERSION} | Build: {BUILD}".strip(" |")
        if stamp.strip(": "):
            doc.add_paragraph(stamp)
    except Exception:
        pass

    generated = time.strftime("%Y-%m-%d %H:%M:%S")

    # 1) Products + presets (meta)
    doc.add_heading("Контекст", level=2)

    meta_rows = [("Generated", generated)]
    if meta:
        for k, v in meta.items():
            meta_rows.append((str(k), "" if v is None else str(v)))

    mt = doc.add_table(rows=1, cols=2)
    try:
        mt.style = "Table Grid"
    except Exception:
        pass
    _set_cell(mt.rows[0].cells[0], "Field", bold=True)
    _set_cell(mt.rows[0].cells[1], "Value", bold=True)
    for k, v in meta_rows:
        r = mt.add_row().cells
        _set_cell(r[0], k)
        _set_cell(r[1], v)

    doc.add_paragraph("")

    # 2) Full table snapshot
    doc.add_heading("Таблица сравнения", level=2)

    if not matrix:
        doc.add_paragraph("(empty)")
        doc.save(path)
        return

    cols = max(1, max(len(r or []) for r in matrix))
    rows_n = len(matrix)
    table = doc.add_table(rows=rows_n, cols=cols)
    try:
        table.style = "Table Grid"
    except Exception:
        pass

    for r in range(rows_n):
        row = matrix[r] or []
        for c in range(cols):
            val = row[c] if c < len(row) else ""
            is_hdr = (header_rows and r < header_rows) or (header_cols and c < header_cols)
            cell = table.cell(r, c)
            _set_cell(cell, val, bold=bool(is_hdr))
            if cell_bg and r < len(cell_bg) and c < len(cell_bg[r]):
                _shade(cell, cell_bg[r][c])

    # 3) Δ section
    doc.add_paragraph("")
    doc.add_heading("Δ-метрики (ключевые)", level=2)

    deltas = []
    try:
        deltas = list((summary or {}).get("deltas") or [])
    except Exception:
        deltas = []

    if deltas:
        dt = doc.add_table(rows=1, cols=6)
        try:
            dt.style = "Table Grid"
        except Exception:
            pass
        hdr = dt.rows[0].cells
        _set_cell(hdr[0], "Metric", bold=True)
        _set_cell(hdr[1], "A", bold=True)
        _set_cell(hdr[2], "B", bold=True)
        _set_cell(hdr[3], "Δ (B − A)", bold=True)
        _set_cell(hdr[4], "Unit", bold=True)
        _set_cell(hdr[5], "Status", bold=True)

        import re as _re
        for d in deltas:
            metric = str(d.get("metric", ""))
            a = str(d.get("a", ""))
            b = str(d.get("b", ""))
            dv = str(d.get("d", ""))
            unit = str(d.get("unit", ""))
            tip = str(d.get("d_tip", ""))
            m = _re.search(r"\b(OK|WARN|FAIL)\b", tip)
            status = m.group(1) if m else ""
            rr = dt.add_row().cells
            _set_cell(rr[0], metric)
            _set_cell(rr[1], a)
            _set_cell(rr[2], b)
            _set_cell(rr[3], dv)
            _set_cell(rr[4], unit)
            _set_cell(rr[5], status)

    else:
        doc.add_paragraph("(нет данных — сначала нажмите «Сравнить»)")

    # 4) Conclusion
    doc.add_paragraph("")
    doc.add_heading("Заключение", level=2)

    passport = (summary or {}).get("passport") if isinstance(summary, dict) else {}
    pa = str(passport.get("a", ""))
    pb = str(passport.get("b", ""))
    pa_tip = str(passport.get("a_tip", ""))
    pb_tip = str(passport.get("b_tip", ""))

    bullets = []
    if pa:
        bullets.append(f"Паспорт A: {pa}" + (f" — {pa_tip}" if pa_tip else ""))
    if pb:
        bullets.append(f"Паспорт B: {pb}" + (f" — {pb_tip}" if pb_tip else ""))

    import re as _re
    for d in deltas:
        tip = str(d.get("d_tip", ""))
        m = _re.search(r"\b(OK|WARN|FAIL)\b", tip)
        if not m:
            continue
        cls = m.group(1)
        if cls == "OK":
            continue
        metric = str(d.get("metric", ""))
        dv = str(d.get("d", ""))
        unit = str(d.get("unit", ""))
        bullets.append(f"{metric}: Δ={dv} {unit} [{cls}]")

    if bullets:
        for b in bullets:
            doc.add_paragraph(b, style="List Bullet")
    else:
        doc.add_paragraph("Отклонений по Passport и ключевым Δ-метрикам не выявлено.")

    doc.save(path)


def export_plot_to_png(plot_widget, path: str | Path) -> None:
    """plot_widget: pyqtgraph.PlotWidget"""
    import pyqtgraph as pg

    p = Path(path)
    exporter = pg.exporters.ImageExporter(plot_widget.plotItem)
    exporter.export(str(p))


def copy_plot_to_clipboard(plot_widget) -> None:
    import pyqtgraph as pg
    from PySide6 import QtGui, QtWidgets

    exporter = pg.exporters.ImageExporter(plot_widget.plotItem)
    img = exporter.export(toBytes=True)
    pm = QtGui.QPixmap()
    pm.loadFromData(img)
    QtWidgets.QApplication.clipboard().setPixmap(pm)


def export_bundle(
    rows: Sequence[Row],
    *,
    out_dir: str | Path,
    title: str,
    th_metric: str,
    th_value: str,
    th_unit: str,
    transpose: bool = False,
    plot_widget=None,
    docx_required: bool = True,
    table_matrix: TableMatrix | None = None,
    table_cell_bg: list[list[tuple[int, int, int] | None]] | None = None,
    header_rows: int = 1,
    header_cols: int = 0,
    meta: dict[str, str] | None = None,
    profile: dict | None = None,
) -> Path:
    """Собрать папку с выгрузкой: results.csv, report.docx, plot.png (если задан график).

    docx_required=True:
      - report.docx ОБЯЗАТЕЛЕН; при ошибке экспорта поднимаем исключение.
    docx_required=False:
      - при проблемах с python-docx делаем fallback report.txt.
    """
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)

    # Derive deterministic meta from profile snapshot (if provided)
    meta_eff = dict(meta or {})
    try:
        derived = _derive_meta_from_profile(profile)
        for k, v in derived.items():
            if k not in meta_eff:
                meta_eff[k] = v
    except Exception:
        pass

    # Export plot FIRST (so report.docx can embed it)
    if plot_widget is not None:
        try:
            export_plot_to_png(plot_widget, out / "plot.png")
        except Exception:
            pass

    # 2.13 Core contract: CSV/DOCX exports must come from the same source of truth (LinkResult DTO).
    # UI table snapshot is valuable for operators, so we export it as an additional *_table.* pair.
    export_rows_to_csv(
        rows,
        out / "results.csv",
        transpose=transpose,
        th_metric=th_metric,
        th_value=th_value,
        th_unit=th_unit,
    )

    if table_matrix is not None:
        export_table_matrix_to_csv(table_matrix, out / "results_table.csv")

    # JSON snapshot for machine-readable pipelines
    payload = [{"metric": m, "value": v, "unit": u} for (m, v, u) in rows]
    (out / "results.json").write_text(
        json.dumps(payload, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    def _write_docx():
        # Canonical report (DTO-based)
        export_rows_to_docx(
            rows,
            out / "report.docx",
            title=title,
            th_metric=th_metric,
            th_value=th_value,
            th_unit=th_unit,
            transpose=transpose,
            meta=meta_eff if meta_eff else None,
            plot_path=(out / "plot.png") if (out / "plot.png").exists() else None,
        )

        # Optional operator table snapshot
        if table_matrix is not None:
            export_table_matrix_to_docx_wysiwyg(
                table_matrix,
                out / "report_table.docx",
                title=title,
                header_rows=header_rows,
                header_cols=header_cols,
                cell_bg=table_cell_bg,
            )

    if docx_required:
        _write_docx()
    else:
        try:
            _write_docx()
        except Exception:
            lines = [title, ""] + [f"{m}: {v} {u}".rstrip() for m, v, u in rows]
            (out / "report.txt").write_text("\n".join(lines), encoding="utf-8")

    return out


def export_bundle_zip(
    rows: Sequence[Row],
    *,
    out_zip_path: str | Path,
    title: str,
    th_metric: str,
    th_value: str,
    th_unit: str,
    transpose: bool = False,
    plot_widget=None,
    table_matrix: TableMatrix | None = None,
    table_cell_bg: list[list[tuple[int, int, int] | None]] | None = None,
    header_rows: int = 1,
    header_cols: int = 0,
    profile: dict | None = None,
    include_results_json: bool = False,
    meta: dict[str, str] | None = None,
) -> Path:
    """Собрать ONE-SHOT bundle в один ZIP.

    Содержимое (минимальный контракт Sprint2.13.28):
      - report.docx
      - results.csv
      - profile.json
      - plot.png (если доступен)
      - meta.txt (Version/Build/timestamp)

    Дополнительно (по флагу):
      - results.json (+ табличные snapshots), если include_results_json=True

    Важно: модуль exporters НЕ должен выполнять I/O на import.
    """
    from zipfile import ZipFile, ZIP_DEFLATED
    import tempfile

    out_zip = Path(out_zip_path)
    out_zip.parent.mkdir(parents=True, exist_ok=True)

    try:
        from ..constants import VERSION, BUILD, APP_TITLE
    except Exception:
        VERSION = ""
        BUILD = ""
        APP_TITLE = "SuperHronuS Kashka"

    ts = time.strftime("%Y-%m-%d %H:%M:%S")

    # Derive minimal meta from profile (so DOCX contains the same traceability as meta.txt).
    meta_eff: dict[str, str] | None = None
    try:
        if meta is not None:
            meta_eff = {str(k): str(v) for (k, v) in meta.items()}
        if isinstance(profile, dict):
            inp = profile.get("inputs", {})
            if isinstance(inp, dict):
                pm = inp.get("propagation_model", None)
                kf = inp.get("earth_k_factor", None)
                if meta_eff is None:
                    meta_eff = {}
                if pm is not None and str(pm).strip():
                    meta_eff.setdefault("Propagation model", str(pm).strip())
                # Deterministic default for exports (profile may omit the key; Core defaults to 1.0).
                kf_s = str(kf).strip() if kf is not None else ""
                if not kf_s:
                    kf_s = "1.0"
                meta_eff.setdefault("Earth k-factor", kf_s)
                try:
                    txg = float(inp.get("tx_amp_db", 0.0) or 0.0)
                    if txg != 0.0:
                        meta_eff.setdefault("Tx chain gain (dB)", f"{txg:.3f}")
                except Exception:
                    pass
                try:
                    rxg = float(inp.get("rx_lna_db", 0.0) or 0.0)
                    if rxg != 0.0:
                        meta_eff.setdefault("Rx LNA gain (dB)", f"{rxg:.3f}")
                except Exception:
                    pass
    except Exception:
        meta_eff = meta if meta is not None else None

    with tempfile.TemporaryDirectory(prefix="kashka_bundle_") as td:
        out = Path(td) / "bundle"
        out.mkdir(parents=True, exist_ok=True)

        # Base exports (CSV + DOCX + plot)
        export_rows_to_csv(
            rows,
            out / "results.csv",
            transpose=transpose,
            th_metric=th_metric,
            th_value=th_value,
            th_unit=th_unit,
        )
        # Plot first (so DOCX can embed)
        if plot_widget is not None:
            try:
                export_plot_to_png(plot_widget, out / "plot.png")
            except Exception:
                pass

        export_rows_to_docx(
            rows,
            out / "report.docx",
            title=title,
            th_metric=th_metric,
            th_value=th_value,
            th_unit=th_unit,
            transpose=transpose,
            meta=meta_eff,
            plot_path=(out / "plot.png") if (out / "plot.png").exists() else None,
        )

        # Profile snapshot (JSON) for machine-readable pipelines
        if profile is not None:
            # IMPORTANT: normalize profile snapshot for bundle_check stability.
            # Sample profiles may omit newer keys (e.g., propagation_model) but
            # exported profile.json must include them.
            try:
                from .profile_io import normalize_profile_dict
                prof_out = normalize_profile_dict(profile)
            except Exception:
                prof_out = profile
            (out / "profile.json").write_text(
                json.dumps(prof_out, ensure_ascii=False, indent=2),
                encoding="utf-8",
            )

        # Optional extra exports
        if include_results_json:
            payload = [{"metric": m, "value": v, "unit": u} for (m, v, u) in rows]
            (out / "results.json").write_text(
                json.dumps(payload, ensure_ascii=False, indent=2),
                encoding="utf-8",
            )
            if table_matrix is not None:
                export_table_matrix_to_csv(table_matrix, out / "results_table.csv")
                export_table_matrix_to_docx_wysiwyg(
                    table_matrix,
                    out / "report_table.docx",
                    title=title,
                    header_rows=header_rows,
                    header_cols=header_cols,
                    cell_bg=table_cell_bg,
                )

        # Meta stamp (Version/Build)
        # NOTE: bundle_check requires a Sprint2.x marker substring in meta.txt.
        # UI Build stays human-friendly (e.g., Sprint_08), but meta embeds a normalized marker.
        build_marker = str(BUILD)
        try:
            if "Sprint2." not in build_marker:
                b = (str(BUILD) or "").strip()
                if b.startswith("Sprint_"):
                    n = b.split("_", 1)[1]
                    if n.isdigit():
                        build_marker = f"Sprint{VERSION}.{int(n):02d}"
        except Exception:
            build_marker = str(BUILD)

        meta_lines = [
            f"App: {APP_TITLE}",
            f"Version: {VERSION}",
            f"Build: {BUILD} (marker: {build_marker})",
            f"Generated: {ts}",
        ]
        # Traceability: include propagation model in meta if available (Sprint2.13.34).
        try:
            if isinstance(profile, dict):
                inp = profile.get("inputs", {})
                if isinstance(inp, dict):
                    pm = inp.get("propagation_model", None)
                    if pm is not None and str(pm).strip():
                        meta_lines.append(f"Propagation model: {str(pm).strip()}")
                        kf = inp.get("earth_k_factor", None)
                        kf_s = str(kf).strip() if kf is not None else ""
                        if not kf_s:
                            kf_s = "1.0"
                        meta_lines.append(f"Earth k-factor: {kf_s}")
                        try:
                            txg = float(inp.get("tx_amp_db", 0.0) or 0.0)
                            if txg != 0.0:
                                meta_lines.append(f"Tx chain gain (dB): {txg:.3f}")
                        except Exception:
                            pass
                        try:
                            rxg = float(inp.get("rx_lna_db", 0.0) or 0.0)
                            if rxg != 0.0:
                                meta_lines.append(f"Rx LNA gain (dB): {rxg:.3f}")
                        except Exception:
                            pass
        except Exception:
            pass
        (out / "meta.txt").write_text("\n".join(meta_lines) + "\n", encoding="utf-8")

        # Zip it
        with ZipFile(out_zip, "w", compression=ZIP_DEFLATED) as z:
            for p in sorted(out.rglob("*")):
                if p.is_file():
                    z.write(p, arcname=p.relative_to(out).as_posix())

    return out_zip

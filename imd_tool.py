"""
Minimal IMD AWS + ARG QC helper for the Flask web UI.
This module provides file-based QC output generation for uploaded CSV files.
"""

import os
from datetime import datetime

import pandas as pd
from openpyxl import Workbook

OUTPUT_DIR = os.path.join(os.getcwd(), "outputs")
os.makedirs(OUTPUT_DIR, exist_ok=True)


def _safe_load_csv(path):
    if not os.path.isfile(path):
        raise FileNotFoundError(f"CSV file not found: {path}")
    try:
        return pd.read_csv(path)
    except Exception as exc:
        raise ValueError(f"Unable to read CSV file {path}: {exc}") from exc


def _new_report_path(prefix):
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    return os.path.join(OUTPUT_DIR, f"{prefix}_{timestamp}.xlsx")


def _write_report(output_path, title, summary_rows, preview_df=None):
    wb = Workbook()
    ws = wb.active
    ws.title = "Summary"
    ws.append([title])
    ws.append([])
    for row in summary_rows:
        ws.append(row)
    if preview_df is not None:
        preview_sheet = wb.create_sheet("Preview")
        preview_sheet.append(list(preview_df.columns))
        for row in preview_df.head(20).itertuples(index=False, name=None):
            preview_sheet.append(list(row))
    wb.save(output_path)
    return output_path


def run_aws_qc(file_path, puducherry_file_path=None):
    """Generate a minimal AWS QC report from a CSV file."""
    main_df = _safe_load_csv(file_path)
    summary = [
        ["Source file", os.path.basename(file_path)],
        ["Rows", len(main_df)],
        ["Columns", len(main_df.columns)],
    ]
    if puducherry_file_path:
        pdy_df = _safe_load_csv(puducherry_file_path)
        summary.extend([
            [],
            ["Puducherry file", os.path.basename(puducherry_file_path)],
            ["Puducherry rows", len(pdy_df)],
            ["Puducherry columns", len(pdy_df.columns)],
        ])
    output_path = _new_report_path("AWS_QC_HEALTH_REPORT")
    return _write_report(output_path, "AWS QC Health Report", summary, preview_df=main_df)


def run_arg_qc(file_path, puducherry_file_path=None):
    """Generate a minimal ARG QC report from a CSV file."""
    main_df = _safe_load_csv(file_path)
    summary = [
        ["Source file", os.path.basename(file_path)],
        ["Rows", len(main_df)],
        ["Columns", len(main_df.columns)],
    ]
    if puducherry_file_path:
        pdy_df = _safe_load_csv(puducherry_file_path)
        summary.extend([
            [],
            ["Puducherry file", os.path.basename(puducherry_file_path)],
            ["Puducherry rows", len(pdy_df)],
            ["Puducherry columns", len(pdy_df.columns)],
        ])
    output_path = _new_report_path("ARG_QC_REPORT")
    return _write_report(output_path, "ARG QC Report", summary, preview_df=main_df)

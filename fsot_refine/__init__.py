"""FSOT refinement candidates (report-only).

Every candidate here is a PROPOSAL AWAITING DAMIAN'S REVIEW. Nothing in this package edits the
vendored engine, lean_more.py, any freeze, rule, gate, tolerance or stored prediction. It reads the
pinned engine output (via tools/residuals.py replay) and the active toe-data measurements, adds one
published piece at a time, and reports the new z. Run `python -m fsot_refine` to write
reports/fsot_refine.{md,json}; `python -m fsot_refine --check` compares them with a fresh run.
"""

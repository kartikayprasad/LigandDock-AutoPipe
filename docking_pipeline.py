#!/usr/bin/env python3
"""
LigandDock-AutoPipe: End-to-end ligand preparation and AutoDock Vina batch docking pipeline.

Signature:
    Prepared and maintained by Dr. Kartikay Prasad
    GitHub: https://github.com/kartikayprasad

Reference learning material:
    Molecular Docking Course: Leading from Beginner to Advance
    https://www.udemy.com/course/molecular-docking-course-leading-from-beginner-to-advance/

Important note:
    Before running this pipeline, check your AutoDock Vina config file carefully.
    Confirm the grid center, grid box size, exhaustiveness, num_modes, receptor path assumptions,
    and whether the docking box correctly covers the intended binding pocket.
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import shutil
import subprocess
import sys
from dataclasses import dataclass, asdict
from datetime import datetime
from pathlib import Path
from typing import Iterable, Optional


@dataclass
class LigandRecord:
    ligand_input: str
    ligand_name: str
    prepared_ligand: str = ""
    docking_output: str = ""
    docking_log: str = ""
    conversion_status: str = "not_started"
    docking_status: str = "not_started"
    best_affinity_kcal_per_mol: Optional[float] = None
    error: str = ""


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="End-to-end ligand conversion and AutoDock Vina batch docking pipeline."
    )
    parser.add_argument("--ligand-list", required=True, help="Text file containing one ligand filename per line.")
    parser.add_argument("--input-format", required=True, help="Input ligand format, e.g. sdf, mol2, pdb.")
    parser.add_argument("--output-format", default="pdbqt", help="Prepared ligand output format. Default: pdbqt.")
    parser.add_argument("--receptor", required=True, help="Prepared receptor file, usually protein.pdbqt.")
    parser.add_argument("--config", required=True, help="AutoDock Vina config file.")
    parser.add_argument("--outdir", default="docking_results", help="Output directory. Default: docking_results.")
    parser.add_argument("--obabel", default="obabel", help="Open Babel executable name/path. Default: obabel.")
    parser.add_argument("--vina", default="vina", help="AutoDock Vina executable name/path. Default: vina.")
    parser.add_argument("--skip-conversion", action="store_true", help="Use ligands from ligand-list as already prepared ligands.")
    parser.add_argument("--overwrite", action="store_true", help="Overwrite existing outputs if present.")
    parser.add_argument("--dry-run", action="store_true", help="Print planned commands without executing them.")
    return parser.parse_args()


def ensure_executable(executable: str) -> None:
    if Path(executable).exists():
        return
    if shutil.which(executable) is None:
        raise FileNotFoundError(f"Executable not found: {executable}")


def read_ligand_list(ligand_list: Path) -> list[Path]:
    ligands: list[Path] = []
    with ligand_list.open("r", encoding="utf-8") as handle:
        for raw_line in handle:
            line = raw_line.strip()
            if not line or line.startswith("#"):
                continue
            ligands.append(Path(line))
    if not ligands:
        raise ValueError(f"No ligand entries found in {ligand_list}")
    return ligands


def create_output_dirs(outdir: Path) -> dict[str, Path]:
    folders = {
        "prepared_ligands": outdir / "prepared_ligands",
        "docking_outputs": outdir / "docking_outputs",
        "docking_logs": outdir / "docking_logs",
        "summaries": outdir / "summaries",
        "failed_jobs": outdir / "failed_jobs",
        "commands": outdir / "commands",
    }
    for folder in folders.values():
        folder.mkdir(parents=True, exist_ok=True)
    return folders


def run_command(command: list[str], dry_run: bool = False) -> subprocess.CompletedProcess[str]:
    if dry_run:
        print("DRY-RUN:", " ".join(command))
        return subprocess.CompletedProcess(command, 0, stdout="", stderr="")
    return subprocess.run(command, text=True, capture_output=True, check=False)


def convert_ligand(
    ligand_path: Path,
    input_format: str,
    output_format: str,
    output_path: Path,
    obabel: str,
    overwrite: bool,
    dry_run: bool,
) -> tuple[bool, str]:
    if output_path.exists() and not overwrite:
        return True, "existing_output_reused"
    command = [
        obabel,
        f"-i{input_format}",
        str(ligand_path),
        f"-o{output_format}",
        "-O",
        str(output_path),
        "--gen3d",
        "-d",
    ]
    result = run_command(command, dry_run=dry_run)
    if result.returncode != 0:
        return False, result.stderr.strip() or result.stdout.strip() or "Open Babel conversion failed"
    return True, "converted"


def dock_ligand(
    receptor: Path,
    ligand_path: Path,
    config: Path,
    output_path: Path,
    log_path: Path,
    vina: str,
    overwrite: bool,
    dry_run: bool,
) -> tuple[bool, str]:
    if output_path.exists() and log_path.exists() and not overwrite:
        return True, "existing_output_reused"
    command = [
        vina,
        "--config",
        str(config),
        "--receptor",
        str(receptor),
        "--ligand",
        str(ligand_path),
        "--out",
        str(output_path),
        "--log",
        str(log_path),
    ]
    result = run_command(command, dry_run=dry_run)
    if result.returncode != 0:
        return False, result.stderr.strip() or result.stdout.strip() or "Vina docking failed"
    return True, "docked"


def parse_vina_best_affinity(log_path: Path) -> Optional[float]:
    if not log_path.exists():
        return None
    text = log_path.read_text(encoding="utf-8", errors="ignore")
    # Typical Vina table starts with mode | affinity | dist from best mode.
    # We collect numeric affinity values from table-like rows and return the first/best mode score.
    for line in text.splitlines():
        stripped = line.strip()
        match = re.match(r"^\s*1\s+(-?\d+(?:\.\d+)?)\s+", stripped)
        if match:
            return float(match.group(1))
    # Fallback: collect all negative kcal/mol-like values and return the minimum.
    values = [float(x) for x in re.findall(r"(-?\d+\.\d+)", text)]
    negative_values = [v for v in values if v < 0]
    return min(negative_values) if negative_values else None


def write_csv(records: Iterable[LigandRecord], path: Path, ranked: bool = False) -> None:
    rows = list(records)
    if ranked:
        rows = sorted(
            rows,
            key=lambda r: (r.best_affinity_kcal_per_mol is None, r.best_affinity_kcal_per_mol or 9999),
        )
    fieldnames = list(asdict(rows[0]).keys()) if rows else list(LigandRecord("", "").__dict__.keys())
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        for record in rows:
            writer.writerow(asdict(record))


def write_run_report(records: list[LigandRecord], path: Path, args: argparse.Namespace) -> None:
    successful_conversions = sum(r.conversion_status in {"converted", "existing_output_reused", "skipped"} for r in records)
    failed_conversions = sum(r.conversion_status == "failed" for r in records)
    successful_dockings = sum(r.docking_status in {"docked", "existing_output_reused"} for r in records)
    failed_dockings = sum(r.docking_status == "failed" for r in records)
    ranked = [r for r in records if r.best_affinity_kcal_per_mol is not None]
    ranked.sort(key=lambda r: r.best_affinity_kcal_per_mol)
    best = ranked[0] if ranked else None

    lines = [
        "LigandDock-AutoPipe Run Report",
        "================================",
        f"Run timestamp: {datetime.now().isoformat(timespec='seconds')}",
        "",
        "Signature:",
        "Prepared and maintained by Dr. Kartikay Prasad",
        "GitHub: https://github.com/kartikayprasad",
        "",
        "Config-file warning:",
        "Before running, always verify the AutoDock Vina config file: grid center, grid size, exhaustiveness,",
        "num_modes, and whether the docking box covers the intended binding pocket.",
        "",
        "Input parameters:",
        f"Ligand list: {args.ligand_list}",
        f"Input format: {args.input_format}",
        f"Output format: {args.output_format}",
        f"Receptor: {args.receptor}",
        f"Config: {args.config}",
        f"Output directory: {args.outdir}",
        "",
        "Processing summary:",
        f"Total ligand entries: {len(records)}",
        f"Successful conversions: {successful_conversions}",
        f"Failed conversions: {failed_conversions}",
        f"Successful dockings: {successful_dockings}",
        f"Failed dockings: {failed_dockings}",
        "",
    ]
    if best:
        lines.extend([
            "Best predicted ligand:",
            f"Ligand: {best.ligand_name}",
            f"Best affinity: {best.best_affinity_kcal_per_mol} kcal/mol",
            "",
        ])
    lines.extend([
        "Reference material:",
        "Molecular Docking Course: Leading from Beginner to Advance",
        "https://www.udemy.com/course/molecular-docking-course-leading-from-beginner-to-advance/",
    ])
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    args = parse_args()
    ligand_list = Path(args.ligand_list).resolve()
    receptor = Path(args.receptor).resolve()
    config = Path(args.config).resolve()
    outdir = Path(args.outdir).resolve()

    if not ligand_list.exists():
        raise FileNotFoundError(f"Ligand list not found: {ligand_list}")
    if not receptor.exists():
        raise FileNotFoundError(f"Receptor file not found: {receptor}")
    if not config.exists():
        raise FileNotFoundError(f"Config file not found: {config}")

    print("IMPORTANT: Check your AutoDock Vina config file before running this pipeline.")
    print("Confirm grid center, grid size, exhaustiveness, num_modes, and binding-pocket coverage.\n")

    if not args.skip_conversion:
        ensure_executable(args.obabel)
    ensure_executable(args.vina)

    folders = create_output_dirs(outdir)
    input_ligands = read_ligand_list(ligand_list)
    records: list[LigandRecord] = []

    for ligand in input_ligands:
        ligand_path = ligand if ligand.is_absolute() else (ligand_list.parent / ligand).resolve()
        ligand_name = ligand_path.stem
        record = LigandRecord(ligand_input=str(ligand_path), ligand_name=ligand_name)

        if not ligand_path.exists():
            record.conversion_status = "failed"
            record.docking_status = "failed"
            record.error = f"Ligand file not found: {ligand_path}"
            records.append(record)
            continue

        if args.skip_conversion:
            prepared_ligand = ligand_path
            record.prepared_ligand = str(prepared_ligand)
            record.conversion_status = "skipped"
        else:
            prepared_ligand = folders["prepared_ligands"] / f"{ligand_name}.{args.output_format}"
            record.prepared_ligand = str(prepared_ligand)
            ok, message = convert_ligand(
                ligand_path,
                args.input_format,
                args.output_format,
                prepared_ligand,
                args.obabel,
                args.overwrite,
                args.dry_run,
            )
            record.conversion_status = message if ok else "failed"
            if not ok:
                record.error = message
                records.append(record)
                continue

        docking_output = folders["docking_outputs"] / f"{ligand_name}_docking_output.pdbqt"
        docking_log = folders["docking_logs"] / f"{ligand_name}_logfile.txt"
        record.docking_output = str(docking_output)
        record.docking_log = str(docking_log)

        ok, message = dock_ligand(
            receptor,
            prepared_ligand,
            config,
            docking_output,
            docking_log,
            args.vina,
            args.overwrite,
            args.dry_run,
        )
        record.docking_status = message if ok else "failed"
        if not ok:
            record.error = message
        else:
            record.best_affinity_kcal_per_mol = parse_vina_best_affinity(docking_log)
        records.append(record)

    write_csv(records, folders["summaries"] / "docking_summary.csv", ranked=False)
    write_csv(records, folders["summaries"] / "ranked_docking_results.csv", ranked=True)
    write_run_report(records, folders["summaries"] / "run_report.txt", args)

    failed_conversions = [r.ligand_input for r in records if r.conversion_status == "failed"]
    failed_dockings = [r.ligand_input for r in records if r.docking_status == "failed"]
    (folders["failed_jobs"] / "failed_conversions.txt").write_text("\n".join(failed_conversions) + ("\n" if failed_conversions else ""), encoding="utf-8")
    (folders["failed_jobs"] / "failed_dockings.txt").write_text("\n".join(failed_dockings) + ("\n" if failed_dockings else ""), encoding="utf-8")

    manifest = {
        "pipeline": "LigandDock-AutoPipe",
        "timestamp": datetime.now().isoformat(timespec="seconds"),
        "arguments": vars(args),
        "records": [asdict(r) for r in records],
    }
    (folders["summaries"] / "run_manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")

    print(f"Pipeline completed. Results written to: {outdir}")
    print(f"Summary table: {folders['summaries'] / 'ranked_docking_results.csv'}")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise SystemExit(1)

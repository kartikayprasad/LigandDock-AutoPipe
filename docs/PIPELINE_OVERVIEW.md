# Pipeline Overview

```text
Ligand list
    ↓
Input validation
    ↓
Open Babel ligand conversion
    ↓
Prepared PDBQT ligands
    ↓
AutoDock Vina batch docking
    ↓
Docking outputs and logs
    ↓
Vina log parsing
    ↓
Docking summary CSV
    ↓
Ranked ligand table
    ↓
Run report and manifest
```

## Inputs

| Input | Description |
|---|---|
| `ligands.txt` | One ligand filename per line |
| Ligand files | Raw ligand files such as `.sdf`, `.mol2`, `.pdb`, or prepared `.pdbqt` |
| `protein.pdbqt` | Prepared receptor file |
| `config.txt` | AutoDock Vina docking configuration |

## Outputs

| Output folder | Contents |
|---|---|
| `prepared_ligands/` | Converted ligand files |
| `docking_outputs/` | Docked ligand pose files |
| `docking_logs/` | Vina log files |
| `summaries/` | CSV, JSON, and text reports |
| `failed_jobs/` | Failed conversion and docking lists |

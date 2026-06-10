# Tutorial: Running LigandDock-AutoPipe

This tutorial shows how to run the full ligand conversion and docking workflow.

## Step 1: Prepare receptor

Prepare your receptor in `.pdbqt` format using your preferred receptor-preparation workflow.

Example final receptor file:

```text
protein.pdbqt
```

## Step 2: Prepare ligands

Place all ligand files in one folder. Example:

```text
ligand1.sdf
ligand2.sdf
ligand3.sdf
```

Create a ligand list file:

```text
ligands.txt
```

Example content:

```text
ligand1.sdf
ligand2.sdf
ligand3.sdf
```

## Step 3: Prepare AutoDock Vina config file

Create `config.txt`.

Example:

```text
center_x = 10.5
center_y = 24.2
center_z = -3.8

size_x = 20
size_y = 20
size_z = 20

exhaustiveness = 8
num_modes = 10
energy_range = 3
```

Before running the pipeline, check this file carefully. The grid center and grid size must correspond to the biological binding pocket of interest.

## Step 4: Run dry-run check

```bash
python docking_pipeline.py \
  --ligand-list ligands.txt \
  --input-format sdf \
  --output-format pdbqt \
  --receptor protein.pdbqt \
  --config config.txt \
  --outdir docking_results \
  --dry-run
```

This checks the planned commands without running the actual conversion or docking jobs.

## Step 5: Run complete pipeline

```bash
python docking_pipeline.py \
  --ligand-list ligands.txt \
  --input-format sdf \
  --output-format pdbqt \
  --receptor protein.pdbqt \
  --config config.txt \
  --outdir docking_results
```

## Step 6: Check output

Open:

```text
docking_results/summaries/ranked_docking_results.csv
```

This file ranks ligands using the best predicted Vina affinity score.

## Step 7: Inspect docking poses

The docking pose files are present in:

```text
docking_results/docking_outputs/
```

Use PyMOL, Discovery Studio Visualizer, ChimeraX, or another molecular visualization tool to inspect binding poses.

## Step 8: Report results

For a manuscript, thesis, or project report, include:

- Receptor PDB/source
- Receptor preparation method
- Ligand source
- Ligand preparation method
- Vina version
- Grid center and grid size
- Exhaustiveness
- Top-ranked ligands
- Binding interactions and pose inspection

## Common errors

### `Executable not found: obabel`

Open Babel is not installed or not available in your PATH.

### `Executable not found: vina`

AutoDock Vina is not installed or not available in your PATH. Use `--vina ./vina` if the executable is present in the current directory.

### No affinity found in output CSV

Check the corresponding Vina log file in:

```text
docking_results/docking_logs/
```

The docking may have failed, or the log format may differ from the expected Vina table.

---

# Running through Docker

Docker is recommended for users who want a reproducible environment without manually installing Open Babel and AutoDock Vina.

## Step 1: Build the image

```bash
docker build -t liganddock-autopipe:latest .
```

## Step 2: Prepare input files

Create a folder called `data`:

```bash
mkdir -p data
```

Place the following files inside it:

```text
ligands.txt
protein.pdbqt
config.txt
ligand1.sdf
ligand2.sdf
ligand3.sdf
```

## Step 3: Check config file

Before starting the pipeline, open `config.txt` and verify:

```text
center_x, center_y, center_z
size_x, size_y, size_z
exhaustiveness
num_modes
energy_range
```

The docking box should cover the intended binding pocket.

## Step 4: Run Docker command

```bash
docker run --rm \
  -v "$PWD/data:/data" \
  -v "$PWD/docking_results:/results" \
  liganddock-autopipe:latest \
  --ligand-list /data/ligands.txt \
  --input-format sdf \
  --output-format pdbqt \
  --receptor /data/protein.pdbqt \
  --config /data/config.txt \
  --outdir /results
```

## Step 5: Check output

The ranked result file will be available at:

```text
docking_results/summaries/ranked_docking_results.csv
```

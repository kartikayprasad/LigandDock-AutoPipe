# LigandDock-AutoPipe

**LigandDock-AutoPipe** is an end-to-end molecular docking automation pipeline for ligand format conversion, ligand preparation, AutoDock Vina batch docking, docking-log parsing, and ranked binding-affinity summary generation.

Prepared and maintained by **Dr. Kartikay Prasad**.

GitHub: <https://github.com/kartikayprasad>

## Scientific repo name suggestion

Recommended repository name:

```text
LigandDock-AutoPipe
```

Alternative names:

```text
VinaLigPrep-AutoDock
DockFlow-Vina
AutoDockBatch-Pro
LigandPrepVinaFlow
```

## What this pipeline does

The pipeline combines two common docking tasks into one reproducible workflow:

1. Converts raw ligand files such as `.sdf`, `.mol2`, or `.pdb` into docking-ready `.pdbqt` format using Open Babel.
2. Runs AutoDock Vina docking for each prepared ligand against a receptor.
3. Stores docking output files and log files in organized folders.
4. Parses Vina log files to extract best binding affinity values.
5. Generates ranked docking summary files.

## Important before running

Before starting the pipeline, check your AutoDock Vina `config.txt` file carefully.

Verify:

- `center_x`, `center_y`, `center_z`
- `size_x`, `size_y`, `size_z`
- `exhaustiveness`
- `num_modes`
- Whether the docking box covers the intended binding pocket
- Whether your receptor is already prepared in `.pdbqt` format

Incorrect grid-box parameters can make the docking results biologically meaningless even if the pipeline runs successfully.

## Reference learning material

This pipeline is associated with the following course material:

**Molecular Docking Course: Leading from Beginner to Advance**  
<https://www.udemy.com/course/molecular-docking-course-leading-from-beginner-to-advance/>

## Requirements

External software:

- Python 3.8+
- Open Babel / `obabel`
- AutoDock Vina / `vina`

Python packages:

- No mandatory third-party Python package is required.

## Installation

Clone the repository:

```bash
 git clone https://github.com/kartikayprasad/LigandDock-AutoPipe.git
 cd LigandDock-AutoPipe
```

Check Open Babel:

```bash
obabel -V
```

Check AutoDock Vina:

```bash
vina --help
```

If Vina is available as a local executable, you can pass its path using `--vina ./vina`.

## Input files

Minimum inputs:

```text
ligands.txt
protein.pdbqt
config.txt
ligand1.sdf
ligand2.sdf
ligand3.sdf
```

Example `ligands.txt`:

```text
ligand1.sdf
ligand2.sdf
ligand3.sdf
```

Example `config.txt`:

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

## Basic usage

```bash
python docking_pipeline.py \
  --ligand-list ligands.txt \
  --input-format sdf \
  --output-format pdbqt \
  --receptor protein.pdbqt \
  --config config.txt \
  --outdir docking_results
```

If your Vina executable is in the current folder:

```bash
python docking_pipeline.py \
  --ligand-list ligands.txt \
  --input-format sdf \
  --output-format pdbqt \
  --receptor protein.pdbqt \
  --config config.txt \
  --vina ./vina \
  --outdir docking_results
```

## Use already prepared `.pdbqt` ligands

```bash
python docking_pipeline.py \
  --ligand-list prepared_ligands.txt \
  --input-format pdbqt \
  --receptor protein.pdbqt \
  --config config.txt \
  --skip-conversion \
  --outdir docking_results
```

## Output structure

```text
docking_results/
├── prepared_ligands/
│   ├── ligand1.pdbqt
│   ├── ligand2.pdbqt
│   └── ligand3.pdbqt
│
├── docking_outputs/
│   ├── ligand1_docking_output.pdbqt
│   ├── ligand2_docking_output.pdbqt
│   └── ligand3_docking_output.pdbqt
│
├── docking_logs/
│   ├── ligand1_logfile.txt
│   ├── ligand2_logfile.txt
│   └── ligand3_logfile.txt
│
├── summaries/
│   ├── docking_summary.csv
│   ├── ranked_docking_results.csv
│   ├── run_manifest.json
│   └── run_report.txt
│
├── failed_jobs/
│   ├── failed_conversions.txt
│   └── failed_dockings.txt
│
└── commands/
```

## Main output files

| File | Description |
|---|---|
| `prepared_ligands/*.pdbqt` | Converted ligand files |
| `docking_outputs/*_docking_output.pdbqt` | Vina docking pose outputs |
| `docking_logs/*_logfile.txt` | Vina docking logs |
| `summaries/docking_summary.csv` | Full ligand-wise status summary |
| `summaries/ranked_docking_results.csv` | Ligands ranked by best affinity score |
| `summaries/run_report.txt` | Human-readable run report |
| `summaries/run_manifest.json` | Machine-readable run metadata |
| `failed_jobs/*.txt` | Failed conversion/docking entries |

## Notes on interpreting docking scores

AutoDock Vina reports predicted binding affinity in kcal/mol. More negative values generally indicate stronger predicted binding. However, docking scores are computational estimates and should not be interpreted as experimental binding constants. Results should be further validated using binding-site inspection, pose analysis, interaction profiling, molecular dynamics simulation, and experimental assays where applicable.

## Legacy scripts

The original two educational scripts are preserved in:

```text
legacy_scripts/
├── Automating_ligand_conversion.py
└── Docking_automation.py
```

The combined `docking_pipeline.py` script improves organization, error handling, output folder generation, log parsing, and report generation.

---

## Docker-based usage

A Docker image is provided so the pipeline can be run without manually installing Python, Open Babel, and AutoDock Vina on the host system.

### Build image

```bash
docker build -t liganddock-autopipe:latest .
```

### Folder structure for Docker run

Create a `data/` folder in the repository root and keep your receptor, config file, ligand list, and ligand files inside it:

```text
data/
├── ligands.txt
├── protein.pdbqt
├── config.txt
├── ligand1.sdf
├── ligand2.sdf
└── ligand3.sdf
```

Before running, check `config.txt` carefully. Confirm the grid center, grid box size, exhaustiveness, number of output modes, and binding-pocket coverage.

### Run image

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

### Docker Compose

```bash
docker compose up --build
```

More details are available in [`docs/DOCKER_USAGE.md`](docs/DOCKER_USAGE.md).

---

## How to push this project to GitHub

### 1. Open terminal inside the project folder

```bash
cd LigandDock-AutoPipe
```

### 2. Initialize Git

```bash
git init
```

### 3. Add all files

```bash
git add .
```

### 4. Commit files

```bash
git commit -m "Initial release of LigandDock-AutoPipe"
```

### 5. Rename branch to main

```bash
git branch -M main
```

### 6. Create a new GitHub repository

Recommended repository name:

```text
LigandDock-AutoPipe
```

Do not initialize the GitHub repo with README, `.gitignore`, or license if you are pushing this local project, because these files are already included.

### 7. Add GitHub remote

Replace `USERNAME` with your GitHub username:

```bash
git remote add origin https://github.com/USERNAME/LigandDock-AutoPipe.git
```

For your account, it would look like:

```bash
git remote add origin https://github.com/kartikayprasad/LigandDock-AutoPipe.git
```

### 8. Push to GitHub

```bash
git push -u origin main
```

If GitHub asks for a password, use a GitHub Personal Access Token, not your GitHub account password. If your repository contains GitHub Actions workflow files, the token must include `workflow` scope. This project currently does not require a workflow file.

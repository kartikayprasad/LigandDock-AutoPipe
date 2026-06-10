# Docker Usage

LigandDock-AutoPipe can be run inside Docker so users do not need to manually install Python, Open Babel, or AutoDock Vina on their local machine.

## Important configuration warning

Before running the pipeline, manually inspect your AutoDock Vina `config.txt` file. Confirm the grid center, grid box size, exhaustiveness, number of modes, and whether the docking box covers the intended receptor binding pocket.

## Build the Docker image

From the repository root:

```bash
docker build -t liganddock-autopipe:latest .
```

## Prepare input data

Create a local `data/` folder:

```bash
mkdir -p data
```

Place these files inside `data/`:

```text
data/
├── ligands.txt
├── protein.pdbqt
├── config.txt
├── ligand1.sdf
├── ligand2.sdf
└── ligand3.sdf
```

Example `ligands.txt`:

```text
ligand1.sdf
ligand2.sdf
ligand3.sdf
```

## Run with Docker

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

## Run with Docker Compose

```bash
docker compose up --build
```

Results will be written to:

```text
docking_results/
├── prepared_ligands/
├── docking_outputs/
├── docking_logs/
├── summaries/
├── failed_jobs/
└── commands/
```

## Check tool versions inside Docker

```bash
docker run --rm --entrypoint bash liganddock-autopipe:latest -lc "obabel -V && vina --help | head"
```

## Reference material

Molecular Docking Course: Leading from Beginner to Advance  
https://www.udemy.com/course/molecular-docking-course-leading-from-beginner-to-advance/

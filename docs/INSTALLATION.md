# Installation guide — Windows

This guide reflects the local Windows development setup. Confirm paths and dependency versions against the current source before using it on another machine.

## Prerequisites

- Windows 10 or 11
- Python 3.11 recommended
- Git
- Ollama installed and running
- Disk space for dependencies, model weights and the local vector index

## 1. Clone and create the environment

```powershell
git clone https://github.com/raniaelharch/UniMind-AI.git
cd UniMind-AI
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
```

## 2. Install dependencies

When `requirements.txt` is present:

```powershell
pip install -r requirements.txt
pip check
```

Keep this file synchronized with the tested local environment. Do not guess dependency versions.

## 3. Configure local model storage

The development computer used an external drive to avoid filling the system drive:

```powershell
$env:OLLAMA_MODELS = "E:\UniMind-AI\models"
ollama list
```

This setting applies to the current PowerShell session. Change it to a suitable path on another computer.

## 4. Verify a local language model

A small model used during development:

```powershell
ollama pull qwen3:0.6b
ollama list
```

Mistral was also available in the recorded development environment. Choose a model appropriate for available RAM, disk space and performance needs.

## 5. Verify embeddings

The development setup used a local `multilingual-e5-small` model and confirmed a vector dimension of 384. Ensure the configured model directory exists and is accessible.

## 6. Index documents

Run from the repository root:

```powershell
python -m backend.ingestion.run_indexing
```

Only process documents you are authorized to use. Keep large source PDFs and generated vector-store files out of Git unless publication is explicitly approved.

## 7. Launch Streamlit

Find the actual Streamlit entry point in the source tree, then run:

```powershell
streamlit run <actual-entry-point>.py
```

The placeholder must be replaced with the real file path. The exact entry point is intentionally not guessed here.

## Troubleshooting

### ModuleNotFoundError: No module named backend

Run the module from the project root:

```powershell
python -m backend.ingestion.run_indexing
```

Avoid launching a package module as a standalone script from inside its subdirectory.

### Ollama model unavailable

Check installed models and running model processes:

```powershell
ollama list
ollama ps
```

Pull the exact model expected by the application configuration.

### Not enough disk space

Keep model weights, virtual environments and local indexes on a drive with adequate free space. Update all configured paths consistently.

### Vector dimension mismatch

Use the embedding model and vector dimension expected by the current code. If the embedding model changes, rebuild the index through the ingestion pipeline.

## Reproducibility checklist

- [ ] Python version recorded
- [ ] Dependencies pinned
- [ ] Ollama model names recorded
- [ ] Embedding model and dimension recorded
- [ ] Corpus version recorded
- [ ] Indexing command tested from repository root
- [ ] Streamlit entry point verified

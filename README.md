<div align="center">

<img src="assets/unimind-logo.svg" alt="UniMind AI logo" width="160">

# UniMind AI
### Your intelligent, multilingual university companion

**A university-focused assistant powered by Hybrid Retrieval-Augmented Generation (RAG).**

[![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Interface-Streamlit-FF4B4B?logo=streamlit)](https://streamlit.io/)
[![RAG](https://img.shields.io/badge/AI-Hybrid%20RAG-7657D5)](#architecture)

</div>

---

## Overview

UniMind AI is an academic assistant designed to make university information easier to find and understand. It combines document retrieval with language-model generation so that responses can be grounded in an indexed university knowledge base.

The project is being developed around an EMSI-oriented document corpus and a multilingual experience. Its goal is to provide a conversational entry point for questions about academic programmes, institutional information, procedures and student resources.

> **Project notice:** UniMind AI is an independent student engineering project under active development. It is not an official EMSI service. Important information must be checked against the original source documents and the relevant university department.

## Key capabilities

- **Hybrid retrieval:** combines semantic and lexical signals to identify relevant passages.
- **Grounded generation:** retrieves supporting text before asking a language model to formulate an answer.
- **Multilingual direction:** designed for French, English, Arabic and Darija queries.
- **Local-first AI:** supports local embeddings and local language models through Ollama.
- **University knowledge base:** designed for institutional documents such as brochures, curriculum information and codes of conduct.
- **Modular pipeline:** separates ingestion, indexing, retrieval, generation and presentation.

Feature availability depends on the current source-code version.

## Architecture

```mermaid
flowchart TD
 A[University PDF documents] --> B[Document loading]
 B --> C[Text extraction and chunking]
 C --> D[Multilingual embeddings]
 C --> E[Lexical retrieval index]
 D --> F[(Qdrant vector store)]
 E --> G[Hybrid retrieval]
 F --> G
 H[Student question] --> G
 G --> I[Relevant passages]
 I --> J[Local LLM through Ollama]
 J --> K[Grounded answer]
 K --> L[Streamlit interface]
```

### Technology stack

| Layer | Technology / approach |
|---|---|
| Language | Python |
| Interface | Streamlit |
| Document ingestion | PDF extraction and text chunking |
| Embeddings | Multilingual E5-small; 384-dimensional vectors verified locally |
| Vector store | Qdrant |
| Retrieval | Hybrid semantic and lexical search |
| Local inference | Ollama |
| Models tested locally | qwen3:0.6b and mistral:latest |

## Getting started

### Prerequisites

- Windows 10/11 or a supported Python environment
- Python 3.11 recommended for the current development setup
- Git
- Ollama for local language-model inference
- Disk space for dependencies, models and the local index

### Windows installation

Clone the repository:

```powershell
git clone https://github.com/raniaelharch/UniMind-AI.git
cd UniMind-AI
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
```

When the dependency file is present, install it with:

```powershell
pip install -r requirements.txt
pip check
```

Verify Ollama and the local model:

```powershell
ollama list
ollama pull qwen3:0.6b
```

The development computer stored Ollama models outside the system drive:

```powershell
$env:OLLAMA_MODELS = "E:\UniMind-AI\models"
```

Change this path on other computers. Embedding-model and Qdrant paths must also match the current application configuration.

### Index the document corpus

From the repository root, with the virtual environment active:

```powershell
python -m backend.ingestion.run_indexing
```

This module-based indexing command was verified during development.

### Launch the interface

The Streamlit entry-point filename must match the actual source tree. For example:

```powershell
streamlit run app.py
```

Replace `app.py` with the real entry point if it has a different name or location. Confirm the final command from the actual source tree.

## Project structure

The following ingestion modules were confirmed during development:

```text
UniMind-AI/
├── backend/
│   └── ingestion/
│       ├── document_loader.py
│       ├── text_splitter.py
│       ├── indexing_pipeline.py
│       └── run_indexing.py
├── assets/
│   └── unimind-logo.svg
├── docs/
│   ├── ARCHITECTURE.md
│   ├── INSTALLATION.md
│   └── DATA_AND_PRIVACY.md
├── README.md
├── CONTRIBUTING.md
└── .gitignore
```

This is a documentation overview, not a claim that every application file has already been published.

## Roadmap

- [x] Set up the local Python environment
- [x] Extract text from initial university PDF documents
- [x] Configure multilingual local embeddings
- [x] Build the first Qdrant-backed index
- [x] Verify the hybrid retrieval pipeline
- [ ] Publish the complete application source and tested dependency file
- [ ] Add verified interface screenshots and an end-to-end demo
- [ ] Expand the document corpus and source metadata
- [ ] Add automated retrieval and answer-grounding tests
- [ ] Improve evaluation, observability and deployment documentation

## Responsible use

- Verify important academic or administrative information in the original document.
- Do not upload confidential student records or restricted institutional documents without authorization.
- Never commit API keys, credentials, private documents, model weights or local vector databases.
- If the indexed sources do not support an answer, the assistant should make that limitation clear.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for the contribution workflow.

<div align="center">

**UniMind AI — Connecting students to knowledge.**

Built as an academic AI engineering project.

</div>

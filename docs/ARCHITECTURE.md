# UniMind AI — Technical architecture

## Purpose

UniMind AI is a university-oriented assistant using Retrieval-Augmented Generation (RAG) to answer questions from a curated collection of institutional documents.

## Processing flow

1. Load university documents.
2. Extract and normalize text.
3. Split text into passages.
4. Generate multilingual embeddings.
5. Store vectors and metadata in Qdrant.
6. Combine semantic retrieval with lexical matching.
7. Provide selected passages to a language model.
8. Return an answer through the user interface.

## Ingestion pipeline

The following package modules were present and successfully imported during development:

- `backend/ingestion/document_loader.py`
- `backend/ingestion/text_splitter.py`
- `backend/ingestion/indexing_pipeline.py`
- `backend/ingestion/run_indexing.py`

Verified indexing command from the project root:

```powershell
python -m backend.ingestion.run_indexing
```

The initial corpus included university brochure and curriculum PDFs, plus a code-of-conduct document. Confirm the current corpus directory before each indexing run.

## Embedding layer

The local development environment successfully loaded a multilingual E5-small embedding model with vector dimension **384**.

Use the same embedding model and preprocessing conventions for document indexing and query embedding. Changing the embedding model may require rebuilding the vector collection.

## Retrieval layer

- **Semantic retrieval** finds passages with related meaning even when wording differs.
- **Lexical retrieval** helps match exact terms, names and expressions.
- **Hybrid retrieval** combines both signals to improve candidate selection.

Qdrant is the vector-store component. Collection names and storage paths must be read from the current configuration.

## Generation layer

Ollama provides local inference in the development environment. Models available during recorded local tests included `qwen3:0.6b` and `mistral:latest`.

Retrieved passages should be passed as context. The assistant should disclose uncertainty when the indexed documents do not contain sufficient evidence.

## Interface

The application interface is built with Streamlit. Confirm the actual entry-point filename from the source tree before documenting a final launch command.

## Evaluation plan

| Dimension | Evaluation question |
|---|---|
| Retrieval relevance | Are retrieved passages relevant to the query? |
| Source coverage | Does the corpus contain the answer? |
| Grounding | Is each factual claim supported by a retrieved passage? |
| Multilingual behavior | Does retrieval work for French, English and Arabic queries? |
| Abstention | Does the assistant admit when evidence is missing? |
| Robustness | Does it handle misspellings and ambiguous wording? |
| Latency | Is the system responsive on target hardware? |

Maintain a versioned test set with expected source documents and expected answer points.

## Design principles

- Prefer indexed evidence over unsupported model knowledge.
- Preserve metadata so answers can be traced to source documents.
- Keep ingestion, retrieval, generation and presentation modular.
- Make local model and storage paths configurable.
- Never commit secrets or private student records.

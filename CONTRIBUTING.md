# Contributing to UniMind AI

Thank you for helping improve UniMind AI.

## Workflow

1. Discuss substantial changes with the project maintainers.
2. Create a focused branch for your work.
3. Keep changes small and explain their purpose.
4. Test affected ingestion, retrieval or interface behavior.
5. Open a pull request with a clear summary and test notes.

## Engineering guidelines

- Keep ingestion, retrieval, generation and interface code modular.
- Avoid hard-coded machine-specific paths.
- Do not commit model weights, local indexes, secrets or restricted documents.
- Preserve source metadata and traceability.
- Prefer evidence-grounded answers and explicit uncertainty.
- Update documentation when commands, models or configuration change.

## Pull request checklist

- [ ] The change has a clear purpose.
- [ ] Relevant tests or manual checks have been performed.
- [ ] No secrets or private data are included.
- [ ] Documentation is updated where needed.
- [ ] New dependencies are justified and recorded.

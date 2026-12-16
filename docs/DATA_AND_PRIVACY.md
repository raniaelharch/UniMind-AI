# Data handling and privacy

UniMind AI retrieves passages from university documents to support responses. The quality and safe use of the assistant depend on the provenance and permitted use of those documents.

## Document sources

The early development corpus included public-facing university material such as a school brochure, curriculum information and a code-of-conduct document.

Before adding a document:

1. Confirm that it is authentic and current.
2. Confirm that its use and redistribution are permitted.
3. Record its title, issuing organization and publication or update date when available.
4. Preserve a traceable source reference in indexed metadata.
5. Re-index after approved updates.

## Personal and confidential information

Do not commit or index these materials without explicit authorization and an appropriate legal and security basis:

- Student records, grades or disciplinary records
- Identity documents, phone numbers, private email addresses or home addresses
- Staff-only documents or internal procedures
- Credentials, API keys, access tokens or passwords
- Confidential research or commercial information

## Local storage

Local model files and vector indexes may contain copies or derived representations of source documents. Treat source corpora, vector databases, caches and logs as data assets.

Keep local data directories out of version control unless their content is intentionally approved for public release.

## Answer reliability

- Verify important academic or administrative information against the original source.
- Distinguish source-backed information from general explanation.
- If indexed documents do not support an answer, say so.
- Do not present generated text as an official university decision or policy.

## Public repository checklist

- [ ] No secrets or credentials
- [ ] No private or restricted documents
- [ ] No personal data
- [ ] No model weights or large generated files
- [ ] No local vector database files
- [ ] No logs containing user queries or document content

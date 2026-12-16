
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from backend.models.embedding_model import EmbeddingModel
from backend.retrieval.vector_store import VectorStore


def main():
    print("\n=== UNIMIND AI : TEST QDRANT ===")

    embedding_model = EmbeddingModel()

    documents = [
        "L'attestation de scolarité est délivrée par le service administratif.",
        "Les étudiants peuvent consulter leurs notes sur leur espace étudiant.",
        "Les demandes de stage PFE nécessitent une convention de stage."
    ]

    metadata = [
        {
            "institution": "EMSI",
            "category": "administration",
            "language": "fr"
        },
        {
            "institution": "EMSI",
            "category": "examens",
            "language": "fr"
        },
        {
            "institution": "EMSI",
            "category": "internship",
            "language": "fr"
        }
    ]

    vectors = embedding_model.encode_documents(documents)

    store = VectorStore(
        collection_name="unimind_test",
        vector_size=384
    )

    try:
        inserted = store.add_documents(
            documents,
            vectors,
            metadata
        )

        print("\nDocuments insérés :", inserted)
        print("Total dans la collection :", store.count_documents())

        question = "Comment obtenir mon attestation de scolarité ?"
        query_vector = embedding_model.encode_query(question)

        results = store.search(query_vector, limit=3)

        print("\n--- Résultats de recherche ---")

        for result in results:
            print("\nScore :", round(result.score, 4))
            print("Texte :", result.payload["text"])
            print("Catégorie :", result.payload["category"])

        print("\nTest Qdrant terminé.")

    finally:
        store.close()


if __name__ == "__main__":
    main()

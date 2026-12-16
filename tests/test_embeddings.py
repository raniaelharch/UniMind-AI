
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from backend.models.embedding_model import EmbeddingModel


def main():
    print("\n=== UNIMIND AI : TEST EMBEDDINGS ===")

    embedding_model = EmbeddingModel()

    questions = [
        "Comment obtenir une attestation de scolarité ?",
        "How can I obtain a certificate of enrollment?",
        "كيف يمكنني الحصول على شهادة التسجيل؟",
        "Chno khasni bach nakhod certificat de scolarité?"
    ]

    vectors = [
        embedding_model.encode_query(question)
        for question in questions
    ]

    print("\n--- Résultats des embeddings ---")

    for question, vector in zip(questions, vectors):
        norm = float((vector ** 2).sum() ** 0.5)

        print(f"\nQuestion : {question}")
        print(f"Dimension : {vector.shape}")
        print(f"Norme : {norm:.4f}")

    documents = [
        "L'attestation de scolarité est délivrée par le service administratif.",
        "Students can request an enrollment certificate from the administration."
    ]

    document_vectors = embedding_model.encode_documents(documents)

    print("\n--- Test des documents ---")
    print("Nombre de documents :", len(document_vectors))
    print("Dimensions :", document_vectors.shape)

    print("\nTest terminé.")


if __name__ == "__main__":
    main()

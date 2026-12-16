
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from backend.ingestion.document_loader import DocumentLoader
from backend.ingestion.text_splitter import TextSplitter


def main():
    print("\n=== UNIMIND AI : TEST INGESTION ===")

    sample_dir = PROJECT_ROOT / "data" / "raw" / "test"
    sample_dir.mkdir(parents=True, exist_ok=True)

    sample_file = sample_dir / "test_university.txt"

    sample_file.write_text(
        """
        Guide administratif universitaire

        Les étudiants peuvent demander une attestation de scolarité
        auprès du service administratif de leur établissement.

        Les demandes de stage PFE doivent être accompagnées
        d'une convention de stage validée par les responsables.

        Les résultats des examens sont communiqués par
        les services pédagogiques.
        """,
        encoding="utf-8"
    )

    loader = DocumentLoader()
    document = loader.load(sample_file)

    splitter = TextSplitter(chunk_size=250, overlap=40)
    chunks = splitter.split(document["text"])

    print("Document :", document["filename"])
    print("Caractères :", document["characters"])
    print("Nombre de passages :", len(chunks))

    for index, chunk in enumerate(chunks, start=1):
        print(f"\n--- Passage {index} ---")
        print(chunk)

    print("\nTest ingestion terminé.")


if __name__ == "__main__":
    main()

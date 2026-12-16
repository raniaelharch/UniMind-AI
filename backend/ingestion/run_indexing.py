
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from backend.ingestion.indexing_pipeline import IndexingPipeline


RAW_DIR = PROJECT_ROOT / "data" / "raw"

SUPPORTED = {
    ".pdf",
    ".docx",
    ".html",
    ".htm",
    ".txt"
}

# Anciens documents déplacés dans data/excluded.
# Leurs passages seront supprimés uniquement s'ils ne sont plus dans data/raw.
OBSOLETE_SOURCES = [
    "Universities/UH2C/Guide-etudiant-UH2C.pdf.pdf",
    "Universities/UIR/Reglement-UIR.pdf.pdf",
]


def main():

    print("\n" + "=" * 65)
    print("UNIMIND AI - INDEXATION DU CORPUS")
    print("=" * 65)

    if not RAW_DIR.exists():
        print("ERREUR : dossier data/raw introuvable.")
        return

    files = sorted([
        path.resolve()
        for path in RAW_DIR.rglob("*")
        if path.is_file()
        and path.suffix.lower() in SUPPORTED
        and not any(
            part.lower() in {"test", "tests", "__pycache__"}
            for part in path.parts
        )
    ])

    current_sources = {
        path.relative_to(RAW_DIR).as_posix()
        for path in files
    }

    if not files:
        print("Aucun document universitaire trouvé.")
        return

    print(f"\nDocuments détectés : {len(files)}")

    for index, path in enumerate(files, start=1):
        print(f"{index}. {path.name}")

    pipeline = IndexingPipeline()

    try:

        # 1. Nettoyage ciblé des anciens documents déplacés.
        print("\n--- NETTOYAGE DES ANCIENS PASSAGES ---")

        for source_path in OBSOLETE_SOURCES:

            if source_path in current_sources:
                print(f"Document encore présent : {source_path}")
                continue

            old_ids = pipeline.vector_store.get_point_ids_by_source_path(
                source_path
            )

            if old_ids:
                deleted = pipeline.vector_store.delete_points(old_ids)

                print(
                    f"Supprimés : {deleted} passages de {source_path}"
                )
            else:
                print(f"Aucun ancien passage : {source_path}")

        # 2. Indexation des documents actuels.
        print("\n--- INDEXATION DES DOCUMENTS ---")

        success = 0
        failed = 0
        total_chunks = 0

        for index, file_path in enumerate(files, start=1):

            print("\n" + "-" * 60)
            print(f"DOCUMENT {index}/{len(files)} : {file_path.name}")
            print("-" * 60)

            try:

                result = pipeline.index_file(file_path)

                print("Institution :", result["institution"])
                print("Catégorie :", result["category"])
                print("Langue :", result["language"])
                print("Caractères :", result["characters"])
                print("Passages :", result["chunks"])
                print("Points indexés :", result["indexed_points"])
                print(
                    "Anciennes versions supprimées :",
                    result["obsolete_points_deleted"]
                )

                success += 1
                total_chunks += result["chunks"]

            except Exception as error:

                failed += 1

                print(
                    f"ÉCHEC : {file_path.name} : {error}"
                )

        # 3. Bilan.
        print("\n" + "=" * 65)
        print("BILAN DE L'INDEXATION")
        print("=" * 65)

        print("Documents détectés :", len(files))
        print("Documents réussis :", success)
        print("Documents échoués :", failed)
        print("Nouveaux passages générés :", total_chunks)

        print(
            "Total de passages dans Qdrant :",
            pipeline.vector_store.count_documents()
        )

        print("\nINDEXATION TERMINÉE.")

    finally:
        pipeline.close()


if __name__ == "__main__":
    main()

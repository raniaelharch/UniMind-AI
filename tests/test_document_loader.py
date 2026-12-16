
from pathlib import Path
from backend.ingestion.document_loader import DocumentLoader


PDF_DIRECTORY = Path("data/raw")

loader = DocumentLoader()

pdf_files = sorted(PDF_DIRECTORY.rglob("*.pdf"))

print("=" * 75)
print("UNIMIND AI - AUDIT DE L'EXTRACTION PDF")
print("=" * 75)

for pdf_path in pdf_files:
    print(f"\nDOCUMENT : {pdf_path.name}")
    print("-" * 75)

    try:
        result = loader.load(pdf_path)

        text = result["text"]

        print("Statut       : SUCCÈS")
        print(f"Caractères   : {result['characters']}")
        print(f"Pages        : {text.count('[Page ')}")

        print("\nAPERÇU DU TEXTE :")
        print(text[:1200])

        print("\nCONTRÔLES :")
        print(
            "Texte espacé détecté :",
            bool(
                __import__("re").search(
                    r"\b(?:[A-Za-zÀ-ÿ]\s+){4,}[A-Za-zÀ-ÿ]\b",
                    text
                )
            )
        )

        print(
            "Caractères de remplacement :",
            text.count("\ufffd")
        )

        print(
            "Texte arabe présent :",
            any("\u0600" <= c <= "\u06ff" for c in text)
        )

    except Exception as error:
        print("ERREUR :", error)

print("\n" + "=" * 75)
print("AUDIT TERMINÉ")
print("=" * 75)

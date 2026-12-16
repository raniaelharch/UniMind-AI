
from pathlib import Path
from pypdf import PdfReader

pdf_path = Path(
    "data/raw/EMSI/Cursus-EMSI.pdf.pdf"
)

reader = PdfReader(str(pdf_path))

for page_number in [1, 2, 3]:
    if page_number >= len(reader.pages):
        continue

    page = reader.pages[page_number]

    print("\n" + "=" * 75)
    print(f"PAGE {page_number + 1} - EXTRACTION STANDARD")
    print("=" * 75)

    standard = page.extract_text() or ""
    print(standard[:2500])

    print("\n" + "=" * 75)
    print(f"PAGE {page_number + 1} - EXTRACTION LAYOUT")
    print("=" * 75)

    try:
        layout = page.extract_text(
            extraction_mode="layout"
        ) or ""

        print(layout[:2500])

    except Exception as error:
        print("Erreur extraction layout :", error)

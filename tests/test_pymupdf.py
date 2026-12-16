
from pathlib import Path
import fitz

pdf_path = Path(
    "data/raw/EMSI/Cursus-EMSI.pdf.pdf"
)

document = fitz.open(pdf_path)

print("=" * 75)
print("UNIMIND AI - TEST EXTRACTION PYMUPDF")
print("=" * 75)

for page_number in [1, 2, 3]:
    if page_number >= len(document):
        continue

    page = document[page_number]

    text = page.get_text("text", sort=True)

    print(f"\nPAGE {page_number + 1}")
    print("-" * 75)
    print(text[:3000])

    print("\nEXTRACTION BLOCS :")
    blocks = page.get_text("blocks", sort=True)

    for block in blocks[:5]:
        if len(block) > 4 and isinstance(block[4], str):
            print(block[4][:500])

document.close()

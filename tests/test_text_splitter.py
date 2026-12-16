
from backend.ingestion.text_splitter import TextSplitter


splitter = TextSplitter(chunk_size=1800, overlap=250)

sample = """
[Page 1]

CONDITIONS DE VALIDATION

La validation d'un semestre dépend des résultats obtenus par l'étudiant.
Les règles de compensation et les modalités de validation sont définies
par le règlement pédagogique de l'établissement.

[Page 2]

PROGRAMME DE FORMATION

Le programme comprend les mathématiques, l'informatique,
les systèmes intelligents et les bases de données.
""" + ("Contenu pédagogique détaillé. " * 200)

chunks = splitter.split(sample)

print("=" * 70)
print("TEST DU TEXT SPLITTER - UNIMIND AI")
print("=" * 70)

print(f"Nombre de chunks : {len(chunks)}")

for index, chunk in enumerate(chunks, start=1):
    print(f"\nCHUNK {index}")
    print("-" * 70)
    print(f"Caractères : {len(chunk)}")
    print(chunk[:500])

    assert len(chunk) <= 1800, "Chunk trop long !"
    assert chunk.strip(), "Chunk vide !"

print("\nTous les contrôles sont passés.")

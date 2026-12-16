
from backend.retrieval.hybrid_search import HybridSearch


def main():
    engine = HybridSearch()

    try:
        questions = [
            "Quelles sont les conditions de validation ?",
            "How can a student validate a semester?",
            "ما هي شروط النجاح؟"
        ]

        for question in questions:
            print("\n" + "=" * 65)
            print("QUESTION :", question)

            results = engine.search(
                question=question,
                top_k=3
            )

            for index, result in enumerate(results, start=1):
                print(f"\nSOURCE {index}")
                print("Document :", result["metadata"].get("filename"))
                print("Score :", result["score"])
                print("Extrait :", result["text"][:400])

    finally:
        engine.close()


if __name__ == "__main__":
    main()

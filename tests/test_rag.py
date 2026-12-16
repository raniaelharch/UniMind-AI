
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from backend.rag.rag_engine import RAGEngine


def main():
    rag = RAGEngine()

    try:
        question = "Quelles formations propose l'EMSI ?"

        print("\nQUESTION :", question)

        result = rag.ask(
            question=question,
            institution="EMSI",
            top_k=5
        )

        print("\n=== REPONSE UNIMIND AI ===")
        print(result["answer"])

        print("\n=== SOURCES ===")

        for source in result["sources"]:
            print("\nDocument :", source["document"])
            print("Institution :", source["institution"])
            print("Page :", source["page"])
            print("Score :", source["score"])

    finally:
        rag.close()


if __name__ == "__main__":
    main()

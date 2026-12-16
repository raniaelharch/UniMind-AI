
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from backend.models.ollama_client import OllamaClient


def main():
    ai = OllamaClient()

    print("\n=== UNIMIND AI : TEST DU LLM ===")

    status = ai.check_connection()
    print("\nConnexion :", status)

    if not status["connected"]:
        print("Erreur : Ollama n'est pas accessible.")
        return

    if not status["model_available"]:
        print("Erreur : Qwen3 n'est pas disponible.")
        return

    result = ai.generate(
        prompt="Explique le rôle d'un assistant universitaire IA.",
        system_prompt=(
            "Tu es UniMind AI, un assistant universitaire. "
            "Réponds clairement et en français."
        )
    )

    print("\nRéponse :")
    print(result["answer"])

    print("\nTemps :", result["duration_seconds"], "secondes")
    print("Tokens générés :", result["generated_tokens"])


if __name__ == "__main__":
    main()

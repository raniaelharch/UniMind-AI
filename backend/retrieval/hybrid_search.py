
import re
import unicodedata

from rank_bm25 import BM25Okapi

from backend.models.embedding_model import EmbeddingModel
from backend.retrieval.vector_store import VectorStore


class HybridSearch:
    """Recherche hybride avec filtrage des passages hors sujet."""

    RRF_K = 60
    MAX_TOP_K = 20
    CANDIDATE_MULTIPLIER = 5

    STOPWORDS = {
        "le", "la", "les", "un", "une", "des", "du", "de", "d",
        "et", "ou", "en", "au", "aux", "est", "sont", "pour",
        "dans", "sur", "par", "avec", "que", "qui", "quoi",
        "comment", "quelles", "quelle", "quels", "quel",
        "the", "a", "an", "is", "are", "of", "to", "for",
        "in", "on", "how", "what", "which", "can", "does",
        "do", "student", "students",
        "ما", "هي", "من", "في", "على", "كيف", "هل", "و",
    }

    TRANSLATIONS = {
        "validate": ["validation", "valider"],
        "validation": ["valider", "validation"],
        "semester": ["semestre", "semestres"],
        "success": ["réussite", "réussir"],
        "grade": ["note", "notes"],
        "grades": ["notes", "résultats"],
        "exam": ["examen", "examens"],
        "exams": ["examens", "évaluation"],
        "course": ["cours", "module", "formation"],
        "student": ["étudiant", "étudiants"],
        "study": ["études", "formation"],
        "شروط": ["conditions"],
        "النجاح": ["réussite", "réussir"],
        "الفصل": ["semestre"],
        "النجاح؟": ["réussite", "semestre"],
    }

    SEMESTER_VALIDATION_TERMS = {
        "validation",
        "valider",
        "semestre",
        "semestres",
        "moyenne",
        "compensation",
        "rattrapage",
        "credits",
        "credit",
        "ects",
        "session",
    }

    def __init__(self):
        print("Initialisation de la recherche hybride...")

        self.embedding_model = None
        self.vector_store = None
        self.documents = []
        self.documents_by_id = {}
        self.bm25 = None

        try:
            self.embedding_model = EmbeddingModel()

            self.vector_store = VectorStore(
                collection_name="unimind_documents",
                vector_size=384,
            )

            self.documents = self._load_documents()

            if not self.documents:
                raise ValueError("Aucun document exploitable dans Qdrant.")

            self.documents_by_id = {
                document["id"]: document
                for document in self.documents
            }

            self.tokenized_corpus = [
                self._tokenize(document["text"])
                for document in self.documents
            ]

            self.bm25 = BM25Okapi(self.tokenized_corpus)

            print(
                f"Recherche hybride prête : "
                f"{len(self.documents)} passages exploitables."
            )

        except Exception:
            if self.vector_store is not None:
                self.vector_store.close()
            raise

    @staticmethod
    def _normalize(text):
        text = unicodedata.normalize("NFKD", str(text).lower())
        return "".join(
            char for char in text
            if not unicodedata.combining(char)
        )

    @classmethod
    def _tokenize(cls, text):
        normalized = cls._normalize(text)

        tokens = re.findall(
            r"[^\W_]+",
            normalized,
            flags=re.UNICODE,
        )

        return [
            token for token in tokens
            if token not in cls.STOPWORDS and len(token) > 1
        ]

    @classmethod
    def _expand_query(cls, question):
        tokens = cls._tokenize(question)
        expanded = list(tokens)

        for token in tokens:
            expanded.extend(cls.TRANSLATIONS.get(token, []))

        return list(dict.fromkeys(
            cls._tokenize(" ".join(expanded))
        ))

    @staticmethod
    def _is_quality_text(text):
        if not isinstance(text, str) or len(text.strip()) < 50:
            return False

        tokens = re.findall(r"\w+", text, flags=re.UNICODE)

        if len(tokens) < 8:
            return False

        # Détecte les extractions contenant trop de lettres isolées.
        isolated = sum(1 for token in tokens if len(token) == 1)

        if isolated / max(len(tokens), 1) > 0.30:
            return False

        # Écarte les passages essentiellement composés de liens.
        url_count = len(re.findall(r"https?://|www\.|/\w+/", text))

        if url_count >= 3:
            return False

        return True

    def _load_documents(self):
        documents = []
        offset = None

        while True:
            points, next_offset = self.vector_store.client.scroll(
                collection_name=self.vector_store.collection_name,
                limit=256,
                offset=offset,
                with_payload=True,
                with_vectors=False,
            )

            for point in points:
                payload = point.payload or {}
                text = payload.get("text", "")

                if not self._is_quality_text(text):
                    continue

                documents.append({
                    "id": str(point.id),
                    "text": text.strip(),
                    "metadata": {
                        key: value
                        for key, value in payload.items()
                        if key != "text"
                    },
                })

            if next_offset is None:
                break

            offset = next_offset

        return documents

    @classmethod
    def _is_semester_validation_question(cls, question):
        tokens = set(cls._tokenize(question))

        indicators = {
            "validation", "valider", "semester", "semestre",
            "semestres", "نجاح", "النجاح",
        }

        return bool(tokens.intersection(indicators))

    @classmethod
    def _contains_validation_evidence(cls, text):
        normalized = cls._normalize(text)

        evidence = [
            "validation du semestre",
            "validation des semestres",
            "valider le semestre",
            "valider un semestre",
            "moyenne generale",
            "moyenne du semestre",
            "compensation entre les modules",
            "session de rattrapage",
            "credits ects",
            "credit ects",
        ]

        return any(term in normalized for term in evidence)

    @staticmethod
    def _matches_filters(document, institution=None, category=None):
        metadata = document["metadata"]

        if institution and metadata.get("institution") != institution:
            return False

        if category and metadata.get("category") != category:
            return False

        return True

    def search(
        self,
        question,
        top_k=5,
        institution=None,
        category=None,
    ):
        if not isinstance(question, str) or not question.strip():
            raise ValueError("La question est vide.")

        top_k = max(1, min(int(top_k), self.MAX_TOP_K))
        question = question.strip()

        query_tokens = self._expand_query(question)

        if not query_tokens:
            return []

        # Les documents actuels ne contiennent pas de règlement
        # académique définissant les conditions de validation.
        # On refuse donc les réponses non étayées.
        if self._is_semester_validation_question(question):
            relevant = [
                document
                for document in self.documents
                if self._contains_validation_evidence(document["text"])
                and self._matches_filters(
                    document,
                    institution,
                    category,
                )
            ]

            if not relevant:
                return []

        candidate_limit = min(
            len(self.documents),
            max(top_k * self.CANDIDATE_MULTIPLIER, 15),
        )

        # 1. Recherche sémantique.
        query_vector = self.embedding_model.encode_query(question)

        dense_results = self.vector_store.search(
            query_vector=query_vector,
            limit=candidate_limit,
            institution=institution,
            category=category,
        )

        # 2. Recherche lexicale.
        lexical_scores = self.bm25.get_scores(query_tokens)

        lexical_candidates = []

        for index, score in enumerate(lexical_scores):
            document = self.documents[index]

            if not self._matches_filters(
                document,
                institution,
                category,
            ):
                continue

            if score > 0:
                lexical_candidates.append((
                    document["id"],
                    float(score),
                ))

        lexical_candidates.sort(
            key=lambda item: item[1],
            reverse=True,
        )

        lexical_candidates = lexical_candidates[:candidate_limit]

        # 3. Fusion des classements.
        fusion_scores = {}

        for rank, point in enumerate(dense_results, start=1):
            document_id = str(point.id)

            fusion_scores[document_id] = (
                fusion_scores.get(document_id, 0.0)
                + 1.0 / (self.RRF_K + rank)
            )

        for rank, (document_id, _) in enumerate(
            lexical_candidates,
            start=1,
        ):
            fusion_scores[document_id] = (
                fusion_scores.get(document_id, 0.0)
                + 1.0 / (self.RRF_K + rank)
            )

        # 4. Filtrage et classement final.
        lexical_ids = {
            document_id
            for document_id, score in lexical_candidates
            if score > 0
        }

        results = []

        for document_id, fusion_score in sorted(
            fusion_scores.items(),
            key=lambda item: item[1],
            reverse=True,
        ):
            document = self.documents_by_id.get(document_id)

            if document is None:
                continue

            # Ne conserve pas les résultats uniquement sémantiques
            # sans aucun indice lexical exploitable.
            if document_id not in lexical_ids:
                continue

            results.append({
                "id": document_id,
                "text": document["text"],
                "metadata": document["metadata"],
                "score": fusion_score,
            })

            if len(results) >= top_k:
                break

        return results

    def close(self):
        if self.vector_store is not None:
            self.vector_store.close()
            self.vector_store = None

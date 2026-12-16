
import hashlib
import re
from pathlib import Path
from uuid import uuid5, NAMESPACE_URL

from backend.ingestion.document_loader import DocumentLoader
from backend.ingestion.text_splitter import TextSplitter
from backend.models.embedding_model import EmbeddingModel
from backend.retrieval.vector_store import VectorStore


class IndexingPipeline:

    def __init__(self):
        self.root = Path(__file__).resolve().parents[2]
        self.raw_root = self.root / "data" / "raw"

        self.loader = DocumentLoader()

        self.splitter = TextSplitter(
            chunk_size=1800,
            overlap=250
        )

        self.embedding_model = EmbeddingModel()

        self.vector_store = VectorStore(
            collection_name="unimind_documents",
            vector_size=384
        )

    def resolve_metadata(self, path, text):

        relative = path.relative_to(self.raw_root)
        parts = [part.lower() for part in relative.parts]
        filename = path.stem.lower()

        institution = "Unknown"
        category = "general"

        if "emsi" in parts:
            institution = "EMSI"

            if "reglement" in filename or "règlement" in filename:
                category = "regulations"

            elif "cursus" in filename:
                category = "academic_programs"

            elif "brochure" in filename:
                category = "institutional_information"

            else:
                category = "academic_programs"

        elif "uh2c" in parts:
            institution = "Université Hassan II"
            category = "student_life"

        elif "uir" in parts:
            institution = "Université Internationale de Rabat"
            category = "regulations"

        elif "reglementation" in parts:
            institution = "Ministère de l'Enseignement Supérieur"
            category = "national_regulations"

        language = self.detect_language(text)

        return {
            "institution": institution,
            "category": category,
            "language": language,
            "filename": path.name,
            "source_path": relative.as_posix(),
            "source_url": "",
            "source_type": path.suffix.lower(),
            "publication_date": None,
            "license": "À vérifier dans le document"
        }

    @staticmethod
    def detect_language(text):

        if not text or not text.strip():
            return "unknown"

        sample = text[:10000]

        arabic_count = len(
            re.findall(r"[\u0600-\u06FF]", sample)
        )

        if arabic_count >= 10:
            return "ar"

        words = re.findall(
            r"[a-zA-ZÀ-ÿ]+",
            sample.lower()
        )

        word_set = set(words)

        french_words = {
            "le", "la", "les", "des", "une", "un",
            "dans", "pour", "avec", "étudiant",
            "université", "formation", "enseignement",
            "études", "règlement", "école", "ingénieur",
            "cycle", "année", "programme", "établissement"
        }

        english_words = {
            "the", "and", "for", "with", "student",
            "university", "education", "academic",
            "study", "regulation", "course", "school",
            "engineering", "program", "degree"
        }

        fr_score = len(word_set.intersection(french_words))
        en_score = len(word_set.intersection(english_words))

        if fr_score > en_score and fr_score > 0:
            return "fr"

        if en_score > fr_score and en_score > 0:
            return "en"

        return "unknown"

    def index_file(self, file_path):

        path = Path(file_path).resolve()

        if not path.is_file():
            raise FileNotFoundError(
                f"Document introuvable : {path}"
            )

        try:
            path.relative_to(self.raw_root.resolve())
        except ValueError:
            raise ValueError(
                "Le document doit se trouver dans data/raw."
            )

        print("Extraction du document...")

        document = self.loader.load(path)
        text = document["text"]

        if not text or not text.strip():
            raise ValueError("Le document ne contient aucun texte exploitable.")

        print("Découpage en passages...")

        chunks = self.splitter.split(text)

        if not chunks:
            raise ValueError("Aucun passage généré.")

        file_hash = hashlib.sha256(
            path.read_bytes()
        ).hexdigest()

        metadata_base = self.resolve_metadata(path, text)

        print("Génération des embeddings...")

        vectors = self.embedding_model.encode_documents(chunks)

        metadata = []
        point_ids = []

        for index, chunk in enumerate(chunks):

            metadata.append({
                **metadata_base,
                "file_hash": file_hash,
                "chunk_index": index,
                "total_chunks": len(chunks),
                "chunk_characters": len(chunk)
            })

            point_id = str(
                uuid5(
                    NAMESPACE_URL,
                    f"{metadata_base['source_path']}:{file_hash}:{index}"
                )
            )

            point_ids.append(point_id)

        old_ids = self.vector_store.get_point_ids_by_source_path(
            metadata_base["source_path"]
        )

        inserted = self.vector_store.add_documents(
            chunks,
            vectors,
            metadata,
            point_ids=point_ids
        )

        new_ids = set(point_ids)

        obsolete_ids = [
            point_id
            for point_id in old_ids
            if str(point_id) not in new_ids
        ]

        deleted = self.vector_store.delete_points(obsolete_ids)

        return {
            "filename": path.name,
            "institution": metadata_base["institution"],
            "category": metadata_base["category"],
            "language": metadata_base["language"],
            "characters": document["characters"],
            "chunks": len(chunks),
            "indexed_points": inserted,
            "obsolete_points_deleted": deleted,
            "file_hash": file_hash
        }

    def close(self):
        self.vector_store.close()

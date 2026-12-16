
from pathlib import Path

from qdrant_client import QdrantClient, models
from qdrant_client.models import (
    Distance,
    VectorParams,
    PointStruct,
    Filter,
    FieldCondition,
    MatchValue,
)


class VectorStore:

    def __init__(
        self,
        collection_name="unimind_documents",
        vector_size=384,
    ):
        self.root = Path(r"E:\UniMind-AI")
        self.storage_path = self.root / "data" / "qdrant"

        self.collection_name = collection_name
        self.vector_size = vector_size

        self.storage_path.mkdir(parents=True, exist_ok=True)

        self.client = QdrantClient(
            path=str(self.storage_path)
        )

        self._create_collection()

    def _create_collection(self):
        collections = self.client.get_collections().collections
        names = [collection.name for collection in collections]

        if self.collection_name not in names:
            self.client.create_collection(
                collection_name=self.collection_name,
                vectors_config=VectorParams(
                    size=self.vector_size,
                    distance=Distance.COSINE,
                ),
            )
            print(f"Collection créée : {self.collection_name}")
        else:
            info = self.client.get_collection(
                collection_name=self.collection_name
            )

            existing_size = info.config.params.vectors.size

            if existing_size != self.vector_size:
                raise ValueError(
                    f"Dimension Qdrant incorrecte : {existing_size}"
                )

            print(f"Collection existante : {self.collection_name}")

    def add_documents(
        self,
        texts,
        vectors,
        metadata=None,
        point_ids=None,
    ):
        if not texts:
            return 0

        if len(texts) != len(vectors):
            raise ValueError("Nombre de textes et vecteurs différent.")

        if metadata is None:
            metadata = [{} for _ in texts]

        if len(metadata) != len(texts):
            raise ValueError("Nombre de métadonnées incorrect.")

        if point_ids is None or len(point_ids) != len(texts):
            raise ValueError("Identifiants des points manquants ou incorrects.")

        points = []

        for text, vector, meta, point_id in zip(
            texts, vectors, metadata, point_ids
        ):
            vector_list = (
                vector.tolist()
                if hasattr(vector, "tolist")
                else list(vector)
            )

            if len(vector_list) != self.vector_size:
                raise ValueError("Dimension du vecteur incorrecte.")

            points.append(
                PointStruct(
                    id=point_id,
                    vector=vector_list,
                    payload={
                        "text": text,
                        **meta,
                    },
                )
            )

        self.client.upsert(
            collection_name=self.collection_name,
            points=points,
            wait=True,
        )

        return len(points)

    def get_point_ids_by_source_path(self, source_path):
        point_ids = []
        offset = None

        query_filter = Filter(
            must=[
                FieldCondition(
                    key="source_path",
                    match=MatchValue(value=source_path),
                )
            ]
        )

        while True:
            records, next_offset = self.client.scroll(
                collection_name=self.collection_name,
                scroll_filter=query_filter,
                limit=100,
                offset=offset,
                with_payload=False,
                with_vectors=False,
            )

            point_ids.extend(record.id for record in records)

            if next_offset is None:
                break

            offset = next_offset

        return point_ids

    def delete_points(self, point_ids):
        if not point_ids:
            return 0

        self.client.delete(
            collection_name=self.collection_name,
            points_selector=models.PointIdsList(
                points=point_ids
            ),
            wait=True,
        )

        return len(point_ids)

    def search(
        self,
        query_vector,
        limit=5,
        institution=None,
        category=None,
        language=None,
        query_filter=None,
        **kwargs,
    ):
        if query_vector is None:
            raise ValueError("Vecteur de recherche vide.")

        vector_list = (
            query_vector.tolist()
            if hasattr(query_vector, "tolist")
            else list(query_vector)
        )

        if len(vector_list) != self.vector_size:
            raise ValueError(
                f"Dimension incorrecte : {len(vector_list)}"
            )

        conditions = []

        if institution:
            conditions.append(
                FieldCondition(
                    key="institution",
                    match=MatchValue(value=institution),
                )
            )

        if category:
            conditions.append(
                FieldCondition(
                    key="category",
                    match=MatchValue(value=category),
                )
            )

        if language:
            conditions.append(
                FieldCondition(
                    key="language",
                    match=MatchValue(value=language),
                )
            )

        if conditions:
            existing_conditions = (
                list(query_filter.must or [])
                if query_filter is not None
                else []
            )

            query_filter = Filter(
                must=existing_conditions + conditions
            )

        results = self.client.query_points(
            collection_name=self.collection_name,
            query=vector_list,
            query_filter=query_filter,
            limit=limit,
            with_payload=True,
        )

        # Retourner les objets Qdrant directement.
        # hybrid_search.py utilise point.id, point.score et point.payload.
        return results.points

    def count_documents(self):
        result = self.client.count(
            collection_name=self.collection_name,
            exact=True,
        )

        return result.count

    def close(self):
        if self.client is not None:
            self.client.close()
            self.client = None

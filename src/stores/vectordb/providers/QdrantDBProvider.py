import logging
from typing import Optional

from qdrant_client import QdrantClient, models

from ..VectorDBInterface import VectorDBInterface
from ..VectorDBEnums import DistanceMetricEnum


class QdrantDBProvider(VectorDBInterface):
    def __init__(self, db_path: str, distance_metric: str) -> None:
        self.client: Optional[QdrantClient] = None
        self.db_path = db_path
        match distance_metric:
            case DistanceMetricEnum.COSINE.value:
                self.distance_metric = models.Distance.COSINE
            case DistanceMetricEnum.DOT.value:
                self.distance_metric = models.Distance.DOT
            case _:
                raise ValueError(f"Invalid distance metric: {distance_metric}")
        self.logger = logging.getLogger(__name__)

    def connect(self):
        self.client = QdrantClient(path=self.db_path)
        self.logger.info(f"Connected to QdrantDB at {self.db_path}")

    def disconnect(self):
        self.client = None
        self.logger.info("Disconnected from QdrantDB")

    def is_collection_exists(self, collection_name: str) -> bool:
        if self.client is None:
            raise ConnectionError("Not connected to QdrantDB")
        return self.client.collection_exists(collection_name=collection_name)

    def list_all_collections(self) -> list:
        if self.client is None:
            raise ConnectionError("Not connected to QdrantDB")
        collections = self.client.get_collections()
        return [collection.name for collection in collections.collections]

    def get_collection_info(self, collection_name: str) -> dict:
        if self.client is None:
            raise ConnectionError("Not connected to QdrantDB")
        collection_info = self.client.get_collection(collection_name=collection_name)
        return collection_info.model_dump()

    def delete_collection(self, collection_name: str):
        if self.client is None:
            raise ConnectionError("Not connected to QdrantDB")
        if not self.is_collection_exists(collection_name):
            raise ValueError(
                f"Collection '{collection_name}' does not exist in QdrantDB"
            )
        self.client.delete_collection(collection_name=collection_name)
        self.logger.info(f"Collection '{collection_name}' deleted from QdrantDB")

    def create_collection(
        self, collection_name: str, vector_size: int, do_reset: bool = False
    ):
        if self.client is None:
            raise ConnectionError("Not connected to QdrantDB")
        if do_reset:
            self.delete_collection(collection_name)
        if not self.is_collection_exists(collection_name):
            self.client.create_collection(
                collection_name=collection_name,
                vectors_config=models.VectorParams(
                    size=vector_size, distance=self.distance_metric
                ),
            )
            self.logger.info(f"Collection '{collection_name}' created in QdrantDB")

            return True
        return False

    def insert_one(
        self,
        collection_name: str,
        text: str,
        vector: list,
        metadata: Optional[dict] = None,
        record_id: Optional[str] = None,
    ):
        if self.client is None:
            raise ConnectionError("Not connected to QdrantDB")
        if not self.is_collection_exists(collection_name):
            self.logger.error(
                f"Can not insert new record to a non-existed collection {collection_name}"
            )
            return False
        _ = self.client.upsert(
            collection_name=collection_name,
            points=[
                models.PointStruct(
                    id=record_id if record_id is not None else "",
                    vector=vector,
                    payload={"text": text, "metadata": metadata},
                )
            ],
        )
        return True

    def insert_many(
        self,
        collection_name: str,
        texts: list,
        vectors: list,
        metadata: Optional[list] = None,
        record_ids: Optional[list] = None,
        batch_size: int = 50,
    ):
        if self.client is None:
            raise ConnectionError("Not connected to QdrantDB")
        if metadata is None:
            metadata = [None] * len(texts)
        if record_ids is None:
            record_ids = [None] * len(texts)
        for i in range(0, len(texts), batch_size):
            batch_end_idx = i + batch_size
            batch_texts = texts[i:batch_end_idx]
            batch_vectors = vectors[i:batch_end_idx]
            batch_metadata = metadata[i:batch_end_idx]
            batch_record_ids = record_ids[i:batch_end_idx]

            batch_points = [
                models.PointStruct(
                    id=batch_record_ids[j] if batch_record_ids[j] is not None else "",
                    vector=batch_vectors[j],
                    payload={"text": batch_texts[j], "metadata": batch_metadata[j]},
                )
                for j in range(len(batch_texts))
            ]
            try:
                _ = self.client.upsert(
                    collection_name=collection_name,
                    points=batch_points,
                )
            except Exception as e:
                self.logger.error(f"Error inserting batch starting at index {i}: {e}")
                return False
        return True

    def search_by_vector(self, collection_name: str, vector: list, top_k: int):
        if self.client is None:
            raise ConnectionError("Not connected to QdrantDB")
        return self.client.query_points(
            collection_name=collection_name,
            query_vector=vector,
            limit=top_k,
        )

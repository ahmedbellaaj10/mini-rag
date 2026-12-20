from abc import ABC, abstractmethod
from typing import Optional


class VectorDBInterface(ABC):
    @abstractmethod
    def connect(self):
        pass

    @abstractmethod
    def disconnect(self):
        pass

    @abstractmethod
    def is_collection_exists(self, collection_name: str) -> bool:
        pass

    @abstractmethod
    def list_all_collections(self) -> list:
        pass

    @abstractmethod
    def get_collection_info(self, collection_name: str) -> dict:
        pass

    def delete_collection(self, collection_name: str):
        pass

    @abstractmethod
    def create_collection(
        self, collection_name: str, vector_size: int, do_reset: bool = False
    ):
        pass

    def insert_one(
        self,
        collection_name: str,
        text: str,
        vector: list,
        metadata: Optional[dict] = None,
        record_id: Optional[str] = None,
    ):
        pass

    @abstractmethod
    def insert_many(
        self,
        collection_name: str,
        texts: list,
        vectors: list,
        metadata: Optional[list] = None,
        record_ids: Optional[list] = None,
        batch_size: int = 50,
    ):
        pass

    @abstractmethod
    def search_by_vector(self, collection_name: str, vector: list, top_k: int):
        pass

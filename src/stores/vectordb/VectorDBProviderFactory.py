from .providers import QdrantDBProvider
from .VectorDBInterface import VectorDBInterface
from .VectorDBEnums import VectorDBEnums
from controllers.BaseController import BaseController


class VectorDBProviderFactory:
    def __init__(self, config: dict):
        self.config = config
        self.base_controller = BaseController()

    def create_provider(self, provider: str) -> VectorDBInterface:
        if provider == VectorDBEnums.QDRANT.value:
            db_path = self.base_controller.get_database_path(
                self.config["QDRANT_DB_PATH"]
            )
            return QdrantDBProvider(
                db_path=str(db_path),
                distance_metric=self.config["QDRANT_DISTANCE_METRIC"],
            )
        else:
            raise ValueError(f"Unsupported VectorDB provider: {provider}")

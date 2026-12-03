from enum import Enum


class VectorDBEnums(Enum):
    QDRANT = "QDRANT"


class DistanceMetricEnum(Enum):
    COSINE = "cosine"
    DOT = "dot"

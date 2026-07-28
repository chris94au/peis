from enum import Enum

class ClaimType(Enum):
    FACTUAL = "FACTUAL"
    STATISTICAL = "STATISTICAL"
    CAUSAL = "CAUSAL"
    PREDICTION = "PREDICTION"
    OPINION = "OPINION"


class ClaimStatus(Enum):
    UNKNOWN = "UNKNOWN"
    SUPPORTED = "SUPPORTED"
    CONTESTED = "CONTESTED"
    REFUTED = "REFUTED"

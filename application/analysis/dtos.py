from dataclasses import dataclass
from typing import List

@dataclass
class SummaryDTO:
    short_summary: str
    main_points: List[str]
    topics: List[str]

@dataclass
class ExtractedClaimDTO:
    statement: str
    claimType: str  # FACTUAL, STATISTICAL, CAUSAL, PREDICTION, OPINION

@dataclass
class ArgumentDTO:
    thesis: str
    justification: str
    counterargument: str
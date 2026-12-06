from dataclasses import dataclass, field
from typing import List,Dict

@dataclass
class ParsedDocument:
    pdf_name: str
    topic: str
    page_count: int

    sections: List[Dict] = field(default_factory=list)
    tables: List[Dict] = field(default_factory=list)
    figures: List[Dict] = field(default=list)
    metadata: Dict = field(default_factory=dict)
    
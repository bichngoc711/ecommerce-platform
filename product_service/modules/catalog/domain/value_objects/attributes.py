 
from dataclasses import dataclass, field
from typing import Dict, Any, Optional

@dataclass(frozen=True)
class Attributes:
    data: Dict[str, Any] = field(default_factory=dict)
    
    def get(self, key: str, default: Any = None) -> Any:
        return self.data.get(key, default)
    
    def has(self, key: str) -> bool:
        return key in self.data
    
    def to_dict(self) -> dict:
        return self.data
    
    @classmethod
    def from_dict(cls, data: dict) -> 'Attributes':
        return cls(data)
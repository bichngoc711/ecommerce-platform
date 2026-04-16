 
from dataclasses import dataclass
import re

@dataclass(frozen=True)
class SKU:
    value: str
    
    def __post_init__(self):
        if not self.value:
            raise ValueError("SKU cannot be empty")
        if len(self.value) > 50:
            raise ValueError("SKU cannot exceed 50 characters")
        if not re.match(r'^[A-Z0-9\-]+$', self.value):
            raise ValueError("SKU must contain only uppercase letters, numbers, and hyphens")
    
    def __str__(self) -> str:
        return self.value
    
    @classmethod
    def generate(cls, prefix: str = "SKU") -> 'SKU':
        import uuid
        unique_id = str(uuid.uuid4())[:8].upper()
        return cls(f"{prefix}-{unique_id}")
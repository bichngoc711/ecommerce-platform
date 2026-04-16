 
from typing import List, Dict, Tuple, Optional
import re

class RelationExtractor:
    """Extract relations between entities"""
    
    def __init__(self):
        self.relation_patterns = {
            'MADE_BY': [
                r'(\w+)\s+(?:is|are)\s+made\s+by\s+(\w+)',
                r'(\w+)\s+from\s+(\w+)',
                r'(\w+)\s+manufactured\s+by\s+(\w+)',
            ],
            'BELONGS_TO': [
                r'(\w+)\s+(?:is|are)\s+(?:a|an)\s+(\w+)',
                r'(\w+)\s+belongs\s+to\s+(\w+)',
                r'(\w+)\s+in\s+(\w+)\s+category',
            ],
            'SIMILAR_TO': [
                r'(\w+)\s+(?:is|are)\s+similar\s+to\s+(\w+)',
                r'(\w+)\s+like\s+(\w+)',
            ],
            'BOUGHT_WITH': [
                r'(\w+)\s+(?:is|are)\s+often\s+bought\s+with\s+(\w+)',
                r'(\w+)\s+and\s+(\w+)\s+together',
            ]
        }
    
    def extract(self, text: str, entities: List[Dict]) -> List[Dict]:
        """Extract relations from text"""
        relations = []
        
        for relation_type, patterns in self.relation_patterns.items():
            for pattern in patterns:
                matches = re.finditer(pattern, text, re.IGNORECASE)
                for match in matches:
                    subject = match.group(1)
                    object_ = match.group(2)
                    
                    # Find entity IDs
                    subject_entity = self._find_entity(subject, entities)
                    object_entity = self._find_entity(object_, entities)
                    
                    if subject_entity and object_entity:
                        relations.append({
                            'subject': subject_entity,
                            'relation': relation_type,
                            'object': object_entity,
                            'confidence': 0.8
                        })
        
        return relations
    
    def _find_entity(self, text: str, entities: List[Dict]) -> Optional[Dict]:
        """Find entity by text"""
        for entity in entities:
            if entity['text'].lower() == text.lower():
                return entity
        return None
    
    def extract_product_relations(self, product: Dict) -> List[Tuple[str, str, str]]:
        """Extract relations from product data"""
        relations = []
        
        if product.get('brand'):
            relations.append(('Product', 'MADE_BY', 'Brand'))
        
        if product.get('category'):
            relations.append(('Product', 'BELONGS_TO', 'Category'))
        
        return relations
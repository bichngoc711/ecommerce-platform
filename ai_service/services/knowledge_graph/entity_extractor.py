 
import re
from typing import List, Dict, Any
import spacy

class EntityExtractor:
    """Extract entities from text"""
    
    def __init__(self):
        try:
            self.nlp = spacy.load("en_core_web_sm")
        except:
            self.nlp = None
    
    def extract(self, text: str) -> List[Dict[str, Any]]:
        """Extract entities from text"""
        entities = []
        
        if self.nlp:
            doc = self.nlp(text)
            for ent in doc.ents:
                entities.append({
                    'text': ent.text,
                    'label': ent.label_,
                    'start': ent.start_char,
                    'end': ent.end_char
                })
        
        # Rule-based extraction
        entities.extend(self._extract_product_mentions(text))
        entities.extend(self._extract_price_mentions(text))
        entities.extend(self._extract_brand_mentions(text))
        
        return entities
    
    def _extract_product_mentions(self, text: str) -> List[Dict]:
        """Extract product mentions"""
        entities = []
        
        # Common product patterns
        patterns = [
            r'(iPhone\s*\d+\s*(Pro|Max|Plus)?)',
            r'(Samsung\s*Galaxy\s*\w+\s*\d*)',
            r'(MacBook\s*(Pro|Air)?\s*\d*)',
            r'(Nike\s*\w+\s*\w*)',
            r'(Adidas\s*\w+)',
        ]
        
        for pattern in patterns:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                entities.append({
                    'text': match.group(),
                    'label': 'PRODUCT',
                    'start': match.start(),
                    'end': match.end()
                })
        
        return entities
    
    def _extract_price_mentions(self, text: str) -> List[Dict]:
        """Extract price mentions"""
        entities = []
        pattern = r'\$\s*\d+(?:\.\d{2})?'
        
        matches = re.finditer(pattern, text)
        for match in matches:
            entities.append({
                'text': match.group(),
                'label': 'MONEY',
                'start': match.start(),
                'end': match.end()
            })
        
        return entities
    
    def _extract_brand_mentions(self, text: str) -> List[Dict]:
        """Extract brand mentions"""
        entities = []
        brands = ['Apple', 'Samsung', 'Sony', 'Nike', 'Adidas', 'Dell', 'HP', 'LG', 'Microsoft']
        
        for brand in brands:
            pattern = rf'\b{brand}\b'
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                entities.append({
                    'text': match.group(),
                    'label': 'ORG',
                    'start': match.start(),
                    'end': match.end()
                })
        
        return entities
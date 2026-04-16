 
from typing import List, Dict, Any, Optional
import re

class QueryEngine:
    """Query knowledge graph with natural language"""
    
    def __init__(self):
        self.query_patterns = {
            'recommendations': [
                r'(?:recommend|suggest|show)\s+(?:me\s+)?(?:some\s+)?(?:products|items)\s+(?:like|similar to)\s+(\w+)',
                r'what\s+(?:else\s+)?(?:is|are)\s+similar\s+to\s+(\w+)',
                r'products?\s+related\s+to\s+(\w+)',
            ],
            'frequently_bought': [
                r'what\s+(?:is|are)\s+(?:often|frequently)\s+bought\s+with\s+(\w+)',
                r'people\s+(?:also|often)\s+buy\s+(\w+)\s+with',
            ],
            'product_info': [
                r'(?:tell\s+me\s+about|what\s+is|info(?:rmation)?\s+about)\s+(\w+)',
                r'describe\s+(\w+)',
            ],
            'brand_products': [
                r'(?:what|which)\s+products\s+(?:does|are)\s+(\w+)\s+(?:make|sell|have)',
                r'show\s+(?:me\s+)?(?:all\s+)?(\w+)\s+products',
            ]
        }
    
    def query(self, text: str) -> Dict[str, Any]:
        """Parse natural language query"""
        intent, entity = self._parse_query(text)
        
        result = {
            'intent': intent,
            'entity': entity,
            'query': text,
            'results': []
        }
        
        if intent == 'recommendations':
            result['cypher'] = f"""
                MATCH (p:Product {{name: '{entity}'}})
                MATCH (p)-[:BELONGS_TO]->(c:Category)<-[:BELONGS_TO]-(similar:Product)
                WHERE similar.name <> p.name
                RETURN similar.name as name, similar.price as price
                LIMIT 5
            """
        elif intent == 'frequently_bought':
            result['cypher'] = f"""
                MATCH (p:Product {{name: '{entity}'}})<-[:PURCHASED]-(u:User)-[:PURCHASED]->(other:Product)
                WHERE other.name <> p.name
                RETURN other.name as name, count(*) as frequency
                ORDER BY frequency DESC
                LIMIT 5
            """
        elif intent == 'product_info':
            result['cypher'] = f"""
                MATCH (p:Product {{name: '{entity}'}})
                OPTIONAL MATCH (p)-[:BELONGS_TO]->(c:Category)
                OPTIONAL MATCH (p)-[:MADE_BY]->(b:Brand)
                RETURN p.name as name, p.price as price, c.name as category, b.name as brand
            """
        elif intent == 'brand_products':
            result['cypher'] = f"""
                MATCH (b:Brand {{name: '{entity}'}})<-[:MADE_BY]-(p:Product)
                RETURN p.name as name, p.price as price
                LIMIT 10
            """
        
        return result
    
    def _parse_query(self, text: str) -> tuple:
        """Parse query to determine intent and entity"""
        for intent, patterns in self.query_patterns.items():
            for pattern in patterns:
                match = re.search(pattern, text, re.IGNORECASE)
                if match:
                    return intent, match.group(1)
        
        return 'unknown', None
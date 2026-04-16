 
from typing import List, Dict, Optional
import json
import os

class KnowledgeBase:
    """Knowledge base for chatbot"""
    
    def __init__(self):
        self.faqs = []
        self.policies = []
        self.load()
    
    def load(self):
        """Load knowledge base from files"""
        kb_path = os.path.join(os.path.dirname(__file__), '../../data')
        
        # Load FAQs
        faq_path = os.path.join(kb_path, 'faqs.json')
        if os.path.exists(faq_path):
            with open(faq_path, 'r', encoding='utf-8') as f:
                self.faqs = json.load(f)
        
        # Load policies
        policy_path = os.path.join(kb_path, 'policies.json')
        if os.path.exists(policy_path):
            with open(policy_path, 'r', encoding='utf-8') as f:
                self.policies = json.load(f)
    
    def search_faqs(self, query: str, top_k: int = 3) -> List[Dict]:
        """Search FAQs by query"""
        query_lower = query.lower()
        results = []
        
        for faq in self.faqs:
            score = 0
            if query_lower in faq.get('question', '').lower():
                score += 2
            if query_lower in faq.get('answer', '').lower():
                score += 1
            
            if score > 0:
                results.append({**faq, 'score': score})
        
        results.sort(key=lambda x: x['score'], reverse=True)
        return results[:top_k]
    
    def get_policy(self, policy_type: str) -> Optional[Dict]:
        """Get specific policy"""
        for policy in self.policies:
            if policy.get('type') == policy_type:
                return policy
        return None
    
    def add_faq(self, question: str, answer: str, category: str = 'general'):
        """Add new FAQ"""
        self.faqs.append({
            'question': question,
            'answer': answer,
            'category': category
        })
        self._save_faqs()
    
    def _save_faqs(self):
        """Save FAQs to file"""
        faq_path = os.path.join(os.path.dirname(__file__), '../../data/faqs.json')
        with open(faq_path, 'w', encoding='utf-8') as f:
            json.dump(self.faqs, f, ensure_ascii=False, indent=2)
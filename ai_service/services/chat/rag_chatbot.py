 
from typing import List, Dict, Optional, Tuple
import os
import json
import numpy as np
from sentence_transformers import SentenceTransformer
import faiss

class RAGChatbot:
    """RAG (Retrieval-Augmented Generation) Chatbot"""
    
    def __init__(self):
        self.embedding_model = None
        self.index = None
        self.documents = []
        self.conversation_history = {}
        self.load_model()
    
    def load_model(self):
        """Load embedding model and FAISS index"""
        try:
            self.embedding_model = SentenceTransformer('all-MiniLM-L6-v2')
            
            index_path = os.path.join(os.path.dirname(__file__), '../../models/trained_models/chat_index.faiss')
            docs_path = os.path.join(os.path.dirname(__file__), '../../models/trained_models/chat_docs.json')
            
            if os.path.exists(index_path):
                self.index = faiss.read_index(index_path)
            
            if os.path.exists(docs_path):
                with open(docs_path, 'r', encoding='utf-8') as f:
                    self.documents = json.load(f)
        except Exception as e:
            print(f"Error loading chatbot model: {e}")
    
    def build_knowledge_base(self, products: List[Dict], faqs: List[Dict] = None):
        """Build knowledge base from products and FAQs"""
        documents = []
        
        # Add product documents
        for product in products:
            doc = self._create_product_document(product)
            documents.append(doc)
        
        # Add FAQ documents
        if faqs:
            for faq in faqs:
                doc = {
                    'type': 'faq',
                    'question': faq['question'],
                    'answer': faq['answer'],
                    'text': f"Q: {faq['question']}\nA: {faq['answer']}"
                }
                documents.append(doc)
        
        # Add policy documents
        policies = self._get_policy_documents()
        documents.extend(policies)
        
        self.documents = documents
        
        # Generate embeddings
        texts = [doc['text'] for doc in documents]
        embeddings = self.embedding_model.encode(texts, show_progress_bar=True)
        
        # Build FAISS index
        dimension = embeddings.shape[1]
        self.index = faiss.IndexFlatIP(dimension)
        faiss.normalize_L2(embeddings)
        self.index.add(embeddings)
        
        # Save
        index_path = os.path.join(os.path.dirname(__file__), '../../models/trained_models/chat_index.faiss')
        docs_path = os.path.join(os.path.dirname(__file__), '../../models/trained_models/chat_docs.json')
        
        faiss.write_index(self.index, index_path)
        with open(docs_path, 'w', encoding='utf-8') as f:
            json.dump(documents, f, ensure_ascii=False, indent=2)
    
    def _create_product_document(self, product: Dict) -> Dict:
        """Create document from product data"""
        text_parts = []
        text_parts.append(f"Product: {product.get('name', '')}")
        text_parts.append(f"Price: ${product.get('price', 0)}")
        text_parts.append(f"Category: {product.get('category', '')}")
        text_parts.append(f"Brand: {product.get('brand', '')}")
        text_parts.append(f"Description: {product.get('description', '')}")
        
        if product.get('attributes'):
            for key, value in product['attributes'].items():
                text_parts.append(f"{key}: {value}")
        
        return {
            'type': 'product',
            'product_id': product.get('id'),
            'name': product.get('name'),
            'price': product.get('price'),
            'text': '\n'.join(text_parts)
        }
    
    def _get_policy_documents(self) -> List[Dict]:
        """Get store policy documents"""
        return [
            {
                'type': 'policy',
                'title': 'Return Policy',
                'text': 'We accept returns within 30 days of purchase. Items must be unused and in original packaging. Contact support for return authorization.'
            },
            {
                'type': 'policy',
                'title': 'Shipping Policy',
                'text': 'Standard shipping takes 5-7 business days. Express shipping takes 2-3 business days. Free shipping on orders over $100.'
            },
            {
                'type': 'policy',
                'title': 'Payment Methods',
                'text': 'We accept credit cards, PayPal, and MoMo. All payments are secure and encrypted.'
            }
        ]
    
    def chat(self, user_id: str, message: str, 
             context: Dict = None) -> Dict:
        """Process chat message and return response"""
        # Get conversation history
        history = self.conversation_history.get(user_id, [])
        
        # Retrieve relevant documents
        retrieved_docs = self._retrieve_documents(message, k=3)
        
        # Generate response
        response = self._generate_response(message, retrieved_docs, history)
        
        # Extract product recommendations
        recommendations = self._extract_recommendations(retrieved_docs)
        
        # Update history
        history.append({'role': 'user', 'content': message})
        history.append({'role': 'assistant', 'content': response})
        self.conversation_history[user_id] = history[-10:]  # Keep last 10 messages
        
        return {
            'response': response,
            'recommendations': recommendations,
            'follow_up_questions': self._generate_follow_ups(message, retrieved_docs)
        }
    
    def _retrieve_documents(self, query: str, k: int = 3) -> List[Dict]:
        """Retrieve relevant documents using FAISS"""
        if not self.index or not self.embedding_model:
            return []
        
        query_embedding = self.embedding_model.encode([query])
        faiss.normalize_L2(query_embedding)
        
        scores, indices = self.index.search(query_embedding, k)
        
        retrieved = []
        for score, idx in zip(scores[0], indices[0]):
            if idx < len(self.documents):
                doc = self.documents[idx].copy()
                doc['score'] = float(score)
                retrieved.append(doc)
        
        return retrieved
    
    def _generate_response(self, query: str, retrieved_docs: List[Dict],
                           history: List[Dict]) -> str:
        """Generate response using retrieved documents"""
        # Build context from retrieved documents
        context = "\n\n".join([doc['text'] for doc in retrieved_docs])
        
        # Simple response generation (in production, use LLM like GPT or Llama)
        if any(word in query.lower() for word in ['price', 'cost', 'how much']):
            for doc in retrieved_docs:
                if doc['type'] == 'product':
                    return f"The {doc.get('name', 'product')} costs ${doc.get('price', 'N/A')}."
        
        if any(word in query.lower() for word in ['return', 'refund']):
            for doc in retrieved_docs:
                if doc['type'] == 'policy' and 'return' in doc['title'].lower():
                    return doc['text']
        
        if any(word in query.lower() for word in ['shipping', 'delivery']):
            for doc in retrieved_docs:
                if doc['type'] == 'policy' and 'shipping' in doc['title'].lower():
                    return doc['text']
        
        # Default response with first retrieved document
        if retrieved_docs:
            doc = retrieved_docs[0]
            if doc['type'] == 'product':
                return f"I found {doc.get('name', 'a product')} that might interest you. {doc.get('text', '')[:200]}..."
            elif doc['type'] == 'faq':
                return doc.get('answer', 'I found some information that might help.')
            else:
                return f"Based on your question, here's what I found: {doc['text'][:300]}..."
        
        return "I'm not sure about that. Could you please rephrase your question or ask about our products, shipping, or returns?"
    
    def _extract_recommendations(self, retrieved_docs: List[Dict]) -> List[Dict]:
        """Extract product recommendations from retrieved documents"""
        recommendations = []
        for doc in retrieved_docs:
            if doc['type'] == 'product':
                recommendations.append({
                    'product_id': doc.get('product_id'),
                    'name': doc.get('name'),
                    'price': doc.get('price'),
                    'reason': 'Based on your question'
                })
        return recommendations[:3]
    
    def _generate_follow_ups(self, query: str, retrieved_docs: List[Dict]) -> List[str]:
        """Generate follow-up questions"""
        follow_ups = []
        
        if any(word in query.lower() for word in ['product', 'item']):
            follow_ups = [
                "Would you like to know the price?",
                "Can I help you with shipping information?",
                "Would you like to see similar products?"
            ]
        elif any(word in query.lower() for word in ['shipping', 'delivery']):
            follow_ups = [
                "Would you like to know about express shipping?",
                "Can I help you track an order?",
                "Would you like to see our shipping rates?"
            ]
        else:
            follow_ups = [
                "Can I help you find a specific product?",
                "Would you like to know about our return policy?",
                "Do you need help with an existing order?"
            ]
        
        return follow_ups[:3]
    
    def clear_history(self, user_id: str):
        """Clear conversation history for a user"""
        if user_id in self.conversation_history:
            del self.conversation_history[user_id]
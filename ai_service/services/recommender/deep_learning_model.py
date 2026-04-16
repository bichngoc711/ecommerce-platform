 
import numpy as np
import tensorflow as tf
from typing import List, Dict, Tuple, Optional
import pickle
import os
import json

class DeepLearningRecommender:
    """Neural Collaborative Filtering with Deep Learning"""
    
    def __init__(self):
        self.model = None
        self.user_encoder = None
        self.item_encoder = None
        self.user_map = {}
        self.item_map = {}
        self.reverse_user_map = {}
        self.reverse_item_map = {}
        self.load_model()
    
    def load_model(self):
        """Load pre-trained deep learning model"""
        model_path = os.path.join(os.path.dirname(__file__), '../../models/trained_models/recommender_model.h5')
        encoder_path = os.path.join(os.path.dirname(__file__), '../../models/trained_models/dl_encoders.pkl')
        
        if os.path.exists(model_path):
            self.model = tf.keras.models.load_model(model_path)
        
        if os.path.exists(encoder_path):
            with open(encoder_path, 'rb') as f:
                encoder_data = pickle.load(f)
                self.user_map = encoder_data.get('user_map', {})
                self.item_map = encoder_data.get('item_map', {})
                self.reverse_user_map = {v: k for k, v in self.user_map.items()}
                self.reverse_item_map = {v: k for k, v in self.item_map.items()}
    
    def _build_model(self, num_users: int, num_items: int, embedding_dim: int = 64):
        """Build Neural Collaborative Filtering model"""
        # User input
        user_input = tf.keras.layers.Input(shape=(1,), name='user_input')
        user_embedding = tf.keras.layers.Embedding(
            num_users + 1, embedding_dim, name='user_embedding'
        )(user_input)
        user_vec = tf.keras.layers.Flatten()(user_embedding)
        
        # Item input
        item_input = tf.keras.layers.Input(shape=(1,), name='item_input')
        item_embedding = tf.keras.layers.Embedding(
            num_items + 1, embedding_dim, name='item_embedding'
        )(item_input)
        item_vec = tf.keras.layers.Flatten()(item_embedding)
        
        # GMF part
        gmf = tf.keras.layers.Multiply()([user_vec, item_vec])
        
        # MLP part
        concat = tf.keras.layers.Concatenate()([user_vec, item_vec])
        mlp = tf.keras.layers.Dense(128, activation='relu')(concat)
        mlp = tf.keras.layers.Dropout(0.3)(mlp)
        mlp = tf.keras.layers.Dense(64, activation='relu')(mlp)
        mlp = tf.keras.layers.Dropout(0.3)(mlp)
        mlp = tf.keras.layers.Dense(32, activation='relu')(mlp)
        
        # Combine GMF and MLP
        combined = tf.keras.layers.Concatenate()([gmf, mlp])
        
        # Output layer
        output = tf.keras.layers.Dense(1, activation='sigmoid', name='output')(combined)
        
        model = tf.keras.Model(inputs=[user_input, item_input], outputs=output)
        model.compile(
            optimizer='adam',
            loss='binary_crossentropy',
            metrics=['accuracy', tf.keras.metrics.AUC()]
        )
        
        return model
    
    def train(self, interactions: List[Tuple[str, str, float]], 
              num_epochs: int = 10, batch_size: int = 256):
        """Train the deep learning model"""
        # Build user and item mappings
        users = set()
        items = set()
        for user_id, item_id, _ in interactions:
            users.add(user_id)
            items.add(item_id)
        
        self.user_map = {u: i for i, u in enumerate(users)}
        self.item_map = {p: i for i, p in enumerate(items)}
        self.reverse_user_map = {v: k for k, v in self.user_map.items()}
        self.reverse_item_map = {v: k for k, v in self.item_map.items()}
        
        # Prepare training data
        user_indices = []
        item_indices = []
        ratings = []
        
        for user_id, item_id, rating in interactions:
            user_indices.append(self.user_map[user_id])
            item_indices.append(self.item_map[item_id])
            ratings.append(1.0 if rating > 3 else 0.0)
        
        user_indices = np.array(user_indices)
        item_indices = np.array(item_indices)
        ratings = np.array(ratings)
        
        # Build model
        self.model = self._build_model(len(users), len(items))
        
        # Train
        self.model.fit(
            [user_indices, item_indices],
            ratings,
            epochs=num_epochs,
            batch_size=batch_size,
            validation_split=0.1,
            verbose=1
        )
        
        # Save model
        model_path = os.path.join(os.path.dirname(__file__), '../../models/trained_models/recommender_model.h5')
        encoder_path = os.path.join(os.path.dirname(__file__), '../../models/trained_models/dl_encoders.pkl')
        
        self.model.save(model_path)
        with open(encoder_path, 'wb') as f:
            pickle.dump({
                'user_map': self.user_map,
                'item_map': self.item_map
            }, f)
    
    def predict(self, user_id: str, item_id: str) -> float:
        """Predict interaction probability"""
        if user_id not in self.user_map or item_id not in self.item_map:
            return 0.5
        
        user_idx = np.array([self.user_map[user_id]])
        item_idx = np.array([self.item_map[item_id]])
        
        pred = self.model.predict([user_idx, item_idx], verbose=0)
        return float(pred[0][0])
    
    def recommend(self, user_id: str, n: int = 10, 
                  candidate_items: List[str] = None) -> List[Tuple[str, float]]:
        """Generate recommendations using deep learning model"""
        if user_id not in self.user_map:
            return []
        
        user_idx = self.user_map[user_id]
        
        # Use candidate items or all items
        if candidate_items:
            items_to_score = [item_id for item_id in candidate_items if item_id in self.item_map]
        else:
            items_to_score = list(self.item_map.keys())
        
        if not items_to_score:
            return []
        
        # Batch predict
        user_indices = np.array([user_idx] * len(items_to_score))
        item_indices = np.array([self.item_map[item_id] for item_id in items_to_score])
        
        predictions = self.model.predict([user_indices, item_indices], verbose=0).flatten()
        
        # Sort and return top N
        scored_items = list(zip(items_to_score, predictions))
        scored_items.sort(key=lambda x: x[1], reverse=True)
        
        return scored_items[:n]
    
    def get_item_embeddings(self, item_ids: List[str]) -> Dict[str, np.ndarray]:
        """Get item embeddings for similarity search"""
        embedding_layer = self.model.get_layer('item_embedding')
        embeddings = {}
        
        for item_id in item_ids:
            if item_id in self.item_map:
                idx = self.item_map[item_id]
                emb = embedding_layer.get_weights()[0][idx]
                embeddings[item_id] = emb
        
        return embeddings
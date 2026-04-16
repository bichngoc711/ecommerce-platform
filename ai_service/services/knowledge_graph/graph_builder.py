 
from typing import Dict, List, Optional
import os
from neo4j import GraphDatabase

class KnowledgeGraphBuilder:
    """Build and manage knowledge graph using Neo4j"""
    
    def __init__(self):
        self.driver = None
        self._init_driver()
    
    def _init_driver(self):
        """Initialize Neo4j driver"""
        try:
            uri = os.environ.get('NEO4J_URI', 'bolt://neo4j:7687')
            user = os.environ.get('NEO4J_USER', 'neo4j')
            password = os.environ.get('NEO4J_PASSWORD', 'password')
            
            self.driver = GraphDatabase.driver(uri, auth=(user, password))
        except Exception as e:
            print(f"Neo4j connection error: {e}")
    
    def close(self):
        """Close Neo4j driver"""
        if self.driver:
            self.driver.close()
    
    def build_product_graph(self, products: List[Dict]):
        """Build knowledge graph from product data"""
        if not self.driver:
            return
        
        with self.driver.session() as session:
            # Clear existing graph
            session.run("MATCH (n) DETACH DELETE n")
            
            # Create constraints
            session.run("CREATE CONSTRAINT IF NOT EXISTS FOR (p:Product) REQUIRE p.id IS UNIQUE")
            session.run("CREATE CONSTRAINT IF NOT EXISTS FOR (c:Category) REQUIRE c.name IS UNIQUE")
            session.run("CREATE CONSTRAINT IF NOT EXISTS FOR (b:Brand) REQUIRE b.name IS UNIQUE")
            
            # Create nodes and relationships
            for product in products:
                # Create product node
                session.run("""
                    MERGE (p:Product {id: $id})
                    SET p.name = $name,
                        p.price = $price,
                        p.attributes = $attributes
                """, {
                    'id': product['id'],
                    'name': product['name'],
                    'price': product.get('price', 0),
                    'attributes': product.get('attributes', {})
                })
                
                # Create category relationship
                if product.get('category'):
                    session.run("""
                        MERGE (c:Category {name: $category})
                        WITH c
                        MATCH (p:Product {id: $product_id})
                        MERGE (p)-[:BELONGS_TO]->(c)
                    """, {
                        'category': product['category'],
                        'product_id': product['id']
                    })
                
                # Create brand relationship
                if product.get('brand'):
                    session.run("""
                        MERGE (b:Brand {name: $brand})
                        WITH b
                        MATCH (p:Product {id: $product_id})
                        MERGE (p)-[:MADE_BY]->(b)
                    """, {
                        'brand': product['brand'],
                        'product_id': product['id']
                    })
    
    def add_user_interactions(self, user_id: str, interactions: List[Dict]):
        """Add user interaction data to graph"""
        if not self.driver:
            return
        
        with self.driver.session() as session:
            # Create user node
            session.run("""
                MERGE (u:User {id: $user_id})
            """, {'user_id': user_id})
            
            for interaction in interactions:
                if interaction['type'] == 'view':
                    session.run("""
                        MATCH (u:User {id: $user_id})
                        MATCH (p:Product {id: $product_id})
                        MERGE (u)-[:VIEWED {count: $count, last_viewed: $timestamp}]->(p)
                    """, {
                        'user_id': user_id,
                        'product_id': interaction['product_id'],
                        'count': interaction.get('count', 1),
                        'timestamp': interaction.get('timestamp')
                    })
                elif interaction['type'] == 'purchase':
                    session.run("""
                        MATCH (u:User {id: $user_id})
                        MATCH (p:Product {id: $product_id})
                        MERGE (u)-[:PURCHASED {count: $count, last_purchased: $timestamp}]->(p)
                    """, {
                        'user_id': user_id,
                        'product_id': interaction['product_id'],
                        'count': interaction.get('count', 1),
                        'timestamp': interaction.get('timestamp')
                    })
    
    def get_product_recommendations(self, product_id: str, limit: int = 10) -> List[Dict]:
        """Get product recommendations using graph"""
        if not self.driver:
            return []
        
        with self.driver.session() as session:
            result = session.run("""
                MATCH (p:Product {id: $product_id})
                MATCH (p)-[:BELONGS_TO]->(c:Category)<-[:BELONGS_TO]-(similar:Product)
                WHERE similar.id <> p.id
                OPTIONAL MATCH (p)-[:MADE_BY]->(b:Brand)<-[:MADE_BY]-(similar)
                RETURN similar.id as product_id,
                       similar.name as name,
                       similar.price as price,
                       count(*) as score
                ORDER BY score DESC
                LIMIT $limit
            """, {'product_id': product_id, 'limit': limit})
            
            return [dict(record) for record in result]
    
    def get_frequently_bought_together(self, product_id: str, limit: int = 5) -> List[Dict]:
        """Find frequently bought together products"""
        if not self.driver:
            return []
        
        with self.driver.session() as session:
            result = session.run("""
                MATCH (p:Product {id: $product_id})<-[:PURCHASED]-(u:User)-[:PURCHASED]->(other:Product)
                WHERE other.id <> p.id
                RETURN other.id as product_id,
                       other.name as name,
                       count(*) as frequency
                ORDER BY frequency DESC
                LIMIT $limit
            """, {'product_id': product_id, 'limit': limit})
            
            return [dict(record) for record in result]
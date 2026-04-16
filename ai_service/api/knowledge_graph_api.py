 
from flask import request, jsonify
from app import app
from services.knowledge_graph.graph_builder import KnowledgeGraphBuilder
from services.knowledge_graph.query_engine import QueryEngine

kg_builder = KnowledgeGraphBuilder()
query_engine = QueryEngine()

@app.route('/knowledge-graph/build', methods=['POST'])
def build_knowledge_graph():
    """Build knowledge graph from products"""
    data = request.get_json()
    
    if not data or 'products' not in data:
        return jsonify({'error': 'products array required'}), 400
    
    products = data['products']
    
    kg_builder.build_product_graph(products)
    
    return jsonify({
        'message': 'Knowledge graph built successfully',
        'products_count': len(products)
    }), 200

@app.route('/knowledge-graph/recommendations/<product_id>', methods=['GET'])
def get_graph_recommendations(product_id):
    """Get product recommendations from knowledge graph"""
    limit = int(request.args.get('limit', 10))
    
    recommendations = kg_builder.get_product_recommendations(product_id, limit)
    
    return jsonify({
        'product_id': product_id,
        'recommendations': recommendations
    }), 200

@app.route('/knowledge-graph/frequently-bought/<product_id>', methods=['GET'])
def get_frequently_bought(product_id):
    """Get frequently bought together from graph"""
    limit = int(request.args.get('limit', 5))
    
    results = kg_builder.get_frequently_bought_together(product_id, limit)
    
    return jsonify({
        'product_id': product_id,
        'frequently_bought_together': results
    }), 200

@app.route('/knowledge-graph/query', methods=['POST'])
def query_graph():
    """Query knowledge graph with natural language"""
    data = request.get_json()
    
    if not data or 'query' not in data:
        return jsonify({'error': 'query required'}), 400
    
    query = data['query']
    
    result = query_engine.query(query)
    
    return jsonify({
        'query': query,
        'result': result
    }), 200

@app.route('/knowledge-graph/entities', methods=['POST'])
def extract_entities():
    """Extract entities from text"""
    data = request.get_json()
    
    if not data or 'text' not in data:
        return jsonify({'error': 'text required'}), 400
    
    from services.knowledge_graph.entity_extractor import EntityExtractor
    extractor = EntityExtractor()
    
    entities = extractor.extract(data['text'])
    
    return jsonify({
        'text': data['text'],
        'entities': entities
    }), 200
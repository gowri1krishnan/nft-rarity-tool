"""
NFT Rarity Tool - Flask Web Application (BAYC & AZUKI ONLY)
Main web server for the NFT Rarity Analyzer
"""

from flask import Flask, render_template, request, jsonify
import os
import traceback
from werkzeug.utils import secure_filename
from utils import (
    compute_image_hash,
    find_matching_nft,
    load_processed_data
)

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'static/uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max
app.config['ALLOWED_EXTENSIONS'] = {'png', 'jpg', 'jpeg', 'gif', 'webp'}

# Create upload folder
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# Global variable for rarity data
rarity_data = None

def load_data():
    """Load rarity data on startup"""
    global rarity_data
    print("\n" + "="*60)
    print("Loading rarity data...")
    print("="*60)
    
    rarity_data = load_processed_data()
    
    if rarity_data:
        print("✅ Rarity data loaded successfully")
        print(f"📊 Collections: {', '.join(c.upper() for c in rarity_data.keys())}")
        
        for coll_name, coll_data in rarity_data.items():
            print(f"\n{coll_name.upper()}:")
            print(f"  • Total NFTs: {coll_data['stats']['total_nfts']}")
            print(f"  • Traits: {coll_data['stats']['total_traits']}")
            print(f"  • Image hashes: {len(coll_data.get('image_hashes', {}))}")
            
            if len(coll_data.get('image_hashes', {})) == 0:
                print(f"  ⚠️  WARNING: No image hashes!")
    else:
        print("❌ No rarity data found!")
        print("Please run: python prepare_data.py")
    
    print("="*60)

def allowed_file(filename):
    """Check if file extension is allowed"""
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in app.config['ALLOWED_EXTENSIONS']

@app.route('/')
def index():
    """Render main page"""
    collections = list(rarity_data.keys()) if rarity_data else []
    return render_template('index.html', collections=collections)

@app.route('/api/collections', methods=['GET'])
def get_collections():
    """Get available collections"""
    if not rarity_data:
        return jsonify({'error': 'No data available'}), 503
    
    collections_info = {}
    for collection_name, data in rarity_data.items():
        collections_info[collection_name] = {
            'name': collection_name.upper(),
            'total_nfts': data['stats']['total_nfts'],
            'avg_score': data['stats']['avg_score']
        }
    
    return jsonify(collections_info)

@app.route('/api/analyze', methods=['POST'])
def analyze_nft():
    """Analyze uploaded NFT image"""
    
    print("\n" + "="*60)
    print("ANALYZE REQUEST RECEIVED")
    print("="*60)
    
    try:
        # Check if data is loaded
        if not rarity_data:
            print("ERROR: Rarity data not loaded")
            return jsonify({
                'error': 'Server not ready',
                'details': 'Rarity data not loaded. Please restart the server.'
            }), 503
        
        # Check file upload
        if 'image' not in request.files:
            print("ERROR: No image in request")
            return jsonify({'error': 'No image file provided'}), 400
        
        file = request.files['image']
        collection = request.form.get('collection')
        
        print(f"File: {file.filename}")
        print(f"Collection: {collection}")
        
        # Validate
        if file.filename == '':
            print("ERROR: Empty filename")
            return jsonify({'error': 'No file selected'}), 400
        
        if not collection:
            print("ERROR: No collection provided")
            return jsonify({'error': 'No collection selected'}), 400
        
        if collection not in rarity_data:
            print(f"ERROR: Invalid collection '{collection}'")
            print(f"Available: {list(rarity_data.keys())}")
            return jsonify({
                'error': f'Invalid collection: {collection}',
                'available': list(rarity_data.keys())
            }), 400
        
        if not allowed_file(file.filename):
            print("ERROR: Invalid file type")
            return jsonify({'error': 'Invalid file type. Please upload PNG, JPG, or GIF'}), 400
        
        # Save file
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        print(f"Saved to: {filepath}")
        
        # Compute hash
        print("Computing image hash...")
        uploaded_hash = compute_image_hash(filepath)
        
        if not uploaded_hash:
            os.remove(filepath)
            print("ERROR: Failed to compute hash")
            return jsonify({'error': 'Failed to process image'}), 500
        
        print(f"Hash: {uploaded_hash}")
        
        # Get collection data
        collection_data = rarity_data[collection]
        image_hashes = collection_data.get('image_hashes', {})
        
        print(f"Collection has {len(image_hashes)} image hashes")
        
        if len(image_hashes) == 0:
            os.remove(filepath)
            print("ERROR: No image hashes in collection")
            return jsonify({
                'error': 'Collection data incomplete',
                'details': 'No image hashes found. Please re-run prepare_data.py'
            }), 500
        
        # Find match
        print("Finding match...")
        token_id, distance = find_matching_nft(uploaded_hash, image_hashes, threshold=15)
        
        # Clean up
        os.remove(filepath)
        print(f"Match: Token={token_id}, Distance={distance}")
        
        if token_id:
            nft_data = collection_data['metadata'][token_id]
            
            response = {
                'success': True,
                'match_confidence': 'High' if distance <= 5 else 'Medium' if distance <= 10 else 'Low',
                'hamming_distance': int(distance),
                'nft': {
                    'name': nft_data['name'],
                    'token_id': token_id,
                    'rarity_score': nft_data['rarity_score'],
                    'rank': nft_data['rank'],
                    'total_supply': nft_data['total_supply'],
                    'percentile': nft_data['percentile'],
                    'trait_scores': nft_data['trait_scores'],
                    'attributes': nft_data['attributes']
                },
                'collection': {
                    'name': collection.upper(),
                    'avg_score': collection_data['stats']['avg_score'],
                    'max_score': collection_data['stats']['max_score'],
                    'min_score': collection_data['stats']['min_score']
                }
            }
            
            print("SUCCESS: Match found!")
            return jsonify(response)
        else:
            print(f"NO MATCH: Closest distance was {distance}")
            return jsonify({
                'success': False,
                'error': 'No matching NFT found',
                'details': f'Closest match had distance of {distance}. Try uploading a clearer image or ensure it\'s from the selected collection.',
                'distance': int(distance)
            }), 404
    
    except Exception as e:
        error_trace = traceback.format_exc()
        print("\n" + "="*60)
        print("EXCEPTION:")
        print("="*60)
        print(error_trace)
        print("="*60)
        
        return jsonify({
            'error': 'Internal server error',
            'details': str(e),
            'trace': error_trace.split('\n')[-3:-1]
        }), 500

@app.route('/api/stats/<collection>', methods=['GET'])
def get_collection_stats(collection):
    """Get stats for a collection"""
    if not rarity_data or collection not in rarity_data:
        return jsonify({'error': 'Collection not found'}), 404
    
    return jsonify(rarity_data[collection]['stats'])

@app.errorhandler(413)
def too_large(e):
    return jsonify({'error': 'File too large. Maximum size is 16MB'}), 413

if __name__ == '__main__':
    print("\n" + "="*60)
    print("NFT RARITY TOOL - WEB SERVER")
    print("Collections: BAYC & AZUKI")
    print("="*60)
    load_data()
    print("\n🚀 Starting Flask server...")
    print("🌐 Open: http://localhost:5000")
    print("⏹️  Press CTRL+C to stop")
    print("="*60 + "\n")
    app.run(debug=True, host='0.0.0.0', port=5000)
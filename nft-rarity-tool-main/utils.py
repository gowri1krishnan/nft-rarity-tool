"""
NFT Rarity Tool - Utility Functions
Helper functions for rarity calculation and image processing
"""

import os
import json
import imagehash
from PIL import Image
from collections import Counter

def calculate_trait_rarity(metadata):
    """
    Calculate rarity scores for each trait in the collection
    Returns a dictionary with trait rarity percentages
    """
    total_nfts = len(metadata)
    trait_counts = {}
    
    # Count occurrences of each trait
    for nft in metadata:
        for attribute in nft.get('attributes', []):
            trait_type = attribute['trait_type']
            trait_value = attribute['value']
            
            key = f"{trait_type}:{trait_value}"
            trait_counts[key] = trait_counts.get(key, 0) + 1
    
    # Calculate rarity scores (inverse of frequency)
    trait_rarity = {}
    for trait, count in trait_counts.items():
        frequency = count / total_nfts
        rarity_score = 1 / frequency  # Higher score = more rare
        trait_rarity[trait] = {
            'count': count,
            'frequency': frequency,
            'rarity_score': rarity_score
        }
    
    return trait_rarity

def calculate_nft_rarity(nft_attributes, trait_rarity):
    """
    Calculate overall rarity score for a single NFT
    Uses trait normalization method
    """
    total_score = 0
    trait_scores = []
    
    for attribute in nft_attributes:
        trait_type = attribute['trait_type']
        trait_value = attribute['value']
        key = f"{trait_type}:{trait_value}"
        
        if key in trait_rarity:
            score = trait_rarity[key]['rarity_score']
            total_score += score
            trait_scores.append({
                'trait': f"{trait_type}: {trait_value}",
                'score': round(score, 2),
                'frequency': f"{trait_rarity[key]['frequency']*100:.2f}%"
            })
    
    return {
        'total_score': round(total_score, 2),
        'trait_scores': trait_scores
    }

def compute_image_hash(image_path):
    """
    Compute perceptual hash of an image for matching
    """
    try:
        img = Image.open(image_path)
        return str(imagehash.average_hash(img))
    except Exception as e:
        print(f"Error hashing image {image_path}: {e}")
        return None

def find_matching_nft(uploaded_hash, collection_hashes, threshold=5):
    """
    Find matching NFT based on image hash
    threshold: maximum hamming distance for match
    """
    uploaded_hash_obj = imagehash.hex_to_hash(uploaded_hash)
    
    best_match = None
    best_distance = float('inf')
    
    for token_id, stored_hash in collection_hashes.items():
        stored_hash_obj = imagehash.hex_to_hash(stored_hash)
        distance = uploaded_hash_obj - stored_hash_obj
        
        if distance < best_distance:
            best_distance = distance
            best_match = token_id
    
    if best_distance <= threshold:
        return best_match, best_distance
    return None, best_distance

def load_collection_metadata(collection_name):
    """
    Load metadata for a specific collection
    """
    metadata_path = f"data/collections/{collection_name}/metadata.json"
    
    if not os.path.exists(metadata_path):
        return None
    
    with open(metadata_path, 'r') as f:
        return json.load(f)

def save_processed_data(data, filename='rarity_data.json'):
    """
    Save processed rarity data
    """
    os.makedirs('data/processed', exist_ok=True)
    filepath = f"data/processed/{filename}"
    
    with open(filepath, 'w') as f:
        json.dump(data, f, indent=2)
    
    print(f"Saved processed data to {filepath}")

def load_processed_data(filename='rarity_data.json'):
    """
    Load processed rarity data
    """
    filepath = f"data/processed/{filename}"
    
    if not os.path.exists(filepath):
        return None
    
    with open(filepath, 'r') as f:
        return json.load(f)

def get_rarity_rank(nft_score, all_scores):
    """
    Get rank of NFT based on its rarity score
    """
    sorted_scores = sorted(all_scores, reverse=True)
    rank = sorted_scores.index(nft_score) + 1
    percentile = (1 - (rank / len(all_scores))) * 100
    
    return {
        'rank': rank,
        'total': len(all_scores),
        'percentile': round(percentile, 2)
    }
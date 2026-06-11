"""
NFT Rarity Tool - Data Preparation & Rarity Calculation (BAYC & AZUKI ONLY)
Processes downloaded NFT data and calculates rarity scores
"""

import os
import json
from utils import (
    calculate_trait_rarity, 
    calculate_nft_rarity,
    compute_image_hash,
    save_processed_data
)
from tqdm import tqdm

def process_collection(collection_name):
    """
    Process a single collection: calculate rarity and hash images
    """
    print(f"\n{'='*60}")
    print(f"Processing collection: {collection_name.upper()}")
    print(f"{'='*60}")
    
    # Load metadata
    metadata_path = f"data/collections/{collection_name}/metadata.json"
    
    if not os.path.exists(metadata_path):
        print(f"❌ Metadata not found at {metadata_path}")
        return None
    
    with open(metadata_path, 'r', encoding='utf-8') as f:
        metadata = json.load(f)
    
    print(f"✓ Loaded {len(metadata)} NFTs")
    
    # Check if NFTs have attributes
    nfts_with_attrs = sum(1 for nft in metadata if nft.get('attributes') and len(nft.get('attributes', [])) > 0)
    print(f"✓ NFTs with attributes: {nfts_with_attrs}/{len(metadata)}")
    
    if nfts_with_attrs == 0:
        print(f"❌ ERROR: No NFTs have trait data!")
        print(f"   Please re-download this collection")
        return None
    
    # Calculate trait rarity for the collection
    trait_rarity = calculate_trait_rarity(metadata)
    print(f"✓ Calculated rarity for {len(trait_rarity)} unique traits")
    
    if len(trait_rarity) == 0:
        print(f"❌ ERROR: No traits found!")
        return None
    
    # Process each NFT
    processed_nfts = {}
    image_hashes = {}
    all_scores = []
    
    images_dir = f"data/collections/{collection_name}/images"
    
    print("\n🔄 Processing NFTs and generating image hashes...")
    
    for nft in tqdm(metadata, desc="Processing NFTs", unit="NFT"):
        token_id = str(nft['token_id'])
        
        # Calculate rarity score
        rarity_data = calculate_nft_rarity(nft.get('attributes', []), trait_rarity)
        all_scores.append(rarity_data['total_score'])
        
        # Compute image hash
        image_path = os.path.join(images_dir, nft['image'])
        image_hash = None
        
        if os.path.exists(image_path):
            image_hash = compute_image_hash(image_path)
            if image_hash:
                image_hashes[token_id] = image_hash
        
        processed_nfts[token_id] = {
            'name': nft['name'],
            'image': nft['image'],
            'rarity_score': rarity_data['total_score'],
            'trait_scores': rarity_data['trait_scores'],
            'image_hash': image_hash,
            'attributes': nft.get('attributes', [])
        }
    
    print(f"✓ Processed {len(metadata)} NFTs")
    print(f"✓ Generated {len(image_hashes)} image hashes")
    
    if len(image_hashes) == 0:
        print(f"⚠️  WARNING: No image hashes generated!")
        print(f"   Image matching will not work")
    
    # Calculate ranks
    print("\n📊 Calculating ranks...")
    sorted_scores = sorted(all_scores, reverse=True)
    for token_id, nft_data in processed_nfts.items():
        score = nft_data['rarity_score']
        rank = sorted_scores.index(score) + 1
        percentile = (1 - (rank / len(all_scores))) * 100
        
        nft_data['rank'] = rank
        nft_data['total_supply'] = len(all_scores)
        nft_data['percentile'] = round(percentile, 2)
    
    return {
        'metadata': processed_nfts,
        'trait_rarity': trait_rarity,
        'image_hashes': image_hashes,
        'stats': {
            'total_nfts': len(metadata),
            'total_traits': len(trait_rarity),
            'avg_score': round(sum(all_scores) / len(all_scores), 2) if all_scores else 0,
            'max_score': round(max(all_scores), 2) if all_scores else 0,
            'min_score': round(min(all_scores), 2) if all_scores else 0
        }
    }

def main():
    """
    Main function to process BAYC and AZUKI only
    """
    print("\n" + "="*60)
    print("NFT RARITY TOOL - DATA PREPARATION")
    print("Collections: BAYC & AZUKI")
    print("="*60)
    
    collections = ['bayc', 'azuki']  # Only 2 collections
    all_data = {}
    
    for collection in collections:
        result = process_collection(collection)
        
        if result:
            all_data[collection] = result
            print(f"\n📊 {collection.upper()} Statistics:")
            print(f"   Total NFTs: {result['stats']['total_nfts']}")
            print(f"   Unique Traits: {result['stats']['total_traits']}")
            print(f"   Avg Rarity Score: {result['stats']['avg_score']}")
            print(f"   Score Range: {result['stats']['min_score']} - {result['stats']['max_score']}")
        else:
            print(f"\n⚠️  Skipping {collection} - no valid data found")
    
    if all_data:
        # Save processed data
        save_processed_data(all_data)
        print("\n" + "="*60)
        print("✅ DATA PREPARATION COMPLETE!")
        print("="*60)
        print(f"✓ Processed {len(all_data)} collections")
        print(f"✓ Data saved to: data/processed/rarity_data.json")
        print("\n🎉 Next step: Run 'python app.py' to start the web server")
    else:
        print("\n" + "="*60)
        print("❌ No collections were processed")
        print("="*60)
        print("Please ensure you have:")
        print("1. Run: python download_opensea_improved.py")
        print("2. Check: data/collections/*/metadata.json exists")
        print("3. Check: data/collections/*/images/ contains images")

if __name__ == "__main__":
    main()
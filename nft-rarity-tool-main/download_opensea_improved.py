"""
NFT Rarity Tool - Improved OpenSea Downloader (BAYC & AZUKI ONLY)
Uses individual asset endpoint to guarantee trait data
"""

import os
import json
import time
import requests
from dotenv import load_dotenv
from tqdm import tqdm
from PIL import Image
from io import BytesIO

load_dotenv()

OPENSEA_API_KEY = os.getenv('OPENSEA_API_KEY')
MAX_NFTS = int(os.getenv('MAX_NFTS_PER_COLLECTION', 100))
DOWNLOAD_IMAGES = os.getenv('DOWNLOAD_IMAGES', 'True').lower() == 'true'
REQUEST_DELAY = float(os.getenv('REQUEST_DELAY', 1.0))

class ImprovedOpenSeaDownloader:
    def __init__(self, api_key):
        self.api_key = api_key
        self.headers = {
            "accept": "application/json",
            "x-api-key": api_key
        }
    
    def download_nft_by_id(self, contract_address, token_id):
        """Download individual NFT with traits using v2 API"""
        url = f"https://api.opensea.io/api/v2/chain/ethereum/contract/{contract_address}/nfts/{token_id}"
        
        try:
            response = requests.get(url, headers=self.headers, timeout=15)
            
            if response.status_code == 200:
                data = response.json()
                nft_data = data.get('nft', {})
                
                # Extract token info
                identifier = nft_data.get('identifier', str(token_id))
                name = nft_data.get('name', f'NFT #{identifier}')
                
                # Get image URL
                image_url = (nft_data.get('image_url') or 
                           nft_data.get('display_image_url') or
                           nft_data.get('display_animation_url'))
                
                # Extract traits - v2 format
                attributes = []
                traits = nft_data.get('traits', [])
                
                if traits and isinstance(traits, list):
                    for trait in traits:
                        trait_type = trait.get('trait_type', '')
                        value = trait.get('value', '')
                        
                        if trait_type and value:
                            attributes.append({
                                'trait_type': str(trait_type),
                                'value': str(value)
                            })
                
                return {
                    'token_id': identifier,
                    'name': name,
                    'image': f"{identifier}.png",
                    'image_url': image_url,
                    'attributes': attributes
                }
            
            elif response.status_code == 404:
                return None  # NFT doesn't exist
            else:
                return None
                
        except Exception as e:
            return None
    
    def download_image(self, image_url, save_path):
        """Download and save NFT image"""
        try:
            response = requests.get(image_url, timeout=15)
            response.raise_for_status()
            
            img = Image.open(BytesIO(response.content))
            
            if img.mode in ('RGBA', 'LA', 'P'):
                background = Image.new('RGB', img.size, (255, 255, 255))
                if img.mode == 'P':
                    img = img.convert('RGBA')
                if img.mode in ('RGBA', 'LA'):
                    background.paste(img, mask=img.split()[-1])
                img = background
            
            max_size = (512, 512)
            img.thumbnail(max_size, Image.Resampling.LANCZOS)
            img.save(save_path, 'PNG', optimize=True)
            return True
            
        except Exception as e:
            return False
    
    def download_collection(self, contract_address, collection_name, max_nfts=100, start_id=0):
        """Download collection by fetching individual NFTs"""
        
        print(f"\n{'='*60}")
        print(f"DOWNLOADING: {collection_name.upper()}")
        print(f"{'='*60}")
        print(f"Contract: {contract_address}")
        print(f"Target: {max_nfts} NFTs")
        print(f"Starting from ID: {start_id}")
        
        output_dir = f"data/collections/{collection_name}"
        images_dir = os.path.join(output_dir, 'images')
        os.makedirs(images_dir, exist_ok=True)
        
        all_nfts = []
        successful = 0
        failed = 0
        nfts_with_traits = 0
        
        # Try sequential IDs
        current_id = start_id
        attempts = 0
        max_attempts = max_nfts * 3  # Try up to 3x the target
        
        with tqdm(total=max_nfts, desc="Downloading NFTs") as pbar:
            while successful < max_nfts and attempts < max_attempts:
                nft_data = self.download_nft_by_id(contract_address, current_id)
                
                if nft_data:
                    all_nfts.append(nft_data)
                    successful += 1
                    
                    if len(nft_data['attributes']) > 0:
                        nfts_with_traits += 1
                    
                    # Download image
                    if DOWNLOAD_IMAGES and nft_data['image_url']:
                        image_path = os.path.join(images_dir, nft_data['image'])
                        self.download_image(nft_data['image_url'], image_path)
                    
                    pbar.update(1)
                else:
                    failed += 1
                
                current_id += 1
                attempts += 1
                time.sleep(REQUEST_DELAY)
        
        if successful == 0:
            print(f"\n❌ ERROR: No NFTs downloaded!")
            print(f"   The contract address might be incorrect.")
            print(f"   Failed attempts: {failed}")
            return False
        
        # Save metadata
        metadata_path = os.path.join(output_dir, 'metadata.json')
        with open(metadata_path, 'w', encoding='utf-8') as f:
            json.dump(all_nfts, f, indent=2, ensure_ascii=False)
        
        print(f"\n{'='*60}")
        print(f"✅ SUCCESS: {collection_name.upper()}")
        print(f"{'='*60}")
        print(f"✓ Downloaded: {successful} NFTs")
        print(f"✓ NFTs with traits: {nfts_with_traits}/{successful}")
        print(f"✓ Saved to: {metadata_path}")
        
        if nfts_with_traits == 0:
            print(f"\n⚠️  WARNING: No traits found!")
        
        return True

def main():
    """Main function - BAYC and AZUKI only"""
    
    print("\n" + "="*60)
    print("NFT RARITY TOOL - OPENSEA DOWNLOADER")
    print("Collections: BAYC & AZUKI")
    print("="*60)
    
    if not OPENSEA_API_KEY or OPENSEA_API_KEY == 'your_opensea_api_key_here':
        print("\n❌ ERROR: OpenSea API key not found!")
        print("Please set your API key in the .env file")
        return
    
    print(f"\n✓ API Key loaded")
    print(f"✓ Max NFTs per collection: {MAX_NFTS}")
    print(f"✓ Download images: {DOWNLOAD_IMAGES}")
    print(f"✓ Request delay: {REQUEST_DELAY}s")
    
    downloader = ImprovedOpenSeaDownloader(OPENSEA_API_KEY)
    
    # Only BAYC and AZUKI
    collections = {
        'bayc': {
            'contract': '0xBC4CA0EdA7647A8aB7C2061c2E118A18a936f13D',
            'start_id': 0
        },
        'azuki': {
            'contract': '0xED5AF388653567Af2F388E6224dC7C4b3241C544',
            'start_id': 0
        }
    }
    
    print("\n📋 Collections to download:")
    for name, config in collections.items():
        print(f"  • {name.upper()}: {config['contract']}")
    
    # Estimate time
    total_requests = MAX_NFTS * len(collections)
    estimated_minutes = (total_requests * REQUEST_DELAY) / 60
    print(f"\n⏱️  Estimated time: ~{estimated_minutes:.1f} minutes")
    
    print("\n" + "="*60)
    response = input("Proceed with download? (yes/no): ").lower()
    
    if response not in ['yes', 'y']:
        print("❌ Download cancelled.")
        return
    
    # Download each collection
    start_time = time.time()
    success_count = 0
    
    for collection_name, config in collections.items():
        try:
            if downloader.download_collection(
                config['contract'], 
                collection_name, 
                MAX_NFTS,
                config['start_id']
            ):
                success_count += 1
        except Exception as e:
            print(f"\n❌ Error downloading {collection_name}: {e}")
            import traceback
            traceback.print_exc()
            continue
        
        print("\n" + "-"*60)
    
    # Final summary
    elapsed_time = time.time() - start_time
    
    print("\n" + "="*60)
    print("DOWNLOAD COMPLETE")
    print("="*60)
    print(f"✅ Successfully downloaded: {success_count}/{len(collections)} collections")
    print(f"⏱️  Total time: {elapsed_time/60:.1f} minutes")
    
    if success_count > 0:
        print("\n🎉 Next steps:")
        print("1. Run: python prepare_data.py")
        print("2. Run: python app.py")
        print("3. Open: http://localhost:5000")
    else:
        print("\n❌ No collections were downloaded.")

if __name__ == "__main__":
    main()
"""
Copy NFT images to static folder for carousel display
"""

import os
import shutil

def copy_images_for_carousel():
    """Copy images from data/collections to static/nft-images"""
    
    print("\n" + "="*60)
    print("COPYING IMAGES FOR CAROUSEL")
    print("="*60)
    
    collections = ['bayc', 'azuki']
    
    for collection in collections:
        print(f"\nProcessing {collection.upper()}...")
        
        source_dir = f"data/collections/{collection}/images"
        dest_dir = f"static/nft-images/{collection}"
        
        # Create destination directory
        os.makedirs(dest_dir, exist_ok=True)
        
        if not os.path.exists(source_dir):
            print(f"  ⚠️  Source directory not found: {source_dir}")
            continue
        
        # Get all image files
        image_files = [f for f in os.listdir(source_dir) 
                      if f.endswith(('.png', '.jpg', '.jpeg', '.gif', '.webp'))]
        
        if not image_files:
            print(f"  ⚠️  No images found in {source_dir}")
            continue
        
        # Copy first 20 images for carousel (or all if less than 20)
        images_to_copy = sorted(image_files)[:20]
        copied = 0
        
        for img_file in images_to_copy:
            source_path = os.path.join(source_dir, img_file)
            dest_path = os.path.join(dest_dir, img_file)
            
            try:
                shutil.copy2(source_path, dest_path)
                copied += 1
            except Exception as e:
                print(f"  ❌ Error copying {img_file}: {e}")
        
        print(f"  ✓ Copied {copied} images to {dest_dir}")
    
    print("\n" + "="*60)
    print("✅ CAROUSEL IMAGES READY!")
    print("="*60)
    print("Images are now available at:")
    print("  • static/nft-images/bayc/")
    print("  • static/nft-images/azuki/")
    print("\nThe carousels will automatically load these images.")
    print("\n")

if __name__ == "__main__":
    copy_images_for_carousel()
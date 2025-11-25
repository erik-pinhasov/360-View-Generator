import os
import math
import io
import json
from rembg import remove
from PIL import Image
import imageio
import numpy as np

# --- CONFIGURATION ---
INPUT_FOLDER = "raw_images"
OUTPUT_FOLDER = "output"
FRAME_SIZE = 512  # Target size (width/height) of the product in pixels
# ---------------------

def export_animated_gif(processed_frames, output_path):
    """Exports frames to a high-quality GIF."""
    print("Exporting Animated GIF...")
    rgb_frames = [np.array(frame.convert('RGB')) for frame in processed_frames]
    
    try:
        # Duration determines speed (e.g., 0.1s delay between frames)
        imageio.mimsave(output_path, rgb_frames, duration=0.1, loop=0)
        print(f"✅ GIF exported to {output_path}")
    except Exception as e:
        print(f"❌ Error exporting GIF: {e}")

def process():
    if not os.path.exists(OUTPUT_FOLDER):
        os.makedirs(OUTPUT_FOLDER)

    # Get all image files sorted numerically/alphabetically
    files = sorted([f for f in os.listdir(INPUT_FOLDER) if f.lower().endswith(('.jpg', '.jpeg', '.png'))])
    if not files:
        print("Error: No images found in raw_images!")
        return

    print(f"Processing {len(files)} images... This may take a moment.")
    
    processed_frames = []

    # 1. Process and Clean Each Frame
    for filename in files:
        path = os.path.join(INPUT_FOLDER, filename)
        
        try:
            with open(path, 'rb') as f:
                img_data = f.read()
                
            # AI Background Removal (rembg)
            output_data = remove(img_data)
            img = Image.open(io.BytesIO(output_data)).convert('RGBA')
            
            # Resize and Center on square canvas
            img.thumbnail((FRAME_SIZE, FRAME_SIZE), Image.Resampling.LANCZOS)
            canvas = Image.new('RGBA', (FRAME_SIZE, FRAME_SIZE), (0, 0, 0, 0))
            offset_x = (FRAME_SIZE - img.width) // 2
            offset_y = (FRAME_SIZE - img.height) // 2
            canvas.paste(img, (offset_x, offset_y), img) # Use img as mask for paste
            
            processed_frames.append(canvas)
            print(f"Cleaned and resized: {filename}")
        except Exception as e:
            print(f"Failed to process {filename}: {e}")

    # 2. Create Sprite Sheet Grid
    total_frames = len(processed_frames)
    cols = int(math.ceil(math.sqrt(total_frames)))
    rows = int(math.ceil(total_frames / cols))
    
    sheet_width = cols * FRAME_SIZE
    sheet_height = rows * FRAME_SIZE
    
    print(f"Stitching Sprite Sheet: {cols} cols x {rows} rows")
    
    # Create the final sprite sheet image
    sprite_sheet = Image.new('RGBA', (sheet_width, sheet_height))
    
    for i, frame in enumerate(processed_frames):
        col = i % cols
        row = i // cols
        sprite_sheet.paste(frame, (col * FRAME_SIZE, row * FRAME_SIZE))

    # 3. Save Optimized WebP Image
    sprite_name = "product_sprite.webp"
    output_path = os.path.join(OUTPUT_FOLDER, sprite_name)
    sprite_sheet.save(output_path, 'webp', quality=85)
    
    # 4. Save JSON Configuration
    config_data = {
        "spriteSheetName": sprite_name,
        "totalFrames": total_frames,
        "cols": cols,
        "frameSizePx": FRAME_SIZE
    }

    config_path = os.path.join(OUTPUT_FOLDER, "config.json")
    with open(config_path, 'w') as f:
        json.dump(config_data, f, indent=4)

    print("\n✅ SUCCESS: Sprite sheet and config.json generated!")
    print(f"Check the '{OUTPUT_FOLDER}' folder.")

    gif_path = os.path.join(OUTPUT_FOLDER, "product_spin.gif")
    export_animated_gif(processed_frames, gif_path)
    
    print("\n✅ GIF Export Complete.")

if __name__ == "__main__":
    process()
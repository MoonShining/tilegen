#!/usr/bin/env python3
from PIL import Image
import os


def verify_images():
    output_dir = 'output'
    if not os.path.exists(output_dir):
        print(f'Error: {output_dir} directory does not exist')
        return
    
    files = [f for f in os.listdir(output_dir) if f.endswith('.png')]
    files.sort()
    
    print(f'Found {len(files)} PNG files in {output_dir}:')
    print('-' * 60)
    
    for filename in files:
        filepath = os.path.join(output_dir, filename)
        try:
            with Image.open(filepath) as img:
                print(f'✓ {filename:30} Size: {img.size} Mode: {img.mode}')
        except Exception as e:
            print(f'✗ {filename:30} Error: {e}')
    
    print('-' * 60)
    print('Verification complete!')


if __name__ == '__main__':
    verify_images()

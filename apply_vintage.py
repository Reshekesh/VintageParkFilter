#!/usr/bin/env python3
"""
apply_vintage.py
Apply a vintage (retro) filter to an input image using Pillow only.
Usage: python apply_vintage.py [input_filename]
If no filename supplied, defaults to 'park.jpg'.
"""
import sys
import os
import math
from PIL import Image, ImageOps, ImageEnhance, ImageFilter, ImageChops

def ensure_outputs():
    out_dir = 'outputs'
    if not os.path.isdir(out_dir):
        os.makedirs(out_dir)
    return out_dir

def copy_original(img, out_dir, base_name='park'):
    out_path = os.path.join(out_dir, f'{base_name}_original_copy.jpg')
    img.save(out_path)
    print(f'[+] original copied to: {out_path}')

def apply_sepia_tone(img):
    gray = ImageOps.grayscale(img)
    sepia = ImageOps.colorize(gray, '#704214', '#F5DEB3')
    return sepia

def main():
    in_fname = sys.argv[1] if len(sys.argv) > 1 else 'park.jpg'
    if not os.path.isfile(in_fname):
        print(f"Error: input file '{in_fname}' not found. Add your park image as '{in_fname}'")
        sys.exit(1)

    print(f'[+] Opening: {in_fname}')
    img = Image.open(in_fname).convert('RGB')

    out_dir = ensure_outputs()
    base_name = os.path.splitext(os.path.basename(in_fname))[0]
    copy_original(img, out_dir, base_name)

    img = ImageEnhance.Color(img).enhance(0.85)
    img = ImageEnhance.Contrast(img).enhance(0.95)
    img = img.filter(ImageFilter.GaussianBlur(radius=1))

    sepia = apply_sepia_tone(img)
    blended = Image.blend(img, sepia, alpha=0.45)
    blended = ImageEnhance.Brightness(blended).enhance(1.03)
    blended = ImageEnhance.Color(blended).enhance(1.05)

    width, height = blended.size
    vignette = Image.new('L', (width, height), 0)
    cx, cy = width / 2, height / 2
    max_dist = math.hypot(cx, cy)
    vign_pixels = vignette.load()

    for y in range(height):
        for x in range(width):
            dx, dy = x - cx, y - cy
            dist = math.hypot(dx, dy)
            nd = dist / max_dist
            val = int(255 * (1 - (nd ** 2)))
            if val < 0: val = 0
            vign_pixels[x, y] = val

    dark = Image.new('RGB', blended.size, (20, 10, 0))
    blended = Image.composite(blended, dark, vignette)

    noise = Image.effect_noise((width, height), 100).convert('L')
    noise = ImageEnhance.Brightness(noise).enhance(0.08)
    noise_rgb = Image.merge('RGB', (noise, noise, noise))
    blended = ImageChops.add(blended, noise_rgb)

    out_path = os.path.join(out_dir, f'{base_name}_vintage.jpg')
    blended.save(out_path, quality=95)
    print(f'[+] Vintage image saved to: {out_path}')

if __name__ == '__main__':
    main()

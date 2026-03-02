import sys
import json
import os
import argparse
from datetime import datetime
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import textwrap
import math

def create_gradient(size):
    width, height = size
    gradient = Image.new('L', (width, height), 0)
    draw = ImageDraw.Draw(gradient)
    for y in range(int(height * 0.4)):
        alpha = int(255 * (1 - y / (height * 0.4)))
        draw.line([(0, y), (width, y)], fill=alpha)
    for y in range(int(height * 0.6), height):
        alpha = int(255 * ((y - height * 0.6) / (height * 0.4)))
        draw.line([(0, y), (width, y)], fill=alpha)
    return gradient

def get_text_dimensions(text, font):
    bbox = font.getbbox(text)
    return bbox[2] - bbox[0], bbox[3] - bbox[1]

def wrap_text_by_pixels(text, font, max_pixel_width):
    words = text.split()
    lines = []
    current_line = []
    for word in words:
        test_line = " ".join(current_line + [word])
        w, _ = get_text_dimensions(test_line, font)
        if w <= max_pixel_width:
            current_line.append(word)
        else:
            if current_line:
                lines.append(" ".join(current_line))
            current_line = [word]
    if current_line:
        lines.append(" ".join(current_line))
    return lines

def generate_card(template_path, image_path, text, filename, custom_title=None, card_index=None, card_type="content"):
    if not os.path.exists(template_path):
        sys.exit(1)
    with open(template_path, 'r') as f:
        config = json.load(f)

    target_w, target_h = config['canvas']['width'], config['canvas']['height']
    output_path = os.path.abspath(filename)
    os.makedirs(os.path.dirname(output_path), exist_ok=True)

    img_bg = Image.open(image_path).convert('RGB')
    
    # Logic Center Crop to Fill 1080x1920 (9:16)
    bg_w, bg_h = img_bg.size
    target_aspect = target_w / target_h
    current_aspect = bg_w / bg_h
    
    if current_aspect > target_aspect:
        # Image is wider than 9:16 - Crop sides
        new_width = int(bg_h * target_aspect)
        left = (bg_w - new_width) / 2
        img_bg = img_bg.crop((left, 0, left + new_width, bg_h))
    elif current_aspect < target_aspect:
        # Image is taller than 9:16 - Crop top/bottom
        new_height = int(bg_w / target_aspect)
        top = (bg_h - new_height) / 2
        img_bg = img_bg.crop((0, top, bg_w, top + new_height))
    
    img_bg = img_bg.resize((target_w, target_h), Image.Resampling.LANCZOS)
    
    dim_layer = Image.new('RGBA', (target_w, target_h), (0, 0, 0, int(255 * 0.15)))
    img_bg = Image.alpha_composite(img_bg.convert('RGBA'), dim_layer).convert('RGB')
    img_bg.paste(Image.new('RGB', (target_w, target_h), (0, 0, 0)), (0, 0), create_gradient((target_w, target_h)))

    canvas = img_bg
    draw = ImageDraw.Draw(canvas)
    font_path = "/home/vietnx/WorkSpace/PsychologicalCard/templates/fonts/Chalkboard.ttf"
    
    # Phân biệt Style dựa trên Type
    is_cover = (card_type == "cover")
    
    try:
        # Cover dùng size 0.08 (theo yêu cầu), Content dùng size trong template
        title_size_ratio = 0.08 if is_cover else config['content_area']['title']['font_size_ratio']
        title_size = int(target_w * title_size_ratio)
        title_f = ImageFont.truetype(font_path, title_size)
        body_f = ImageFont.truetype(font_path, int(target_w * config['content_area']['body']['font_size_ratio']))
        footer_f = ImageFont.truetype(font_path, int(target_w * config['content_area']['footer']['font_size_ratio']))
    except:
        title_f = body_f = footer_f = ImageFont.load_default()

    # Title Rendering
    curr_y = int(target_h * 0.4) if is_cover else config['content_area']['title']['margin_top']
    
    # Logic đánh số: Chỉ đánh số nếu là type 'content' và card_index > 0
    prefix = ""
    if not is_cover and card_index is not None:
        try:
            idx = int(card_index)
            if idx > 0: prefix = f"{idx}. "
        except: pass
        
    final_title = str(custom_title) if custom_title else "INSIGHT"
    title_text = f"{prefix}{final_title}"
    
    title_lines = wrap_text_by_pixels(title_text.upper(), title_f, target_w - 100)
    title_line_height = int(title_size * config['content_area']['title']['line_height'])
    for line in title_lines:
        draw.text((target_w // 2, curr_y), line, fill=(255,255,255), font=title_f, anchor="mt")
        curr_y += title_line_height

    # Body Rendering
    # - Content cards: render full body.
    # - Cover card: render a short hook line(s) under the title if `text` is provided.
    if is_cover:
        hook = (text or "").strip()
        if hook:
            curr_y += int(target_h * 0.02)  # small gap under title
            hook_lines = wrap_text_by_pixels(hook, body_f, target_w - 140)
            # keep hook compact on cover
            hook_lines = hook_lines[:2]
            hook_line_height = int(target_w * config['content_area']['body']['font_size_ratio'] * 1.35)
            for line in hook_lines:
                draw.text((target_w // 2 + 1, curr_y + 1), line, fill=(0,0,0,100), font=body_f, anchor="mt")
                draw.text((target_w // 2, curr_y), line, fill=(255,255,255), font=body_f, anchor="mt")
                curr_y += hook_line_height
    else:
        curr_y += config['content_area']['body']['margin_top']
        body_lines = wrap_text_by_pixels(text, body_f, target_w - 100)
        body_line_height = int(target_w * config['content_area']['body']['font_size_ratio'] * 1.5)
        for line in body_lines:
            draw.text((target_w // 2 + 1, curr_y + 1), line, fill=(0,0,0,100), font=body_f, anchor="mt")
            draw.text((target_w // 2, curr_y), line, fill=(255,255,255), font=body_f, anchor="mt")
            curr_y += body_line_height
    
    footer_text = config['content_area']['footer']['text'].format(date=datetime.now().strftime("%d %m %Y"))
    draw.text((target_w // 2, target_h - config['content_area']['footer']['padding']), footer_text, fill=(180,180,180), font=footer_f, anchor="mb")
    canvas.save(output_path)

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument('--template', required=True)
    parser.add_argument('--image', required=True)
    parser.add_argument('--output', required=True)
    parser.add_argument('--json_input', help="Path to JSON file")
    args = parser.parse_args()

    if args.json_input and os.path.exists(args.json_input):
        with open(args.json_input, 'r') as f:
            data = json.load(f)
            # LẤY CẢ TRƯỜNG TYPE TỪ JSON
            generate_card(args.template, args.image, data.get('content', ''), args.output, data.get('headline'), data.get('card_index'), data.get('type', 'content'))

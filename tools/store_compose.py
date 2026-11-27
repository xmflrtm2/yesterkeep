"""itch store images: cover 630x500 + screenshots (2026-11-27).

    py -I tools\\store_compose.py <raw_banner_dir> <store_shots_dir>
        raw_banner_dir  : banner_past.png + banner_now.png from  tools\\readme_shots.py <dir> banner_past banner_now
        store_shots_dir : PNGs from tools\\store_shots.py
    -> store\\cover.png (630x500) + store\\shots\\NN-<name>.jpg (1280x720, the order they go on the itch page)
"""
import os, sys
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from readme_compose import font, text_shadow, gradient, GOLD, CYAN, WHITE  # noqa: E402 (main() only runs as a script)

GAME = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(GAME, 'store')
ORDER = ['roots_past', 'twins', 'map', 'relic', 'warden']  # frozen ghost first (the hook), then run structure, then the boss


def cover(raw):
    past = Image.open(os.path.join(raw, 'banner_past.png')).convert('RGBA')
    now = Image.open(os.path.join(raw, 'banner_now.png')).convert('RGBA')
    # 630x500 = 1.26:1 -> take a 806x640 window around the seam of the two-guards room
    box = (240, 40, 1046, 680)
    past, now = past.crop(box), now.crop(box)
    past, now = past.resize((630, 500), Image.LANCZOS), now.resize((630, 500), Image.LANCZOS)
    w, h = past.size
    top_x, bot_x = 360, 250
    mask = Image.new('L', (w, h), 0)
    ImageDraw.Draw(mask).polygon([(0, 0), (top_x, 0), (bot_x, h), (0, h)], fill=255)
    img = now.copy()
    img.paste(past, (0, 0), mask)
    glow = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(glow).line([(top_x, 0), (bot_x, h)], fill=(255, 245, 220, 255), width=8)
    img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(7)))
    ImageDraw.Draw(img).line([(top_x, 0), (bot_x, h)], fill=(255, 250, 240, 235), width=2)
    gradient(img, 0, 90, 190, 0)
    text_shadow(img, (22, 18), 'YESTERDAY', font('georgiab.ttf', 30), GOLD)
    text_shadow(img, (w - 22, 18), 'TODAY', font('georgiab.ttf', 30), CYAN, anchor='ra')
    gradient(img, h - 150, 150, 0, 240)
    text_shadow(img, (w // 2, h - 66), 'YESTERKEEP', font('georgiab.ttf', 58), WHITE, anchor='ms', blur=10)
    text_shadow(img, (w // 2, h - 28), 'Shift the keep. The era you leave freezes.', font('georgiai.ttf', 22), (230, 224, 212), anchor='ms')
    return img


def main():
    raw, shots = sys.argv[1], sys.argv[2]
    os.makedirs(os.path.join(OUT, 'shots'), exist_ok=True)
    c = cover(raw)
    c.convert('RGB').save(os.path.join(OUT, 'cover.png'), optimize=True)
    print('cover', c.size)
    for k, name in enumerate(ORDER, 1):
        im = Image.open(os.path.join(shots, name + '.png')).convert('RGB')
        out = os.path.join(OUT, 'shots', f'{k:02d}-{name}.jpg')
        im.save(out, quality=90, optimize=True, progressive=True)
        print(out, os.path.getsize(out))


if __name__ == '__main__':
    main()

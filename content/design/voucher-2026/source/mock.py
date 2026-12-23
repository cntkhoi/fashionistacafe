# Photo-like mockup: ivory paper + raised blind emboss + gold foil. Usage: mock.py <layer_png_dir> <out_dir>
import sys, numpy as np
from PIL import Image, ImageFilter
D, OUT = sys.argv[1], sys.argv[2]
PAPER = np.array([247, 243, 234], np.float32)
rng = np.random.default_rng(3)

def mask(path):
    im = Image.open(path).convert('L')
    return im, (255 - np.asarray(im, np.float32)) / 255.0

def blur(a, r):
    im = Image.fromarray(np.clip(a * 255, 0, 255).astype(np.uint8))
    return np.asarray(im.filter(ImageFilter.GaussianBlur(r)), np.float32) / 255.0

def shade(m, r=3.0, d=2):
    h = blur(m, r)
    return np.roll(h, (d, d), (0, 1)) - np.roll(h, (-d, -d), (0, 1))  # +ve = lit (top-left facing)

def side(prefix):
    base, _ = mask(f'{D}/{prefix}_print.png')
    H, W = base.size[1], base.size[0]
    n = rng.normal(0, 1, (H // 4, W // 4)).astype(np.float32)
    n = np.asarray(Image.fromarray(((n * 20) + 128).clip(0, 255).astype(np.uint8)).resize((W, H), Image.BICUBIC).filter(ImageFilter.GaussianBlur(1.5)), np.float32) - 128
    img = PAPER[None, None, :] + n[..., None] * 0.18
    # printed ink: use preview colours where print plate is inked
    prev = np.asarray(Image.open(f'{D}/{prefix}_preview.png').convert('RGB'), np.float32)
    _, pm = mask(f'{D}/{prefix}_print.png')
    img = img * (1 - pm[..., None]) + prev * pm[..., None]
    try:
        _, em = mask(f'{D}/{prefix}_emboss.png')
        sh = shade(em)
        img = img * (1 + 0.55 * sh[..., None]) + 10 * blur(em, 1.0)[..., None]
    except FileNotFoundError:
        em = None
    try:
        _, fm = mask(f'{D}/{prefix}_foil.png')
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        t = (xx / W * 1.3 + yy / H * 0.7)
        g = 0.5 + 0.5 * np.sin(t * 6.0) * np.cos(t * 2.3 + 1)
        dark = np.array([150, 112, 48], np.float32); lite = np.array([238, 208, 140], np.float32)
        gold = dark[None, None] + (lite - dark)[None, None] * g[..., None]
        gold += n[..., None] * 0.25
        if em is not None:
            gold *= 1 + 0.9 * shade(em, 2.0, 2)[..., None]
        fm2 = blur(fm, 0.6)
        img = img * (1 - fm2[..., None]) + gold * fm2[..., None]
    except FileNotFoundError:
        pass
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))

def crop_trim(im, bleed_frac=3 / 176):
    w, h = im.size; bx = round(w * bleed_frac); by = round(h * 3 / 86)
    return im.crop((bx, by, w - bx, h - by))

def card_on(bg, card, pos, angle):
    c = card.convert('RGBA').rotate(angle, expand=True, resample=Image.BICUBIC)
    a = np.asarray(c.split()[3], np.float32) / 255
    P = 90
    m = np.zeros((a.shape[0] + 2 * P, a.shape[1] + 2 * P), np.float32); m[P:-P, P:-P] = a
    sh = Image.fromarray((m * 120).astype(np.uint8)).filter(ImageFilter.GaussianBlur(26))
    bg.paste((60, 50, 40), (pos[0] + 12 - P, pos[1] + 24 - P), sh)
    bg.paste(c, pos, c)

sides = {}
for k in ('front_15', 'front_20', 'back'):
    sides[k] = crop_trim(side(k))
    sides[k].save(f'{OUT}/voucher_{k}_flat.png')
cw, ch = sides['back'].size
for v in (15, 20):
    S = 0.62
    f = sides[f'front_{v}'].resize((int(cw * S), int(ch * S)), Image.LANCZOS)
    b = sides['back'].resize((int(cw * S), int(ch * S)), Image.LANCZOS)
    BW, BH = int(cw * S * 1.25), int(ch * S * 2.55)
    yy = np.linspace(0, 1, BH)[:, None, None]
    bgc = np.array([216, 208, 194], np.float32) * (1 - 0.12 * yy) + np.zeros((1, BW, 1))
    bg = Image.fromarray(bgc.astype(np.uint8))
    card_on(bg, b, (int(BW * 0.13), int(BH * 0.50)), 2.5)
    card_on(bg, f, (int(BW * 0.06), int(BH * 0.06)), -2.0)
    bg.save(f'{OUT}/fc-voucher-{v}pct_mockup.jpg', quality=90)
print('ok')

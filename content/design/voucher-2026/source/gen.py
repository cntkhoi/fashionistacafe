# FC voucher 2026 generator: 170 x 80 mm, bleed 3 mm.
# Builds HTML per side/variant/layer. Layers: preview | print | foil | emboss
import math, os, sys
SRC = os.path.dirname(os.path.abspath(__file__))
W, H, B = 170, 80, 3          # trim and bleed (mm)
GOLD = '#b8954a'
INK = '#3d3530'                # warm charcoal print ink
TAN = '#b89c64'                # printed hairlines on back
PAPER = '#f7f3ea'
LOGO = open(os.path.join(SRC, 'logo_path.txt')).read().strip()
LW, LH = 3162, 1637.2

def f(v): return f"{v:.3f}"

# ---------------- emboss art (front) ----------------
def arch(x0, x1, top, bot):
    r = (x1 - x0) / 2; cy = top + r
    return f"M{f(x0)},{f(bot)} L{f(x0)},{f(cy)} A{f(r)},{f(r)} 0 0 1 {f(x1)},{f(cy)} L{f(x1)},{f(bot)} Z"

def emboss_front():
    lw = 0.45
    s = []
    # double frame
    for ins in (4.6, 5.9):
        s.append(f'<rect x="{ins}" y="{ins}" width="{f(W-2*ins)}" height="{f(H-2*ins)}" fill="none" stroke="#000" stroke-width="{lw}"/>')
    # arch window on the left
    ax0, ax1, atop, abot = 13.0, 57.0, 11.5, 68.5
    g = 1.7
    s.append(f'<path d="{arch(ax0,ax1,atop,abot)}" fill="none" stroke="#000" stroke-width="{lw}"/>')
    s.append(f'<path d="{arch(ax0+g,ax1-g,atop+g,abot)}" fill="none" stroke="#000" stroke-width="{lw}"/>')
    s.append(f'<line x1="{ax0-2}" y1="{abot}" x2="{ax1+2}" y2="{abot}" stroke="#000" stroke-width="{lw}"/>')
    clip = arch(ax0+g+1.3, ax1-g-1.3, atop+g+1.3, abot)
    cx, sy = (ax0+ax1)/2, abot - 0.0
    rays = []
    step = 7.5
    a = step/2
    while a < 180:
        t = math.radians(180 - a)
        c, sn = math.cos(t), -math.sin(t)
        r0, r1 = 13.5, 80
        rays.append(f'<line x1="{f(cx+r0*c)}" y1="{f(sy+r0*sn)}" x2="{f(cx+r1*c)}" y2="{f(sy+r1*sn)}" stroke="#000" stroke-width="{lw}"/>')
        a += step
    for rr in (8.0, 11.0):
        rays.append(f'<path d="M{f(cx-rr)},{f(sy)} A{rr},{rr} 0 0 1 {f(cx+rr)},{f(sy)}" fill="none" stroke="#000" stroke-width="{lw}"/>')
    rays.append(f'<path d="M{f(cx-5)},{f(sy)} A5,5 0 0 1 {f(cx+5)},{f(sy)} Z" fill="#000"/>')
    s.append(f'<clipPath id="ain"><path d="{clip}"/></clipPath><g clip-path="url(#ain)">{"".join(rays)}</g>')
    return ''.join(s)

def logo_svg(x, y, w, color):
    sc = w / LW
    return (f'<svg style="position:absolute;left:{f(x)}mm;top:{f(y)}mm;width:{f(w)}mm;height:{f(LH*sc)}mm;overflow:visible" '
            f'viewBox="0 -2 {LW} {LH+2}"><path d="{LOGO}" fill="{color}" fill-rule="evenodd"/></svg>')

FONTS = ''.join(
    f"@font-face{{font-family:'{n}';src:url('file://{SRC}/{fn}');font-weight:{wt};font-style:{st}}}"
    for n, fn, wt, st in [('EBG','f2.ttf',400,'normal'),('EBG','f0.ttf',400,'italic'),
                          ('EBG','f3.ttf',500,'normal'),('EBG','f1.ttf',500,'italic'),('EBG','f4.ttf',600,'normal')])

def page(body, layer, bg=True):
    paper = PAPER if (layer == 'preview' and bg) else '#fff'
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>{FONTS}
@page{{size:{W+2*B}mm {H+2*B}mm;margin:0}}
html,body{{margin:0;padding:0}}
.sheet{{position:relative;width:{W+2*B}mm;height:{H+2*B}mm;background:{paper};overflow:hidden}}
.trim{{position:absolute;left:{B}mm;top:{B}mm;width:{W}mm;height:{H}mm}}
.t{{position:absolute;white-space:nowrap;font-family:'EBG';line-height:1}}
.c{{transform:translateX(-50%)}}
</style></head><body><div class="sheet"><div class="trim">{body}</div></div></body></html>"""

def T(x, y, txt, size, color, cls='', weight=400, italic=False, track=0, align='left', idn=''):
    # y = baseline (mm). Use a 0-height box with line-height 0 trick: place box top at baseline - 0.8*size
    st = 'italic' if italic else 'normal'
    tr = f'transform:translateX(-50%);' if align == 'center' else ('transform:translateX(-100%);' if align == 'right' else '')
    return (f'<div class="t {cls}" data-id="{idn}" style="left:{f(x)}mm;top:{f(y-0.8*size)}mm;font-size:{f(size)}mm;'
            f'color:{color};font-weight:{weight};font-style:{st};letter-spacing:{track}em;padding-left:{track}em;{tr}">{txt}</div>')

def front(value, layer):
    show = lambda L: layer == 'preview' or layer == L
    col = lambda L: {'foil': GOLD, 'print': INK, 'emboss': '#000'}[L] if layer == 'preview' else '#000'
    out = []
    RX = 113.5  # centre of right zone
    if show('emboss'):
        c = '#d9d1c0' if layer == 'preview' else '#000'
        art = emboss_front().replace('#000', c)
        out.append(f'<svg style="position:absolute;left:0;top:0;width:{W}mm;height:{H}mm" viewBox="0 0 {W} {H}">{art}</svg>')
    # foil (also embossed: combo die) -> logo + value
    foil_items = []
    lw = 36
    foil_items.append(logo_svg(RX - lw/2, 10.4, lw, 'FOILC'))
    foil_items.append(T(RX, 34.4, 'GIFT VOUCHER', 3.0, 'FOILC', weight=500, track=0.42, align='center', idn='gv'))
    foil_items.append(T(RX, 55.6, f'{value}%', 21.0, 'FOILC', weight=400, align='center', idn='val'))
    # short foil rules flanking GIFT VOUCHER
    foil_items.append(f'<div style="position:absolute;left:{f(RX-38)}mm;top:{f(33.2)}mm;width:12mm;height:0.25mm;background:FOILC"></div>')
    foil_items.append(f'<div style="position:absolute;left:{f(RX+26)}mm;top:{f(33.2)}mm;width:12mm;height:0.25mm;background:FOILC"></div>')
    if show('foil'):
        out += [s.replace('FOILC', col('foil')) for s in foil_items]
    if layer == 'emboss':
        # combo emboss under logo + value (registered with foil)
        out += [s.replace('FOILC', '#000') for s in foil_items if 'height:0.25mm' not in s and 'GIFT' not in s]
    if show('print'):
        out.append(T(RX, 63.0, f'Giảm {value}% trên tổng hoá đơn', 3.05, col('print'), align='center', idn='vi'))
        out.append(T(RX, 67.6, f'{value}% off your total bill', 2.85, col('print'), italic=True, align='center', idn='en'))
    return page(''.join(out), layer)

TERMS = [
    ('Voucher có giá trị trong 45 ngày kể từ ngày phát hành.', 'Valid for 45 days from the date of issue.'),
    ('Áp dụng cho mọi hoá đơn, không yêu cầu giá trị tối thiểu.', 'Applicable to any bill, with no minimum spend.'),
    ('Voucher chỉ sử dụng một lần.', 'Valid for one use only.'),
    ('Không quy đổi thành tiền mặt.', 'Not exchangeable for cash.'),
    ('Không áp dụng đồng thời với các ưu đãi khác.', 'Cannot be combined with any other offer.'),
]

def back(layer):
    col = INK if layer == 'preview' else '#000'
    tan = TAN if layer == 'preview' else '#000'
    goldc = GOLD if layer == 'preview' else '#000'
    o = []
    if layer in ('preview', 'print'):
        # printed hairline frame
        o.append(f'<div style="position:absolute;left:4.6mm;top:4.6mm;width:{W-9.2}mm;height:{H-9.2}mm;border:0.2mm solid {tan};box-sizing:border-box"></div>')
        x0 = 12
        o.append(T(x0, 15.6, 'ĐIỀU KIỆN SỬ DỤNG', 2.7, col, weight=500, track=0.22, idn='h'))
        o.append(T(x0 + 41.6, 15.6, 'Terms &amp; Conditions', 2.7, col, italic=True, idn='h2'))
        y = 23.6
        for vi, en in TERMS:
            o.append(T(x0, y, '·', 2.6, tan, weight=600))
            o.append(T(x0 + 2.6, y, vi, 2.55, col, idn='tvi'))
            o.append(T(x0 + 2.6, y + 3.3, en, 2.35, col, italic=True, idn='ten'))
            y += 8.0
        # right column: fill-in fields
        fx0, fx1 = 106, 158
        fy = 15.6
        for vi, en in [('Số', 'No.'), ('Ngày phát hành', 'Date of issue'), ('Hạn sử dụng', 'Valid until'), ('Xác nhận', 'Authorised by')]:
            o.append(T(fx0, fy, f'{vi} <i style="font-style:italic">/ {en}</i>', 2.3, col, idn='fld'))
            o.append(f'<div style="position:absolute;left:{fx0}mm;top:{f(fy+5.2)}mm;width:{fx1-fx0}mm;height:0.18mm;background:{tan}"></div>')
            fy += 10.6
        # footer
        o.append(f'<div style="position:absolute;left:12mm;top:{f(66.2)}mm;width:{W-24}mm;height:0.18mm;background:{tan}"></div>')
        foot = ('<span style="font-weight:600;letter-spacing:0.14em">FASHIONISTA CAFÉ</span>'
                '&nbsp;&nbsp;·&nbsp;&nbsp;22B Phung Khac Khoan, Sai Gon Ward, HCMC'
                '&nbsp;&nbsp;·&nbsp;&nbsp;9:00 – 22:00'
                '&nbsp;&nbsp;·&nbsp;&nbsp;096 540 1488'
                '&nbsp;&nbsp;·&nbsp;&nbsp;fashionistacafe.com')
        o.append(T(W/2, 71.6, foot, 2.25, col, align='center', idn='foot'))
    return page(''.join(o), layer)

if __name__ == '__main__':
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    for v in (15, 20):
        for L in ('preview', 'print', 'foil', 'emboss'):
            open(f'{out}/front_{v}_{L}.html', 'w').write(front(v, L))
    for L in ('preview', 'print'):
        open(f'{out}/back_{L}.html', 'w').write(back(L))
    print('ok')

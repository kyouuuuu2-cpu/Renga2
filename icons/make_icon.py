#!/usr/bin/env python3
"""「簿记」图标：白底，两个字是两块有颜色的玻璃，右边的字压在左边的字上一点点，
重叠的地方照 Liquid Glass：后面的字透过前面的玻璃看得见（有一点放大、磨砂），重叠处更亮，玻璃边有细的高光。

python3 make_icon.py 输出.png [字=簿记] [字体face=2(SC)|0(JP)] [JSON 参数]
在 2048 上画，缩到 1024 存。需要 numpy、scipy、Pillow 和 Noto Sans CJK Bold。
"""
import json, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import gaussian_filter, map_coordinates, grey_dilation, distance_transform_edt

FONT = '/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
N = 2048
P = dict(
    lw=1.2,          # 左上那条亮线的宽
    width=0.78,      # 两个字合起来的墨宽 / 画布
    ov=0.07,         # 重叠多少（画布的比例）
    dy=-0.006,       # 整体上下挪（负数往上）
    thick=2,         # 笔画加粗（像素，2048 上）
    refr=0.018,      # 折射：后面的字在前面的玻璃里挪多少
    frost=0.0028,    # 磨砂：后面的字糊多少
    tintB=0.7,       # 前面那块玻璃的颜色有多浓（其余是透过去的）
    glow=0.42,       # 重叠处更亮多少
    spec=0.95, spec2=0.3, rim=0.2,
    xrim=0.8,        # 重叠处：前面玻璃的边更亮（参考图里玻璃压在玻璃上那条亮边）
    xedge=0.55,      # 重叠处：透过前面的玻璃看得见后面那个字的轮廓
    shadow=0.20,
    A_top='#C97B3B', A_bot='#874316',     # 簿：焦糖
    B_top='#FFAC45', B_bot='#EB841F',     # 记：琥珀
    bg_top='#FFFFFF', bg_bot='#F3F0EC',
    sh_col='#7A4520',
)


def hexc(h):
    h = h.lstrip('#')
    return np.array([int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)], dtype=np.float32)


def vgrad(top, bot, y0, y1):
    t = np.clip((np.arange(N, dtype=np.float32) - y0) / max(1.0, (y1 - y0)), 0, 1)[:, None, None]
    return (hexc(top)[None, None, :] * (1 - t) + hexc(bot)[None, None, :] * t) * np.ones((1, N, 1), np.float32)


def edges(m):
    """到边的距离（字里面，像素）和朝外的方向"""
    inside = m > 0.5
    dist = distance_transform_edt(inside).astype(np.float32)
    sm = gaussian_filter(m, 6.0)             # 方向用糊过的字形算：只在边附近有意义，中间不会出折痕
    gy, gx = np.gradient(sm)
    n = np.sqrt(gx * gx + gy * gy) + 1e-6
    return dist, -gx / n, -gy / n          # (ox, oy) 朝外


def light(m, dist, ox, oy, k):
    """边上的光：朝左上的边一条细亮线，四周一圈很淡的亮边，底边里面一点回光"""
    up = np.clip(ox * -0.55 + oy * -0.83, 0, 1)
    dn = np.clip(ox * 0.45 + oy * 0.89, 0, 1)
    s = k * 2.0                              # 2048 上的像素比例
    line = up ** 1.4 * np.exp(-dist / (P['lw'] * s))
    rim = np.exp(-dist / (1.1 * s))
    back = dn ** 1.5 * np.exp(-np.maximum(dist - 1.5 * s, 0) / (3.0 * s)) * np.clip((dist - 0.8 * s) / s, 0, 1)
    return np.clip((P['spec'] * line + P['rim'] * rim + P['spec2'] * back) * m, 0, 1)[..., None]


def main():
    out = sys.argv[1]
    chars = sys.argv[2] if len(sys.argv) > 2 else '簿记'
    face = int(sys.argv[3]) if len(sys.argv) > 3 else 2
    if len(sys.argv) > 4:
        P.update(json.loads(sys.argv[4]))
    a_ch, b_ch = chars[0], chars[1]

    # 字号：让两个字（减掉重叠）合起来正好是 width
    probe = ImageFont.truetype(FONT, 1000, index=face)
    bb = [ImageDraw.Draw(Image.new('L', (8, 8))).textbbox((0, 0), c, font=probe) for c in (a_ch, b_ch)]
    w1000 = (bb[0][2] - bb[0][0]) + (bb[1][2] - bb[1][0])
    ovpx = P['ov'] * N
    fs = int(round((P['width'] * N + ovpx) / w1000 * 1000))
    font = ImageFont.truetype(FONT, fs, index=face)
    d0 = ImageDraw.Draw(Image.new('L', (8, 8)))
    ba, bbx = d0.textbbox((0, 0), a_ch, font=font), d0.textbbox((0, 0), b_ch, font=font)
    wa, wb = ba[2] - ba[0], bbx[2] - bbx[0]
    total = wa + wb - ovpx
    x0 = (N - total) / 2
    top, bot = min(ba[1], bbx[1]), max(ba[3], bbx[3])
    ytop = (N - (bot - top)) / 2 + P['dy'] * N
    ya = ytop - top

    def mask(ch, x):
        im = Image.new('L', (N, N), 0)
        ImageDraw.Draw(im).text((x, ya), ch, font=font, fill=255)
        m = np.asarray(im, np.float32) / 255.0
        if P['thick'] > 0:
            r = int(P['thick']); yy, xx = np.mgrid[-r:r + 1, -r:r + 1]
            m = grey_dilation(m, footprint=(xx * xx + yy * yy) <= r * r)
        return m

    mA = mask(a_ch, x0 - ba[0])
    mB = mask(b_ch, x0 + wa - ovpx - bbx[0])
    y0, y1 = ytop, ytop + (bot - top)

    # 底
    img = vgrad(P['bg_top'], P['bg_bot'], 0, N)
    # 影子：大而淡一层，贴地一层
    U = np.maximum(mA, mB)
    shc = hexc(P['sh_col'])
    for sig, off, a in ((0.020, 0.016, P['shadow']), (0.006, 0.005, P['shadow'] * 0.55)):
        s = gaussian_filter(U, sig * N)
        s = np.roll(s, int(off * N), axis=0)[..., None] * a
        img = img * (1 - s) + shc * s

    # 簿：后面那块，颜色浓
    dA, oxA, oyA = edges(mA)
    colA = vgrad(P['A_top'], P['A_bot'], y0, y1)
    a = mA[..., None] * 0.97
    img = img * (1 - a) + colA * a
    img = img + (1 - img) * light(mA, dA, oxA, oyA, 1.0)
    imgA = img.copy()

    # 记：前面那块。透过它看得见后面的簿：边上有折射（往里挪）、整块磨砂，再上颜色
    dB, oxB, oyB = edges(mB)
    d = P['refr'] * N * np.exp(-dB / (0.012 * N))        # 只在玻璃边附近折射
    yy, xx = np.mgrid[0:N, 0:N].astype(np.float32)
    ys, xs = yy + d * oyB, xx + d * oxB                   # 往外取样＝里面看到的被放大
    under = np.empty_like(imgA)
    for c in range(3):
        blur = gaussian_filter(imgA[..., c], P['frost'] * N)
        under[..., c] = map_coordinates(blur, [ys, xs], order=1, mode='nearest')
    mA_under = map_coordinates(gaussian_filter(mA, P['frost'] * N), [ys, xs], order=1, mode='nearest')
    rimA = np.exp(-dA / 4.0) * mA                                    # 簿 的轮廓线
    rimA_under = map_coordinates(gaussian_filter(rimA, 1.5), [ys, xs], order=1, mode='nearest')
    colB = vgrad(P['B_top'], P['B_bot'], y0, y1)
    t_ = P['tintB']
    body = under * (1 - t_) + colB * t_
    g = (P['glow'] * mA_under)[..., None]                 # 两层玻璃叠着的地方更亮（照参考图）
    body = body + (1 - body) * g
    body = body + (1 - body) * (P['xedge'] * rimA_under)[..., None]
    a = mB[..., None]
    img = img * (1 - a) + body * a
    img = img + (1 - img) * light(mB, dB, oxB, oyB, 1.0)
    over = np.clip(gaussian_filter(mA, 3.0) * 1.2, 0, 1)            # 记 压在 簿 上的那一段边
    xr = P['xrim'] * np.exp(-dB / 3.2) * mB * over
    img = img + (1 - img) * xr[..., None]

    im = Image.fromarray((np.clip(img, 0, 1) * 255 + 0.5).astype(np.uint8), 'RGB')
    im.resize((1024, 1024), Image.LANCZOS).save(out)
    print(out, 'font', fs, 'overlap px@1024', round(ovpx / 2))


if __name__ == '__main__':
    main()

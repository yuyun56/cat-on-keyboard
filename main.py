#!/usr/bin/env python3
"""Deny Everything: The Cat on the Keyboard.

Writes /output/entry.png (or ENTRY_OUTPUT): one 900x900 picture
drawn procedurally with only the Python standard library. A cat
sits on a keyboard, caught in the act, wearing an innocent
denying expression with one paw still planted on the keys and
the other raised in protest, while the monitor behind glows
with the gibberish it just typed.
"""

import math
import os
import struct
import zlib

W = 900
H = 900
PIX = bytearray(W * H * 3)


def blend(x, y, color, alpha=1.0):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        if alpha >= 1.0:
            PIX[i], PIX[i + 1], PIX[i + 2] = color
        else:
            PIX[i] = int(PIX[i] * (1 - alpha) + color[0] * alpha)
            PIX[i + 1] = int(PIX[i + 1] * (1 - alpha) + color[1] * alpha)
            PIX[i + 2] = int(PIX[i + 2] * (1 - alpha) + color[2] * alpha)


def rect(x0, y0, x1, y1, color, alpha=1.0):
    for y in range(max(0, int(y0)), min(H, int(y1))):
        for x in range(max(0, int(x0)), min(W, int(x1))):
            blend(x, y, color, alpha)


def ellipse(cx, cy, rx, ry, color, alpha=1.0, rot=0.0):
    reach = int(max(rx, ry)) + 2
    cos_r, sin_r = math.cos(rot), math.sin(rot)
    for y in range(int(cy) - reach, int(cy) + reach + 1):
        for x in range(int(cx) - reach, int(cx) + reach + 1):
            dx, dy = x - cx, y - cy
            u = (dx * cos_r + dy * sin_r) / rx
            v = (-dx * sin_r + dy * cos_r) / ry
            if u * u + v * v <= 1.0:
                blend(x, y, color, alpha)


def polygon(points, color, alpha=1.0):
    ys = [p[1] for p in points]
    for y in range(max(0, int(min(ys))), min(H, int(max(ys)) + 1)):
        xs = []
        for i in range(len(points)):
            x1, y1 = points[i]
            x2, y2 = points[(i + 1) % len(points)]
            if (y1 <= y < y2) or (y2 <= y < y1):
                xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            rect(xs[i], y, xs[i + 1] + 1, y + 1, color, alpha)


def line(x1, y1, x2, y2, color, width=4, alpha=1.0):
    steps = int(max(abs(x2 - x1), abs(y2 - y1))) + 1
    r = width / 2
    for s in range(steps + 1):
        t = s / steps
        ellipse(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, r, r, color, alpha)


def arc(cx, cy, rx, ry, a0, a1, color, width=5):
    steps = 60
    prev = None
    for s in range(steps + 1):
        a = a0 + (a1 - a0) * s / steps
        p = (cx + rx * math.cos(a), cy + ry * math.sin(a))
        if prev:
            line(prev[0], prev[1], p[0], p[1], color, width)
        prev = p


# Tiny 3x5 bitmap font for the gibberish on screen.
FONT = {
    'a': '010101111101101', 's': '011100010001110', 'd': '110101101101110',
    'f': '111100110100100', 'g': '011100101101011', 'h': '101101111101101',
    'j': '001001001101010', 'k': '101101110101101', 'l': '100100100100111',
    ';': '000010000010100', 'q': '010101101110011', 'w': '101101101111101',
    'e': '111100110100111', 'r': '110101110101101', 't': '111010010010010',
    'y': '101101010010010', 'u': '101101101101111', 'i': '111010010010111',
    'o': '010101101101010', 'p': '110101110100100', 'z': '111001010100111',
    'x': '101101010101101', 'c': '011100100100011', 'v': '101101101101010',
    'b': '110101110101110', 'n': '101111111101101', ' ': '000000000000000',
}


def text(x, y, s, color, scale=4):
    for ch in s:
        glyph = FONT.get(ch, FONT[' '])
        for row in range(5):
            for col in range(3):
                if glyph[row * 3 + col] == '1':
                    rect(x + col * scale, y + row * scale,
                         x + (col + 1) * scale - 1, y + (row + 1) * scale - 1,
                         color)
        x += 4 * scale


def draw():
    # Night room: deep blue wall, warm desk.
    for y in range(H):
        t = y / H
        rect(0, y, W, y + 1, (int(24 + 30 * t), int(28 + 22 * t), int(58 + 30 * t)))
    rect(0, 700, W, H, (96, 62, 40))
    rect(0, 700, W, 716, (128, 84, 52))

    # Monitor glowing behind the cat.
    rect(78, 48, 822, 452, (18, 20, 30))
    rect(78, 48, 822, 60, (52, 58, 82))
    rect(104, 74, 796, 426, (196, 232, 214))
    rect(104, 74, 796, 112, (38, 92, 84))
    ellipse(132, 93, 10, 10, (244, 114, 96))
    ellipse(164, 93, 10, 10, (250, 204, 92))
    ellipse(196, 93, 10, 10, (110, 220, 140))
    ink = (24, 70, 60)
    text(128, 132, 'asdfghjkl;;;;', ink, 5)
    text(128, 176, 'qwertyuiopasdf', ink, 5)
    text(128, 220, 'zxcvbnasdfghjk', ink, 5)
    text(128, 264, ';;;;lkjhgfdsaq', ink, 5)
    text(128, 308, 'poiuytrewqzxcv', ink, 5)
    rect(452, 304, 468, 338, ink)  # blinking cursor block
    # Screen glow spilling onto the desk.
    ellipse(450, 470, 430, 90, (150, 220, 200), 0.18)
    rect(408, 452, 492, 512, (18, 20, 30))
    rect(330, 500, 570, 522, (18, 20, 30))

    orange = (242, 150, 62)
    orange_dark = (214, 112, 38)
    cream = (255, 236, 205)
    pink = (248, 150, 160)

    # Tail curling out to the right, tip twitching up.
    arc(660, 700, 150, 105, -0.4, 2.5, orange, 46)
    arc(660, 700, 150, 105, -0.4, 0.5, orange_dark, 46)
    ellipse(798, 648, 30, 30, cream)

    # Body planted squarely behind (on) the keyboard.
    ellipse(450, 712, 252, 198, orange)
    ellipse(450, 748, 168, 140, cream)
    for dx in (-190, -150, 150, 190):
        arc(450 + dx, 660, 34, 62, 0.3, 2.8, orange_dark, 13)

    # Head: big close-up, ears up in alarm.
    polygon([(292, 330), (322, 168), (428, 262)], orange)
    polygon([(608, 330), (578, 168), (472, 262)], orange)
    polygon([(322, 306), (338, 212), (398, 268)], pink)
    polygon([(578, 306), (562, 212), (502, 268)], pink)
    ellipse(450, 452, 212, 186, orange)
    ellipse(450, 528, 132, 92, cream)
    # Forehead stripes.
    for dx in (-72, 0, 72):
        line(450 + dx, 292, 450 + dx, 348, orange_dark, 15)
    # Cheek stripes.
    for side in (-1, 1):
        line(450 + side * 196, 452, 450 + side * 148, 466, orange_dark, 12)
        line(450 + side * 192, 500, 450 + side * 146, 500, orange_dark, 12)

    # Innocent denying face: huge eyes glancing sideways, brows up.
    for side in (-1, 1):
        ex = 450 + side * 88
        ellipse(ex, 448, 52, 60, (255, 255, 255))
        ellipse(ex - 22, 440, 21, 30, (34, 30, 40))   # pupils look away
        ellipse(ex - 29, 428, 7, 10, (255, 255, 255))
        arc(ex, 398, 54, 30, math.pi * 1.08, math.pi * 1.92, orange_dark, 9)
    # Nose and a tiny flat "who, me?" mouth.
    polygon([(432, 516), (468, 516), (450, 536)], pink)
    arc(432, 538, 20, 14, 0.15 * math.pi, 0.95 * math.pi, (120, 62, 40), 6)
    arc(468, 538, 20, 14, 0.05 * math.pi, 0.85 * math.pi, (120, 62, 40), 6)
    ellipse(322, 530, 34, 18, pink, 0.55)
    ellipse(578, 530, 34, 18, pink, 0.55)
    # Whiskers.
    for side in (-1, 1):
        for dy, tilt in ((-16, -26), (2, 0), (20, 26)):
            line(450 + side * 70, 524 + dy, 450 + side * 228, 524 + dy + tilt,
                 (255, 248, 235), 5)

    # Keyboard in the foreground, slightly askew under the cat.
    polygon([(64, 748), (836, 724), (876, 884), (24, 884)], (34, 38, 54))
    polygon([(84, 760), (816, 738), (848, 868), (52, 868)], (52, 58, 80))
    key = (226, 232, 244)
    for row in range(3):
        y = 762 + row * 38
        for col in range(13):
            x = 96 + col * 57 + row * 12
            pressed = (row == 1 and col in (8, 9)) or (row == 2 and col == 9)
            rect(x, y + (6 if pressed else 0), x + 46, y + 30,
                 (250, 196, 92) if pressed else key)
    # (No space bar row: the cat is sitting on it.)

    # Right paw still planted firmly on the keys.
    line(612, 648, 648, 772, orange, 74)
    ellipse(652, 792, 62, 40, orange)
    for dx in (-38, -13, 13, 38):
        ellipse(652 + dx, 820, 15, 17, cream)
        line(652 + dx, 800, 652 + dx, 816, orange_dark, 5)
    # Letters escaping from under the paw, big enough to read.
    for x, y, ch in ((688, 636, 'a'), (742, 584, 's'), (668, 566, ';')):
        text(x + 3, y + 3, ch, (24, 28, 58), 9)
        text(x, y, ch, (255, 224, 130), 9)

    # Left paw raised in protest: "not me!"
    line(300, 660, 196, 540, orange, 70)
    ellipse(186, 516, 54, 62, orange)
    ellipse(186, 528, 30, 34, pink)
    for dx, dy in ((-40, -48), (-14, -62), (14, -62), (40, -48)):
        ellipse(186 + dx, 516 + dy, 15, 19, pink)


def save(path):
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)
        raw += PIX[y * stride:(y + 1) * stride]

    def chunk(kind, data):
        c = struct.pack('>I', len(data)) + kind + data
        return c + struct.pack('>I', zlib.crc32(kind + data) & 0xffffffff)

    png = (b'\x89PNG\r\n\x1a\n'
           + chunk(b'IHDR', struct.pack('>IIBBBBB', W, H, 8, 2, 0, 0, 0))
           + chunk(b'IDAT', zlib.compress(bytes(raw), 6))
           + chunk(b'IEND', b''))
    parent = os.path.dirname(path)
    if parent:
        os.makedirs(parent, exist_ok=True)
    with open(path, 'wb') as f:
        f.write(png)
    return len(png)


def main():
    draw()
    out_path = os.environ.get('ENTRY_OUTPUT', '/output/entry.png')
    size = save(out_path)
    print(f'Wrote {W}x{H} PNG ({size} bytes) to {out_path}')


if __name__ == '__main__':
    main()

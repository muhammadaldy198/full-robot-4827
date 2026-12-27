import os, zlib, struct, math

W, H, SS = 600, 800, 2
MODE = "chair"
px = bytearray(W * SS * H * SS * 3)

def blend(x, y, c, a=255):
    if 0 <= x < W * SS and 0 <= y < H * SS:
        i = (y * W * SS + x) * 3
        if a >= 255:
            px[i], px[i+1], px[i+2] = c
        else:
            px[i]   += (c[0] - px[i]) * a // 255
            px[i+1] += (c[1] - px[i+1]) * a // 255
            px[i+2] += (c[2] - px[i+2]) * a // 255

def span(y, x0, x1, c, a=255):
    y = int(round(y * SS)); x0 = int(round(x0 * SS)); x1 = int(round(x1 * SS))
    if y < 0 or y >= H * SS: return
    x0 = max(0, x0); x1 = min(W * SS - 1, x1)
    if a >= 255:
        row = bytes(c) * (x1 - x0 + 1)
        i = (y * W * SS + x0) * 3
        px[i:i+len(row)] = row
    else:
        for x in range(x0, x1 + 1): blend(x, y, c, a)

def poly(pts, c, a=255):
    ys = [p[1] for p in pts]
    y = math.ceil(min(ys) * SS) / SS
    while y <= max(ys):
        xs = []
        for i in range(len(pts)):
            x1, y1 = pts[i]; x2, y2 = pts[(i + 1) % len(pts)]
            if (y1 <= y < y2) or (y2 <= y < y1):
                xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            span(y, xs[i], xs[i+1], c, a)
        y += 1 / SS

def ellipse(cx, cy, rx, ry, c, a=255):
    y = cy - ry
    while y <= cy + ry:
        t = (y - cy) / ry
        dx = rx * math.sqrt(max(0.0, 1 - t * t))
        span(y, cx - dx, cx + dx, c, a)
        y += 1 / SS

def rrect(x, y, w, h, r, c, a=255):
    pts = []
    for cx, cy, s in [(x+w-r, y+r, -90), (x+w-r, y+h-r, 0), (x+r, y+h-r, 90), (x+r, y+r, 180)]:
        for k in range(9):
            t = math.radians(s + k * 11.25)
            pts.append((cx + r * math.cos(t), cy + r * math.sin(t)))
    poly(pts, c, a)

def line(x1, y1, x2, y2, w, c, a=255):
    d = math.hypot(x2 - x1, y2 - y1) or 1
    nx, ny = -(y2 - y1) / d * w / 2, (x2 - x1) / d * w / 2
    poly([(x1+nx, y1+ny), (x2+nx, y2+ny), (x2-nx, y2-ny), (x1-nx, y1-ny)], c, a)
    ellipse(x1, y1, w/2, w/2, c, a); ellipse(x2, y2, w/2, w/2, c, a)

def arch(x, y, w, h, c, a=255):
    rrect(x, y + w/2, w, h - w/2, 4, c, a)
    ellipse(x + w/2, y + w/2, w/2, w/2, c, a)

FONT = {
 'A':"01110 10001 10001 11111 10001 10001 10001",'B':"11110 10001 10001 11110 10001 10001 11110",
 'C':"01110 10001 10000 10000 10000 10001 01110",'D':"11100 10010 10001 10001 10001 10010 11100",
 'E':"11111 10000 10000 11110 10000 10000 11111",'F':"11111 10000 10000 11110 10000 10000 10000",
 'G':"01110 10001 10000 10111 10001 10001 01111",'H':"10001 10001 10001 11111 10001 10001 10001",
 'I':"01110 00100 00100 00100 00100 00100 01110",'J':"00111 00010 00010 00010 00010 10010 01100",
 'K':"10001 10010 10100 11000 10100 10010 10001",'L':"10000 10000 10000 10000 10000 10000 11111",
 'M':"10001 11011 10101 10101 10001 10001 10001",'N':"10001 11001 10101 10011 10001 10001 10001",
 'O':"01110 10001 10001 10001 10001 10001 01110",'P':"11110 10001 10001 11110 10000 10000 10000",
 'Q':"01110 10001 10001 10001 10101 10010 01101",'R':"11110 10001 10001 11110 10100 10010 10001",
 'S':"01111 10000 10000 01110 00001 00001 11110",'T':"11111 00100 00100 00100 00100 00100 00100",
 'U':"10001 10001 10001 10001 10001 10001 01110",'V':"10001 10001 10001 10001 10001 01010 00100",
 'W':"10001 10001 10001 10101 10101 10101 01010",'X':"10001 01010 00100 00100 00100 01010 10001",
 'Y':"10001 01010 00100 00100 00100 00100 00100",'Z':"11111 00001 00010 00100 01000 10000 11111",
 '0':"01110 10001 10001 10001 10001 10001 01110",'1':"00100 01100 00100 00100 00100 00100 01110",
 '2':"01110 10001 00001 00110 01000 10000 11111",'3':"11111 00010 00100 00010 00001 10001 01110",
 '4':"00010 00110 01010 10010 11111 00010 00010",'5':"11111 10000 11110 00001 00001 10001 01110",
 '6':"00110 01000 10000 11110 10001 10001 01110",'7':"11111 00001 00010 00100 01000 01000 01000",
 '8':"01110 10001 10001 01110 10001 10001 01110",'9':"01110 10001 10001 01111 00001 00010 01100",
 "'":"00100 00100 01000 00000 00000 00000 00000",' ':"00000 00000 00000 00000 00000 00000 00000",
 '!':"00100 00100 00100 00100 00100 00000 00100",'.':"00000 00000 00000 00000 00000 00000 00100",
}
def text(s, cx, y, scale, c):
    w = len(s) * 6 * scale - scale
    x = cx - w / 2
    for ch in s:
        rows = FONT[ch].split()
        for r in range(7):
            for k in range(5):
                if rows[r][k] == '1':
                    rrect(x + k*scale - scale*0.08, y + r*scale - scale*0.08,
                          scale*1.16, scale*1.16, scale*0.22, c)
        x += 6 * scale
    return w

CREAM=(255,243,214); INK=(38,32,54); TEAL=(13,110,110); TEALD=(8,74,82); TEALL=(35,150,145)
CORAL=(238,90,70); GOLD=(245,183,49); AMBER=(255,205,92); WOOD=(122,72,40); WOODD=(84,46,26)
PLUM=(86,62,110); PAVE=(205,188,174); PAVED=(158,138,130); SKY1=(126,214,233); SKY2=(255,240,205)

def backdrop():
    for k in range(H * SS):
        t = k / (H * SS)
        c = tuple(int(SKY1[i] + (SKY2[i]-SKY1[i]) * t) for i in range(3))
        span(k / SS, 0, W, c)
    ellipse(512, 86, 42, 42, GOLD); ellipse(512, 86, 54, 54, GOLD, 60)
    for cx, cy, s in [(92,80,1),(470,150,0.7),(120,180,0.6)]:
        ellipse(cx, cy, 46*s, 17*s, (255,255,255), 220)
        ellipse(cx+28*s, cy-10*s, 32*s, 15*s, (255,255,255), 220)
        ellipse(cx-30*s, cy-6*s, 28*s, 13*s, (255,255,255), 220)
    poly([(0,700),(600,700),(600,800),(0,800)], PAVE)
    poly([(0,700),(600,700),(600,716),(0,716)], PAVED)
    for x in range(-40, 640, 92):
        line(x, 716, x-34, 800, 3, PAVED, 160)
    line(0, 756, 600, 756, 3, PAVED, 140)
    ellipse(300, 722, 238, 26, (90,70,80), 110)

def sign(cx, y, line1, line2, w=452):
    rrect(cx-w/2+6, y+8, w, 118, 26, INK, 90)
    rrect(cx-w/2, y, w, 118, 26, CREAM)
    rrect(cx-w/2, y, w, 118, 26, CORAL, 0)
    for k in range(13):
        ellipse(cx-w/2+24+k*(w-48)/12, y+13, 5, 5, GOLD)
        ellipse(cx-w/2+24+k*(w-48)/12, y+105, 5, 5, GOLD)
    s1 = min(8.6, (w-56) / (len(line1)*6-1))
    text(line1, cx, y+22, s1, INK)
    text(line2, cx, y+79, 4.0, CORAL)

def door(cx, top, bottom, number):
    w = 104
    arch(cx-w/2-8, top-8, w+16, bottom-top+8, GOLD)
    arch(cx-w/2, top, w, bottom-top, WOODD)
    arch(cx-w/2+10, top+10, w-20, bottom-top-20, WOOD)
    arch(cx-30, top+22, 60, 96, AMBER)
    line(cx, top+24, cx, top+116, 5, WOODD)
    line(cx-29, top+70, cx+29, top+70, 5, WOODD)
    ellipse(cx-16, top+48, 13, 20, (255,255,255), 130)
    rrect(cx-36, bottom-118, 72, 86, 8, WOODD, 120)
    ellipse(cx+34, bottom-118, 8, 8, GOLD)
    ellipse(cx, top-40, 42, 42, CORAL)
    ellipse(cx, top-40, 35, 35, (196,64,48))
    text(number, cx, top-65, 7.2, CREAM)
    poly([(cx-72,bottom),(cx+72,bottom),(cx+88,bottom+18),(cx-88,bottom+18)], PAVED)
    poly([(cx-88,bottom+18),(cx+88,bottom+18),(cx+102,bottom+34),(cx-102,bottom+34)], (128,108,104))

def window(x, y, w, h, mini=True):
    arch(x-7, y-7, w+14, h+14, CREAM)
    arch(x, y, w, h, AMBER)
    arch(x+8, y+8, w-16, h-16, (255,224,140))
    line(x+w/2, y+6, x+w/2, y+h-6, 5, WOODD)
    if mini:
        cx = x + w/2
        rrect(cx-27, y+h-104, 54, 66, 18, CORAL)
        rrect(cx-20, y+h-96, 40, 50, 14, (255,140,110))
        ellipse(cx-32, y+h-52, 13, 20, CORAL); ellipse(cx+32, y+h-52, 13, 20, CORAL)
        rrect(cx-34, y+h-46, 68, 20, 9, TEAL)
        line(cx-24, y+h-26, cx-28, y+h-4, 8, WOODD)
        line(cx+24, y+h-26, cx+28, y+h-4, 8, WOODD)
    ellipse(x+22, y+34, 10, 26, (255,255,255), 120)

def planter(cx, cy):
    poly([(cx-34,cy),(cx+34,cy),(cx+24,cy+42),(cx-24,cy+42)], CORAL)
    rrect(cx-38, cy-10, 76, 16, 6, (196,64,48))
    for dx, dy, r in [(-24,-26,18),(0,-38,22),(24,-26,18),(-10,-18,16),(12,-16,15)]:
        ellipse(cx+dx, cy+dy, r, r*0.8, (46,150,84))
    for dx, dy in [(-20,-34),(6,-48),(24,-30)]:
        ellipse(cx+dx, cy+dy, 7, 7, GOLD)

def save(path):
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        for x in range(W):
            r = g = b = 0
            for dy in range(SS):
                base = ((y*SS+dy) * W * SS + x*SS) * 3
                for dx in range(SS):
                    i = base + dx*3
                    r += px[i]; g += px[i+1]; b += px[i+2]
            n = SS * SS
            raw += bytes((r//n, g//n, b//n))
    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xffffffff)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "wb") as f: f.write(png)

def nightbg():
    for y in range(0,800,4):
        t=y/800
        rrect(0,y,600,4,0,(int(18+26*t),int(22+34*t),int(58+52*t)))
    import random as _r
    _r.seed(7)
    for _ in range(70):
        ellipse(_r.randint(10,590),_r.randint(10,300),2,2,(255,250,220),200)
    ellipse(500,110,44,44,(255,244,200)); ellipse(478,96,40,40,(30,36,84))
    rrect(0,700,600,100,0,(120,104,96))
    for x in range(0,601,100):
        line(x,700,x-40,800,4,(100,86,80))
    line(0,700,600,700,6,(90,76,70))

def stringlights(y=300):
    for k in range(9):
        x=70+k*58
        yy=y+int(26*math.sin(k*math.pi/8))
        ellipse(x,yy,9,9,[GOLD,CORAL,(96,220,200)][k%3])

def nightrobot2_scene():
    nightbg()
def lamp_post(x):
    line(x,700,x,520,8,INK); line(x,520,x+34,500,8,INK)
    ellipse(x+44,512,20,20,GOLD,90); ellipse(x+44,512,12,12,(255,240,200))
    rrect(x-16,690,32,12,4,INK)

def fullrobot_scene():
    nightbg()
    # arms holding sign
    line(150,470,70,560,34,(120,200,220)); line(450,470,530,560,34,(120,200,220))
    ellipse(64,574,34,34,(170,230,245)); ellipse(536,574,34,34,(170,230,245))
    # body = building
    rrect(130,360,340,342,36,(120,200,220))
    rrect(150,380,300,302,28,(170,230,245))
    # head
    rrect(196,140,208,200,48,(120,200,220))
    rrect(214,158,172,164,40,(210,245,252))
    line(300,140,300,96,10,INK); ellipse(300,88,18,18,CORAL)
    for cx in (254,346):
        ellipse(cx,238,28,34,INK); ellipse(cx-8,226,10,12,(255,255,255))
    ellipse(222,290,22,13,CORAL,200); ellipse(378,290,22,13,CORAL,200)
    rrect(264,288,72,16,8,INK)
    for cx in (182,418):
        rrect(cx-15,216,30,62,12,GOLD)
    stringlights(366)
    rrect(84,396,432,134,34,GOLD,55)
    sign(300,404,"NOBODY'S","ROBOT SHOP",420)
    ellipse(356,64,15,13,(240,150,190),220); ellipse(343,53,11,10,(240,150,190),220); ellipse(369,53,11,10,(240,150,190),220)
    for wx in (168,350):
        window(wx,540,82,104,mini=False)
        ellipse(wx+41,588,24,26,(120,200,220))
        ellipse(wx+32,582,6,8,INK); ellipse(wx+50,582,6,8,INK)
    door(300,540,700,"0")
    planter(84,688); planter(516,688); lamp_post(56)

def fullcat_scene():
    nightbg()
    line(470,640,540,420,30,(250,200,150)); ellipse(544,404,30,30,(250,200,150))
    rrect(130,360,340,342,60,(250,200,150))
    ellipse(300,250,160,140,(250,200,150))
    poly([(190,190),(230,84),(292,160)],(250,200,150))
    poly([(410,190),(370,84),(308,160)],(250,200,150))

if __name__ == "__main__":
    fullrobot_scene()
    out = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    save(os.path.join(out, "entry.png"))

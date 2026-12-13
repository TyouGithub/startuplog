import math, struct, zlib

def make_icon(size):
    img = [[(0, 0, 0, 0)] * size for _ in range(size)]
    cx = cy = size / 2
    corner = size * 0.22

    # 1. 深色圆角背景 #060810
    bg = (6, 8, 16, 255)
    for y in range(size):
        for x in range(size):
            dx = min(x, size - 1 - x)
            dy = min(y, size - 1 - y)
            if dx < corner and dy < corner:
                dist = math.hypot(corner - dx, corner - dy)
                if dist > corner:
                    continue
            img[y][x] = bg

    # 2. 金色边框
    border = (212, 175, 55, 110)
    pad = max(1, size // 100)
    for y in range(size):
        for x in range(size):
            if img[y][x][3] == 0:
                continue
            for nx, ny in [(x-pad,y),(x+pad,y),(x,y-pad),(x,y+pad)]:
                if nx < 0 or ny < 0 or nx >= size or ny >= size or img[ny][nx][3] == 0:
                    img[y][x] = border
                    break

    def blend(base, color, alpha):
        a = alpha / 255
        return (int(base[0]*(1-a)+color[0]*a),
                int(base[1]*(1-a)+color[1]*a),
                int(base[2]*(1-a)+color[2]*a), 255)

    def draw_line(x0, y0, x1, y1, color, width=1):
        dx, dy = x1-x0, y1-y0
        length = math.hypot(dx, dy)
        if length == 0: return
        steps = int(length * 2) + 1
        for i in range(steps + 1):
            t = i / steps
            fx = x0 + dx * t
            fy = y0 + dy * t
            for ox in range(-width+1, width):
                for oy in range(-width+1, width):
                    px, py = int(fx+ox), int(fy+oy)
                    if 0 <= px < size and 0 <= py < size and img[py][px][3] > 0:
                        img[py][px] = blend(img[py][px], color[:3], color[3])

    def draw_circle(cx2, cy2, rad, color):
        for y in range(int(cy2-rad)-2, int(cy2+rad)+3):
            for x in range(int(cx2-rad)-2, int(cx2+rad)+3):
                if 0 <= x < size and 0 <= y < size:
                    d = math.hypot(x - cx2, y - cy2)
                    if d <= rad:
                        a = min(255, int(color[3] * min(1.0, rad - d + 1)))
                        img[y][x] = blend(img[y][x], color[:3], a)

    scale = size / 28
    lw = max(1, int(size / 120))

    # 3. 六边形轮廓
    hex_pts = [(14,4),(22,9),(22,19),(14,24),(6,19),(6,9)]
    gold = (212, 175, 55, 178)
    for i in range(len(hex_pts)):
        x0, y0 = hex_pts[i][0]*scale, hex_pts[i][1]*scale
        x1, y1 = hex_pts[(i+1)%len(hex_pts)][0]*scale, hex_pts[(i+1)%len(hex_pts)][1]*scale
        draw_line(x0, y0, x1, y1, gold, width=lw+1)

    # 4. 放射线
    ray_c = (212, 175, 55, 102)
    rays = [((14,7),(14,11)),((14,17),(14,21)),
            ((7,10.5),(10.5,12.5)),((17.5,15.5),(21,17.5)),
            ((7,17.5),(10.5,15.5)),((17.5,12.5),(21,10.5))]
    for (ax,ay),(bx,by) in rays:
        draw_line(ax*scale, ay*scale, bx*scale, by*scale, ray_c, width=lw)

    # 5. 中心圆点
    draw_circle(cx, cy, 3*scale, (212, 175, 55, 160))
    draw_circle(cx, cy, 1.5*scale, (255, 220, 100, 230))

    # 转 PNG
    def to_png(pixels, w, h):
        def row(r):
            return b'\x00' + b''.join(struct.pack('BBBB', *px) for px in r)
        raw = b''.join(row(pixels[y]) for y in range(h))
        compressed = zlib.compress(raw, 9)
        def chunk(name, data):
            c = name + data
            return struct.pack('>I', len(data)) + c + struct.pack('>I', zlib.crc32(c) & 0xffffffff)
        ihdr = struct.pack('>IIBBBBB', w, h, 8, 6, 0, 0, 0)
        return b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', ihdr) + chunk(b'IDAT', compressed) + chunk(b'IEND', b'')

    return to_png(img, size, size)

for sz in [192, 512]:
    data = make_icon(sz)
    with open(f'/Users/zhangjiashuo/WorkBuddy/20260314095753/icon{sz}.png', 'wb') as f:
        f.write(data)
    print(f'icon{sz}.png  {len(data)} bytes')
print('done')

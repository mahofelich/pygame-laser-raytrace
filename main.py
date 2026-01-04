import pygame, math

pygame.init()
screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
W, H = screen.get_size()
clock = pygame.time.Clock()

EPS = 1e-6

def norm(x, y):
    l = math.hypot(x, y)
    if l < EPS: return (0.0, 0.0)
    return (x / l, y / l)

def ray_seg_hit(px, py, dx, dy, ax, ay, bx, by):
    """Return (t, hx, hy) for nearest ray hit with segment, or None."""
    vx, vy = (bx - ax, by - ay)
    denom = dx * vy - dy * vx  # cross(d, v)
    if abs(denom) < EPS:
        return None

    apx, apy = (ax - px, ay - py)
    t = (apx * vy - apy * vx) / denom          # cross(ap, v) / denom
    u = (apx * dy - apy * dx) / denom          # cross(ap, d) / denom

    if t > EPS and 0.0 <= u <= 1.0:
        hx, hy = (px + dx * t, py + dy * t)
        return (t, hx, hy)
    return None

def reflect(dx, dy, nx, ny):
    # d' = d - 2*(d·n)*n   (n unit)
    dp = dx * nx + dy * ny
    return (dx - 2 * dp * nx, dy - 2 * dp * ny)

def cast_laser(start, dx, dy, total_len, max_bounces, segments):
    px, py = float(start[0]), float(start[1])
    dx, dy = norm(dx, dy)
    pts = [(px, py)]
    remaining = total_len

    for _ in range(max_bounces):
        best = None  # (t, hx, hy, ax, ay, bx, by)

        for (a, b) in segments:
            ax, ay = a
            bx, by = b
            hit = ray_seg_hit(px, py, dx, dy, ax, ay, bx, by)
            if hit is None:
                continue
            t, hx, hy = hit
            if t <= remaining and (best is None or t < best[0]):
                best = (t, hx, hy, ax, ay, bx, by)

        if best is None:
            # no mirror hit: extend and stop
            pts.append((px + dx * remaining, py + dy * remaining))
            return pts

        t, hx, hy, ax, ay, bx, by = best
        pts.append((hx, hy))
        remaining -= t
        px, py = hx, hy

        # segment normal (pick the one facing incoming ray)
        sx, sy = (bx - ax, by - ay)
        nx, ny = norm(-sy, sx)
        if dx * nx + dy * ny > 0:  # flip normal if pointing same way as ray
            nx, ny = -nx, -ny

        dx, dy = reflect(dx, dy, nx, ny)
        dx, dy = norm(dx, dy)

        # small nudge to avoid immediate re-hit flicker
        px += dx * 0.5
        py += dy * 0.5
        pts[-1] = (px, py)  # keep the visual hit point slightly nudged

        if remaining <= 0:
            break

    pts.append((px + dx * remaining, py + dy * remaining))
    return pts

# --- state ---
pivot = [W // 2, H // 2]
angle = 0.0
rot_speed = 3.0

laser_len = 50000.0
max_bounces = 20

mirrors = []
drawing = False
temp_start = None
temp_end = None

running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                running = False
            elif event.key == pygame.K_c:
                mirrors.clear()

        elif event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 3:  # right click = pivot
                pivot[0], pivot[1] = event.pos
            elif event.button == 1:  # left click = start mirror
                drawing = True
                temp_start = event.pos
                temp_end = event.pos

        elif event.type == pygame.MOUSEMOTION and drawing:
            temp_end = event.pos

        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1 and drawing:
            drawing = False
            if temp_start and temp_end and temp_start != temp_end:
                mirrors.append((temp_start, temp_end))
            temp_start = temp_end = None

    keys = pygame.key.get_pressed()
    if keys[pygame.K_LEFT]:
        angle += rot_speed
    if keys[pygame.K_RIGHT]:
        angle -= rot_speed

    rad = math.radians(angle)
    dx, dy = math.cos(rad), math.sin(rad)

    pts = cast_laser(pivot, dx, dy, laser_len, max_bounces, mirrors)

    screen.fill("white")

    for (a, b) in mirrors:
        pygame.draw.line(screen, "black", a, b, 4)
    if drawing and temp_start and temp_end:
        pygame.draw.line(screen, "gray", temp_start, temp_end, 2)

    pygame.draw.circle(screen, "blue", pivot, 5)

    for i in range(len(pts) - 1):
        pygame.draw.line(screen, "red", pts[i], pts[i + 1], 3)

    pygame.display.flip()
    clock.tick(60)

pygame.quit()

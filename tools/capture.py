"""Record the pictures on the site from the real games, without a window.
Run from anywhere, once per game, using that game's own Python:
  ../runny-runny/venv/bin/python   tools/capture.py 1 OUT
  ../runny-runny-2/venv/bin/python tools/capture.py 2 OUT
Writes OUT/loop-<n>/NNN.png (frames for the moving picture) and OUT/*.png
(stills). Nothing is saved into the game folders."""
import os, random, sys
os.environ["SDL_VIDEODRIVER"] = os.environ["SDL_AUDIODRIVER"] = "dummy"
sys.dont_write_bytecode = True
part, out = sys.argv[1], sys.argv[2]
here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(here, "..", "..", "runny-runny" + ("-2" if part == "2" else "")))
import pygame
import main as m

pygame.init(); pygame.freetype.init()
pygame.display.set_mode(m.WINDOW_SIZE)
s = pygame.Surface(m.WINDOW_SIZE).convert()
font = lambda n: pygame.freetype.SysFont(None, n)
loop = os.path.join(out, "loop-" + part); os.makedirs(loop, exist_ok=True)
count = 0
EVERY = 3  # keep every 3rd frame: 20 pictures a second


def frame(i):
    global count
    if i % EVERY == 0:
        pygame.image.save(pygame.transform.smoothscale(s, (720, 540)), f"{loop}/{count:03}.png"); count += 1


def still(name):
    pygame.image.save(s, f"{out}/{name}.png")


if part == "1":
    big, mid, small = font(90), font(54), font(30)
    bgs = m.build_world_backgrounds(); m.load_obstacle_sprites()
    flag = pygame.Rect(0, 0, m.FLAG_WIDTH, m.FLAG_HEIGHT); flag.midtop = (480, m.FLAG_TOP_MARGIN)
    for i in range(75):
        m.draw_title_screen(s, 200 + i, {"best_runs": []}, big, mid, small)
        frame(i)
        if i == 0: still("1-title")

    def run(world, level, seed, frames, record):
        """Blobby heads up the screen, dodging. Returns False if he gets hit."""
        random.seed(seed)
        st = m.GameState(); p = pygame.Rect(0, 0, 40, 40)
        st.current_world, st.current_level, st.current_screen = world, level, 2
        st.hearts = float(st.max_hearts)
        obs, pits, pus = m.setup_obstacles_for_level(world, level), [], []
        m.reset_screen_layout(st, p, obs, pits, pus, s.get_rect())
        for k, o in enumerate(obs): o.rect.x = random.randint(350, 1300)
        parts, got = [], 0
        path = sorted(st.lava_path, key=lambda r: -r.centery)
        for i in range(frames):
            for o in obs:
                o.update()
                if any(q.collides_with(o.rect) for q in pits): o.respawn()
            goal = min((c for c in st.coins if c.centery < p.centery + 10), key=lambda c: abs(c.centerx - p.centerx) + abs(c.centery - p.centery), default=pygame.Rect(480, 100, 1, 1))
            moves = [(4 if goal.centerx > p.centerx + 4 else -4 if goal.centerx < p.centerx - 4 else 0, -4), (0, -4), (4, 0), (-4, 0), (0, 0), (0, 4)]
            for dx, dy in moves:
                n = p.move(dx, dy).clamp(s.get_rect())
                if any(q.collides_with(n) for q in pits): continue
                if path and not any(r.collidepoint(n.center) for r in path): continue
                if any(o.rect.move(-36, 0).union(o.rect).inflate(16, 16).colliderect(n) for o in obs): continue
                p = n; break
            if any(o.rect.colliderect(p) for o in obs) or p.top < 20: return False
            for c in st.coins[:]:
                if p.colliderect(c):
                    st.coins.remove(c); got += 1
                    m.spawn_burst(parts, c.center, 10, m.COIN_COLOR, speed=3.5, lifetime=22, size=4)
            parts = [q for q in parts if q.update()]
            if not record: continue
            s.blit(bgs[world], (0, 0))
            for seg in st.lava_path: pygame.draw.rect(s, m.LAVA_PATH_COLOR, seg)
            for q in pits + obs + pus: q.draw(s)
            for c in st.coins: m.draw_coin(s, c, i)
            for q in parts: q.draw(s)
            m.draw_player_styled(s, p, m.PLAYER_COLOR, i)
            m.draw_hearts(s, st.hearts, st.max_hearts)
            m.draw_progress_indicator(s, small, world, st.world_name, level, 2, st.total_screens)
            m.draw_timers(s, small, world, 600 + i, 3000 * world + i)
            m.draw_coin_score(s, small, world, 3 + got, 15 * world + got)
            frame(i)
            if i == frames // 2: still("1-" + st.world_name.lower())
        return got >= 1

    for world, level in ((1, 5), (2, 5), (3, 4)):
        seed = next(k for k in range(3000) if run(world, level, k, 108, False))
        run(world, level, seed, 108, True)
else:
    import math
    g = m.Game({"big": font(80), "mid": font(48), "small": font(30), "tiny": font(22)}, m.init_sounds())
    held = set()

    class Keys:
        def __getitem__(self, k): return k in held
    pygame.key.get_pressed = lambda: Keys()
    st = g.state

    def tick(i=None):
        g.update(); g.draw(s)
        if i is not None: frame(i)
    for _ in range(200): tick()
    g.particles.clear(); g.draw(s); still("2-title")
    for i in range(75): tick(i)

    def go(key, pos, frames, shot, at, walk=None, hunt=False, seed=1, **kw):
        random.seed(seed); st.mode = "play"
        for k, v in kw.items(): setattr(st, k, v)
        g.enter_area(key, pos); st.dialog = []; st.banner_timer = st.toast_timer = 0
        g.particles.clear()
        for i in range(frames):
            held.clear()
            if walk:
                held.add(walk(i))
            if hunt and g.enemies:
                e = min(g.enemies, key=lambda e: math.hypot(e.x - g.player.x, e.y - g.player.y))
                dx, dy = e.x - g.player.x, e.y - g.player.y
                if abs(dx) > 34: held.add(pygame.K_RIGHT if dx > 0 else pygame.K_LEFT)
                if abs(dy) > 20: held.add(pygame.K_DOWN if dy > 0 else pygame.K_UP)
                if math.hypot(dx, dy) < 75 and i % 24 < 2: g.handle_key(pygame.K_SPACE)
            st.hearts = st.max_hearts; st.dialog = []
            tick(i)
            if i == at: still(shot)
        held.clear()
    R, L, U, D = pygame.K_RIGHT, pygame.K_LEFT, pygame.K_UP, pygame.K_DOWN
    st.flags["talked_mayor"] = True
    go("market", (180, 345), 96, "2-blobville", 50, walk=lambda i: R, coins=12)
    st.flags.update(bridge1=True, sword=True, feather=True); st.weapons = ["hat", "sword"]; st.weapon = "sword"
    go("water1", (300, 380), 108, "2-water-world", 40, hunt=True, coins=24)
    st.flags.update(armor=True, bridge2=True, boots=True)
    for k in m.LEVEL_ORDER[:7]: st.reached.add(k)
    go("metal1", (380, 200), 108, "2-metal-world", 45, hunt=True, coins=51)
    st.flags.update(trident=True, castle_key=True, bridge3=True, king_intro=True)
    for k in m.LEVEL_ORDER[:13]: st.reached.add(k)
    st.weapons.append("trident"); st.weapon = "trident"
    go("castle_a2", (560, 430), 2, "2-castle-hall", 1, coins=80)
    count -= 1
    def fight(i):
        if i % 30 < 2 and i > 45: g.handle_key(pygame.K_SPACE)
        return U if i < 45 else (L if i % 40 < 20 else R)
    go("throne", (380, 480), 108, "2-castle", 70, walk=fight, coins=96, throne_hp=8)

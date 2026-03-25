import pygame
import sys
import math
import random
import time

pygame.init()

# ── Window ──────────────────────────────────────────────────────────────────
SW, SH = 1100, 700
screen = pygame.display.set_mode((SW, SH))
pygame.display.set_caption("SHADOW REALM  ·  An Adventure")
clock = pygame.time.Clock()

# ── Colours ──────────────────────────────────────────────────────────────────
C = {
    "bg":       (10,  12,  20),
    "floor":    (38,  42,  58),
    "floor2":   (42,  48,  65),
    "wall":     (22,  25,  38),
    "wall_top": (55,  60,  85),
    "player":   (120, 200, 255),
    "player2":  (80,  140, 200),
    "sword":    (220, 220, 180),
    "enemy":    (220,  80,  80),
    "enemy2":   (160,  40,  40),
    "boss":     (200,  60, 200),
    "boss2":    (120,  20, 140),
    "goblin":   (80,  180,  80),
    "goblin2":  (40,  120,  40),
    "hp_bar":   (220,  60,  60),
    "mp_bar":   (60,  120, 220),
    "xp_bar":   (220, 180,  40),
    "green":    (80,  220, 120),
    "gold":     (255, 210,  60),
    "white":    (230, 235, 255),
    "dim":      (120, 130, 160),
    "panel":    (18,  22,  35),
    "accent":   (100, 180, 255),
    "red":      (220,  70,  70),
    "potion":   (180,  60, 200),
    "chest":    (200, 160,  40),
    "door":     (160, 120,  60),
    "fire":     (255, 140,  30),
    "spell":    (80,  160, 255),
    "dmg":      (255, 100,  60),
    "heal":     (80,  240, 140),
    "miss":     (180, 180, 180),
}

# ── Fonts ────────────────────────────────────────────────────────────────────
F = {
    "title":  pygame.font.SysFont("consolas", 48, bold=True),
    "large":  pygame.font.SysFont("consolas", 26, bold=True),
    "med":    pygame.font.SysFont("consolas", 18, bold=True),
    "small":  pygame.font.SysFont("consolas", 14),
    "tiny":   pygame.font.SysFont("consolas", 12),
    "dmg":    pygame.font.SysFont("consolas", 20, bold=True),
}

# ── Constants ────────────────────────────────────────────────────────────────
TILE  = 40
COLS  = 22   # viewport tiles
ROWS  = 16

# ── Tile types ───────────────────────────────────────────────────────────────
WALL  = 0
FLOOR = 1
DOOR  = 2
STAIR = 3

# ══════════════════════════════════════════════════════════════════════════════
# MAP DEFINITIONS  (0=wall 1=floor 2=door 3=stairs)
# ══════════════════════════════════════════════════════════════════════════════
MAPS = [
  # Level 1 – "Dungeon Entrance"
  [
    "######################",
    "#..........#.........#",
    "#..........#.........#",
    "#....####..#....###..#",
    "#....#  #..D....#.#..#",
    "#....#  #..#....#.#..#",
    "#....####..#....###..#",
    "#..........#.........#",
    "##D#########.........#",
    "#..........#....####.#",
    "#..........#....#....#",
    "#....###...#....#.S..#",
    "#....#.#...#....#....#",
    "#....###...#....######",
    "#..........#.........#",
    "######################",
  ],
  # Level 2 – "Catacombs"
  [
    "######################",
    "#....................#",
    "#.###.##.##.###.###.#",
    "#.#.#.#...#.#...#...#",
    "#.###.#...#.###.###.#",
    "#.#...#...#...#...#.#",
    "#.#...####.###.###..#",
    "#..................D.#",
    "#.###.##.##.###.###.#",
    "#...#....#....#.....#",
    "#.#.#.##.##.###.###.#",
    "#.#.#....#....#.#...#",
    "#.###.##.##.####.#..#",
    "#........#......#.S.#",
    "#....................#",
    "######################",
  ],
  # Level 3 – "Boss Chamber"
  [
    "######################",
    "#....................#",
    "#....................#",
    "#....................#",
    "#....##########......#",
    "#....#        #......#",
    "#....#        #......#",
    "#....#  BOSS  #......#",
    "#....#        #......#",
    "#....#        #......#",
    "#....##########......#",
    "#....................#",
    "#....................#",
    "#....................#",
    "#....................#",
    "######################",
  ],
]

def parse_map(raw):
    tiles = []
    for row in raw:
        tr = []
        for ch in row:
            if   ch == '#': tr.append(WALL)
            elif ch == 'D': tr.append(DOOR)
            elif ch == 'S': tr.append(STAIR)
            else:           tr.append(FLOOR)
        # pad to 22
        while len(tr) < 22: tr.append(WALL)
        tiles.append(tr)
    return tiles

LEVELS = [parse_map(m) for m in MAPS]

# ══════════════════════════════════════════════════════════════════════════════
# UTILITY
# ══════════════════════════════════════════════════════════════════════════════
def dist(a, b):
    return math.hypot(a[0]-b[0], a[1]-b[1])

def draw_rect_alpha(surf, col, rect, alpha, radius=0):
    s = pygame.Surface((rect[2], rect[3]), pygame.SRCALPHA)
    pygame.draw.rect(s, (*col, alpha), (0,0,rect[2],rect[3]), border_radius=radius)
    surf.blit(s, (rect[0], rect[1]))

def draw_circle_alpha(surf, col, pos, r, alpha):
    s = pygame.Surface((r*2, r*2), pygame.SRCALPHA)
    pygame.draw.circle(s, (*col, alpha), (r,r), r)
    surf.blit(s, (pos[0]-r, pos[1]-r))

def txt(surf, text, font, col, x, y, center=False):
    s = font.render(str(text), True, col)
    if center: x -= s.get_width()//2
    surf.blit(s, (x, y))

# ══════════════════════════════════════════════════════════════════════════════
# FLOATING TEXT
# ══════════════════════════════════════════════════════════════════════════════
class FloatText:
    def __init__(self, text, x, y, col):
        self.text = text
        self.x, self.y = x, y
        self.col = col
        self.life = 60
        self.max_life = 60

    def update(self):
        self.y -= 1.2
        self.life -= 1

    def draw(self, surf, ox, oy):
        if self.life <= 0: return
        alpha = int(255 * self.life / self.max_life)
        s = F["dmg"].render(self.text, True, self.col)
        ts = pygame.Surface(s.get_size(), pygame.SRCALPHA)
        ts.fill((0,0,0,0))
        ts.blit(s, (0,0))
        ts.set_alpha(alpha)
        surf.blit(ts, (self.x - ox - s.get_width()//2, self.y - oy))

# ══════════════════════════════════════════════════════════════════════════════
# PARTICLE
# ══════════════════════════════════════════════════════════════════════════════
class Particle:
    def __init__(self, x, y, col, vel=None, life=30, size=4):
        self.x, self.y = x, y
        self.col = col
        angle = random.uniform(0, math.pi*2)
        spd   = random.uniform(1, 4)
        self.vx = math.cos(angle)*spd if vel is None else vel[0]+random.uniform(-1,1)
        self.vy = math.sin(angle)*spd if vel is None else vel[1]+random.uniform(-1,1)
        self.life = life
        self.max_life = life
        self.size = size

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.vy += 0.1
        self.life -= 1

    def draw(self, surf, ox, oy):
        if self.life <= 0: return
        alpha = int(255 * self.life / self.max_life)
        r = max(1, int(self.size * self.life / self.max_life))
        draw_circle_alpha(surf, self.col, (int(self.x-ox), int(self.y-oy)), r, alpha)

# ══════════════════════════════════════════════════════════════════════════════
# ITEM
# ══════════════════════════════════════════════════════════════════════════════
class Item:
    def __init__(self, kind, wx, wy):
        self.kind = kind   # "hp", "mp", "gold", "sword", "armor"
        self.wx, self.wy = wx, wy   # world pixel
        self.bob = random.uniform(0, math.pi*2)
        self.collected = False

    @property
    def label(self):
        return {"hp":"Health Potion","mp":"Mana Potion",
                "gold":"Gold Coins","sword":"Iron Sword","armor":"Steel Armor"}.get(self.kind,"?")

    def draw(self, surf, ox, oy):
        if self.collected: return
        self.bob += 0.08
        boff = math.sin(self.bob) * 4
        sx = int(self.wx - ox)
        sy = int(self.wy - oy + boff)
        col_map = {"hp":C["hp_bar"],"mp":C["spell"],"gold":C["gold"],
                   "sword":C["sword"],"armor":(160,180,200)}
        col = col_map.get(self.kind, C["white"])
        # glow
        draw_circle_alpha(surf, col, (sx,sy), 16, 40)
        pygame.draw.circle(surf, col, (sx,sy), 10)
        pygame.draw.circle(surf, C["white"], (sx,sy), 10, 2)
        # icon
        if self.kind == "hp":
            pygame.draw.rect(surf, C["white"], (sx-2, sy-6, 4, 12))
            pygame.draw.rect(surf, C["white"], (sx-6, sy-2, 12, 4))
        elif self.kind == "mp":
            pygame.draw.circle(surf, C["white"], (sx,sy), 4)
        elif self.kind == "gold":
            s = F["tiny"].render("G", True, C["bg"])
            surf.blit(s, (sx-s.get_width()//2, sy-s.get_height()//2))

# ══════════════════════════════════════════════════════════════════════════════
# PROJECTILE (spell)
# ══════════════════════════════════════════════════════════════════════════════
class Spell:
    def __init__(self, x, y, dx, dy, dmg, owner="player"):
        self.x, self.y = x, y
        speed = 7
        l = math.hypot(dx,dy) or 1
        self.vx = dx/l * speed
        self.vy = dy/l * speed
        self.dmg = dmg
        self.owner = owner
        self.life = 60
        self.trail = []

    def update(self, tiles):
        self.trail.append((self.x, self.y))
        if len(self.trail) > 8: self.trail.pop(0)
        self.x += self.vx
        self.y += self.vy
        self.life -= 1
        tc = int(self.x//TILE)
        tr = int(self.y//TILE)
        if 0<=tr<len(tiles) and 0<=tc<len(tiles[0]):
            if tiles[tr][tc] == WALL:
                self.life = 0

    def draw(self, surf, ox, oy):
        for i,(tx,ty) in enumerate(self.trail):
            alpha = int(80 * i / len(self.trail))
            r = 3 + i//2
            draw_circle_alpha(surf, C["spell"], (int(tx-ox),int(ty-oy)), r, alpha)
        pygame.draw.circle(surf, C["white"], (int(self.x-ox), int(self.y-oy)), 6)
        draw_circle_alpha(surf, C["spell"], (int(self.x-ox), int(self.y-oy)), 10, 120)

# ══════════════════════════════════════════════════════════════════════════════
# ENEMY
# ══════════════════════════════════════════════════════════════════════════════
class Enemy:
    def __init__(self, kind, tx, ty, level=1):
        self.kind = kind
        self.x = tx*TILE + TILE//2
        self.y = ty*TILE + TILE//2
        self.tx, self.ty = tx, ty
        self.alive = True
        self.level = level

        stats = {
            "skeleton": (40,  40,  5,  3,  2, 10, 5),
            "goblin":   (30,  60,  4,  4,  3, 8,  6),
            "troll":    (80,  25,  3,  8,  1, 20, 12),
            "boss":     (300, 30,  2,  20, 5, 100,50),
        }
        hp, spd, atkspd, atk, ag, xp, gold = stats.get(kind, stats["skeleton"])
        self.max_hp = hp + level*10
        self.hp = self.max_hp
        self.speed = spd * 0.4
        self.atk_cooldown = atkspd * 30
        self.atk_timer = 0
        self.atk = atk + level*2
        self.aggro_range = ag * TILE
        self.xp_reward = xp + level*3
        self.gold_reward = gold
        self.state = "patrol"
        self.patrol_timer = 0
        self.patrol_dx = random.choice([-1,0,0,1])
        self.patrol_dy = random.choice([-1,0,0,1])
        self.flash = 0
        self.anim = 0

    @property
    def col(self):
        return {"skeleton":C["enemy"],"goblin":C["goblin"],
                "troll":(180,120,60),"boss":C["boss"]}.get(self.kind, C["enemy"])
    @property
    def col2(self):
        return {"skeleton":C["enemy2"],"goblin":C["goblin2"],
                "troll":(120,80,30),"boss":C["boss2"]}.get(self.kind, C["enemy2"])
    @property
    def radius(self):
        return {"skeleton":14,"goblin":12,"troll":20,"boss":28}.get(self.kind, 14)

    def update(self, player, tiles):
        if not self.alive: return
        self.anim += 0.1
        self.atk_timer = max(0, self.atk_timer - 1)
        self.flash = max(0, self.flash - 1)
        px, py = player.x, player.y
        d = dist((self.x, self.y), (px, py))

        if d < self.aggro_range:
            self.state = "chase"
        elif self.state == "chase" and d > self.aggro_range * 1.5:
            self.state = "patrol"

        if self.state == "chase":
            dx = px - self.x
            dy = py - self.y
            l = math.hypot(dx,dy) or 1
            nx = self.x + dx/l * self.speed
            ny = self.y + dy/l * self.speed
            if not self._collide_wall(nx, self.y, tiles): self.x = nx
            if not self._collide_wall(self.x, ny, tiles): self.y = ny
        else:
            self.patrol_timer -= 1
            if self.patrol_timer <= 0:
                self.patrol_timer = random.randint(40, 120)
                self.patrol_dx = random.choice([-1,0,0,0,1])
                self.patrol_dy = random.choice([-1,0,0,0,1])
            nx = self.x + self.patrol_dx * self.speed * 0.5
            ny = self.y + self.patrol_dy * self.speed * 0.5
            if not self._collide_wall(nx, self.y, tiles): self.x = nx
            if not self._collide_wall(self.x, ny, tiles): self.y = ny

        # attack player
        if d < self.radius + player.radius + 5 and self.atk_timer == 0:
            self.atk_timer = self.atk_cooldown
            player.take_damage(self.atk)

    def _collide_wall(self, nx, ny, tiles):
        r = self.radius - 4
        for dx,dy in [(-r,-r),(r,-r),(-r,r),(r,r)]:
            tc = int((nx+dx)//TILE)
            tr = int((ny+dy)//TILE)
            if 0<=tr<len(tiles) and 0<=tc<len(tiles[0]):
                if tiles[tr][tc] == WALL: return True
        return False

    def take_damage(self, dmg):
        self.hp -= dmg
        self.flash = 12
        if self.hp <= 0:
            self.hp = 0
            self.alive = False

    def draw(self, surf, ox, oy):
        if not self.alive: return
        sx = int(self.x - ox)
        sy = int(self.y - oy)
        r  = self.radius
        bob = math.sin(self.anim)*2 if self.state == "patrol" else math.sin(self.anim*2)*3

        col  = (255,200,200) if self.flash else self.col
        col2 = self.col2

        # shadow
        draw_circle_alpha(surf, (0,0,0), (sx, sy+r-2), r-2, 80)
        # body
        pygame.draw.circle(surf, col2, (sx, int(sy+bob)), r)
        pygame.draw.circle(surf, col,  (sx, int(sy+bob)), r-3)

        # face
        if self.kind == "skeleton":
            pygame.draw.circle(surf, C["bg"], (sx-4, int(sy+bob)-2), 3)
            pygame.draw.circle(surf, C["bg"], (sx+4, int(sy+bob)-2), 3)
            pygame.draw.rect(surf, C["bg"], (sx-4, int(sy+bob)+3, 8, 2))
        elif self.kind == "goblin":
            pygame.draw.circle(surf, C["bg"], (sx-3, int(sy+bob)-1), 3)
            pygame.draw.circle(surf, C["bg"], (sx+3, int(sy+bob)-1), 3)
            # ears
            pygame.draw.polygon(surf, col, [(sx-r,int(sy+bob)-4),(sx-r-5,int(sy+bob)-12),(sx-r+4,int(sy+bob)-8)])
            pygame.draw.polygon(surf, col, [(sx+r,int(sy+bob)-4),(sx+r+5,int(sy+bob)-12),(sx+r-4,int(sy+bob)-8)])
        elif self.kind == "boss":
            pygame.draw.circle(surf, C["gold"], (sx-6, int(sy+bob)-4), 4)
            pygame.draw.circle(surf, C["gold"], (sx+6, int(sy+bob)-4), 4)
            # crown
            pts = [(sx-12,int(sy+bob)-r),(sx-8,int(sy+bob)-r-8),(sx-4,int(sy+bob)-r-2),
                   (sx,int(sy+bob)-r-10),(sx+4,int(sy+bob)-r-2),(sx+8,int(sy+bob)-r-8),(sx+12,int(sy+bob)-r)]
            pygame.draw.lines(surf, C["gold"], False, pts, 3)

        # HP bar
        bw = r*2
        bx = sx - r
        by = int(sy + bob) - r - 10
        pygame.draw.rect(surf, C["enemy2"], (bx, by, bw, 5), border_radius=2)
        pygame.draw.rect(surf, C["hp_bar"], (bx, by, int(bw * self.hp/self.max_hp), 5), border_radius=2)

# ══════════════════════════════════════════════════════════════════════════════
# PLAYER
# ══════════════════════════════════════════════════════════════════════════════
class Player:
    def __init__(self):
        self.x = 3*TILE + TILE//2
        self.y = 3*TILE + TILE//2
        self.radius = 16
        self.max_hp = 100
        self.hp = 100
        self.max_mp = 80
        self.mp = 80
        self.speed = 3.0
        self.atk = 15
        self.defense = 2
        self.level = 1
        self.xp = 0
        self.xp_next = 50
        self.gold = 0
        self.inv = {"hp":3, "mp":2}   # potions
        self.sword_level = 1
        self.armor_level = 1
        self.atk_timer = 0
        self.atk_range = 50
        self.atk_anim = 0
        self.hurt_flash = 0
        self.invuln = 0
        self.direction = (1,0)
        self.anim = 0
        self.mp_regen_timer = 0

    def level_up(self):
        self.level += 1
        self.max_hp += 20
        self.hp = min(self.hp+20, self.max_hp)
        self.max_mp += 10
        self.mp = min(self.mp+10, self.max_mp)
        self.atk += 5
        self.xp_next = int(self.xp_next * 1.6)
        return True

    def gain_xp(self, amount):
        self.xp += amount
        leveled = False
        while self.xp >= self.xp_next:
            self.xp -= self.xp_next
            leveled = self.level_up()
        return leveled

    def take_damage(self, dmg):
        if self.invuln > 0: return
        actual = max(1, dmg - self.defense)
        self.hp -= actual
        self.hurt_flash = 20
        self.invuln = 30
        self.hp = max(0, self.hp)

    def heal(self, amount):
        self.hp = min(self.hp + amount, self.max_hp)

    def restore_mp(self, amount):
        self.mp = min(self.mp + amount, self.max_mp)

    def use_hp_potion(self):
        if self.inv.get("hp",0) > 0 and self.hp < self.max_hp:
            self.inv["hp"] -= 1
            self.heal(40)
            return True
        return False

    def use_mp_potion(self):
        if self.inv.get("mp",0) > 0 and self.mp < self.max_mp:
            self.inv["mp"] -= 1
            self.restore_mp(30)
            return True
        return False

    def cast_spell(self, tx, ty):
        cost = 20
        if self.mp < cost: return None
        self.mp -= cost
        dx = tx - self.x
        dy = ty - self.y
        return Spell(self.x, self.y, dx, dy, self.atk+10)

    def update(self, keys, tiles):
        self.anim += 0.12
        self.atk_timer = max(0, self.atk_timer - 1)
        self.hurt_flash = max(0, self.hurt_flash - 1)
        self.invuln = max(0, self.invuln - 1)
        self.atk_anim = max(0, self.atk_anim - 1)
        self.mp_regen_timer += 1
        if self.mp_regen_timer >= 120:
            self.mp_regen_timer = 0
            self.mp = min(self.mp+1, self.max_mp)

        dx, dy = 0, 0
        if keys[pygame.K_w] or keys[pygame.K_UP]:    dy = -1
        if keys[pygame.K_s] or keys[pygame.K_DOWN]:  dy =  1
        if keys[pygame.K_a] or keys[pygame.K_LEFT]:  dx = -1
        if keys[pygame.K_d] or keys[pygame.K_RIGHT]: dx =  1

        if dx or dy:
            l = math.hypot(dx,dy)
            dx,dy = dx/l, dy/l
            self.direction = (dx,dy)
            nx = self.x + dx * self.speed
            ny = self.y + dy * self.speed
            if not self._wall_check(nx, self.y, tiles): self.x = nx
            if not self._wall_check(self.x, ny, tiles): self.y = ny

    def _wall_check(self, nx, ny, tiles):
        r = self.radius - 4
        for ddx,ddy in [(-r,-r),(r,-r),(-r,r),(r,r)]:
            tc = int((nx+ddx)//TILE)
            tr = int((ny+ddy)//TILE)
            if 0<=tr<len(tiles) and 0<=tc<len(tiles[0]):
                if tiles[tr][tc] == WALL: return True
        return False

    def melee_attack(self, enemies):
        if self.atk_timer > 0: return []
        self.atk_timer = 25
        self.atk_anim = 15
        hits = []
        ax = self.x + self.direction[0] * self.atk_range
        ay = self.y + self.direction[1] * self.atk_range
        for e in enemies:
            if not e.alive: continue
            if dist((ax,ay),(e.x,e.y)) < e.radius + 20:
                dmg = random.randint(self.atk-5, self.atk+5)
                e.take_damage(dmg)
                hits.append((e, dmg))
        return hits

    def draw(self, surf, ox, oy):
        sx = int(self.x - ox)
        sy = int(self.y - oy)
        r  = self.radius
        bob = math.sin(self.anim) * 2

        # shadow
        draw_circle_alpha(surf, (0,0,0), (sx, sy+r-1), r-3, 100)

        col = (255,150,150) if self.hurt_flash else C["player"]
        col2 = C["player2"]

        # cape
        cape_pts = [
            (sx - int(self.direction[1]*r*0.8), sy + int(self.direction[0]*r*0.8) + int(bob)),
            (sx + int(self.direction[1]*r*0.8), sy - int(self.direction[0]*r*0.8) + int(bob)),
            (sx - int(self.direction[0]*r*1.2), sy - int(self.direction[1]*r*1.2) + int(bob)),
        ]
        pygame.draw.polygon(surf, (60,40,100), cape_pts)

        # body
        pygame.draw.circle(surf, col2, (sx, int(sy+bob)), r)
        pygame.draw.circle(surf, col,  (sx, int(sy+bob)), r-3)

        # eyes
        ex = sx + int(self.direction[0]*5)
        ey = int(sy+bob) + int(self.direction[1]*5)
        pygame.draw.circle(surf, C["bg"],    (ex-4+int(self.direction[1]*3), ey-3), 3)
        pygame.draw.circle(surf, C["bg"],    (ex+4-int(self.direction[1]*3), ey-3), 3)
        pygame.draw.circle(surf, C["accent"],(ex-4+int(self.direction[1]*3), ey-3), 2)
        pygame.draw.circle(surf, C["accent"],(ex+4-int(self.direction[1]*3), ey-3), 2)

        # sword
        if self.atk_anim > 0:
            prog = self.atk_anim / 15.0
            sw_len = 30
            angle = math.atan2(self.direction[1], self.direction[0])
            angle += (1-prog) * math.pi/2
            ex2 = sx + int(math.cos(angle)*sw_len)
            ey2 = sy + int(math.sin(angle)*sw_len)
            pygame.draw.line(surf, C["sword"], (sx,int(sy+bob)), (ex2,int(ey2+bob)), 4)
            pygame.draw.circle(surf, C["white"], (ex2, int(ey2+bob)), 4)

        # level badge
        s = F["tiny"].render(f"Lv{self.level}", True, C["gold"])
        surf.blit(s, (sx - s.get_width()//2, int(sy+bob) - r - 16))

# ══════════════════════════════════════════════════════════════════════════════
# CAMERA
# ══════════════════════════════════════════════════════════════════════════════
class Camera:
    def __init__(self):
        self.x = 0.0
        self.y = 0.0
        self.target_x = 0.0
        self.target_y = 0.0

    def update(self, player, map_w, map_h):
        self.target_x = player.x - SW//2
        self.target_y = player.y - SH//2
        self.target_x = max(0, min(self.target_x, map_w - SW))
        self.target_y = max(0, min(self.target_y, map_h - SH))
        self.x += (self.target_x - self.x) * 0.12
        self.y += (self.target_y - self.y) * 0.12

# ══════════════════════════════════════════════════════════════════════════════
# HUD
# ══════════════════════════════════════════════════════════════════════════════
def draw_bar(surf, x, y, w, h, val, maxval, col, bg=(30,35,50)):
    pygame.draw.rect(surf, bg, (x,y,w,h), border_radius=h//2)
    fw = int(w * max(0,val) / max(1,maxval))
    if fw > 0:
        pygame.draw.rect(surf, col, (x,y,fw,h), border_radius=h//2)
    pygame.draw.rect(surf, (60,70,100), (x,y,w,h), 1, border_radius=h//2)

def draw_hud(surf, player, level_num, messages):
    # dark panel
    draw_rect_alpha(surf, C["panel"], (10, 10, 280, 120), 200, 10)

    # HP
    txt(surf, f"HP", F["small"], C["hp_bar"], 18, 18)
    draw_bar(surf, 50, 20, 200, 14, player.hp, player.max_hp, C["hp_bar"])
    txt(surf, f"{player.hp}/{player.max_hp}", F["tiny"], C["white"], 56, 22)

    # MP
    txt(surf, f"MP", F["small"], C["spell"], 18, 42)
    draw_bar(surf, 50, 44, 200, 14, player.mp, player.max_mp, C["spell"])
    txt(surf, f"{player.mp}/{player.max_mp}", F["tiny"], C["white"], 56, 46)

    # XP
    txt(surf, f"XP", F["small"], C["xp_bar"], 18, 66)
    draw_bar(surf, 50, 68, 200, 14, player.xp, player.xp_next, C["xp_bar"])
    txt(surf, f"{player.xp}/{player.xp_next}", F["tiny"], C["white"], 56, 70)

    # stats row
    txt(surf, f"Lv {player.level}", F["small"], C["gold"], 18,  92)
    txt(surf, f"⚔ {player.atk}", F["small"],   C["white"], 75,  92)
    txt(surf, f"🪙 {player.gold}", F["small"],  C["gold"],  140, 92)

    # inventory
    draw_rect_alpha(surf, C["panel"], (10, 140, 160, 50), 200, 8)
    txt(surf, "ITEMS", F["tiny"], C["dim"], 18, 145)
    txt(surf, f"❤ x{player.inv.get('hp',0)}  [Q]", F["small"], C["hp_bar"], 18, 160)
    txt(surf, f"✦ x{player.inv.get('mp',0)}  [E]", F["small"], C["spell"],  90, 160)

    # floor
    draw_rect_alpha(surf, C["panel"], (SW-160, 10, 150, 36), 200, 8)
    txt(surf, f"FLOOR  {level_num+1}", F["med"], C["accent"], SW-150, 18)

    # controls hint
    draw_rect_alpha(surf, C["panel"], (SW-220, SH-90, 210, 80), 180, 8)
    for i,(line,col) in enumerate([
        ("WASD / ↑↓←→  Move", C["dim"]),
        ("SPACE  Sword attack", C["dim"]),
        ("RMB    Cast spell", C["dim"]),
        ("Q/E    Use potion", C["dim"]),
    ]):
        txt(surf, line, F["tiny"], col, SW-215, SH-87+i*17)

    # message log
    now = time.time()
    for i,(msg,t,col) in enumerate(messages[-5:]):
        age = now - t
        if age > 4: continue
        alpha = max(0, int(255 * (1 - age/4)))
        s = F["small"].render(msg, True, col)
        ts = pygame.Surface(s.get_size(), pygame.SRCALPHA)
        ts.fill((0,0,0,0))
        ts.blit(s,(0,0))
        ts.set_alpha(alpha)
        surf.blit(ts, (SW//2 - s.get_width()//2, SH-130+i*22))

# ══════════════════════════════════════════════════════════════════════════════
# DRAW MAP
# ══════════════════════════════════════════════════════════════════════════════
def draw_map(surf, tiles, ox, oy):
    rows = len(tiles)
    cols_m = len(tiles[0]) if rows else 0
    for r in range(rows):
        for c in range(cols_m):
            sx = c*TILE - int(ox)
            sy = r*TILE - int(oy)
            if sx > SW+TILE or sy > SH+TILE or sx < -TILE or sy < -TILE:
                continue
            t = tiles[r][c]
            if t == WALL:
                pygame.draw.rect(surf, C["wall"], (sx, sy, TILE, TILE))
                pygame.draw.rect(surf, C["wall_top"], (sx, sy, TILE, 4))
                pygame.draw.rect(surf, (30,34,50), (sx,sy,TILE,TILE),1)
            else:
                shade = C["floor"] if (r+c)%2==0 else C["floor2"]
                pygame.draw.rect(surf, shade, (sx, sy, TILE, TILE))
                if t == DOOR:
                    pygame.draw.rect(surf, C["door"], (sx+6, sy+4, TILE-12, TILE-4))
                    pygame.draw.circle(surf, C["gold"], (sx+TILE//2, sy+TILE//2), 4)
                elif t == STAIR:
                    for i in range(4):
                        pygame.draw.rect(surf, C["wall_top"],
                                         (sx+4+i*4, sy+TILE-10-i*4, TILE-8-i*8, 4))

# ══════════════════════════════════════════════════════════════════════════════
# SPAWN ENEMIES & ITEMS per level
# ══════════════════════════════════════════════════════════════════════════════
ENEMY_SPAWNS = [
    [("skeleton",8,3),("skeleton",14,2),("goblin",5,8),("goblin",17,10),
     ("skeleton",9,12),("troll",14,12)],
    [("goblin",3,3),("goblin",10,4),("skeleton",16,3),("troll",8,8),
     ("skeleton",3,11),("goblin",15,11),("troll",18,7),("skeleton",12,12)],
    [("boss",11,7),("skeleton",6,3),("skeleton",16,3),
     ("goblin",6,12),("goblin",16,12)],
]
ITEM_SPAWNS = [
    [("hp",6,5),("mp",15,6),("gold",10,9),("hp",4,13),("sword",18,4)],
    [("hp",5,5),("mp",12,8),("gold",8,12),("hp",18,9),("armor",4,13)],
    [("hp",4,7),("hp",14,7),("mp",4,12),("mp",14,12)],
]

def spawn_level(lvl):
    enemies = [Enemy(k, tx, ty, lvl+1) for k,tx,ty in ENEMY_SPAWNS[lvl]]
    items   = [Item(k, tx*TILE+TILE//2, ty*TILE+TILE//2) for k,tx,ty in ITEM_SPAWNS[lvl]]
    return enemies, items

# ══════════════════════════════════════════════════════════════════════════════
# SCREENS
# ══════════════════════════════════════════════════════════════════════════════
def draw_menu(surf, tick):
    surf.fill(C["bg"])
    # animated bg dots
    random.seed(0)
    for _ in range(40):
        x = random.randint(0,SW)
        y = random.randint(0,SH)
        r = random.randint(1,3)
        col = random.choice([C["accent"], C["spell"], C["gold"]])
        phase = random.uniform(0, math.pi*2)
        alpha = int(120 + 100*math.sin(tick*0.03 + phase))
        draw_circle_alpha(surf, col, (x,y), r, alpha)

    # title
    t = F["title"].render("SHADOW REALM", True, C["accent"])
    surf.blit(t, (SW//2 - t.get_width()//2, 160))
    sub = F["med"].render("An Adventure of Dungeon and Darkness", True, C["dim"])
    surf.blit(sub, (SW//2 - sub.get_width()//2, 224))
    pygame.draw.line(surf, C["accent"],
                     (SW//2-220, 255), (SW//2+220, 255), 1)

    lines = [
        ("WASD / Arrow Keys", "Move"),
        ("SPACE",             "Sword Attack"),
        ("Right Mouse Button","Cast Spell  (costs MP)"),
        ("Q",                 "Use HP Potion"),
        ("E",                 "Use MP Potion"),
        ("Step on STAIRS",    "Next Floor"),
    ]
    y0 = 290
    for k,v in lines:
        s1 = F["small"].render(k, True, C["gold"])
        s2 = F["small"].render(v, True, C["white"])
        surf.blit(s1, (SW//2-200, y0))
        surf.blit(s2, (SW//2+20,  y0))
        y0 += 26

    pulse = int(200 + 55*math.sin(tick*0.06))
    ps = F["large"].render("Press  ENTER  to Begin", True, (pulse, pulse, 255))
    surf.blit(ps, (SW//2 - ps.get_width()//2, SH-110))

def draw_gameover(surf, player):
    surf.fill((5,5,10))
    t = F["title"].render("YOU DIED", True, C["red"])
    surf.blit(t, (SW//2-t.get_width()//2, 200))
    s = F["med"].render(f"Reached Floor {player.level}  ·  Gold: {player.gold}", True, C["dim"])
    surf.blit(s, (SW//2-s.get_width()//2, 290))
    s2 = F["small"].render("Press  R  to Restart   |   ESC  to Quit", True, C["white"])
    surf.blit(s2, (SW//2-s2.get_width()//2, 380))

def draw_win(surf, player):
    surf.fill((5,8,5))
    t = F["title"].render("VICTORY!", True, C["gold"])
    surf.blit(t, (SW//2-t.get_width()//2, 180))
    s = F["med"].render("The Shadow Realm has been purged!", True, C["green"])
    surf.blit(s, (SW//2-s.get_width()//2, 270))
    stats = [
        f"Hero Level  : {player.level}",
        f"Gold Found  : {player.gold}",
        f"HP Remaining: {player.hp}/{player.max_hp}",
    ]
    for i,st in enumerate(stats):
        ss = F["small"].render(st, True, C["white"])
        surf.blit(ss, (SW//2-ss.get_width()//2, 330+i*30))
    s2 = F["small"].render("Press  R  to Play Again   |   ESC  to Quit", True, C["dim"])
    surf.blit(s2, (SW//2-s2.get_width()//2, 460))

# ══════════════════════════════════════════════════════════════════════════════
# MAIN GAME
# ══════════════════════════════════════════════════════════════════════════════
def new_game():
    player = Player()
    level  = 0
    tiles  = LEVELS[level]
    enemies, items = spawn_level(level)
    spells    = []
    particles = []
    floats    = []
    messages  = []
    camera    = Camera()
    return player, level, tiles, enemies, items, spells, particles, floats, messages, camera

def add_msg(messages, text, col=None):
    messages.append((text, time.time(), col or C["white"]))

def run():
    (player, level, tiles, enemies, items,
     spells, particles, floats, messages, camera) = new_game()

    state = "menu"
    tick  = 0
    map_w = len(tiles[0]) * TILE
    map_h = len(tiles)    * TILE

    while True:
        dt  = clock.tick(60)
        mx, my = pygame.mouse.get_pos()
        keys = pygame.key.get_pressed()

        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                pygame.quit(); sys.exit()

            if ev.type == pygame.KEYDOWN:
                if ev.key == pygame.K_ESCAPE:
                    pygame.quit(); sys.exit()

                if state == "menu" and ev.key == pygame.K_RETURN:
                    state = "play"

                if state in ("gameover","win") and ev.key == pygame.K_r:
                    (player, level, tiles, enemies, items,
                     spells, particles, floats, messages, camera) = new_game()
                    map_w = len(tiles[0]) * TILE
                    map_h = len(tiles)    * TILE
                    state = "play"

                if state == "play":
                    if ev.key == pygame.K_SPACE:
                        hits = player.melee_attack(enemies)
                        for e,dmg in hits:
                            floats.append(FloatText(f"-{dmg}", e.x, e.y-20, C["dmg"]))
                            for _ in range(8):
                                particles.append(Particle(e.x,e.y,C["hp_bar"]))
                            if not e.alive:
                                leveled = player.gain_xp(e.xp_reward)
                                player.gold += random.randint(1, e.gold_reward)
                                add_msg(messages, f"Slew {e.kind}! +{e.xp_reward} XP", C["xp_bar"])
                                if leveled:
                                    add_msg(messages, f"✦ LEVEL UP → Lv {player.level}!", C["gold"])
                                    for _ in range(20):
                                        particles.append(Particle(player.x, player.y,
                                                                   C["gold"], life=50))
                        if not hits:
                            floats.append(FloatText("miss", player.x, player.y-30, C["miss"]))

                    if ev.key == pygame.K_q:
                        if player.use_hp_potion():
                            add_msg(messages, "Used HP Potion  +40 HP", C["hp_bar"])
                            floats.append(FloatText("+40 HP", player.x, player.y-30, C["heal"]))
                        else:
                            add_msg(messages, "No HP potions!", C["red"])

                    if ev.key == pygame.K_e:
                        if player.use_mp_potion():
                            add_msg(messages, "Used MP Potion  +30 MP", C["spell"])
                        else:
                            add_msg(messages, "No MP potions!", C["red"])

            if state == "play" and ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 3:
                wx = mx + camera.x
                wy = my + camera.y
                sp = player.cast_spell(wx, wy)
                if sp:
                    spells.append(sp)
                    add_msg(messages, "✦ Spell cast!", C["spell"])
                else:
                    add_msg(messages, "Not enough MP!", C["red"])

        # ── Update ────────────────────────────────────────────────────────
        tick += 1
        if state == "play":
            player.update(keys, tiles)
            camera.update(player, map_w, map_h)
            ox, oy = camera.x, camera.y

            for e in enemies:
                e.update(player, tiles)

            # spells
            for sp in spells[:]:
                sp.update(tiles)
                if sp.life <= 0:
                    spells.remove(sp); continue
                for e in enemies:
                    if not e.alive: continue
                    if dist((sp.x,sp.y),(e.x,e.y)) < e.radius + 8:
                        e.take_damage(sp.dmg)
                        floats.append(FloatText(f"-{sp.dmg}", e.x, e.y-20, C["spell"]))
                        for _ in range(12):
                            particles.append(Particle(sp.x,sp.y,C["spell"]))
                        if not e.alive:
                            leveled = player.gain_xp(e.xp_reward)
                            player.gold += random.randint(1, e.gold_reward)
                            add_msg(messages, f"Slew {e.kind}! +{e.xp_reward} XP", C["xp_bar"])
                            if leveled:
                                add_msg(messages, f"✦ LEVEL UP → Lv {player.level}!", C["gold"])
                        sp.life = 0; spells.remove(sp); break

            # items
            for it in items:
                if it.collected: continue
                if dist((player.x,player.y),(it.wx,it.wy)) < player.radius+14:
                    it.collected = True
                    if it.kind == "hp":
                        player.inv["hp"] = player.inv.get("hp",0)+1
                        add_msg(messages, "Picked up HP Potion", C["hp_bar"])
                    elif it.kind == "mp":
                        player.inv["mp"] = player.inv.get("mp",0)+1
                        add_msg(messages, "Picked up MP Potion", C["spell"])
                    elif it.kind == "gold":
                        g = random.randint(10,30)
                        player.gold += g
                        add_msg(messages, f"Found {g} Gold!", C["gold"])
                    elif it.kind == "sword":
                        player.atk += 8; player.sword_level += 1
                        add_msg(messages, f"Iron Sword! ATK +8", C["sword"])
                    elif it.kind == "armor":
                        player.defense += 3; player.armor_level += 1
                        add_msg(messages, f"Steel Armor! DEF +3", C["accent"])
                    for _ in range(10):
                        particles.append(Particle(it.wx, it.wy, C["gold"], life=40))

            # particles & floats
            for p in particles[:]:
                p.update()
                if p.life <= 0: particles.remove(p)
            for f in floats[:]:
                f.update()
                if f.life <= 0: floats.remove(f)

            # stairs → next level
            tc = int(player.x//TILE)
            tr = int(player.y//TILE)
            if 0<=tr<len(tiles) and 0<=tc<len(tiles[0]):
                if tiles[tr][tc] == STAIR:
                    level += 1
                    if level >= len(LEVELS):
                        state = "win"
                    else:
                        tiles = LEVELS[level]
                        map_w = len(tiles[0])*TILE
                        map_h = len(tiles)*TILE
                        enemies, items = spawn_level(level)
                        spells.clear(); particles.clear(); floats.clear()
                        player.x = 3*TILE+TILE//2
                        player.y = 3*TILE+TILE//2
                        player.heal(20)
                        camera.x = 0; camera.y = 0
                        add_msg(messages, f"⬇ Descended to Floor {level+1}!", C["accent"])

            # hurt flash vignette data
            if player.hp <= 0:
                state = "gameover"

        # ── Draw ──────────────────────────────────────────────────────────
        screen.fill(C["bg"])
        ox, oy = (camera.x, camera.y) if state=="play" else (0,0)

        if state == "menu":
            draw_menu(screen, tick)

        elif state == "play":
            draw_map(screen, tiles, ox, oy)
            for it in items:  it.draw(screen, ox, oy)
            for p in particles: p.draw(screen, ox, oy)
            for sp in spells:   sp.draw(screen, ox, oy)
            for e in enemies:   e.draw(screen, ox, oy)
            player.draw(screen, ox, oy)
            for f in floats:    f.draw(screen, ox, oy)
            draw_hud(screen, player, level, messages)

            # hurt vignette
            if player.hurt_flash > 0:
                alpha = int(120 * player.hurt_flash / 20)
                draw_rect_alpha(screen, C["red"], (0,0,SW,SH), alpha, 0)

        elif state == "gameover":
            draw_gameover(screen, player)

        elif state == "win":
            draw_win(screen, player)

        pygame.display.flip()

if __name__ == "__main__":
    try:
        run()
    except Exception as e:
        import traceback
        traceback.print_exc()
        input("Press Enter to close...")
        

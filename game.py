"""
🎮 PIXEL QUEST - A 2D Platformer Game
=====================================
10 unique levels with different themes:
  1  Grasslands        6  Ice Kingdom
  2  Purple Cavern     7  Desert Sands
  3  Lava Ruins        8  Haunted Forest
  4  Ocean Depths      9  Sky Citadel
  5  Crystal Mines    10  Final Volcano

Controls:
  Arrow Keys / WASD  → Move & Jump (double-jump!)
  P / ESC            → Pause
  Enter              → Confirm menus
"""

import pygame
import sys
import math
import random

# ─────────────────────────────────────────────
#  CONSTANTS
# ─────────────────────────────────────────────
SCREEN_W, SCREEN_H = 900, 550
FPS        = 60
TILE       = 48
GRAVITY    = 0.55
JUMP_FORCE = -13.5
TOTAL_LEVELS = 10

# ── Colour palette ─────────────────────────────
WHITE      = (255, 255, 255)
BLACK      = (10,  10,  10)
YELLOW     = (255, 220,  40)
ORANGE     = (255, 140,  20)
RED        = (230,  50,  50)
GREEN      = ( 60, 180,  60)
DARK_GREEN = ( 30, 120,  30)
BROWN      = (140,  80,  20)
BLUE       = ( 50, 130, 255)
GRAY       = (160, 160, 160)
DARK_GRAY  = ( 60,  60,  60)
GOLD       = (255, 200,   0)
HEALTH_R   = (220,  50,  50)
HEALTH_G   = ( 50, 200,  80)
PINK       = (255, 100, 160)
CYAN       = (  0, 210, 230)
PURPLE     = (140,  60, 200)

# ── Per-level themes (sky_top, sky_bot, hill1, hill2, cloud, plat_top, plat_mid, plat_bot) ──
LEVEL_THEMES = [
    # 0 – Grasslands
    {"name": "Grasslands",
     "sky_top":(100,170,255),"sky_bot":(200,230,255),
     "hill1":(50,130,50),"hill2":(80,160,80),"cloud":WHITE,
     "pt":(80,200,80),"pm":(100,160,60),"pb":BROWN,
     "enemy_colors":[(220,60,60),(60,180,60),(180,60,220)]},
    # 1 – Purple Cavern
    {"name": "Purple Cavern",
     "sky_top":(30,20,80),"sky_bot":(100,60,180),
     "hill1":(40,20,80),"hill2":(60,40,120),"cloud":(180,140,255),
     "pt":(140,80,200),"pm":(100,50,160),"pb":(60,30,100),
     "enemy_colors":[(200,50,200),(100,50,220),(160,40,160)]},
    # 2 – Lava Ruins
    {"name": "Lava Ruins",
     "sky_top":(255,130,60),"sky_bot":(255,200,100),
     "hill1":(160,50,20),"hill2":(200,80,30),"cloud":(255,230,160),
     "pt":(200,120,40),"pm":(180,80,20),"pb":(120,50,10),
     "enemy_colors":[(255,80,20),(200,40,10),(240,120,20)]},
    # 3 – Ocean Depths
    {"name": "Ocean Depths",
     "sky_top":(0,60,140),"sky_bot":(0,120,200),
     "hill1":(0,40,100),"hill2":(0,80,160),"cloud":(100,200,255),
     "pt":(0,160,200),"pm":(0,120,160),"pb":(0,60,100),
     "enemy_colors":[(0,200,200),(0,150,220),(50,180,180)]},
    # 4 – Crystal Mines
    {"name": "Crystal Mines",
     "sky_top":(20,10,50),"sky_bot":(60,30,120),
     "hill1":(40,20,100),"hill2":(80,40,160),"cloud":(200,160,255),
     "pt":(160,100,255),"pm":(120,60,200),"pb":(60,20,120),
     "enemy_colors":[(200,100,255),(160,50,220),(120,80,255)]},
    # 5 – Ice Kingdom
    {"name": "Ice Kingdom",
     "sky_top":(180,230,255),"sky_bot":(220,245,255),
     "hill1":(160,210,240),"hill2":(200,235,255),"cloud":WHITE,
     "pt":(200,240,255),"pm":(160,210,240),"pb":(100,160,200),
     "enemy_colors":[(100,200,255),(50,160,220),(150,220,255)]},
    # 6 – Desert Sands
    {"name": "Desert Sands",
     "sky_top":(255,200,80),"sky_bot":(255,230,150),
     "hill1":(200,160,60),"hill2":(230,190,100),"cloud":(255,240,200),
     "pt":(220,180,80),"pm":(200,150,60),"pb":(160,100,30),
     "enemy_colors":[(220,160,40),(200,120,20),(240,180,60)]},
    # 7 – Haunted Forest
    {"name": "Haunted Forest",
     "sky_top":(20,10,30),"sky_bot":(60,30,80),
     "hill1":(20,40,20),"hill2":(40,70,40),"cloud":(100,80,120),
     "pt":(60,80,40),"pm":(40,60,20),"pb":(20,30,10),
     "enemy_colors":[(180,0,180),(150,0,200),(200,50,150)]},
    # 8 – Sky Citadel
    {"name": "Sky Citadel",
     "sky_top":(80,160,255),"sky_bot":(160,210,255),
     "hill1":(200,220,255),"hill2":(220,235,255),"cloud":WHITE,
     "pt":(220,220,240),"pm":(180,180,220),"pb":(140,140,180),
     "enemy_colors":[(255,200,50),(220,180,40),(255,220,80)]},
    # 9 – Final Volcano
    {"name": "Final Volcano",
     "sky_top":(80,0,0),"sky_bot":(180,40,0),
     "hill1":(100,20,0),"hill2":(150,40,0),"cloud":(255,120,40),
     "pt":(220,60,20),"pm":(180,30,10),"pb":(120,10,0),
     "enemy_colors":[(255,50,0),(220,20,0),(255,100,0)]},
]


# ─────────────────────────────────────────────
#  SOUND GENERATOR
# ─────────────────────────────────────────────
def create_sounds():
    sounds = {}
    sr = 22050

    def make(gen_fn):
        try:
            import numpy as np
            buf = gen_fn(sr, np)
            arr = np.array(buf, dtype="int16").reshape(-1, 1)
            return pygame.sndarray.make_sound(np.concatenate([arr, arr], axis=1))
        except Exception:
            return None

    def jump_gen(sr, np):
        import array as arr
        n = int(sr * 0.15); b = arr.array("h")
        for i in range(n):
            t = i/sr; freq = 300 + 600*(i/n); fade = 1-i/n
            b.append(int(math.sin(2*math.pi*freq*t)*32767*0.3*fade))
        return b

    def coin_gen(sr, np):
        import array as arr
        n = int(sr * 0.18); b = arr.array("h")
        for i in range(n):
            t = i/sr; freq = 880 if i < n//2 else 1320; fade = 1-i/n
            b.append(int(math.sin(2*math.pi*freq*t)*32767*0.35*fade))
        return b

    def hit_gen(sr, np):
        import array as arr
        n = int(sr * 0.2); b = arr.array("h")
        for i in range(n):
            t = i/sr; freq = 120-80*(i/n); fade = 1-i/n
            noise = random.uniform(-0.4, 0.4)
            v = math.sin(2*math.pi*freq*t)*0.6 + noise*0.4
            b.append(int(v*32767*0.5*fade))
        return b

    def complete_gen(sr, np):
        import array as arr
        notes = [523,659,784,1047]; chunks = []
        for freq in notes:
            n = int(sr*0.13); b = arr.array("h")
            for i in range(n):
                t = i/sr; fade = 1-i/n
                b.append(int(math.sin(2*math.pi*freq*t)*32767*0.35*fade))
            chunks.extend(b)
        return chunks

    sounds["jump"]     = make(jump_gen)
    sounds["coin"]     = make(coin_gen)
    sounds["hit"]      = make(hit_gen)
    sounds["complete"] = make(complete_gen)
    return sounds


def create_music(sample_rate=22050):
    import io, struct
    try:
        import numpy as np
    except ImportError:
        return
    tempo = 128
    beat = 60 / tempo
    melody = [
        (64,1),(67,1),(69,1),(71,1),(72,2),(69,1),(67,1),
        (64,1),(67,1),(71,1),(69,1),(67,4),
        (72,1),(71,1),(69,1),(67,1),(69,2),(67,1),(64,1),
        (60,1),(62,1),(64,1),(65,1),(67,4),
    ]
    def m2hz(m): return 440.0*2**((m-69)/12)
    segs = []
    for midi, beats in melody:
        hz = m2hz(midi); n = int(sample_rate*beat*beats)
        t  = np.linspace(0, beat*beats, n, endpoint=False)
        env = np.clip(1-t/(beat*beats)*0.5, 0.1, 1.0)
        w = (np.sin(2*np.pi*hz*t)*0.4 + np.sin(2*np.pi*hz*2*t)*0.15)*env
        segs.append(w)
    full = (np.concatenate(segs)*32767).astype(np.int16)
    stereo = np.stack([full, full], axis=1)
    buf = io.BytesIO()
    n_s = len(full); ds = n_s*4
    buf.write(b"RIFF"); buf.write(struct.pack("<I", 36+ds))
    buf.write(b"WAVE"); buf.write(b"fmt ")
    buf.write(struct.pack("<IHHIIHH", 16, 1, 2, sample_rate, sample_rate*4, 4, 16))
    buf.write(b"data"); buf.write(struct.pack("<I", ds))
    buf.write(stereo.tobytes()); buf.seek(0)
    pygame.mixer.music.load(buf)
    pygame.mixer.music.set_volume(0.3)
    pygame.mixer.music.play(-1)


# ─────────────────────────────────────────────
#  DRAWING HELPERS
# ─────────────────────────────────────────────
def draw_rounded_rect(surf, color, rect, radius=8):
    pygame.draw.rect(surf, color, rect, border_radius=radius)

def draw_gradient_rect(surf, top_color, bot_color, rect):
    x, y, w, h = rect
    for i in range(h):
        r2 = i / max(h-1,1)
        r = int(top_color[0]+(bot_color[0]-top_color[0])*r2)
        g = int(top_color[1]+(bot_color[1]-top_color[1])*r2)
        b = int(top_color[2]+(bot_color[2]-top_color[2])*r2)
        pygame.draw.line(surf,(r,g,b),(x,y+i),(x+w-1,y+i))

def draw_text(surf, text, size, color, cx, cy, shadow=False):
    font = pygame.font.SysFont("Arial Rounded MT Bold,Arial", size, bold=True)
    if shadow:
        s = font.render(text, True, BLACK)
        surf.blit(s, s.get_rect(center=(cx+2, cy+2)))
    img = font.render(text, True, color)
    surf.blit(img, img.get_rect(center=(cx, cy)))
    return img.get_rect(center=(cx, cy))

def draw_outlined_text(surf, text, size, color, outline, cx, cy):
    font = pygame.font.SysFont("Arial Rounded MT Bold,Arial", size, bold=True)
    for dx, dy in [(-2,0),(2,0),(0,-2),(0,2)]:
        o = font.render(text, True, outline)
        surf.blit(o, o.get_rect(center=(cx+dx, cy+dy)))
    img = font.render(text, True, color)
    surf.blit(img, img.get_rect(center=(cx, cy)))


# ─────────────────────────────────────────────
#  PARALLAX BACKGROUND
# ─────────────────────────────────────────────
class ParallaxBackground:
    def __init__(self, level_index):
        self.offset = 0.0
        t = LEVEL_THEMES[level_index % TOTAL_LEVELS]
        self.theme = t
        W, H = SCREEN_W, SCREEN_H

        self.sky = pygame.Surface((W, H))
        draw_gradient_rect(self.sky, t["sky_top"], t["sky_bot"], (0,0,W,H))

        self.hills1 = pygame.Surface((W*3, H), pygame.SRCALPHA)
        self._draw_hills(self.hills1, t["hill1"], 12, 120, 260, W*3, H)

        self.hills2 = pygame.Surface((W*3, H), pygame.SRCALPHA)
        self._draw_hills(self.hills2, t["hill2"], 8, 160, 200, W*3, H)

        self.clouds = [[random.randint(0,W*3), random.randint(30,160),
                        random.randint(60,130)] for _ in range(8)]

    def _draw_hills(self, surf, color, peaks, min_h, max_h, total_w, sh):
        pts = [(0, sh)]
        step = total_w // peaks
        for i in range(peaks+2):
            pts.append((i*step+random.randint(-20,20),
                        sh-random.randint(min_h, max_h)))
        pts.append((total_w, sh))
        pygame.draw.polygon(surf, color, pts)

    def update(self, camera_x): self.offset = camera_x

    def draw(self, surf):
        surf.blit(self.sky, (0,0))
        for cx, cy, cs in self.clouds:
            rx = int(cx - self.offset*0.15) % (SCREEN_W*3) - SCREEN_W
            c = self.theme["cloud"]
            pygame.draw.ellipse(surf, c, (rx,          cy+cs//4, cs,    cs//2))
            pygame.draw.ellipse(surf, c, (rx+cs//4,    cy,       cs//2, cs//2))
            pygame.draw.ellipse(surf, c, (rx+cs//2,    cy+cs//8, cs//2, cs//2))
        ox1 = -int(self.offset*0.3) % (SCREEN_W*3)
        surf.blit(self.hills1,(ox1,0)); surf.blit(self.hills1,(ox1+SCREEN_W*3,0))
        ox2 = -int(self.offset*0.55) % (SCREEN_W*3)
        surf.blit(self.hills2,(ox2,0)); surf.blit(self.hills2,(ox2+SCREEN_W*3,0))


# ─────────────────────────────────────────────
#  PLATFORM
# ─────────────────────────────────────────────
class Platform(pygame.sprite.Sprite):
    def __init__(self, x, y, w, h, theme_idx=0):
        super().__init__()
        t = LEVEL_THEMES[theme_idx % TOTAL_LEVELS]
        self.image = pygame.Surface((w, h))
        self.image.fill(t["pm"])
        pygame.draw.rect(self.image, t["pt"], (0, 0, w, 10))
        pygame.draw.rect(self.image, t["pb"], (0, h-8, w, 8))
        # Decorative tufts on top
        for i in range(0, w, 18):
            col = tuple(max(0,c-40) for c in t["pt"])
            pygame.draw.line(self.image, col, (i+4,8), (i+4,1), 3)
            pygame.draw.line(self.image, col, (i+8,9), (i+8,3), 2)
        self.rect = pygame.Rect(x, y, w, h)


# ─────────────────────────────────────────────
#  COIN
# ─────────────────────────────────────────────
class Coin(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.base_y = y; self.timer = random.randint(0,60); self.size = 14
        self.image = pygame.Surface((self.size*2, self.size*2), pygame.SRCALPHA)
        self.rect  = self.image.get_rect(center=(x,y))
        self._draw()

    def _draw(self):
        s = self.size; self.image.fill((0,0,0,0))
        pygame.draw.circle(self.image, GOLD,   (s,s), s)
        pygame.draw.circle(self.image, YELLOW, (s-2,s-2), s-4)
        pygame.draw.circle(self.image, WHITE,  (s-4,s-5), 4)

    def update(self):
        self.timer += 1
        self.rect.centery = int(self.base_y + math.sin(self.timer*0.1)*4)


# ─────────────────────────────────────────────
#  PLAYER
# ─────────────────────────────────────────────
class Player(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.pos  = pygame.math.Vector2(x, y)
        self.vel  = pygame.math.Vector2(0, 0)
        self.w, self.h = 34, 44
        self.image = pygame.Surface((self.w, self.h), pygame.SRCALPHA)
        self.rect  = self.image.get_rect(topleft=(x,y))
        self.on_ground = False; self.facing = 1
        self.anim_timer = 0; self.anim_frame = 0
        self.jump_count = 0; self.invincible = 0
        self.health = 5; self.max_health = 5
        self.coins = 0; self.alive = True

    def _draw_frame(self, frame, facing, on_ground):
        surf = pygame.Surface((self.w, self.h), pygame.SRCALPHA)
        W, H = self.w, self.h; cx = W//2
        pygame.draw.ellipse(surf, (70,130,230), (4,16,W-8,H-20))
        pygame.draw.circle(surf, (255,210,160), (cx,14), 13)
        pygame.draw.ellipse(surf, (80,40,10), (cx-12,2,24,14))
        eye_open = (frame%60) < 55; eye_y = 12
        ex = cx+4 if facing==1 else cx-4
        if eye_open:
            pygame.draw.circle(surf, WHITE, (ex,eye_y), 4)
            pygame.draw.circle(surf, (40,40,180), (ex+facing,eye_y), 2)
        else:
            pygame.draw.line(surf, BLACK, (ex-3,eye_y), (ex+3,eye_y), 2)
        pygame.draw.arc(surf,(200,80,80),(cx-5,16,10,6),math.pi,2*math.pi,2)
        leg = math.sin(frame*0.35)*8 if on_ground else 0
        pygame.draw.line(surf,(50,90,190),(cx-5,H-18),(cx-5+int(leg),H-2),6)
        pygame.draw.line(surf,(50,90,190),(cx+5,H-18),(cx+5-int(leg),H-2),6)
        pygame.draw.ellipse(surf,RED,(cx-12+int(leg),H-8,14,7))
        pygame.draw.ellipse(surf,RED,(cx-2-int(leg),H-8,14,7))
        arm = math.sin(frame*0.35+math.pi)*10 if on_ground else 0
        pygame.draw.line(surf,(70,130,230),(cx-6,20),(cx-14,28+int(arm)),5)
        pygame.draw.line(surf,(70,130,230),(cx+6,20),(cx+14,28-int(arm)),5)
        if facing == -1: surf = pygame.transform.flip(surf,True,False)
        return surf

    def update(self, keys, platforms, dt):
        if not self.alive: return
        speed = 4.5
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:   self.vel.x=-speed; self.facing=-1
        elif keys[pygame.K_RIGHT] or keys[pygame.K_d]: self.vel.x=speed;  self.facing=1
        else: self.vel.x *= 0.75
        self.vel.y = min(self.vel.y + GRAVITY, 18)
        self.pos.x += self.vel.x
        self.rect.x = int(self.pos.x)
        self._collide_x(platforms)
        self.pos.y += self.vel.y
        self.rect.y = int(self.pos.y)
        self.on_ground = False
        self._collide_y(platforms)
        if self.pos.y > 2000: self.health=0; self.alive=False
        self.anim_timer += 1
        if self.anim_timer%4==0: self.anim_frame+=1
        self.image = self._draw_frame(self.anim_frame, self.facing, self.on_ground)
        if self.invincible > 0: self.invincible -= 1

    def jump(self):
        if self.on_ground:   self.vel.y=JUMP_FORCE;      self.jump_count=1; return True
        elif self.jump_count<2: self.vel.y=JUMP_FORCE*0.85; self.jump_count=2; return True
        return False

    def _collide_x(self, platforms):
        for p in platforms:
            if self.rect.colliderect(p.rect):
                if self.vel.x>0: self.rect.right=p.rect.left
                else:            self.rect.left =p.rect.right
                self.pos.x=self.rect.x; self.vel.x=0

    def _collide_y(self, platforms):
        for p in platforms:
            if self.rect.colliderect(p.rect):
                if self.vel.y>0:
                    self.rect.bottom=p.rect.top; self.on_ground=True
                    self.jump_count=0; self.vel.y=0
                elif self.vel.y<0:
                    self.rect.top=p.rect.bottom; self.vel.y=0
                self.pos.y=self.rect.y

    def take_damage(self):
        if self.invincible==0:
            self.health-=1; self.invincible=60
            if self.health<=0: self.alive=False
            return True
        return False

    def draw(self, surf, cam_x):
        if self.invincible>0 and self.invincible%6<3: return
        surf.blit(self.image,(self.rect.x-cam_x, self.rect.y))


# ─────────────────────────────────────────────
#  ENEMY
# ─────────────────────────────────────────────
class Enemy(pygame.sprite.Sprite):
    def __init__(self, x, y, patrol_left, patrol_right, color=(220,60,60)):
        super().__init__()
        self.w, self.h = 36, 36
        self.image = pygame.Surface((self.w,self.h), pygame.SRCALPHA)
        self.rect  = self.image.get_rect(topleft=(x,y))
        self.pos   = pygame.math.Vector2(x,y)
        self.vel   = pygame.math.Vector2(1.8, 0)
        self.patrol_left=patrol_left; self.patrol_right=patrol_right
        self.color=color; self.timer=0; self.alive=True
        self._draw()

    def _draw(self):
        surf = pygame.Surface((self.w,self.h), pygame.SRCALPHA)
        W,H = self.w,self.h; cx=W//2
        pygame.draw.ellipse(surf,self.color,(3,10,W-6,H-10))
        pygame.draw.circle(surf,self.color,(cx,14),13)
        pygame.draw.line(surf,BLACK,(cx-8,7),(cx-2,10),3)
        pygame.draw.line(surf,BLACK,(cx+8,7),(cx+2,10),3)
        pygame.draw.circle(surf,WHITE,(cx-5,13),4)
        pygame.draw.circle(surf,WHITE,(cx+5,13),4)
        pygame.draw.circle(surf,BLACK,(cx-4,14),2)
        pygame.draw.circle(surf,BLACK,(cx+6,14),2)
        pygame.draw.polygon(surf,WHITE,[(cx-4,19),(cx-6,24),(cx-2,19)])
        pygame.draw.polygon(surf,WHITE,[(cx+4,19),(cx+6,24),(cx+2,19)])
        foot_x = int(math.sin(self.timer*0.25)*5)
        pygame.draw.ellipse(surf,DARK_GRAY,(cx-12+foot_x,H-8,12,8))
        pygame.draw.ellipse(surf,DARK_GRAY,(cx+1-foot_x,H-8,12,8))
        self.image=surf

    def update(self, player_pos):
        self.timer+=1
        self.pos.x+=self.vel.x
        if self.pos.x<=self.patrol_left:   self.vel.x= abs(self.vel.x)
        elif self.pos.x+self.w>=self.patrol_right: self.vel.x=-abs(self.vel.x)
        dx=player_pos.x-self.pos.x
        if abs(dx)<180: self.vel.x=2.4*(1 if dx>0 else -1)
        self.rect.x=int(self.pos.x); self._draw()

    def draw(self, surf, cam_x):
        surf.blit(self.image,(self.rect.x-cam_x,self.rect.y))


# ─────────────────────────────────────────────
#  PARTICLES
# ─────────────────────────────────────────────
class Particle:
    def __init__(self, x, y, color):
        self.x,self.y=x,y
        self.vx=random.uniform(-3,3); self.vy=random.uniform(-5,-1)
        self.life=random.randint(20,40); self.max_life=self.life
        self.color=color; self.r=random.randint(3,7)

    def update(self):
        self.x+=self.vx; self.y+=self.vy; self.vy+=0.3
        self.life-=1; return self.life>0

    def draw(self, surf, cam_x):
        pygame.draw.circle(surf,self.color,(int(self.x-cam_x),int(self.y)),self.r)


# ─────────────────────────────────────────────
#  LEVEL BUILDER  (10 levels, increasing difficulty)
# ─────────────────────────────────────────────
def build_level(index):
    """
    Returns (platforms, coins, enemies, player_start, goal_x, world_width)
    Levels 0-9 each have unique layouts, enemy counts and world sizes.
    """
    T = TILE; th = index % TOTAL_LEVELS
    ground_y = SCREEN_H - T

    # ── helpers ─────────────────────────────────
    def ground_seg(x_start, x_end):
        return [Platform(x, ground_y, T, T*2, th)
                for x in range(x_start, x_end, T)]

    def float_plat(x, y, tiles):
        return Platform(x, y, tiles*T, T, th)

    def enemy(x, pl, pr):
        cols = LEVEL_THEMES[th]["enemy_colors"]
        col  = cols[(x//100) % len(cols)]
        return Enemy(x, ground_y-36, pl, pr, col)

    # ── difficulty scaling ───────────────────────
    # world grows, gaps widen, enemies multiply
    base_w   = 3800 + index * 400   # 3800 … 7400
    n_coins  = 10  + index * 2       # 10 … 28
    n_enemy  = 4   + index           # 4 … 13
    gap_size = T   + index * 8       # 48 … 120  pixels between ground segs

    plats  = []
    coins  = []
    enemies= []

    # ── Generate ground with gaps ────────────────
    seg_len  = random.randint(8, 14) * T
    x_cursor = 0
    while x_cursor < base_w:
        end = min(x_cursor + seg_len, base_w + T)
        plats += ground_seg(x_cursor, end)
        x_cursor = end + gap_size + random.randint(0, T)
        seg_len  = random.randint(6, 14) * T

    # Always solid start & near-end ground
    plats += ground_seg(0, 5*T)
    plats += ground_seg(base_w - 5*T, base_w + T)

    # ── Floating platforms (more per level) ──────
    n_floats = 10 + index * 2
    step     = base_w // (n_floats + 1)
    for i in range(n_floats):
        fx = step * (i+1) + random.randint(-T, T)
        fy = random.randint(SCREEN_H//2 - 60, SCREEN_H - T*3)
        fw = random.randint(2, 4)
        plats.append(float_plat(fx, fy, fw))
        # Coin above platform
        if len(coins) < n_coins:
            coins.append(Coin(fx + fw*T//2, fy - 30))

    # Fill remaining coins along path
    while len(coins) < n_coins:
        cx2 = random.randint(T*2, base_w - T*2)
        cy2 = random.randint(SCREEN_H//2, SCREEN_H - T*3)
        coins.append(Coin(cx2, cy2))

    # ── Enemies along ground segments ────────────
    placed = 0
    spacing = base_w // (n_enemy + 1)
    for i in range(n_enemy):
        ex = spacing*(i+1) + random.randint(-T, T)
        ex = max(T*3, min(ex, base_w - T*3))
        patrol_range = T * (4 + index//2)
        enemies.append(enemy(ex, ex - patrol_range, ex + patrol_range))
        placed += 1

    goal_x = base_w - T*2
    return plats, [Coin(c.rect.centerx,c.base_y) for c in coins], enemies, (80, 400), goal_x, base_w


# ─────────────────────────────────────────────
#  HUD
# ─────────────────────────────────────────────
def draw_hud(surf, player, level_idx):
    BW, BH = 160, 22; bx, by = 16, 16
    pygame.draw.rect(surf, DARK_GRAY, (bx-2,by-2,BW+4,BH+4), border_radius=6)
    pygame.draw.rect(surf, (40,40,40), (bx,by,BW,BH), border_radius=5)
    ratio = player.health / player.max_health
    hp_col = HEALTH_G if ratio>0.5 else (ORANGE if ratio>0.25 else HEALTH_R)
    pygame.draw.rect(surf, hp_col, (bx,by,int(BW*ratio),BH), border_radius=5)
    draw_text(surf,f"HP  {player.health}/{player.max_health}",14,WHITE,bx+BW//2,by+BH//2)
    pygame.draw.circle(surf,GOLD,(bx+10,by+BH+22),10)
    pygame.draw.circle(surf,YELLOW,(bx+8,by+BH+20),7)
    draw_text(surf,f"x {player.coins}",18,GOLD,bx+60,by+BH+22)
    draw_text(surf,f"Level {level_idx+1}/{TOTAL_LEVELS}",18,WHITE,SCREEN_W-80,24,shadow=True)


# ─────────────────────────────────────────────
#  GOAL FLAG
# ─────────────────────────────────────────────
def draw_goal(surf, goal_x, cam_x, timer):
    sx = goal_x - cam_x
    pygame.draw.rect(surf, GRAY, (sx, SCREEN_H-TILE*3, 6, TILE*2+10))
    wave = math.sin(timer*0.1)*8
    pts  = [(sx+6,SCREEN_H-TILE*3),(sx+46,SCREEN_H-TILE*3+15+wave),(sx+6,SCREEN_H-TILE*3+30)]
    pygame.draw.polygon(surf, ORANGE, pts)
    pygame.draw.circle(surf, YELLOW, (int(sx+22), int(SCREEN_H-TILE*3+14+wave*0.5)), 7)


# ─────────────────────────────────────────────
#  MENUS
# ─────────────────────────────────────────────
def draw_sky_bg(surf, tick):
    pulse = abs(math.sin(tick*0.02))*20
    draw_gradient_rect(surf,
        (int(80+pulse),int(120+pulse),255),
        (int(160+pulse*0.5),210,255),
        (0,0,SCREEN_W,SCREEN_H))
    random.seed(42)
    for _ in range(40):
        sx=random.randint(0,SCREEN_W); sy=random.randint(0,SCREEN_H//2)
        r=random.randint(1,3); b=200+int(math.sin(tick*0.03+sx)*55)
        pygame.draw.circle(surf,(b,b,b),(sx,sy),r)
    random.seed()


def start_menu(screen, clock, sounds):
    tick=0
    while True:
        clock.tick(FPS); tick+=1
        draw_sky_bg(screen, tick)
        draw_rounded_rect(screen,(0,0,0,160),(SCREEN_W//2-220,70,440,130),18)
        draw_outlined_text(screen,"🎮  PIXEL  QUEST",54,YELLOW,ORANGE,SCREEN_W//2,125)
        draw_text(screen,"10 Levels of Adventure!",20,WHITE,SCREEN_W//2,178)

        btn_y=280
        b1=pygame.Rect(SCREEN_W//2-120,btn_y,240,54)
        b2=pygame.Rect(SCREEN_W//2-120,btn_y+80,240,54)
        draw_rounded_rect(screen,GREEN,b1,14)
        draw_rounded_rect(screen,BLUE ,b2,14)
        draw_text(screen,"▶  START GAME",24,WHITE,SCREEN_W//2,btn_y+27)
        draw_text(screen,"QUIT",24,WHITE,SCREEN_W//2,btn_y+107)
        draw_text(screen,"Arrow Keys/WASD – Move & Jump    P/ESC – Pause",16,GRAY,SCREEN_W//2,SCREEN_H-30)
        pygame.display.flip()

        for ev in pygame.event.get():
            if ev.type==pygame.QUIT: pygame.quit(); sys.exit()
            if ev.type==pygame.MOUSEBUTTONDOWN:
                if b1.collidepoint(ev.pos): return
                if b2.collidepoint(ev.pos): pygame.quit(); sys.exit()
            if ev.type==pygame.KEYDOWN:
                if ev.key in(pygame.K_RETURN,pygame.K_SPACE): return
                if ev.key==pygame.K_ESCAPE: pygame.quit(); sys.exit()


def level_complete_screen(screen, clock, level_idx, coins_this_level):
    """Brief animated screen shown between levels."""
    tick=0
    while tick < 180:
        clock.tick(FPS); tick+=1
        draw_sky_bg(screen, tick)
        draw_outlined_text(screen,f"Level {level_idx+1} Clear!",56,GOLD,ORANGE,SCREEN_W//2,180)
        next_name = LEVEL_THEMES[(level_idx+1)%TOTAL_LEVELS]["name"] if level_idx+1 < TOTAL_LEVELS else "Final!"
        draw_text(screen,f"Next: {next_name}",28,WHITE,SCREEN_W//2,260,shadow=True)
        draw_text(screen,f"Coins: {coins_this_level}",24,GOLD,SCREEN_W//2,310)
        draw_text(screen,"(press any key to continue)",18,GRAY,SCREEN_W//2,400)
        pygame.display.flip()
        for ev in pygame.event.get():
            if ev.type==pygame.QUIT: pygame.quit(); sys.exit()
            if ev.type==pygame.KEYDOWN: return
            if ev.type==pygame.MOUSEBUTTONDOWN: return


def pause_menu(screen, clock):
    overlay=pygame.Surface((SCREEN_W,SCREEN_H),pygame.SRCALPHA)
    overlay.fill((0,0,0,140)); screen.blit(overlay,(0,0))
    draw_outlined_text(screen,"PAUSED",64,WHITE,DARK_GRAY,SCREEN_W//2,180)
    r1=pygame.Rect(SCREEN_W//2-110,270,220,50)
    r2=pygame.Rect(SCREEN_W//2-110,340,220,50)
    draw_rounded_rect(screen,GREEN,r1,12)
    draw_rounded_rect(screen,RED,  r2,12)
    draw_text(screen,"▶  RESUME",22,WHITE,SCREEN_W//2,295)
    draw_text(screen,"✖  QUIT",  22,WHITE,SCREEN_W//2,365)
    pygame.display.flip()
    while True:
        clock.tick(FPS)
        for ev in pygame.event.get():
            if ev.type==pygame.QUIT: pygame.quit(); sys.exit()
            if ev.type==pygame.KEYDOWN:
                if ev.key in(pygame.K_p,pygame.K_ESCAPE): return "resume"
            if ev.type==pygame.MOUSEBUTTONDOWN:
                if r1.collidepoint(ev.pos): return "resume"
                if r2.collidepoint(ev.pos): pygame.quit(); sys.exit()


def game_over_screen(screen, clock, total_coins, won):
    tick=0
    while True:
        clock.tick(FPS); tick+=1
        draw_sky_bg(screen, tick)
        if won:
            draw_outlined_text(screen,"🏆  YOU WIN!",62,GOLD,ORANGE,SCREEN_W//2,130)
            draw_text(screen,"All 10 levels conquered!",24,WHITE,SCREEN_W//2,195)
        else:
            draw_outlined_text(screen,"💀  GAME OVER",60,RED,DARK_GRAY,SCREEN_W//2,130)
            draw_text(screen,"Better luck next time...",24,WHITE,SCREEN_W//2,195)
        draw_text(screen,f"Total coins collected: {total_coins}",26,GOLD,SCREEN_W//2,260)

        r1=pygame.Rect(SCREEN_W//2-120,310,240,54)
        r2=pygame.Rect(SCREEN_W//2-120,380,240,54)
        draw_rounded_rect(screen,GREEN,r1,14)
        draw_rounded_rect(screen,BLUE ,r2,14)
        draw_text(screen,"▶  PLAY AGAIN",22,WHITE,SCREEN_W//2,337)
        draw_text(screen,"✖  QUIT",      22,WHITE,SCREEN_W//2,407)
        pygame.display.flip()

        for ev in pygame.event.get():
            if ev.type==pygame.QUIT: pygame.quit(); sys.exit()
            if ev.type==pygame.MOUSEBUTTONDOWN:
                if r1.collidepoint(ev.pos): return "restart"
                if r2.collidepoint(ev.pos): pygame.quit(); sys.exit()
            if ev.type==pygame.KEYDOWN:
                if ev.key==pygame.K_RETURN: return "restart"
                if ev.key==pygame.K_ESCAPE: pygame.quit(); sys.exit()


# ─────────────────────────────────────────────
#  MAIN GAME
# ─────────────────────────────────────────────
class Game:
    def __init__(self):
        pygame.init()
        pygame.mixer.init(frequency=22050, size=-16, channels=2, buffer=512)
        self.screen = pygame.display.set_mode((SCREEN_W, SCREEN_H))
        pygame.display.set_caption("🎮 Pixel Quest – 10 Levels")
        self.clock  = pygame.time.Clock()
        self.sounds = create_sounds()
        try: create_music()
        except Exception: pass

    def play_sound(self, name):
        s = self.sounds.get(name)
        if s: s.play()

    def load_level(self, idx):
        plats, coins, enemies, pstart, goal_x, world_w = build_level(idx)
        self.platforms = plats
        self.coins     = pygame.sprite.Group(coins)
        self.enemies   = enemies
        self.player    = Player(*pstart)
        self.goal_x    = goal_x
        self.world_w   = world_w
        self.bg        = ParallaxBackground(idx)
        self.level_idx = idx
        self.cam_x     = 0.0
        self.timer     = 0
        self.particles = []
        self.jump_held = False

    def run(self):
        start_menu(self.screen, self.clock, self.sounds)
        level_idx   = 0
        total_coins = 0

        while True:
            self.load_level(level_idx)
            self.player.coins = total_coins
            result = self.game_loop()

            if result == "dead":
                r = game_over_screen(self.screen, self.clock, self.player.coins, won=False)
                if r == "restart":
                    level_idx=0; total_coins=0

            elif result == "level_complete":
                self.play_sound("complete")
                coins_this = self.player.coins - total_coins
                total_coins = self.player.coins
                level_idx += 1
                if level_idx >= TOTAL_LEVELS:
                    game_over_screen(self.screen, self.clock, total_coins, won=True)
                    level_idx=0; total_coins=0
                else:
                    level_complete_screen(self.screen, self.clock,
                                          level_idx-1, coins_this)

    def game_loop(self):
        while True:
            dt = self.clock.tick(FPS)
            self.timer += 1

            for ev in pygame.event.get():
                if ev.type==pygame.QUIT: pygame.quit(); sys.exit()
                if ev.type==pygame.KEYDOWN:
                    if ev.key in(pygame.K_p,pygame.K_ESCAPE):
                        pause_menu(self.screen, self.clock)
                    if ev.key in(pygame.K_UP,pygame.K_w,pygame.K_SPACE):
                        if not self.jump_held:
                            if self.player.jump(): self.play_sound("jump")
                        self.jump_held=True
                if ev.type==pygame.KEYUP:
                    if ev.key in(pygame.K_UP,pygame.K_w,pygame.K_SPACE):
                        self.jump_held=False

            keys=pygame.key.get_pressed()
            self.player.update(keys, self.platforms, dt)

            target_cam=self.player.rect.centerx - SCREEN_W//2.5
            target_cam=max(0, min(target_cam, self.world_w-SCREEN_W))
            self.cam_x += (target_cam-self.cam_x)*0.12

            self.bg.update(self.cam_x)
            self.coins.update()
            for e in self.enemies:
                if e.alive: e.update(self.player.pos)

            # Coin pickup
            for coin in list(self.coins):
                if self.player.rect.colliderect(coin.rect):
                    self.player.coins+=1
                    self.coins.remove(coin)
                    self.play_sound("coin")
                    for _ in range(8):
                        self.particles.append(Particle(coin.rect.centerx,coin.rect.centery,GOLD))

            # Enemy collision
            for e in self.enemies:
                if not e.alive: continue
                if self.player.rect.colliderect(e.rect):
                    if self.player.vel.y>2 and self.player.rect.bottom<e.rect.centery:
                        e.alive=False; self.player.vel.y=JUMP_FORCE*0.6
                        for _ in range(10):
                            self.particles.append(Particle(e.rect.centerx,e.rect.centery,e.color))
                    else:
                        if self.player.take_damage():
                            self.play_sound("hit")
                            for _ in range(8):
                                self.particles.append(
                                    Particle(self.player.rect.centerx,self.player.rect.centery,RED))

            self.particles=[p for p in self.particles if p.update()]

            if not self.player.alive: return "dead"
            if self.player.rect.x >= self.goal_x: return "level_complete"

            # ── Draw ──────────────────────────────
            self.bg.draw(self.screen)

            for p in self.platforms:
                sx=p.rect.x-int(self.cam_x)
                if -TILE<sx<SCREEN_W+TILE:
                    self.screen.blit(p.image,(sx,p.rect.y))

            for coin in self.coins:
                sx=coin.rect.x-int(self.cam_x)
                if -40<sx<SCREEN_W+40:
                    self.screen.blit(coin.image,(sx,coin.rect.y))

            draw_goal(self.screen, self.goal_x, int(self.cam_x), self.timer)

            for e in self.enemies:
                if e.alive:
                    sx=e.rect.x-int(self.cam_x)
                    if -60<sx<SCREEN_W+60: e.draw(self.screen,int(self.cam_x))

            self.player.draw(self.screen, int(self.cam_x))
            for p in self.particles: p.draw(self.screen, int(self.cam_x))

            draw_hud(self.screen, self.player, self.level_idx)

            # Level name banner (first 3 sec)
            if self.timer < 180:
                name = LEVEL_THEMES[self.level_idx]["name"]
                draw_text(self.screen,
                          f"Level {self.level_idx+1}  –  {name}",
                          30, WHITE, SCREEN_W//2, 60, shadow=True)

            pygame.display.flip()


if __name__ == "__main__":
    game = Game()
    game.run()

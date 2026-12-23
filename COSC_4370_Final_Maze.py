import math
import os
import random
import sys

try:
    import pygame
    from pygame.locals import *
    from OpenGL.GL import *
except ImportError as exc:
    print("Missing package:", exc)
    print("Install with:  python3 -m pip install pygame PyOpenGL")
    print("On Python 3.13+ use:  python3 -m pip install pygame-ce PyOpenGL")
    sys.exit(1)


WINDOW_W, WINDOW_H = 1280, 800


CELLS_X, CELLS_Z = 36, 36
LEVELS = 1
BLOCK = 3.00
WALL_H = 4.00
SLAB = 0.50
LEVEL_H = WALL_H + SLAB
SHAFTS_PER_GAP = 5
SHAFT_SPACING = 5
CLIMB_SPEED = 3.4
SLIDE_SPEED = 1.6
LADDER_WIDTH = 1.30
STEP_UP = 0.50
HOLE_MARGIN = 0.55
SHAFT_STEP_UP = 1.30
BRAID_CHANCE = 0.085

EYE_H = 1.62
PLAYER_R = 0.30
WALK_SPEED = 4.20
SPRINT_SCALE = 1.60
SPRINT_AIR_SCALE = 1.18
BOOST_SCALE = 1.70
SLOW_SCALE = 0.45
GRAVITY = -34.0
JUMP_SPEED = 8.70
LAUNCH_SPEED = 17.8
MOUSE_SENS = 0.115


WALL_TILE_W = 1.00
WALL_TILE_H = 1.00
FLOOR_TILE = 1.00
WALL_REPEAT_U = max(1, int(round(BLOCK / WALL_TILE_W)))
WALL_REPEAT_V = max(1, int(round(WALL_H / WALL_TILE_H)))
FLOOR_REPEAT = max(1, int(round(BLOCK / FLOOR_TILE)))

WISP_SPEED = 3.00
WISP_GRACE = 6.0
WISP_STUN = 2.6
WISP_REACH = 0.85
WISP_DAMAGE = 2
WISP_HEIGHT = 1.25

MAX_HP = 10
INVULN_TIME = 1.1
HINT_START = 2
HINT_DURATION = 6.0


SKY_COLOR = (0.40, 0.36, 0.52)
GROUND_COLOR = (0.21, 0.20, 0.26)
FILL_DIR = (0.62, 0.00, 0.78)
FILL_AMOUNT = 0.30
EXPOSURE = 1.25
AO_STRENGTH = 0.26
AO_FLOOR_CONTACT = 0.48


MAX_LIGHTS = 8
LIGHT_KD = 1.00
LIGHT_KS = 0.28
SHININESS = 34.0
TORCH_COUNT = 260
TORCH_Y = 2.75
TORCH_HEIGHTS = (2.5, 2.5, 2.5, 2.9, 1.9)
TORCH_SPACING = 2
TORCH_PAIR_CHANCE = 0.12
TORCH_RANGE = 7.2
TORCH_COLOR = (1.35, 0.76, 0.30)

PROP_SHADE = (0.82, 0.86, 0.80)

FOG_DENSITY = 0.0290
FOG_COLOR = (0.034, 0.028, 0.056)

DOWNCAST_COLOR = (0.86, 0.72, 1.00)
DOWNCAST_STRENGTH = 0.14
SUN_COLOR = (0.86, 0.84, 0.94)
SUN_KD = 0.42
SUN_KS = 0.08

ITEM_COUNTS = (
    ("dead", "totem", 18),
    ("dead", "void", 42),
    ("off", "web", 78),
    ("off", "spin", 53),
    ("on", "heart", 10),
    ("on", "hint", 8),
    ("off", "heart", 32),
    ("off", "hint", 24),
    ("on", "boost", 45),
    ("top", "launch", 28),
    ("any", "spike", 105),
)

MAX_PATH_SPIKES = 3
LUCKY_COUNT = 24
LUCKY_REACH = 2.5
LUCKY_SIZE = 1.0
GOLD_HEART_VALUE = 4
GOLD_HEART_MAX = 3
TOTEM_INVULN = 7.0

SUPPORT_CHANCE = 0.38
SUPPORT_BEAM_Y = 3.00
RAIL_CHANCE = 0.30
RAIL_WIDTH = 1.00
VINE_CHANCE = 0.16
WEB_SIZE = 1.00
WEB_HEIGHT = 1.00
UNDER_GI = 0.95
ROOF_REGIONS = 10
ROOF_MIN_R, ROOF_MAX_R = 2, 5
ROOF_COLLAPSE = 0.08
ROOF_T = 1.0
COVER_GI = 0.86
COVER_BOUNCE = 0.48

LAVA_COUNT = 100
LAVA_ON_PATH = 24
LAVA_LEN = BLOCK
LAVA_DEPTH = 1.00
LAVA_SURFACE = -0.15
LAVA_LIGHT = (0.36, 0.86, 2.10)
LAVA_RANGE = 6.4
LAVA_DAMAGE = 1
LAVA_SLOW = 0.50
LAVA_SINK = 0.45
LAVA_GRACE = 0.20

SKY_FILE = "skybox-space-galaxy.png"
MUSIC_FILES = ["Element.mp3", "Abnormal_Circumstances.mp3"]
MUSIC_END = USEREVENT + 1
KEY_SYS_VOL_UP = (0x40000080,)
KEY_SYS_VOL_DOWN = (0x40000081,)
KEY_SYS_MUTE = (0x4000007F, 0x40000106)
RUN_MSG = "RUN THE WRAITHS ARE AFTER YOU"
MUSIC_VOLUME = 0.50
VOLUME_STEP = 0.10
SKY_RADIUS = 150.0
SKY_BRIGHTNESS = 0.85
SKY_SPIRAL_ELEVATION = 42.0


WORLD_VS = """
#version 120
varying vec3  vWorld;
varying vec3  vNormal;
varying vec2  vUV;
varying float vAO;
varying float vSky;
varying float vEyeDist;

void main()
{
    vWorld   = gl_Vertex.xyz;
    vNormal  = gl_Normal;
    vUV      = gl_MultiTexCoord0.xy;
    vAO      = gl_Color.r;
    vSky     = gl_Color.g;
    vec4 eye = gl_ModelViewMatrix * gl_Vertex;
    vEyeDist = length(eye.xyz);
    gl_Position = gl_ProjectionMatrix * eye;
}
"""

WORLD_FS = """
#version 120
#define MAX_LIGHTS 8

varying vec3  vWorld;
varying vec3  vNormal;
varying vec2  vUV;
varying float vAO;
varying float vSky;
varying float vEyeDist;

uniform sampler2D uTex;


uniform vec3  uSkyColor;
uniform vec3  uGroundColor;
uniform vec3  uFillDir;
uniform float uFillAmount;
uniform float uExposure;
uniform vec3  uDowncast;
uniform float uWallH;
uniform float uSkyFloorY;
uniform float uAlphaCut;
uniform float uUnderGI;
uniform float uCoverGI;
uniform float uCoverBounce;
uniform vec3  uSunDir;
uniform vec3  uSunColor;
uniform float uSunKd;
uniform float uSunKs;


uniform vec3  uCamPos;
uniform int   uLightCount;
uniform vec3  uLightPos[MAX_LIGHTS];
uniform vec3  uLightColor[MAX_LIGHTS];
uniform float uLightRange[MAX_LIGHTS];
uniform float uKd;
uniform float uKs;
uniform float uShininess;

uniform vec3  uTint;
uniform float uFogDensity;
uniform vec3  uFogColor;

void main()
{
    vec4 texel = texture2D(uTex, vUV);
    if (texel.a < uAlphaCut) discard;
    vec3 albedo = texel.rgb;
    vec3 N = normalize(vNormal);
    vec3 V = normalize(uCamPos - vWorld);


    float hemi = N.y * 0.5 + 0.5;
    vec3  gi   = mix(uGroundColor, uSkyColor, hemi);
    float fill  = 0.5 + 0.5 * dot(N, normalize(uFillDir));
    float horiz = 1.0 - abs(N.y);
    gi *= mix(1.0, mix(1.0 - uFillAmount, 1.0 + uFillAmount, fill), horiz);

    float under = step(vWorld.y, uSkyFloorY - 0.05);
    gi *= mix(1.0, uUnderGI, under);
    gi *= mix(uCoverGI, 1.0, vSky);
    vec3 color = albedo * gi * vAO * uExposure;

    float up   = max(N.y, 0.0);
    float rise = clamp((vWorld.y - uSkyFloorY) / uWallH, 0.0, 1.0);
    color += albedo * uDowncast * (0.55 * up + 0.85 * horiz * rise * rise)
           * vAO * (1.0 - under) * vSky;

    vec3  S    = normalize(uSunDir);
    float lam  = dot(N, S) * 0.5 + 0.5;
    float sky  = mix(uCoverBounce, 1.0, vSky) * (1.0 - under);
    vec3  Hs   = normalize(S + V);
    float sspec = pow(max(dot(N, Hs), 0.0), 24.0);
    color += (albedo * uSunColor * uSunKd * lam * lam + uSunColor * uSunKs * sspec)
           * vAO * sky;


    for (int i = 0; i < MAX_LIGHTS; ++i)
    {
        if (i >= uLightCount) break;

        vec3  toL  = uLightPos[i] - vWorld;
        float dist = length(toL);
        float att  = clamp(1.0 - dist / uLightRange[i], 0.0, 1.0);
        att = att * att;
        if (att <= 0.001) continue;

        vec3  L   = toL / max(dist, 0.0001);
        float ndl = max(dot(N, L), 0.0);

        float spec = 0.0;
        if (ndl > 0.0)
        {
            vec3 H = normalize(L + V);
            spec = pow(max(dot(N, H), 0.0), uShininess);
        }

        color += att * uLightColor[i]
               * (uKd * ndl * albedo + uKs * spec)
               * (0.35 + 0.65 * vAO);
    }

    color *= uTint;

    float fog = 1.0 - exp(-uFogDensity * vEyeDist);
    color = mix(color, uFogColor, clamp(fog, 0.0, 1.0));

    gl_FragColor = vec4(color, 1.0);
}
"""

SPRITE_VS = """
#version 120
varying vec2  vUV;
varying float vEyeDist;

void main()
{
    vUV = gl_MultiTexCoord0.xy;
    vec4 eye = gl_ModelViewMatrix * gl_Vertex;
    vEyeDist = length(eye.xyz);
    gl_Position = gl_ProjectionMatrix * eye;
}
"""

SPRITE_FS = """
#version 120
varying vec2  vUV;
varying float vEyeDist;

uniform sampler2D uTex;
uniform vec3  uColor;
uniform float uAlpha;
uniform float uTime;
uniform float uWobble;
uniform float uGlow;
uniform float uAlphaCut;
uniform float uFogDensity;
uniform vec3  uFogColor;

void main()
{
    vec2 uv = vUV;
    if (uWobble > 0.0)
    {
        uv.x += sin(uv.y * 11.0 + uTime * 2.7) * uWobble;
        uv.y += cos(uv.x *  9.0 + uTime * 2.1) * uWobble;
        uv = clamp(uv, 0.002, 0.998);
    }

    vec4 texel = texture2D(uTex, uv);
    if (texel.a < uAlphaCut) discard;

    float pulse = 1.0 + uGlow * (0.55 + 0.45 * sin(uTime * 4.5));
    vec3  color = texel.rgb * uColor * pulse;

    float fog = 1.0 - exp(-uFogDensity * vEyeDist);
    color = mix(color, uFogColor, clamp(fog * 0.65, 0.0, 1.0));

    gl_FragColor = vec4(color, texel.a * uAlpha);
}
"""


def set_perspective(fovy_deg, aspect, z_near, z_far):
    f = 1.0 / math.tan(math.radians(fovy_deg) * 0.5)
    m = (GLfloat * 16)(
        f / aspect, 0.0, 0.0, 0.0,
        0.0, f, 0.0, 0.0,
        0.0, 0.0, (z_far + z_near) / (z_near - z_far), -1.0,
        0.0, 0.0, (2.0 * z_far * z_near) / (z_near - z_far), 0.0)
    glLoadMatrixf(m)


def set_look_at(ex, ey, ez, cx, cy, cz, upx, upy, upz):
    fx, fy, fz = cx - ex, cy - ey, cz - ez
    fl = math.sqrt(fx * fx + fy * fy + fz * fz) or 1.0
    fx, fy, fz = fx / fl, fy / fl, fz / fl
    sx = fy * upz - fz * upy
    sy = fz * upx - fx * upz
    sz = fx * upy - fy * upx
    sl = math.sqrt(sx * sx + sy * sy + sz * sz) or 1.0
    sx, sy, sz = sx / sl, sy / sl, sz / sl
    ux = sy * fz - sz * fy
    uy = sz * fx - sx * fz
    uz = sx * fy - sy * fx
    m = (GLfloat * 16)(sx, ux, -fx, 0.0,
                       sy, uy, -fy, 0.0,
                       sz, uz, -fz, 0.0,
                       0.0, 0.0, 0.0, 1.0)
    glMultMatrixf(m)
    glTranslatef(-ex, -ey, -ez)


def rainbow(t):
    return (0.55 + 0.45 * math.sin(t),
            0.55 + 0.45 * math.sin(t + 2.094),
            0.55 + 0.45 * math.sin(t + 4.189))


def clamp(v, lo, hi):
    return lo if v < lo else (hi if v > hi else v)


def fmt_time(seconds):
    m = int(seconds) // 60
    s = seconds - m * 60
    return "%02d:%05.2f" % (m, s)


def compile_shader(source, kind, label):
    shader = glCreateShader(kind)
    glShaderSource(shader, source)
    glCompileShader(shader)
    if glGetShaderiv(shader, GL_COMPILE_STATUS) != GL_TRUE:
        log = glGetShaderInfoLog(shader)
        if isinstance(log, bytes):
            log = log.decode("utf-8", "replace")
        sys.exit("[%s] shader compile error:\n%s" % (label, log))
    return shader


class Shader(object):


    def __init__(self, vs_src, fs_src, label):
        vs = compile_shader(vs_src, GL_VERTEX_SHADER, label + ".vert")
        fs = compile_shader(fs_src, GL_FRAGMENT_SHADER, label + ".frag")
        self.pid = glCreateProgram()
        glAttachShader(self.pid, vs)
        glAttachShader(self.pid, fs)
        glLinkProgram(self.pid)
        if glGetProgramiv(self.pid, GL_LINK_STATUS) != GL_TRUE:
            log = glGetProgramInfoLog(self.pid)
            if isinstance(log, bytes):
                log = log.decode("utf-8", "replace")
            sys.exit("[%s] program link error:\n%s" % (label, log))
        glDeleteShader(vs)
        glDeleteShader(fs)
        self._loc = {}

    def use(self):
        glUseProgram(self.pid)

    def loc(self, name):
        if name not in self._loc:
            self._loc[name] = glGetUniformLocation(self.pid, name)
        return self._loc[name]

    def set1i(self, name, v):
        glUniform1i(self.loc(name), int(v))

    def set1f(self, name, v):
        glUniform1f(self.loc(name), float(v))

    def set3f(self, name, a, b, c):
        glUniform3f(self.loc(name), float(a), float(b), float(c))

    def set3(self, name, triple):
        glUniform3f(self.loc(name), float(triple[0]), float(triple[1]), float(triple[2]))

    def set3fv(self, name, count, flat):
        if count == 0:
            return
        glUniform3fv(self.loc(name + "[0]"), count,
                     (GLfloat * len(flat))(*flat))

    def set1fv(self, name, count, flat):
        if count == 0:
            return
        glUniform1fv(self.loc(name + "[0]"), count,
                     (GLfloat * len(flat))(*flat))


SEARCH_DIRS = []


def init_search_dirs():
    here = os.path.dirname(os.path.abspath(__file__))
    SEARCH_DIRS.extend([here,
                        os.path.join(here, "textures"),
                        os.path.join(here, "assets"),
                        os.getcwd(),
                        os.path.join(os.getcwd(), "textures")])


def find_asset(filename):
    for d in SEARCH_DIRS:
        p = os.path.join(d, filename)
        if os.path.isfile(p):
            return p
    return None


def fallback_surface(filename):

    print("  ! missing texture '%s' - using placeholder" % filename)
    surf = pygame.Surface((16, 16), pygame.SRCALPHA, 32)
    for y in range(16):
        for x in range(16):
            on = ((x // 4) + (y // 4)) % 2 == 0
            surf.set_at((x, y), (220, 40, 220, 255) if on else (40, 40, 48, 255))
    return surf


def load_texture(filename, repeat=True, crisp=True, mipmap=True):
    path = find_asset(filename)
    if path is not None:
        image = pygame.image.load(path)
        surf = pygame.Surface(image.get_size(), pygame.SRCALPHA, 32)
        surf.blit(image, (0, 0))
    else:
        surf = fallback_surface(filename)

    w, h = surf.get_size()
    to_bytes = getattr(pygame.image, "tobytes", None) or pygame.image.tostring
    data = to_bytes(surf, "RGBA", True)

    tex = glGenTextures(1)
    glBindTexture(GL_TEXTURE_2D, tex)
    glPixelStorei(GL_UNPACK_ALIGNMENT, 1)
    wrap = GL_REPEAT if repeat else GL_CLAMP_TO_EDGE
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_S, wrap)
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_T, wrap)
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER,
                    GL_NEAREST if crisp else GL_LINEAR)
    if mipmap:
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER,
                        GL_LINEAR_MIPMAP_LINEAR)
        try:
            glTexParameteri(GL_TEXTURE_2D, GL_GENERATE_MIPMAP, GL_TRUE)
        except Exception:
            pass
        glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA, w, h, 0,
                     GL_RGBA, GL_UNSIGNED_BYTE, data)
        try:
            if bool(glGenerateMipmap):
                glGenerateMipmap(GL_TEXTURE_2D)
        except Exception:
            pass
    else:
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER,
                        GL_NEAREST if crisp else GL_LINEAR)
        glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA, w, h, 0,
                     GL_RGBA, GL_UNSIGNED_BYTE, data)
    glBindTexture(GL_TEXTURE_2D, 0)
    return tex


TEXTURE_FILES = {
    "wall_0":   ("wall_stone.png",     True,  True,  True),
    "wall_1":   ("wall_cobble.png",    True,  True,  True),
    "wall_2":   ("wall_mossy.png",     True,  True,  True),
    "floor_0":  ("floor_dirt.png",     True,  True,  True),
    "floor_1":  ("floor_gravel.png",   True,  True,  True),
    "floor_2":  ("planks.png",         True,  True,  True),
    "log":      ("log.png",            True,  True,  True),
    "vines":    ("vines.png",          True,  True,  False),
    "rails":    ("rail.png",           True,  True,  False),
    "ladders":  ("ladder.png",         True,  True,  False),
    "webs":     ("web_block.png",      True,  True,  False),
    "goal":     ("goal_portal.png",    False, False, True),
    "spike":    ("trap_spike.png",     False, True,  True),
    "void":     ("trap_void.png",      False, False, True),
    "spin":     ("pad_spin.png",       False, True,  True),
    "boost":    ("pad_boost.png",      False, True,  True),
    "launch":   ("pad_launch.png",     False, True,  True),
    "hint":     ("item_hint.png",      False, True,  True),
    "heart":    ("item_heart.png",     False, True,  True),
    "hud_full": ("heart_full.png",     False, True,  False),
    "hud_half": ("heart_half.png",     False, True,  False),
    "hud_empty":("heart_empty.png",    False, True,  False),
    "hud_gold": ("heart_gold_full.png", False, True,  False),
    "hud_gold_half": ("heart_gold_half.png", False, True, False),
    "totem":    ("item_totem.png",      False, True,  True),
    "torch":    ("prop_torch.png",     False, True,  True),
    "wisp":     ("enemy_ember.png",     False, True,  True),
    "wisp_red": ("enemy_ember_red.png", False, True,  True),
    "lava":     ("lava_blue.png",       True,  True,  True),
    "glow":     ("glow_soft.png",      False, False, True),
    "lucky":    ("lucky_block.png",     False, True,  True),
}


def build_sky_list(slices=48, stacks=24):
    handle = glGenLists(1)
    glNewList(handle, GL_COMPILE)
    for i in range(stacks):
        t0 = math.pi * i / stacks
        t1 = math.pi * (i + 1) / stacks
        glBegin(GL_QUAD_STRIP)
        for j in range(slices + 1):
            phi = 2.0 * math.pi * j / slices
            u = j / float(slices)
            for t in (t0, t1):
                glTexCoord2f(u, 1.0 - t / math.pi)
                glVertex3f(SKY_RADIUS * math.sin(t) * math.cos(phi),
                           SKY_RADIUS * math.cos(t),
                           SKY_RADIUS * math.sin(t) * math.sin(phi))
        glEnd()
    glEndList()
    return handle


class Wraith(object):
    def __init__(self, name, tex, hunt, dull, hot, msg_color):
        self.name = name
        self.tex = tex
        self.hunt = hunt
        self.dull = dull
        self.hot = hot
        self.msg_color = msg_color
        self.pos = [0.0, WISP_HEIGHT, 0.0]
        self.cell = (0, 0)
        self.next = (0, 0)
        self.sleep = 0.0
        self.flash = 0.0
        self.announced = False


def load_all_textures():
    print("loading textures...")
    out = {}
    for key, (fname, repeat, crisp, mipmap) in TEXTURE_FILES.items():
        out[key] = load_texture(fname, repeat, crisp, mipmap)
    return out


ITEM_DEFS = {
    "spike":  dict(tex="spike",  flat=True,  size=1.85, y=0.06,
                   color=(1.00, 0.60, 0.55), glow=0.30, wobble=0.000,
                   light=(1.05, 0.26, 0.18), light_range=4.0, consumable=False),
    "web":    dict(tex="webs",   flat=True,  size=2.20, y=0.06,
                   color=(0.88, 0.94, 1.00), glow=0.15, wobble=0.010,
                   light=(0.42, 0.52, 0.72), light_range=3.2, consumable=False),
    "void":   dict(tex="void",   flat=True,  size=2.05, y=0.06,
                   color=(1.00, 0.90, 1.00), glow=0.55, wobble=0.022,
                   light=(0.62, 0.26, 1.00), light_range=4.4, consumable=False),
    "spin":   dict(tex="spin",   flat=True,  size=1.90, y=0.06,
                   color=(0.80, 1.00, 1.00), glow=0.45, wobble=0.000,
                   light=(0.28, 0.88, 1.00), light_range=4.0, consumable=False),
    "boost":  dict(tex="boost",  flat=True,  size=1.95, y=0.06,
                   color=(1.00, 0.96, 0.62), glow=0.50, wobble=0.000,
                   light=(1.05, 0.84, 0.28), light_range=4.4, consumable=False),
    "launch": dict(tex="launch", flat=True,  size=1.95, y=0.06,
                   color=(0.88, 0.96, 1.00), glow=0.50, wobble=0.000,
                   light=(0.48, 0.78, 1.05), light_range=4.4, consumable=False),
    "hint":   dict(tex="hint",   flat=False, size=0.85, y=1.15,
                   color=(1.00, 1.00, 1.00), glow=0.55, wobble=0.000,
                   light=(1.20, 1.00, 0.50), light_range=5.0, consumable=True),
    "heart":  dict(tex="heart",  flat=False, size=0.85, y=1.15,
                   color=(1.00, 1.00, 1.00), glow=0.60, wobble=0.000,
                   light=(1.30, 0.36, 0.50), light_range=5.0, consumable=True),
    "totem":  dict(tex="totem",  flat=False, size=0.95, y=1.20,
                   color=(1.00, 1.00, 1.00), glow=0.80, wobble=0.000,
                   light=(1.40, 1.05, 0.40), light_range=5.5, consumable=True),
}


FULL_CELL_TRAPS = ("spike", "void", "spin")
for _name, _def in ITEM_DEFS.items():
    if _def["flat"]:
        _def["size"] *= BLOCK / 2.4
    if _name in FULL_CELL_TRAPS:
        _def["size"] = BLOCK


class Maze(object):

    WALL, OPEN = 1, 0

    def __init__(self, cells_x, cells_z, levels, seed=None):
        self.seed = random.randrange(1, 10 ** 9) if seed is None else seed
        rng = random.Random(self.seed)

        self.cx, self.cz, self.levels = cells_x, cells_z, levels
        self.gw, self.gh = cells_x * 2 + 1, cells_z * 2 + 1
        self.grids = []
        for _ in range(levels):
            grid = [[Maze.WALL] * self.gw for _ in range(self.gh)]
            self._carve(rng, grid)
            self._braid(rng, grid)
            self.grids.append(grid)

        self.start = (0, 0, 0)
        self.goal = (cells_x - 1, cells_z - 1, levels - 1)
        self.shafts = {}
        self._place_shafts(rng)

        self.path = self.solve(self.start, self.goal)
        self.path_set = set(self.path)
        self.dead_ends = self._dead_ends()
        self.roof = self._place_roof(rng)

        self.items = {}
        self.item_dirs = {}
        self._place_items(rng)
        self._orient_pads()
        self.lava = self._place_lava(rng)
        self.webs = self._place_webs(rng)
        self.lucky = self._place_lucky(rng)
        self.torches = self._place_wall_props(rng, TORCH_COUNT)
        self.supports = self._place_supports(rng)
        self.rails = self._place_rails(rng)

    @staticmethod
    def g(cell):
        return cell[0] * 2 + 1, cell[1] * 2 + 1

    @staticmethod
    def base(level):
        return level * LEVEL_H

    def in_cells(self, cx, cz):
        return 0 <= cx < self.cx and 0 <= cz < self.cz

    def solid(self, gx, gz, level):
        if gx < 0 or gz < 0 or gx >= self.gw or gz >= self.gh:
            return True
        if level < 0 or level >= self.levels:
            return True
        return self.grids[level][gz][gx] == Maze.WALL

    def is_hole(self, gx, gz, level):
        if level <= 0 or gx % 2 == 0 or gz % 2 == 0:
            return False
        return ((gx - 1) // 2, (gz - 1) // 2, level - 1) in self.shafts

    def floor_exists(self, gx, gz, level):
        if self.solid(gx, gz, level):
            return False
        return not self.is_hole(gx, gz, level)

    def hole_rect(self, key):
        cx, cz, l = key
        dx, dz = self.shafts[key]
        gx, gz = cx * 2 + 1, cz * 2 + 1
        m = HOLE_MARGIN
        x0, x1 = gx * BLOCK + m, (gx + 1) * BLOCK - m
        z0, z1 = gz * BLOCK + m, (gz + 1) * BLOCK - m
        if dx == 1:
            x1 += m
        elif dx == -1:
            x0 -= m
        elif dz == 1:
            z1 += m
        else:
            z0 -= m
        return x0, x1, z0, z1

    def floor_at(self, x, z, level):
        gx, gz = int(x // BLOCK), int(z // BLOCK)
        if self.solid(gx, gz, level):
            return False
        if self.is_hole(gx, gz, level):
            x0, x1, z0, z1 = self.hole_rect(((gx - 1) // 2, (gz - 1) // 2, level - 1))
            return not (x0 < x < x1 and z0 < z < z1)
        return True

    def cell_neighbors(self, cell):
        cx, cz, l = cell
        gx, gz = Maze.g(cell)
        grid = self.grids[l]
        out = []
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if grid[gz + dz][gx + dx] == Maze.OPEN:
                n = (cx + dx, cz + dz, l)
                if self.in_cells(n[0], n[1]):
                    out.append(n)
        if cell in self.shafts:
            out.append((cx, cz, l + 1))
        if (cx, cz, l - 1) in self.shafts:
            out.append((cx, cz, l - 1))
        return out

    def flat_neighbors(self, cell):
        return [n for n in self.cell_neighbors(cell) if n[2] == cell[2]]

    def cell_center(self, cell):
        gx, gz = Maze.g(cell)
        return (gx + 0.5) * BLOCK, (gz + 0.5) * BLOCK

    @staticmethod
    def cell_of(x, z):
        gx, gz = int(x // BLOCK), int(z // BLOCK)
        return (gx - 1) // 2, (gz - 1) // 2

    def _carve(self, rng, grid):
        start = (0, 0)
        gx, gz = start[0] * 2 + 1, start[1] * 2 + 1
        grid[gz][gx] = Maze.OPEN
        visited = {start}
        stack = [start]
        while stack:
            cx, cz = stack[-1]
            options = []
            for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nxt = (cx + dx, cz + dz)
                if self.in_cells(*nxt) and nxt not in visited:
                    options.append((nxt, dx, dz))
            if not options:
                stack.pop()
                continue
            nxt, dx, dz = rng.choice(options)
            gx, gz = cx * 2 + 1, cz * 2 + 1
            grid[gz + dz][gx + dx] = Maze.OPEN
            grid[nxt[1] * 2 + 1][nxt[0] * 2 + 1] = Maze.OPEN
            visited.add(nxt)
            stack.append(nxt)

    def _braid(self, rng, grid):
        for gz in range(1, self.gh - 1):
            for gx in range(1, self.gw - 1):
                is_edge = (gx % 2 == 0) != (gz % 2 == 0)
                if is_edge and grid[gz][gx] == Maze.WALL:
                    if rng.random() < BRAID_CHANCE:
                        grid[gz][gx] = Maze.OPEN

    def _place_shafts(self, rng):
        avoid = set()
        for end in (self.start, self.goal):
            avoid.add((end[0], end[1]))
            for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                avoid.add((end[0] + dx, end[1] + dz))
        used = set()
        for l in range(self.levels - 1):
            cells = [(x, z) for z in range(self.cz) for x in range(self.cx)]
            rng.shuffle(cells)
            placed = []
            for (x, z) in cells:
                if len(placed) >= SHAFTS_PER_GAP:
                    break
                if (x, z) in avoid or (x, z) in used:
                    continue
                if any(abs(x - px) + abs(z - pz) < SHAFT_SPACING for (px, pz) in placed):
                    continue
                gx, gz = x * 2 + 1, z * 2 + 1
                dirs = [(1, 0), (-1, 0), (0, 1), (0, -1)]
                rng.shuffle(dirs)
                for dx, dz in dirs:
                    if self.solid(gx + dx, gz + dz, l) and self.solid(gx + dx, gz + dz, l + 1):
                        self.shafts[(x, z, l)] = (dx, dz)
                        placed.append((x, z))
                        used.add((x, z))
                        break

    def _place_roof(self, rng):
        roof = set()
        if self.levels != 1:
            return roof
        keep_open = set()
        for (ex, ez, _) in (self.start, self.goal):
            for dx in range(-2, 3):
                for dz in range(-2, 3):
                    keep_open.add((ex + dx, ez + dz))
        for _ in range(ROOF_REGIONS):
            sx, sz = rng.randrange(self.cx), rng.randrange(self.cz)
            rx = rng.randint(ROOF_MIN_R, ROOF_MAX_R)
            rz = rng.randint(ROOF_MIN_R, ROOF_MAX_R)
            for cx in range(sx - rx, sx + rx + 1):
                for cz in range(sz - rz, sz + rz + 1):
                    if not self.in_cells(cx, cz) or (cx, cz) in keep_open:
                        continue
                    if ((cx - sx) / (rx + 0.5)) ** 2 + ((cz - sz) / (rz + 0.5)) ** 2 > 1.0:
                        continue
                    gx, gz = cx * 2 + 1, cz * 2 + 1
                    for bx in range(gx - 1, gx + 2):
                        for bz in range(gz - 1, gz + 2):
                            roof.add((bx, bz))
        for (bx, bz) in list(roof):
            if not self.solid(bx, bz, 0) and rng.random() < ROOF_COLLAPSE:
                roof.discard((bx, bz))
        return roof

    def shaft_cells(self):
        out = set()
        for (x, z, l) in self.shafts:
            out.add((x, z, l))
            out.add((x, z, l + 1))
        return out

    def solve(self, start, goal):
        prev = {start: None}
        queue = [start]
        head = 0
        while head < len(queue):
            cur = queue[head]
            head += 1
            if cur == goal:
                break
            for n in self.cell_neighbors(cur):
                if n not in prev:
                    prev[n] = cur
                    queue.append(n)
        if goal not in prev:
            return [start]
        path, node = [], goal
        while node is not None:
            path.append(node)
            node = prev[node]
        path.reverse()
        return path

    def all_cells(self):
        return [(x, z, l) for l in range(self.levels)
                for z in range(self.cz) for x in range(self.cx)]

    def _dead_ends(self):
        return [c for c in self.all_cells() if len(self.cell_neighbors(c)) == 1]

    def _place_items(self, rng):
        banned = {self.start, self.goal}
        banned.update(self.cell_neighbors(self.start))
        banned.update(self.cell_neighbors(self.goal))
        banned.update(self.shaft_cells())
        cells = [c for c in self.all_cells() if c not in banned]
        top = self.levels - 1
        pools = {
            "off": [c for c in cells if c not in self.path_set],
            "on": [c for c in self.path[2:-2] if c not in banned],
            "dead": [c for c in self.dead_ends if c not in banned],
            "any": list(cells),
            "top": [c for c in cells if c[2] == top
                    and Maze.g(c) not in self.roof],
        }
        for pool in pools.values():
            rng.shuffle(pool)
        used = set()
        on_path_spikes = 0
        for pool, kind, count in ITEM_COUNTS:
            src = pools[pool]
            placed = 0
            while src and placed < count:
                cell = src.pop()
                if cell in used:
                    continue
                if kind == "spike" and cell in self.path_set:
                    if on_path_spikes >= MAX_PATH_SPIKES:
                        continue
                    on_path_spikes += 1
                used.add(cell)
                self.items[cell] = kind
                placed += 1

    def _orient_pads(self):
        index = {cell: i for i, cell in enumerate(self.path)}
        for cell, kind in self.items.items():
            if kind != "boost" or cell not in index:
                continue
            i = index[cell]
            nxt = self.path[i + 1] if i + 1 < len(self.path) else self.path[i - 1]
            dx, dz = nxt[0] - cell[0], nxt[1] - cell[1]
            if dx == 0 and dz == 0:
                continue
            length = math.hypot(dx, dz)
            self.item_dirs[cell] = (dx / length, dz / length)

    def passages(self):
        for l in range(self.levels):
            grid = self.grids[l]
            for gz in range(1, self.gh - 1):
                for gx in range(1, self.gw - 1):
                    if grid[gz][gx] != Maze.OPEN:
                        continue
                    if gx % 2 == 0 and gz % 2 == 1:
                        yield (gx, gz, l), 0, ((gx - 1) // 2, (gz - 1) // 2, l), \
                            ((gx + 1) // 2, (gz - 1) // 2, l)
                    elif gz % 2 == 0 and gx % 2 == 1:
                        yield (gx, gz, l), 1, ((gx - 1) // 2, (gz - 1) // 2, l), \
                            ((gx - 1) // 2, (gz + 1) // 2, l)

    def _place_webs(self, rng):
        out = {}
        for cell, kind in self.items.items():
            if kind != "web":
                continue
            gx, gz = Maze.g(cell)
            l = cell[2]
            spots = [(ix, iz) for ix in range(3) for iz in range(3)]
            rng.shuffle(spots)
            blocks = set()
            for (ix, iz) in spots:
                blocks.add((ix, 0, iz))
                if rng.random() < 0.45:
                    blocks.add((ix, 1, iz))
                    if rng.random() < 0.35:
                        blocks.add((ix, 2, iz))
            walls = []
            for (ix, iz) in spots:
                if ((ix == 0 and self.solid(gx - 1, gz, l)) or
                        (ix == 2 and self.solid(gx + 1, gz, l)) or
                        (iz == 0 and self.solid(gx, gz - 1, l)) or
                        (iz == 2 and self.solid(gx, gz + 1, l))):
                    walls.append((ix, iz))
            for (ix, iz) in walls[:rng.randint(1, 3)]:
                top = int(WALL_H) - 1
                blocks.add((ix, top, iz))
                if rng.random() < 0.5:
                    blocks.add((ix, top - 1, iz))
            out[cell] = sorted(blocks)
        return out

    def _place_lucky(self, rng):
        banned = {self.start, self.goal}
        banned.update(self.cell_neighbors(self.start))
        banned.update(self.cell_neighbors(self.goal))
        banned.update(self.shaft_cells())
        free = [c for c in self.all_cells() if c not in banned and c not in self.items
                and c not in self.path_set]
        rng.shuffle(free)
        return set(free[:LUCKY_COUNT])

    def web_boxes(self, cell):
        gx, gz = Maze.g(cell)
        x0 = gx * BLOCK + (BLOCK - 3.0) * 0.5
        z0 = gz * BLOCK + (BLOCK - 3.0) * 0.5
        y0 = Maze.base(cell[2])
        for (ix, iy, iz) in self.webs.get(cell, ()):
            yield (x0 + ix, y0 + iy, z0 + iz)

    def _place_lava(self, rng):
        banned = {self.start, self.goal}
        banned.update(self.cell_neighbors(self.start))
        banned.update(self.cell_neighbors(self.goal))
        banned.update(self.shaft_cells())
        on_path, off_path = [], []
        for block, axis, a, b in self.passages():
            if a in banned or b in banned:
                continue
            if a in self.path_set and b in self.path_set:
                on_path.append((block, axis))
            else:
                off_path.append((block, axis))
        rng.shuffle(on_path)
        rng.shuffle(off_path)
        chosen = on_path[:LAVA_ON_PATH]
        chosen += off_path[:LAVA_COUNT - len(chosen)]
        return dict(chosen)

    def lava_rect(self, block):
        gx, gz = block[0], block[1]
        axis = self.lava[block]
        x0, x1 = gx * BLOCK, (gx + 1) * BLOCK
        z0, z1 = gz * BLOCK, (gz + 1) * BLOCK
        if axis == 0:
            c = (x0 + x1) * 0.5
            return c - LAVA_LEN * 0.5, c + LAVA_LEN * 0.5, z0, z1
        c = (z0 + z1) * 0.5
        return x0, x1, c - LAVA_LEN * 0.5, c + LAVA_LEN * 0.5

    def _place_wall_props(self, rng, count):
        out = []
        taken = []
        shafts = self.shaft_cells()
        cells = self.all_cells()
        rng.shuffle(cells)
        for cell in cells:
            if len(out) >= count:
                break
            if cell in shafts or cell == self.goal or self.items.get(cell) == "web":
                continue
            gx, gz = Maze.g(cell)
            l = cell[2]
            covered = (gx, gz) in getattr(self, "roof", ())
            if rng.random() > (0.95 if covered else 0.62):
                continue
            close = sum(1 for (tx, tz, tl) in taken
                        if tl == l and abs(tx - cell[0]) + abs(tz - cell[1]) <= TORCH_SPACING)
            if close and rng.random() > TORCH_PAIR_CHANCE:
                continue
            dirs = [(1, 0), (-1, 0), (0, 1), (0, -1)]
            rng.shuffle(dirs)
            for dx, dz in dirs:
                if self.solid(gx + dx, gz + dz, l):
                    slide = rng.choice((-1.0, 0.0, 0.0, 1.0))
                    height = rng.choice(TORCH_HEIGHTS)
                    out.append(((gx + 0.5) * BLOCK + dx * BLOCK * 0.41 + dz * slide,
                                Maze.base(l) + height,
                                (gz + 0.5) * BLOCK + dz * BLOCK * 0.41 + dx * slide))
                    taken.append((cell[0], cell[1], l))
                    break
        return out

    def _place_supports(self, rng):
        out = []
        for block, axis, a, b in self.passages():
            if block in self.lava:
                continue
            if rng.random() < SUPPORT_CHANCE:
                out.append((block, axis))
        return out

    def _place_rails(self, rng):
        out = set()
        shafts = self.shaft_cells()
        for cell in self.all_cells():
            if cell in self.items or cell in shafts:
                continue
            nbs = self.flat_neighbors(cell)
            if len(nbs) != 2:
                continue
            (ax, az, _), (bx, bz, _) = nbs
            if ax != bx and az != bz:
                continue
            if rng.random() > RAIL_CHANCE:
                continue
            axis = 0 if az == bz else 1
            gx, gz = Maze.g(cell)
            l = cell[2]
            out.add(((gx, gz, l), axis))
            for n in nbs:
                pgx = gx + (n[0] - cell[0])
                pgz = gz + (n[1] - cell[1])
                if (pgx, pgz, l) not in self.lava:
                    out.add(((pgx, pgz, l), axis))
        return sorted(out)


def _hash3(gx, gz, l, salt):
    h = (gx * 73856093) ^ (gz * 19349663) ^ (l * 83492791) ^ (salt * 2654435761)
    return (h & 0xFFFFFFFF) % 1000 / 1000.0


def _wall_variant(gx, gz, l):
    v = _hash3(gx // 2, gz // 2, l, 1)
    moss = 0.12 + 0.06 * (LEVELS - 1 - l)
    if v < moss:
        return 2
    return 1 if v < moss + 0.45 else 0


def _floor_variant(gx, gz, l):
    v = _hash3(gx // 3, gz // 3, l, 2)
    if v < 0.45:
        return 0
    return 1 if v < 0.80 else 2


def _corner_ao(maze, gx, gz, l, ox, oz):
    n = 0
    if maze.solid(gx + ox, gz, l):
        n += 1
    if maze.solid(gx, gz + oz, l):
        n += 1
    if maze.solid(gx + ox, gz + oz, l):
        n += 1
    return 1.0 - AO_STRENGTH * n


def _emit_box(emit, x0, y0, z0, x1, y1, z1, scale=1.0, faces="nsewtb"):
    def uv(a, b):
        return (a / scale, b / scale)
    sx, sy, sz = x1 - x0, y1 - y0, z1 - z0
    if "e" in faces:
        emit((1.0, 0.0, 0.0), (((x1, y0, z0), uv(0, 0), 0.8), ((x1, y0, z1), uv(sz, 0), 0.8),
                               ((x1, y1, z1), uv(sz, sy), 1.0), ((x1, y1, z0), uv(0, sy), 1.0)))
    if "w" in faces:
        emit((-1.0, 0.0, 0.0), (((x0, y0, z1), uv(0, 0), 0.8), ((x0, y0, z0), uv(sz, 0), 0.8),
                                ((x0, y1, z0), uv(sz, sy), 1.0), ((x0, y1, z1), uv(0, sy), 1.0)))
    if "s" in faces:
        emit((0.0, 0.0, 1.0), (((x0, y0, z1), uv(0, 0), 0.8), ((x1, y0, z1), uv(sx, 0), 0.8),
                               ((x1, y1, z1), uv(sx, sy), 1.0), ((x0, y1, z1), uv(0, sy), 1.0)))
    if "n" in faces:
        emit((0.0, 0.0, -1.0), (((x1, y0, z0), uv(0, 0), 0.8), ((x0, y0, z0), uv(sx, 0), 0.8),
                                ((x0, y1, z0), uv(sx, sy), 1.0), ((x1, y1, z0), uv(0, sy), 1.0)))
    if "t" in faces:
        emit((0.0, 1.0, 0.0), (((x0, y1, z1), uv(0, 0), 1.0), ((x1, y1, z1), uv(sx, 0), 1.0),
                               ((x1, y1, z0), uv(sx, sz), 1.0), ((x0, y1, z0), uv(0, sz), 1.0)))
    if "b" in faces:
        emit((0.0, -1.0, 0.0), (((x0, y0, z0), uv(0, 0), 0.7), ((x1, y0, z0), uv(sx, 0), 0.7),
                                ((x1, y0, z1), uv(sx, sz), 0.7), ((x0, y0, z1), uv(0, sz), 0.7)))


def _emit_lava_floor(maze, block, emit, rf, wall_emit=None):
    gx, gz, l = block
    axis = maze.lava[block]
    y = Maze.base(l)
    a0 = (gx if axis == 0 else gz) * BLOCK
    b0 = (gz if axis == 0 else gx) * BLOCK
    a1, b1 = a0 + BLOCK, b0 + BLOCK
    p0 = a0 + (BLOCK - LAVA_LEN) * 0.5
    p1 = p0 + LAVA_LEN
    d = y - LAVA_DEPTH
    wall_emit = wall_emit or emit

    def P(a, yy, b):
        return (a, yy, b) if axis == 0 else (b, yy, a)

    def Nrm(na, ny, nb):
        return (na, ny, nb) if axis == 0 else (nb, ny, na)

    for (s0, s1) in ((a0, p0), (p1, a1)):
        if s1 - s0 < 1e-4:
            continue
        emit(Nrm(0.0, 1.0, 0.0),
             ((P(s0, y, b1), (s0 - a0, b1 - b0), 0.95),
              (P(s1, y, b1), (s1 - a0, b1 - b0), 0.95),
              (P(s1, y, b0), (s1 - a0, 0.0), 0.95),
              (P(s0, y, b0), (s0 - a0, 0.0), 0.95)))
    for (pa, na) in ((p0, 1.0), (p1, -1.0)):
        emit(Nrm(na, 0.0, 0.0),
             ((P(pa, d, b0), (0.0, 0.0), 0.80),
              (P(pa, d, b1), (BLOCK, 0.0), 0.80),
              (P(pa, y, b1), (BLOCK, LAVA_DEPTH), 0.95),
              (P(pa, y, b0), (0.0, LAVA_DEPTH), 0.95)))
    for (pb, nb) in ((b0, 1.0), (b1, -1.0)):
        wall_emit(Nrm(0.0, 0.0, nb),
                  ((P(p0, d, pb), (0.0, 0.0), 0.80),
                   (P(p1, d, pb), (LAVA_LEN, 0.0), 0.80),
                   (P(p1, y, pb), (LAVA_LEN, LAVA_DEPTH), 0.95),
                   (P(p0, y, pb), (0.0, LAVA_DEPTH), 0.95)))


def _frame_strips(bx0, bx1, bz0, bz1, hx0, hx1, hz0, hz1):
    out = []
    if hz0 > bz0:
        out.append((bx0, bx1, bz0, hz0))
    if hz1 < bz1:
        out.append((bx0, bx1, hz1, bz1))
    if hx0 > bx0:
        out.append((bx0, hx0, hz0, hz1))
    if hx1 < bx1:
        out.append((hx1, bx1, hz0, hz1))
    return out


def build_display_lists(maze):
    count = [0]
    contact = AO_FLOOR_CONTACT
    ru, rv = float(WALL_REPEAT_U), float(WALL_REPEAT_V)
    rf = float(FLOOR_REPEAT)
    top = maze.levels - 1
    groups = {}

    def emit_to(key):
        bucket = groups.setdefault(key, [])

        def emit(normal, corners):
            bucket.append((normal, corners))
            count[0] += 1
        return emit

    def occ(gx, gz, l):
        return AO_STRENGTH if maze.solid(gx, gz, l) else 0.0

    vines = emit_to("vines")
    support_blocks = set(b for (b, _) in maze.supports)

    for l in range(maze.levels):
        y0 = Maze.base(l)
        y1 = y0 + WALL_H
        for gz in range(maze.gh):
            for gx in range(maze.gw):
                if not maze.solid(gx, gz, l):
                    continue
                emit = emit_to("wall_%d" % _wall_variant(gx, gz, l))
                x0, x1 = gx * BLOCK, (gx + 1) * BLOCK
                z0, z1 = gz * BLOCK, (gz + 1) * BLOCK
                faces = []
                if not maze.solid(gx + 1, gz, l):
                    a = 1.0 - occ(gx + 1, gz + 1, l)
                    b = 1.0 - occ(gx + 1, gz - 1, l)
                    faces.append(((1.0, 0.0, 0.0), (x1, z1), (x1, z0), a, b))
                if not maze.solid(gx - 1, gz, l):
                    a = 1.0 - occ(gx - 1, gz - 1, l)
                    b = 1.0 - occ(gx - 1, gz + 1, l)
                    faces.append(((-1.0, 0.0, 0.0), (x0, z0), (x0, z1), a, b))
                if not maze.solid(gx, gz + 1, l):
                    a = 1.0 - occ(gx - 1, gz + 1, l)
                    b = 1.0 - occ(gx + 1, gz + 1, l)
                    faces.append(((0.0, 0.0, 1.0), (x0, z1), (x1, z1), a, b))
                if not maze.solid(gx, gz - 1, l):
                    a = 1.0 - occ(gx + 1, gz - 1, l)
                    b = 1.0 - occ(gx - 1, gz - 1, l)
                    faces.append(((0.0, 0.0, -1.0), (x1, z0), (x0, z0), a, b))
                for i, (n, pa, pb, a, b) in enumerate(faces):
                    emit(n, (((pa[0], y0, pa[1]), (0.0, 0.0), a * contact),
                             ((pb[0], y0, pb[1]), (ru, 0.0), b * contact),
                             ((pb[0], y1, pb[1]), (ru, rv), b),
                             ((pa[0], y1, pa[1]), (0.0, rv), a)))
                    if _hash3(gx * 4 + i, gz, l, 7) < VINE_CHANCE:
                        off = 0.05
                        ox, oz = n[0] * off, n[2] * off
                        vy0 = y0 + WALL_H * 0.30
                        vines(n, (((pa[0] + ox, vy0, pa[1] + oz), (0.0, 0.0), a),
                                  ((pb[0] + ox, vy0, pb[1] + oz), (ru, 0.0), b),
                                  ((pb[0] + ox, y1, pb[1] + oz), (ru, rv * 0.70), b),
                                  ((pa[0] + ox, y1, pa[1] + oz), (0.0, rv * 0.70), a)))
                if l == top and faces and (gx, gz) not in maze.roof:
                    emit((0.0, 1.0, 0.0),
                         (((x0, y1, z1), (0.0, 0.0), 0.92),
                          ((x1, y1, z1), (rf, 0.0), 0.92),
                          ((x1, y1, z0), (rf, rf), 0.92),
                          ((x0, y1, z0), (0.0, rf), 0.92)))

        under = emit_to("under")
        topceil = emit_to("top_ceil")
        for gz in range(maze.gh):
            for gx in range(maze.gw):
                if maze.solid(gx, gz, l):
                    continue
                x0, x1 = gx * BLOCK, (gx + 1) * BLOCK
                z0, z1 = gz * BLOCK, (gz + 1) * BLOCK
                if maze.is_hole(gx, gz, l):
                    hx0, hx1, hz0, hz1 = maze.hole_rect(((gx - 1) // 2, (gz - 1) // 2, l - 1))
                    fe = emit_to("floor_%d" % _floor_variant(gx, gz, l))
                    for (sx0, sx1, sz0, sz1) in _frame_strips(x0, x1, z0, z1, hx0, hx1, hz0, hz1):
                        u0, u1 = (sx0 - x0) / BLOCK * rf, (sx1 - x0) / BLOCK * rf
                        v0, v1 = (sz0 - z0) / BLOCK * rf, (sz1 - z0) / BLOCK * rf
                        fe((0.0, 1.0, 0.0), (((sx0, y0, sz1), (u0, v1), 0.9), ((sx1, y0, sz1), (u1, v1), 0.9),
                                             ((sx1, y0, sz0), (u1, v0), 0.9), ((sx0, y0, sz0), (u0, v0), 0.9)))
                elif maze.floor_exists(gx, gz, l):
                    if (gx, gz, l) in maze.lava:
                        _emit_lava_floor(maze, (gx, gz, l),
                                         emit_to("floor_%d" % _floor_variant(gx, gz, l)), rf,
                                         emit_to("wall_%d" % _wall_variant(gx, gz, l)))
                    else:
                        fv = 2 if (gx, gz, l) in support_blocks else _floor_variant(gx, gz, l)
                        emit_to("floor_%d" % fv)(
                            (0.0, 1.0, 0.0),
                            (((x0, y0, z1), (0.0, 0.0), _corner_ao(maze, gx, gz, l, -1, 1)),
                             ((x1, y0, z1), (rf, 0.0), _corner_ao(maze, gx, gz, l, 1, 1)),
                             ((x1, y0, z0), (rf, rf), _corner_ao(maze, gx, gz, l, 1, -1)),
                             ((x0, y0, z0), (0.0, rf), _corner_ao(maze, gx, gz, l, -1, -1))))
                target = under if (l < top or (gx, gz) in maze.roof) else topceil
                hole_above = maze.is_hole(gx, gz, l + 1)
                if not hole_above:
                    target((0.0, -1.0, 0.0),
                           (((x0, y1, z0), (0.0, 0.0), _corner_ao(maze, gx, gz, l, -1, -1)),
                            ((x1, y1, z0), (rf, 0.0), _corner_ao(maze, gx, gz, l, 1, -1)),
                            ((x1, y1, z1), (rf, rf), _corner_ao(maze, gx, gz, l, 1, 1)),
                            ((x0, y1, z1), (0.0, rf), _corner_ao(maze, gx, gz, l, -1, 1))))
                else:
                    hx0, hx1, hz0, hz1 = maze.hole_rect(((gx - 1) // 2, (gz - 1) // 2, l))
                    for (sx0, sx1, sz0, sz1) in _frame_strips(x0, x1, z0, z1, hx0, hx1, hz0, hz1):
                        u0, u1 = (sx0 - x0) / BLOCK * rf, (sx1 - x0) / BLOCK * rf
                        v0, v1 = (sz0 - z0) / BLOCK * rf, (sz1 - z0) / BLOCK * rf
                        target((0.0, -1.0, 0.0), (((sx0, y1, sz0), (u0, v0), 0.8), ((sx1, y1, sz0), (u1, v0), 0.8),
                                                  ((sx1, y1, sz1), (u1, v1), 0.8), ((sx0, y1, sz1), (u0, v1), 0.8)))
                    band = emit_to("floor_2")
                    yb0, yb1 = y1, Maze.base(l + 1)
                    k = SLAB / BLOCK * rf
                    ux, uz = (hx1 - hx0) / BLOCK * rf, (hz1 - hz0) / BLOCK * rf
                    if hx0 > x0:
                        band((1.0, 0.0, 0.0), (((hx0, yb0, hz1), (0, 0), 0.6), ((hx0, yb0, hz0), (uz, 0), 0.6),
                                               ((hx0, yb1, hz0), (uz, k), 0.6), ((hx0, yb1, hz1), (0, k), 0.6)))
                    if hx1 < x1:
                        band((-1.0, 0.0, 0.0), (((hx1, yb0, hz0), (0, 0), 0.6), ((hx1, yb0, hz1), (uz, 0), 0.6),
                                                ((hx1, yb1, hz1), (uz, k), 0.6), ((hx1, yb1, hz0), (0, k), 0.6)))
                    if hz0 > z0:
                        band((0.0, 0.0, 1.0), (((hx0, yb0, hz0), (0, 0), 0.6), ((hx1, yb0, hz0), (ux, 0), 0.6),
                                               ((hx1, yb1, hz0), (ux, k), 0.6), ((hx0, yb1, hz0), (0, k), 0.6)))
                    if hz1 < z1:
                        band((0.0, 0.0, -1.0), (((hx1, yb0, hz1), (0, 0), 0.6), ((hx0, yb0, hz1), (ux, 0), 0.6),
                                                ((hx0, yb1, hz1), (ux, k), 0.6), ((hx1, yb1, hz1), (0, k), 0.6)))
                    wall = emit_to("wall_0")
                    kd = SLAB / WALL_TILE_H
                    lx = maze.shafts[((gx - 1) // 2, (gz - 1) // 2, l)]
                    if lx == (1, 0):
                        wall((-1.0, 0.0, 0.0), (((x1, yb0, z0), (0, 0), 0.6), ((x1, yb0, z1), (ru, 0), 0.6),
                                                ((x1, yb1, z1), (ru, kd), 0.6), ((x1, yb1, z0), (0, kd), 0.6)))
                    elif lx == (-1, 0):
                        wall((1.0, 0.0, 0.0), (((x0, yb0, z1), (0, 0), 0.6), ((x0, yb0, z0), (ru, 0), 0.6),
                                               ((x0, yb1, z0), (ru, kd), 0.6), ((x0, yb1, z1), (0, kd), 0.6)))
                    elif lx == (0, 1):
                        wall((0.0, 0.0, -1.0), (((x1, yb0, z1), (0, 0), 0.6), ((x0, yb0, z1), (ru, 0), 0.6),
                                                ((x0, yb1, z1), (ru, kd), 0.6), ((x1, yb1, z1), (0, kd), 0.6)))
                    else:
                        wall((0.0, 0.0, 1.0), (((x0, yb0, z0), (0, 0), 0.6), ((x1, yb0, z0), (ru, 0), 0.6),
                                               ((x1, yb1, z0), (ru, kd), 0.6), ((x0, yb1, z0), (0, kd), 0.6)))

    posts = emit_to("log")
    beams = emit_to("under")
    for (block, axis) in maze.supports:
        gx, gz, l = block
        y0 = Maze.base(l)
        yb0, yb1 = y0 + SUPPORT_BEAM_Y, y0 + WALL_H
        x0, x1 = gx * BLOCK, (gx + 1) * BLOCK
        z0, z1 = gz * BLOCK, (gz + 1) * BLOCK
        e = 0.04
        if axis == 0:
            c0 = x0 + (BLOCK - 1.0) * 0.5
            c1 = c0 + 1.0
            posts((0.0, 0.0, 1.0), (((c0, y0, z0 + e), (0, 0), 0.75), ((c1, y0, z0 + e), (1, 0), 0.75),
                                    ((c1, yb1, z0 + e), (1, WALL_H), 1.0), ((c0, yb1, z0 + e), (0, WALL_H), 1.0)))
            posts((0.0, 0.0, -1.0), (((c1, y0, z1 - e), (0, 0), 0.75), ((c0, y0, z1 - e), (1, 0), 0.75),
                                     ((c0, yb1, z1 - e), (1, WALL_H), 1.0), ((c1, yb1, z1 - e), (0, WALL_H), 1.0)))
            _emit_box(beams, c0, yb0, z0, c1, yb1, z1, 1.0, "ewtb")
        else:
            c0 = z0 + (BLOCK - 1.0) * 0.5
            c1 = c0 + 1.0
            posts((1.0, 0.0, 0.0), (((x0 + e, y0, c1), (0, 0), 0.75), ((x0 + e, y0, c0), (1, 0), 0.75),
                                    ((x0 + e, yb1, c0), (1, WALL_H), 1.0), ((x0 + e, yb1, c1), (0, WALL_H), 1.0)))
            posts((-1.0, 0.0, 0.0), (((x1 - e, y0, c0), (0, 0), 0.75), ((x1 - e, y0, c1), (1, 0), 0.75),
                                     ((x1 - e, yb1, c1), (1, WALL_H), 1.0), ((x1 - e, yb1, c0), (0, WALL_H), 1.0)))
            _emit_box(beams, x0, yb0, c0, x1, yb1, c1, 1.0, "nstb")

    rails = emit_to("rails")
    hw = RAIL_WIDTH * 0.5
    for (block, axis) in maze.rails:
        gx, gz, l = block
        y = Maze.base(l) + 0.05
        x0, x1 = gx * BLOCK, (gx + 1) * BLOCK
        z0, z1 = gz * BLOCK, (gz + 1) * BLOCK
        vlen = BLOCK / 1.0
        if axis == 0:
            c = (z0 + z1) * 0.5
            rails((0.0, 1.0, 0.0), (((x0, y, c - hw), (0.0, 0.0), 1.0), ((x0, y, c + hw), (1.0, 0.0), 1.0),
                                    ((x1, y, c + hw), (1.0, vlen), 1.0), ((x1, y, c - hw), (0.0, vlen), 1.0)))
        else:
            c = (x0 + x1) * 0.5
            rails((0.0, 1.0, 0.0), (((c - hw, y, z0), (0.0, 0.0), 1.0), ((c + hw, y, z0), (1.0, 0.0), 1.0),
                                    ((c + hw, y, z1), (1.0, vlen), 1.0), ((c - hw, y, z1), (0.0, vlen), 1.0)))

    ladders = emit_to("ladders")
    for (cx, cz, l), (dx, dz) in maze.shafts.items():
        wx, wz = maze.cell_center((cx, cz, l))
        y0 = Maze.base(l)
        y1 = Maze.base(l + 1) + 1.4
        reps = (y1 - y0) / 1.0
        fx, fz = wx + dx * (BLOCK * 0.5 - 0.04), wz + dz * (BLOCK * 0.5 - 0.04)
        px, pz = -dz * LADDER_WIDTH * 0.5, dx * LADDER_WIDTH * 0.5
        n = (-float(dx), 0.0, -float(dz))
        ladders(n, (((fx - px, y0, fz - pz), (0.0, 0.0), 1.0), ((fx + px, y0, fz + pz), (1.0, 0.0), 1.0),
                    ((fx + px, y1, fz + pz), (1.0, reps), 1.0), ((fx - px, y1, fz - pz), (0.0, reps), 1.0)))

    webs = emit_to("webs")
    for cell in maze.webs:
        for (bx, by, bz) in maze.web_boxes(cell):
            by1 = by + 1.0
            for (a, b, n) in (((bx, bz), (bx + 1.0, bz + 1.0), (0.707, 0.0, -0.707)),
                              ((bx + 1.0, bz), (bx, bz + 1.0), (0.707, 0.0, 0.707))):
                webs(n, (((a[0], by, a[1]), (0.0, 0.0), 1.0), ((b[0], by, b[1]), (1.0, 0.0), 1.0),
                         ((b[0], by1, b[1]), (1.0, 1.0), 1.0), ((a[0], by1, a[1]), (0.0, 1.0), 1.0)))

    if maze.levels == 1 and maze.roof:
        ry0, ry1 = WALL_H, WALL_H + ROOF_T
        for (bx, bz) in maze.roof:
            emit = emit_to("wall_%d" % _wall_variant(bx, bz, 0))
            x0, x1 = bx * BLOCK, (bx + 1) * BLOCK
            z0, z1 = bz * BLOCK, (bz + 1) * BLOCK
            emit((0.0, 1.0, 0.0), (((x0, ry1, z1), (0.0, 0.0), 0.92), ((x1, ry1, z1), (rf, 0.0), 0.92),
                                   ((x1, ry1, z0), (rf, rf), 0.92), ((x0, ry1, z0), (0.0, rf), 0.92)))
            k = ROOF_T / WALL_TILE_H
            if (bx + 1, bz) not in maze.roof:
                emit((1.0, 0.0, 0.0), (((x1, ry0, z1), (0, 0), 0.8), ((x1, ry0, z0), (ru, 0), 0.8),
                                       ((x1, ry1, z0), (ru, k), 0.9), ((x1, ry1, z1), (0, k), 0.9)))
            if (bx - 1, bz) not in maze.roof:
                emit((-1.0, 0.0, 0.0), (((x0, ry0, z0), (0, 0), 0.8), ((x0, ry0, z1), (ru, 0), 0.8),
                                        ((x0, ry1, z1), (ru, k), 0.9), ((x0, ry1, z0), (0, k), 0.9)))
            if (bx, bz + 1) not in maze.roof:
                emit((0.0, 0.0, 1.0), (((x0, ry0, z1), (0, 0), 0.8), ((x1, ry0, z1), (ru, 0), 0.8),
                                       ((x1, ry1, z1), (ru, k), 0.9), ((x0, ry1, z1), (0, k), 0.9)))
            if (bx, bz - 1) not in maze.roof:
                emit((0.0, 0.0, -1.0), (((x1, ry0, z0), (0, 0), 0.8), ((x0, ry0, z0), (ru, 0), 0.8),
                                        ((x0, ry1, z0), (ru, k), 0.9), ((x1, ry1, z0), (0, k), 0.9)))

    def sky_at(pos, normal):
        if maze.levels != 1 or not maze.roof or pos[1] > WALL_H - 0.01:
            return 1.0
        px = pos[0] + normal[0] * 0.15
        pz = pos[2] + normal[2] * 0.15
        total = 0.0
        weight = 0.0
        for dx in (-1.6, -0.8, 0.0, 0.8, 1.6):
            for dz in (-1.6, -0.8, 0.0, 0.8, 1.6):
                w = 1.0 / (1.0 + dx * dx + dz * dz)
                b = (int((px + dx) // BLOCK), int((pz + dz) // BLOCK))
                total += w * (0.0 if b in maze.roof else 1.0)
                weight += w
        return total / weight

    lists = {}
    for key, quads in groups.items():
        handle = glGenLists(1)
        glNewList(handle, GL_COMPILE)
        glBegin(GL_QUADS)
        for normal, corners in quads:
            glNormal3f(normal[0], normal[1], normal[2])
            for (pos, uv, ao) in corners:
                glColor3f(ao, sky_at(pos, normal), ao)
                glTexCoord2f(uv[0], uv[1])
                glVertex3f(pos[0], pos[1], pos[2])
        glEnd()
        glEndList()
        lists[key] = handle

    print("  maze baked: %d quads in %d display lists (vertex AO included)"
          % (count[0], len(lists)))
    return lists


def free_display_lists(lists):
    for handle in lists.values():
        glDeleteLists(handle, 1)


def begin_2d(width, height):
    glUseProgram(0)
    glMatrixMode(GL_PROJECTION)
    glPushMatrix()
    glLoadIdentity()
    glOrtho(0, width, height, 0, -1, 1)
    glMatrixMode(GL_MODELVIEW)
    glPushMatrix()
    glLoadIdentity()
    glDisable(GL_DEPTH_TEST)
    glEnable(GL_BLEND)
    glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)


def end_2d():
    glDisable(GL_BLEND)
    glEnable(GL_DEPTH_TEST)
    glMatrixMode(GL_PROJECTION)
    glPopMatrix()
    glMatrixMode(GL_MODELVIEW)
    glPopMatrix()


def draw_rect(x, y, w, h, color):
    glDisable(GL_TEXTURE_2D)
    glColor4f(*color)
    glBegin(GL_QUADS)
    glVertex2f(x, y)
    glVertex2f(x + w, y)
    glVertex2f(x + w, y + h)
    glVertex2f(x, y + h)
    glEnd()


def draw_tri(points, color):
    glDisable(GL_TEXTURE_2D)
    glColor4f(*color)
    glBegin(GL_TRIANGLES)
    for (x, y) in points:
        glVertex2f(x, y)
    glEnd()


def draw_tex_rect(tex, x, y, w, h, color=(1.0, 1.0, 1.0, 1.0)):
    glEnable(GL_TEXTURE_2D)
    glBindTexture(GL_TEXTURE_2D, tex)
    glColor4f(*color)
    glBegin(GL_QUADS)
    glTexCoord2f(0.0, 1.0); glVertex2f(x, y)
    glTexCoord2f(1.0, 1.0); glVertex2f(x + w, y)
    glTexCoord2f(1.0, 0.0); glVertex2f(x + w, y + h)
    glTexCoord2f(0.0, 0.0); glVertex2f(x, y + h)
    glEnd()
    glBindTexture(GL_TEXTURE_2D, 0)
    glDisable(GL_TEXTURE_2D)


class TextPanel(object):


    def __init__(self, font, pad=11, gap=4, bg=(0, 0, 0, 150), center=False):
        self.font = font
        self.pad = pad
        self.gap = gap
        self.bg = bg
        self.center = center
        self.tex = glGenTextures(1)
        self.w = self.h = 0
        self._key = None
        glBindTexture(GL_TEXTURE_2D, self.tex)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_S, GL_CLAMP_TO_EDGE)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_T, GL_CLAMP_TO_EDGE)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR)
        glBindTexture(GL_TEXTURE_2D, 0)

    def set_lines(self, lines):
        key = tuple((t, tuple(c)) for t, c in lines)
        if key == self._key:
            return
        self._key = key
        surfaces = [self.font.render(t if t else " ", True, c) for t, c in lines]
        w = max(s.get_width() for s in surfaces) + 2 * self.pad
        h = sum(s.get_height() for s in surfaces) + self.gap * (len(surfaces) - 1) \
            + 2 * self.pad
        panel = pygame.Surface((w, h), pygame.SRCALPHA, 32)
        panel.fill(self.bg)
        y = self.pad
        for s in surfaces:
            x = (w - s.get_width()) // 2 if self.center else self.pad
            panel.blit(s, (x, y))
            y += s.get_height() + self.gap
        to_bytes = getattr(pygame.image, "tobytes", None) or pygame.image.tostring
        data = to_bytes(panel, "RGBA", True)
        glBindTexture(GL_TEXTURE_2D, self.tex)
        glPixelStorei(GL_UNPACK_ALIGNMENT, 1)
        glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA, w, h, 0,
                     GL_RGBA, GL_UNSIGNED_BYTE, data)
        glBindTexture(GL_TEXTURE_2D, 0)
        self.w, self.h = w, h

    def draw(self, x, y, alpha=1.0):
        if self.w:
            draw_tex_rect(self.tex, x, y, self.w, self.h, (1.0, 1.0, 1.0, alpha))


class Game(object):

    def __init__(self):
        global WINDOW_W, WINDOW_H
        pygame.init()
        try:
            info = pygame.display.Info()
            if info.current_w > 0 and info.current_h > 0:
                WINDOW_W = min(WINDOW_W, int(info.current_w * 0.95))
                WINDOW_H = min(WINDOW_H, int(info.current_h * 0.90))
        except Exception:
            pass
        try:
            pygame.display.gl_set_attribute(pygame.GL_DEPTH_SIZE, 24)
        except Exception:
            pass
        pygame.display.set_mode((WINDOW_W, WINDOW_H), DOUBLEBUF | OPENGL)
        pygame.display.set_caption("COSC 4370 - The Shifting Catacombs")
        init_search_dirs()

        print("OpenGL %s" % glGetString(GL_VERSION).decode("utf-8", "replace"))
        self.setup_gl()

        self.world = Shader(WORLD_VS, WORLD_FS, "world")
        self.sprite = Shader(SPRITE_VS, SPRITE_FS, "sprite")
        self.tex = load_all_textures()

        pygame.font.init()
        mono = "menlo,consolas,dejavusansmono,couriernew,monospace"
        self.font = pygame.font.SysFont(mono, 17)
        self.font_small = pygame.font.SysFont(mono, 14)
        self.font_big = pygame.font.SysFont(mono, 34, bold=True)

        self.info_panel = TextPanel(self.font)
        self.msg_panel = TextPanel(self.font, bg=(0, 0, 0, 120), center=True)
        self.help_panel = TextPanel(self.font_small, bg=(0, 0, 0, 110))
        self.over_panel = TextPanel(self.font_big, pad=26, gap=10,
                                    bg=(8, 6, 14, 225), center=True)
        self.win_panel = TextPanel(self.font, pad=20, gap=7,
                                   bg=(8, 6, 14, 215), center=True)

        self.lists = None
        self.maze = None
        self.map_list = None
        self.map_key = None
        self.wraiths = [
            Wraith("ember wraith", "wisp", (1.00, 0.46, 0.14),
                   (0.42, 0.20, 0.10), (1.00, 0.86, 0.60), (255, 170, 90)),
            Wraith("crimson wraith", "wisp_red", (1.00, 0.12, 0.10),
                   (0.40, 0.06, 0.06), (1.00, 0.72, 0.64), (255, 110, 100)),
        ]
        self.running = True
        self.show_hud = True
        self.show_map = True
        self.show_ceiling = False
        self.sky_tex = load_texture(SKY_FILE, repeat=False, crisp=False,
                                    mipmap=True)
        self.sky_list = build_sky_list()
        self.sky_yaw = 0.0
        self.mouse_grabbed = False
        self.time_total = 0.0
        self.best = None
        self.fps = 0.0
        self._info_due = 0.0

        self.show_help = True
        self.volume = MUSIC_VOLUME
        self.muted = False
        self.music_ok = False
        self.start_music()

        self.new_maze()
        self.grab_mouse(True)

    def start_music(self):
        self.tracks = [p for p in (find_asset(n) for n in MUSIC_FILES) if p]
        self.track = -1
        if not self.tracks:
            print("  ! no music files found - playing without music")
            return
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init()
            pygame.mixer.music.set_endevent(MUSIC_END)
            self.music_ok = True
            self.next_track()
        except Exception as exc:
            self.music_ok = False
            print("  ! could not play music (%s) - continuing without it" % exc)

    def next_track(self):
        if not self.music_ok:
            return
        self.track = (self.track + 1) % len(self.tracks)
        try:
            pygame.mixer.music.load(self.tracks[self.track])
            pygame.mixer.music.set_volume(0.0 if self.muted else self.volume)
            pygame.mixer.music.play()
        except Exception as exc:
            print("  ! could not play %s (%s)" % (self.tracks[self.track], exc))

    def change_volume(self, delta=0.0, toggle_mute=False):
        if toggle_mute:
            self.muted = not self.muted
        else:
            self.muted = False
            self.volume = clamp(round(self.volume + delta, 2), 0.0, 1.0)
        if self.music_ok:
            pygame.mixer.music.set_volume(0.0 if self.muted else self.volume)


    def draw_sky(self):
        glUseProgram(0)
        glDisable(GL_DEPTH_TEST)
        glDepthMask(GL_FALSE)
        glDisable(GL_BLEND)
        glEnable(GL_TEXTURE_2D)
        glBindTexture(GL_TEXTURE_2D, self.sky_tex)
        glColor3f(SKY_BRIGHTNESS, SKY_BRIGHTNESS, SKY_BRIGHTNESS)
        glPushMatrix()
        glTranslatef(self.px, self.py, self.pz)
        glRotatef(self.sky_yaw, 0.0, 1.0, 0.0)
        glRotatef(-SKY_SPIRAL_ELEVATION, 0.0, 0.0, 1.0)
        glCallList(self.sky_list)
        glPopMatrix()
        glBindTexture(GL_TEXTURE_2D, 0)
        glColor3f(1.0, 1.0, 1.0)
        glDepthMask(GL_TRUE)
        glEnable(GL_DEPTH_TEST)

    def setup_gl(self):
        glClearColor(FOG_COLOR[0], FOG_COLOR[1], FOG_COLOR[2], 1.0)
        glEnable(GL_DEPTH_TEST)
        glDepthFunc(GL_LEQUAL)
        glShadeModel(GL_SMOOTH)
        glHint(GL_PERSPECTIVE_CORRECTION_HINT, GL_NICEST)
        glViewport(0, 0, WINDOW_W, WINDOW_H)
        glMatrixMode(GL_PROJECTION)
        glLoadIdentity()
        set_perspective(70.0, WINDOW_W / float(WINDOW_H), 0.10, 220.0)
        glMatrixMode(GL_MODELVIEW)

    def grab_mouse(self, on):
        self.mouse_grabbed = on
        pygame.mouse.set_visible(not on)
        pygame.event.set_grab(on)
        setter = getattr(pygame.mouse, "set_relative_mode", None)
        if setter is not None:
            try:
                setter(on)
            except Exception:
                pass
        pygame.mouse.get_rel()


    def new_maze(self, seed=None):
        was_won = getattr(self, "won", False)
        if self.lists is not None:
            free_display_lists(self.lists)
        self.maze = Maze(CELLS_X, CELLS_Z, LEVELS, seed)
        print("generating maze  seed=%d  %dx%dx%d cells  shortest path=%d cells"
              % (self.maze.seed, CELLS_X, CELLS_Z, LEVELS, len(self.maze.path)))
        self.lists = build_display_lists(self.maze)
        self.reset_player()
        if was_won and not self.mouse_grabbed:
            self.grab_mouse(True)

    def reset_player(self):
        sx, sz = self.maze.cell_center(self.maze.start)
        self.px, self.py, self.pz = sx, EYE_H, sz
        self.vy = 0.0
        self.on_ground = True
        nxt = self.maze.path[1] if len(self.maze.path) > 1 else self.maze.goal
        nx, nz = self.maze.cell_center(nxt)
        self.yaw = math.atan2(nx - sx, -(nz - sz))
        self.pitch = 0.0
        self.sky_yaw = math.degrees(math.atan2(-math.cos(self.yaw),
                                               -math.sin(self.yaw)))

        self.hp = MAX_HP
        self.gold_hp = 0
        self.totems = 0
        self.shield_timer = 0.0
        self.hints = HINT_START
        self.deaths = 0
        self.elapsed = 0.0
        self.won = False
        self.win_time = 0.0

        self.speed_timer = 0.0
        self.slow_timer = 0.0
        self.in_lava = False
        self.lava_time = 0.0
        self.shaft_grace = 0.0
        self.lucky_flash = 0.0
        self.invuln = 0.0
        self.hurt_flash = 0.0
        self.shake = 0.0
        self.hint_timer = 0.0
        self.hint_path = []
        self.item_cd = {}
        self.explored = set()
        self.msgs = []

        self.place_wraith(self.wraiths[0], self.maze.start, WISP_GRACE)
        self.place_wraith(self.wraiths[1], self.maze.goal, WISP_GRACE)

    def respawn(self):
        sx, sz = self.maze.cell_center(self.maze.start)
        self.px, self.py, self.pz = sx, EYE_H, sz
        self.vy = 0.0
        self.on_ground = True
        self.slow_timer = 0.0
        self.in_lava = False
        self.lava_time = 0.0
        self.shaft_grace = 0.0
        self.speed_timer = 0.0

    def add_msg(self, text, color=(235, 235, 235)):
        self.msgs.append([text, color, 3.0])
        if len(self.msgs) > 3:
            self.msgs.pop(0)


    def level_now(self):
        lvl = int(math.floor((self.py - EYE_H + 0.6) / LEVEL_H))
        return int(clamp(lvl, 0, LEVELS - 1))

    def shaft_at(self):
        cx, cz = Maze.cell_of(self.px, self.pz)
        feet = self.py - EYE_H
        for l in range(LEVELS - 1):
            key = (cx, cz, l)
            if key in self.maze.shafts:
                x0, x1, z0, z1 = self.maze.hole_rect(key)
                if not (x0 < self.px < x1 and z0 < self.pz < z1):
                    continue
                if Maze.base(l) - 0.1 <= feet <= Maze.base(l + 1) + 0.8:
                    return l
        return None

    def coll_level(self):
        sh = self.shaft_at()
        if sh is None:
            return self.level_now()
        if self.py - EYE_H >= Maze.base(sh + 1) - SHAFT_STEP_UP:
            return sh + 1
        return sh

    def under_roof(self):
        r = PLAYER_R
        for bx in (int((self.px - r) // BLOCK), int((self.px + r) // BLOCK)):
            for bz in (int((self.pz - r) // BLOCK), int((self.pz + r) // BLOCK)):
                if (bx, bz) in self.maze.roof:
                    return True
        return False

    def on_lucky(self, x, z, level):
        c = Maze.cell_of(x, z)
        key = (c[0], c[1], level)
        if key not in self.maze.lucky:
            return False
        bx, bz = self.maze.cell_center(key)
        h = LUCKY_SIZE * 0.5 + PLAYER_R
        return abs(x - bx) < h and abs(z - bz) < h

    def ground_y(self, x, z, feet, step):
        for k in range(LEVELS - 1, -1, -1):
            if self.on_lucky(x, z, k) and Maze.base(k) + LUCKY_SIZE <= feet + step:
                return Maze.base(k) + LUCKY_SIZE
            if not self.maze.floor_at(x, z, k):
                continue
            b = Maze.base(k)
            if self.lava_at(x, z, k):
                b -= LAVA_SINK
            if b <= feet + step:
                return b
        return -LAVA_SINK if self.lava_at(x, z, 0) else 0.0

    def is_blocked(self, x, z, radius=PLAYER_R, level=None):
        if level is None:
            level = self.coll_level()
        roof_high = LEVELS == 1 and self.py + 0.15 > WALL_H
        lcx, lcz = Maze.cell_of(x, z)
        h = LUCKY_SIZE * 0.5
        for dcx in (-1, 0, 1):
            for dcz in (-1, 0, 1):
                lc = (lcx + dcx, lcz + dcz, level)
                if lc in self.maze.lucky and self.py - EYE_H < Maze.base(level) + LUCKY_SIZE:
                    bx, bz = self.maze.cell_center(lc)
                    nx = clamp(x, bx - h, bx + h)
                    nz = clamp(z, bz - h, bz + h)
                    if (x - nx) ** 2 + (z - nz) ** 2 < radius * radius - 1e-6:
                        return True
        gx0 = int((x - radius) // BLOCK)
        gx1 = int((x + radius) // BLOCK)
        gz0 = int((z - radius) // BLOCK)
        gz1 = int((z + radius) // BLOCK)
        r2 = radius * radius
        for gz in range(gz0, gz1 + 1):
            for gx in range(gx0, gx1 + 1):
                if not self.maze.solid(gx, gz, level):
                    if not (roof_high and (gx, gz) in self.maze.roof):
                        continue
                nx = clamp(x, gx * BLOCK, (gx + 1) * BLOCK)
                nz = clamp(z, gz * BLOCK, (gz + 1) * BLOCK)
                dx, dz = x - nx, z - nz
                if dx * dx + dz * dz < r2 - 1e-6:
                    return True
        return False

    def unstick(self):
        level = self.coll_level()
        best, bestd = None, 1e18
        for gz in range(self.maze.gh):
            for gx in range(self.maze.gw):
                if self.maze.solid(gx, gz, level):
                    continue
                cx, cz = (gx + 0.5) * BLOCK, (gz + 0.5) * BLOCK
                d = (cx - self.px) ** 2 + (cz - self.pz) ** 2
                if d < bestd:
                    bestd, best = d, (cx, cz)
        if best:
            self.px, self.pz = best

    def move_player(self, dx, dz):
        level = self.coll_level()
        lo = PLAYER_R
        hix = self.maze.gw * BLOCK - PLAYER_R
        hiz = self.maze.gh * BLOCK - PLAYER_R
        nx = clamp(self.px + dx, lo, hix)
        if not self.is_blocked(nx, self.pz, PLAYER_R, level):
            self.px = nx
        nz = clamp(self.pz + dz, lo, hiz)
        if not self.is_blocked(self.px, nz, PLAYER_R, level):
            self.pz = nz

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == QUIT:
                self.running = False
            elif event.type == MUSIC_END:
                self.next_track()
            elif event.type == KEYDOWN:
                key = event.key
                if key == K_ESCAPE:
                    self.running = False
                elif key == K_TAB:
                    self.grab_mouse(not self.mouse_grabbed)
                elif key == K_r:
                    seed = self.maze.seed
                    self.new_maze(seed)
                elif key == K_n:
                    self.new_maze()
                elif key == K_h:
                    self.show_hud = not self.show_hud
                elif key == K_m:
                    self.show_map = not self.show_map
                elif key == K_f:
                    self.use_hint()
                elif key == K_e:
                    self.use_lucky()
                elif key == K_BACKQUOTE:
                    self.show_help = not self.show_help
                elif key in (K_EQUALS, K_PLUS, K_KP_PLUS) + KEY_SYS_VOL_UP:
                    self.change_volume(VOLUME_STEP)
                elif key in (K_MINUS, K_KP_MINUS) + KEY_SYS_VOL_DOWN:
                    self.change_volume(-VOLUME_STEP)
                elif key in (K_0, K_KP0) + KEY_SYS_MUTE:
                    self.change_volume(toggle_mute=True)
                elif key == K_c:
                    self.show_ceiling = not self.show_ceiling
                elif (key == K_SPACE and self.on_ground and not self.won
                      and self.shaft_at() is None):
                    self.vy = JUMP_SPEED
                    self.on_ground = False

    def use_lucky(self):
        if self.won:
            return
        lvl = self.level_now()
        best = None
        for c in self.maze.lucky:
            if c[2] != lvl:
                continue
            bx, bz = self.maze.cell_center(c)
            d = math.hypot(bx - self.px, bz - self.pz)
            if d < LUCKY_REACH and (best is None or d < best[0]):
                best = (d, c)
        if best is None:
            return
        self.maze.lucky.discard(best[1])
        self.map_key = None
        options = [c for c in self.maze.all_cells()
                   if c not in self.maze.lucky and c != self.maze.goal
                   and self.maze.items.get(c) not in ("web", "void")]
        dest = random.choice(options)
        self.px, self.pz = self.maze.cell_center(dest)
        self.py = Maze.base(dest[2]) + EYE_H
        self.vy = 0.0
        self.on_ground = True
        self.lucky_flash = 1.0
        self.shake = 0.35

    def use_hint(self):
        if self.won:
            return
        if self.hints <= 0:
            return
        self.hints -= 1
        self.hint_timer = HINT_DURATION
        cx, cz = Maze.cell_of(self.px, self.pz)
        here = (cx, cz, self.level_now())
        if not self.maze.in_cells(cx, cz):
            here = self.maze.start
        self.hint_path = self.maze.solve(here, self.maze.goal)


    def place_wraith(self, w, cell, sleep):
        wx, wz = self.maze.cell_center(cell)
        w.pos = [wx, Maze.base(cell[2]) + WISP_HEIGHT, wz]
        w.cell = cell
        w.next = cell
        w.sleep = sleep
        w.flash = 0.0
        w.announced = False

    def far_cell(self, src, min_steps=7):

        dist = {src: 0}
        queue = [src]
        for cur in queue:
            for n in self.maze.cell_neighbors(cur):
                if n not in dist:
                    dist[n] = dist[cur] + 1
                    queue.append(n)
        far = [c for c, d in dist.items() if d >= min_steps]
        if not far:
            far = [max(dist, key=dist.get)]
        return random.choice(far)

    def wraith_color(self, w):
        k = 1.0 if w.sleep <= 0.0 else 0.35 + 0.25 * math.sin(self.time_total * 6.0) ** 2
        base = tuple(w.dull[i] + (w.hunt[i] - w.dull[i]) * k for i in range(3))
        f = w.flash
        return tuple(base[i] + (w.hot[i] - base[i]) * f for i in range(3))

    def update_wraith(self, w, dt):
        w.flash = max(0.0, w.flash - dt * 1.4)
        if w.sleep > 0.0:
            w.sleep -= dt
            if w.sleep <= 0.0 and not w.announced:
                w.announced = True
                if not any(m[0] == RUN_MSG for m in self.msgs):
                    self.add_msg(RUN_MSG, (255, 120, 90))
            return

        pl = self.level_now()
        cx, cz = Maze.cell_of(self.px, self.pz)
        pcell = (cx, cz, pl)
        wx, wy, wz = w.pos

        if pcell == w.cell and w.next == w.cell:
            tx, ty, tz = self.px, self.py - EYE_H + WISP_HEIGHT, self.pz
        else:
            nx, nz = self.maze.cell_center(w.next)
            ny = Maze.base(w.next[2]) + WISP_HEIGHT
            if w.next == w.cell or ((nx - wx) ** 2 + (ny - wy) ** 2 +
                                    (nz - wz) ** 2) < 0.0025:
                w.cell = w.next
                if self.maze.in_cells(cx, cz):
                    path = self.maze.solve(w.cell, pcell)
                    w.next = path[1] if len(path) > 1 else w.cell
                nx, nz = self.maze.cell_center(w.next)
                ny = Maze.base(w.next[2]) + WISP_HEIGHT
            tx, ty, tz = nx, ny, nz

        dx, dy, dz = tx - wx, ty - wy, tz - wz
        d = math.sqrt(dx * dx + dy * dy + dz * dz)
        if d > 1e-5:
            mv = min(WISP_SPEED * dt, d)
            w.pos[0] += dx / d * mv
            w.pos[1] += dy / d * mv
            w.pos[2] += dz / d * mv

        hd = math.hypot(self.px - w.pos[0], self.pz - w.pos[2])
        vd = abs(w.pos[1] - (self.py - EYE_H + WISP_HEIGHT))
        if hd < WISP_REACH and vd < 1.4 and not self.won:
            if self.invuln <= 0.0:
                self.damage(WISP_DAMAGE, "The %s burns you!" % w.name)
                w.flash = 1.0
                if w.sleep <= 0.0 and self.hp < MAX_HP:
                    w.sleep = WISP_STUN

    def lava_at(self, x, z, level=None):
        if level is None:
            level = self.level_now()
        block = (int(x // BLOCK), int(z // BLOCK), level)
        if block not in self.maze.lava:
            return False
        x0, x1, z0, z1 = self.maze.lava_rect(block)
        return x0 <= x <= x1 and z0 <= z <= z1

    def check_lava(self, dt):
        self.in_lava = (self.on_ground and not self.won
                        and self.lava_at(self.px, self.pz, self.level_now()))
        if not self.in_lava:
            self.lava_time = 0.0
            return
        self.lava_time += dt
        if self.lava_time >= LAVA_GRACE:
            self.damage(LAVA_DAMAGE, None)

    def update(self, dt):
        self.time_total += dt

        if self.mouse_grabbed and not self.won:
            mdx, mdy = pygame.mouse.get_rel()
            self.yaw += math.radians(mdx * MOUSE_SENS)
            self.pitch -= math.radians(mdy * MOUSE_SENS)
            self.pitch = clamp(self.pitch, math.radians(-88), math.radians(88))
        elif self.mouse_grabbed:
            pygame.mouse.get_rel()

        for name in ("speed_timer", "slow_timer", "invuln", "hint_timer",
                     "shield_timer"):
            setattr(self, name, max(0.0, getattr(self, name) - dt))
        self.hurt_flash = max(0.0, self.hurt_flash - dt * 1.8)
        self.lucky_flash = max(0.0, self.lucky_flash - dt * 1.5)
        self.shake = max(0.0, self.shake - dt * 1.6)

        for m in self.msgs:
            m[2] -= dt
        self.msgs = [m for m in self.msgs if m[2] > 0.0]

        if self.won:
            return

        self.elapsed += dt

        keys = pygame.key.get_pressed()
        fx, fz = math.sin(self.yaw), -math.cos(self.yaw)
        rx, rz = math.cos(self.yaw), math.sin(self.yaw)
        mx = mz = 0.0
        if keys[K_w]:
            mx += fx; mz += fz
        if keys[K_s]:
            mx -= fx; mz -= fz
        if keys[K_d]:
            mx += rx; mz += rz
        if keys[K_a]:
            mx -= rx; mz -= rz

        speed = WALK_SPEED
        if self.speed_timer > 0.0:
            speed *= BOOST_SCALE
        if self.slow_timer > 0.0:
            speed *= SLOW_SCALE
        if self.in_lava:
            speed *= LAVA_SLOW
        sprint = keys[K_LSHIFT] or keys[K_RSHIFT]
        if sprint:
            speed *= SPRINT_SCALE
            if not self.on_ground:
                speed *= SPRINT_AIR_SCALE

        mag = math.hypot(mx, mz)
        if mag > 1e-6:
            step = speed * dt
            self.move_player(mx / mag * step, mz / mag * step)


        sh = self.shaft_at()
        self.shaft_grace = max(0.0, self.shaft_grace - dt)
        if sh is not None:
            self.shaft_grace = 0.4
            cx, cz = Maze.cell_of(self.px, self.pz)
            lx, lz = self.maze.shafts[(cx, cz, sh)]
            facing = fx * lx + fz * lz
            top = Maze.base(sh + 1) + 0.55
            if keys[K_SPACE] or (keys[K_w] and facing > 0.35):
                self.vy = CLIMB_SPEED if self.py - EYE_H < top else 0.0
            elif keys[K_s]:
                self.vy = -CLIMB_SPEED * 1.3
            else:
                self.vy = max(self.vy + GRAVITY * dt, -SLIDE_SPEED)
        else:
            self.vy += GRAVITY * dt
        self.py += self.vy * dt

        step = SHAFT_STEP_UP if self.shaft_grace > 0.0 else STEP_UP
        ground = self.ground_y(self.px, self.pz, self.py - EYE_H, step) + EYE_H
        if self.py <= ground:
            self.py = ground
            self.vy = max(self.vy, 0.0)
            if not self.on_ground:
                self.on_ground = True
                if self.is_blocked(self.px, self.pz):
                    self.unstick()
        else:
            self.on_ground = False

        gx, gz = int(self.px // BLOCK), int(self.pz // BLOCK)
        if LEVELS == 1 and self.py - EYE_H < WALL_H and self.under_roof():
            if self.py + 0.15 > WALL_H:
                self.py = WALL_H - 0.15
                self.vy = min(self.vy, 0.0)
        if sh is None:
            lvl = self.level_now()
            if lvl < LEVELS - 1 and self.maze.floor_at(self.px, self.pz, lvl + 1):
                ceil = Maze.base(lvl + 1) - SLAB
                if self.py + 0.25 > ceil:
                    self.py = ceil - 0.25
                    self.vy = min(self.vy, 0.0)

        lvl = self.level_now()
        reach = 1
        roof = Maze.base(LEVELS - 1) + WALL_H
        if self.py > roof:
            reach = int(clamp(2.0 + (self.py - roof) * 1.2, 2, 9))
        for dz in range(-reach, reach + 1):
            for dx in range(-reach, reach + 1):
                self.explored.add((gx + dx, gz + dz, lvl))

        for w in self.wraiths:
            self.update_wraith(w, dt)
        self.check_lava(dt)
        self.trigger_items(dt)


    def trigger_items(self, dt):
        for key in list(self.item_cd.keys()):
            self.item_cd[key] -= dt
            if self.item_cd[key] <= 0.0:
                del self.item_cd[key]

        ccx, ccz = Maze.cell_of(self.px, self.pz)
        if not self.maze.in_cells(ccx, ccz):
            return
        lvl = self.level_now()
        cell = (ccx, ccz, lvl)
        cx, cz = self.maze.cell_center(cell)
        near = math.hypot(self.px - cx, self.pz - cz) < BLOCK * 0.46
        gxc, gzc = Maze.g(cell)
        in_block = (int(self.px // BLOCK) == gxc and int(self.pz // BLOCK) == gzc)
        airborne = self.py - EYE_H > Maze.base(lvl) + 1.0

        if cell == self.maze.goal and near and not airborne:
            self.victory()
            return

        kind = self.maze.items.get(cell)
        if kind == "web":
            feet = self.py - EYE_H
            reach = 0.5 + PLAYER_R
            for (bx, by, bz) in self.maze.web_boxes(cell):
                if (abs(self.px - (bx + 0.5)) < reach and abs(self.pz - (bz + 0.5)) < reach
                        and feet < by + 1.0 and feet + 1.8 > by):
                    self.slow_timer = max(self.slow_timer, 1.2)
                    break
            return
        if kind is None or airborne:
            return
        if not (in_block if kind in FULL_CELL_TRAPS else near):
            return

        on_cd = cell in self.item_cd

        if kind == "boost":
            self.speed_timer = max(self.speed_timer, 3.5)
            if not on_cd:
                self.item_cd[cell] = 4.0

        elif on_cd:
            return

        elif kind == "spike":
            self.item_cd[cell] = 2.0
            kx, kz = self.px - cx, self.pz - cz
            mag = math.hypot(kx, kz) or 1.0
            self.move_player(kx / mag * 1.1, kz / mag * 1.1)
            self.damage(2, "Spike trap! -1 heart")

        elif kind == "void":
            self.item_cd[cell] = 3.0
            self.respawn()
            self.damage(2, "Void rift - dragged back to the entrance")

        elif kind == "spin":
            self.item_cd[cell] = 2.5
            turn = random.choice((-1.0, 1.0)) * math.pi * 0.5
            self.yaw += turn
            self.shake = 0.5

        elif kind == "launch":
            self.item_cd[cell] = 2.5
            self.vy = LAUNCH_SPEED
            self.on_ground = False

        elif kind == "hint":
            del self.maze.items[cell]
            self.hints += 1

        elif kind == "heart":
            if self.hp < MAX_HP:
                del self.maze.items[cell]
                self.hp = min(MAX_HP, self.hp + 2)
            elif self.gold_hp < GOLD_HEART_MAX * GOLD_HEART_VALUE:
                del self.maze.items[cell]
                self.gold_hp = min(GOLD_HEART_MAX * GOLD_HEART_VALUE,
                                   self.gold_hp + GOLD_HEART_VALUE)
            else:
                self.item_cd[cell] = 3.0

        elif kind == "totem":
            del self.maze.items[cell]
            self.totems += 1

    def damage(self, amount, reason):
        if self.invuln > 0.0 or self.won:
            return
        absorbed = min(self.gold_hp, amount)
        self.gold_hp -= absorbed
        self.hp -= amount - absorbed
        self.invuln = INVULN_TIME
        self.hurt_flash = 1.0
        self.shake = 0.45
        if self.hp <= 0 and self.totems > 0:
            self.totems -= 1
            self.hp = MAX_HP
            self.invuln = TOTEM_INVULN
            self.shield_timer = TOTEM_INVULN
            self.shake = 0.8
        elif self.hp <= 0:
            self.hp = MAX_HP
            self.gold_hp = 0
            self.deaths += 1
            self.respawn()
            for w in self.wraiths:
                self.place_wraith(w, self.far_cell(self.maze.start, 12), 3.0)

    def victory(self):
        self.won = True
        self.win_time = self.elapsed
        if self.best is None or self.win_time < self.best:
            self.best = self.win_time
        self.grab_mouse(False)


    def camera_dir(self):
        cp = math.cos(self.pitch)
        return (math.sin(self.yaw) * cp,
                math.sin(self.pitch),
                -math.cos(self.yaw) * cp)

    def sun_dir(self):
        e = math.radians(SKY_SPIRAL_ELEVATION)
        a = math.radians(self.sky_yaw)
        return (-math.cos(e) * math.cos(a), math.sin(e), math.cos(e) * math.sin(a))

    def air_factor(self):
        roof = Maze.base(LEVELS - 1) + WALL_H
        if self.py <= roof:
            return 0.0
        return clamp((self.py - roof) / 6.0, 0.0, 1.0)

    def current_fog(self):
        return FOG_DENSITY * (1.0 - 0.75 * self.air_factor())

    def screen_tint(self):

        r = g = b = 1.0
        if self.slow_timer > 0.0:
            r, g, b = 0.88, 0.95, 1.08
        if self.speed_timer > 0.0:
            r, g, b = 1.08, 1.04, 0.90
        if self.shield_timer > 0.0:
            k = min(1.0, self.shield_timer) * (0.85 + 0.15 * math.sin(self.time_total * 6.0))
            r, g, b = r * (1.0 + 0.10 * k), g * (1.0 + 0.05 * k), b * (1.0 - 0.10 * k)
        if self.lucky_flash > 0.0:
            rc = rainbow(self.time_total * 6.0)
            k = self.lucky_flash * 0.35
            r, g, b = r * (1.0 + (rc[0] - 0.5) * k), g * (1.0 + (rc[1] - 0.5) * k), b * (1.0 + (rc[2] - 0.5) * k)
        if self.hurt_flash > 0.0:
            d = 1.0 - 0.42 * self.hurt_flash
            r, g, b = r * d, g * d, b * d
        return (r, g, b)

    def collect_lights(self):
        t = self.time_total
        out = []
        pl = self.level_now()
        feet = self.py - EYE_H

        def same_level(y):
            return abs(y - (feet + 1.5)) < LEVEL_H * 0.85

        pulse = 0.88 + 0.12 * math.sin(t * 3.1)
        gain = 1.55 * pulse
        for w in self.wraiths:
            if not same_level(w.pos[1]):
                continue
            wc = self.wraith_color(w)
            out.append((-1.0, tuple(w.pos),
                        (wc[0] * gain, wc[1] * gain, wc[2] * gain),
                        6.8 + 1.6 * w.flash))

        for block in self.maze.lava:
            if block[2] != pl:
                continue
            lx = (block[0] + 0.5) * BLOCK
            lz = (block[1] + 0.5) * BLOCK
            dd = (lx - self.px) ** 2 + (lz - self.pz) ** 2
            if dd > 260.0:
                continue
            q = 0.85 + 0.15 * math.sin(t * 2.3 + block[0] * 0.9 + block[1] * 1.3)
            out.append((dd, (lx, Maze.base(pl) + 0.35, lz),
                        (LAVA_LIGHT[0] * q, LAVA_LIGHT[1] * q, LAVA_LIGHT[2] * q),
                        LAVA_RANGE))

        for i, (tx, ty, tz) in enumerate(self.maze.torches):
            if not same_level(ty):
                continue
            d = (tx - self.px) ** 2 + (tz - self.pz) ** 2
            if d > 360.0:
                continue
            f = 0.80 + 0.20 * math.sin(t * 7.9 + i * 2.1) * math.sin(t * 3.3 + i)
            out.append((d, (tx, ty, tz),
                        (TORCH_COLOR[0] * f, TORCH_COLOR[1] * f,
                         TORCH_COLOR[2] * f), TORCH_RANGE))

        for c in self.maze.lucky:
            if c[2] != pl:
                continue
            lx, lz = self.maze.cell_center(c)
            dd = (lx - self.px) ** 2 + (lz - self.pz) ** 2
            if dd > 240.0:
                continue
            rc = rainbow(t * 2.0 + c[0] + c[1])
            out.append((dd, (lx, Maze.base(pl) + 0.9, lz),
                        (rc[0] * 1.5, rc[1] * 1.5, rc[2] * 1.5), 5.5))

        goal = self.maze.goal
        if goal[2] == pl:
            gx, gz = self.maze.cell_center(goal)
            out.append(((gx - self.px) ** 2 + (gz - self.pz) ** 2,
                        (gx, Maze.base(pl) + 1.40, gz), (1.30, 0.92, 0.38), 9.0))

        for cell, kind in self.maze.items.items():
            if cell[2] != pl:
                continue
            info = ITEM_DEFS[kind]
            lc = info.get("light")
            if not lc:
                continue
            wx, wz = self.maze.cell_center(cell)
            dd = (wx - self.px) ** 2 + (wz - self.pz) ** 2
            if dd > 240.0:
                continue
            q = 0.74 + 0.26 * math.sin(t * 3.2 + cell[0] * 1.7 + cell[1] * 2.3)
            out.append((dd, (wx, Maze.base(pl) + info["y"] + 0.45, wz),
                        (lc[0] * q, lc[1] * q, lc[2] * q), info["light_range"]))

        out.sort(key=lambda e: e[0])
        return out[:MAX_LIGHTS]

    def draw_world(self):

        sh = self.world
        sh.use()
        glActiveTexture(GL_TEXTURE0)
        sh.set1i("uTex", 0)

        air = self.air_factor()
        sh.set3("uSkyColor", SKY_COLOR)
        sh.set3("uGroundColor", GROUND_COLOR)
        sh.set3("uFillDir", FILL_DIR)
        sh.set1f("uFillAmount", FILL_AMOUNT)
        sh.set1f("uExposure", EXPOSURE * (1.0 + 1.10 * air))
        sh.set1f("uWallH", WALL_H)
        roof = Maze.base(LEVELS - 1) + WALL_H
        sh.set1f("uSkyFloorY", Maze.base(LEVELS - 1))
        sh.set1f("uUnderGI", UNDER_GI)
        sh.set1f("uCoverGI", COVER_GI)
        sh.set1f("uCoverBounce", COVER_BOUNCE)
        sh.set3f("uSunDir", *self.sun_dir())
        sh.set3("uSunColor", SUN_COLOR)
        sh.set1f("uSunKd", SUN_KD)
        sh.set1f("uSunKs", SUN_KS)
        sh.set1f("uAlphaCut", 0.0)
        if self.show_ceiling and self.py < roof - 0.05:
            sh.set3f("uDowncast", 0.0, 0.0, 0.0)
        else:
            sh.set3f("uDowncast", DOWNCAST_COLOR[0] * DOWNCAST_STRENGTH,
                     DOWNCAST_COLOR[1] * DOWNCAST_STRENGTH,
                     DOWNCAST_COLOR[2] * DOWNCAST_STRENGTH)
        sh.set3("uTint", self.screen_tint())
        sh.set1f("uFogDensity", self.current_fog())
        sh.set3("uFogColor", FOG_COLOR)

        sh.set3f("uCamPos", self.px, self.py, self.pz)
        sh.set1f("uKd", LIGHT_KD)
        sh.set1f("uKs", LIGHT_KS)
        sh.set1f("uShininess", SHININESS)
        lights = self.collect_lights()
        n = len(lights)
        pos, col, rng = [], [], []
        for (_, p, c, r) in lights:
            pos.extend(p)
            col.extend(c)
            rng.append(r)
        sh.set1i("uLightCount", n)
        sh.set3fv("uLightPos", n, pos)
        sh.set3fv("uLightColor", n, col)
        sh.set1fv("uLightRange", n, rng)

        glEnable(GL_TEXTURE_2D)
        opaque = [("wall_0", "wall_0"), ("wall_1", "wall_1"), ("wall_2", "wall_2"),
                  ("floor_0", "floor_0"), ("floor_1", "floor_1"),
                  ("floor_2", "floor_2"), ("under", "floor_2"), ("log", "log")]
        if self.show_ceiling and self.py < roof - 0.05:
            opaque.append(("top_ceil", "floor_2"))
        for key, tex in opaque:
            if key in self.lists:
                glBindTexture(GL_TEXTURE_2D, self.tex[tex])
                glCallList(self.lists[key])

        sh.set1f("uAlphaCut", 0.5)
        for key in ("vines", "rails", "ladders", "webs"):
            if key in self.lists:
                glBindTexture(GL_TEXTURE_2D, self.tex[key])
                glCallList(self.lists[key])
        sh.set1f("uAlphaCut", 0.0)
        glBindTexture(GL_TEXTURE_2D, 0)
        glColor3f(1.0, 1.0, 1.0)


    @staticmethod
    def _quad_billboard(x, y, z, w, h, right):
        hx, hz = right[0] * w * 0.5, right[2] * w * 0.5
        hy = h * 0.5
        glBegin(GL_QUADS)
        glTexCoord2f(0.0, 0.0); glVertex3f(x - hx, y - hy, z - hz)
        glTexCoord2f(1.0, 0.0); glVertex3f(x + hx, y - hy, z + hz)
        glTexCoord2f(1.0, 1.0); glVertex3f(x + hx, y + hy, z + hz)
        glTexCoord2f(0.0, 1.0); glVertex3f(x - hx, y + hy, z - hz)
        glEnd()

    @staticmethod
    def _quad_decal_dir(x, y, z, size, dx, dz):

        h = size * 0.5
        px, pz = dz, -dx
        def corner(lx, lz):
            return (x + lx * px + lz * dx, y, z + lx * pz + lz * dz)
        glBegin(GL_QUADS)
        glTexCoord2f(0.0, 0.0); glVertex3f(*corner(-h, -h))
        glTexCoord2f(1.0, 0.0); glVertex3f(*corner(h, -h))
        glTexCoord2f(1.0, 1.0); glVertex3f(*corner(h, h))
        glTexCoord2f(0.0, 1.0); glVertex3f(*corner(-h, h))
        glEnd()

    @staticmethod
    def _quad_decal(x, y, z, size):
        h = size * 0.5
        glBegin(GL_QUADS)
        glTexCoord2f(0.0, 0.0); glVertex3f(x - h, y, z - h)
        glTexCoord2f(1.0, 0.0); glVertex3f(x + h, y, z - h)
        glTexCoord2f(1.0, 1.0); glVertex3f(x + h, y, z + h)
        glTexCoord2f(0.0, 1.0); glVertex3f(x - h, y, z + h)
        glEnd()

    def draw_sprites(self):
        sh = self.sprite
        sh.use()
        glActiveTexture(GL_TEXTURE0)
        sh.set1i("uTex", 0)
        sh.set1f("uTime", self.time_total)
        sh.set1f("uFogDensity", self.current_fog())
        sh.set3("uFogColor", FOG_COLOR)

        t = self.time_total
        right = (math.cos(self.yaw), 0.0, math.sin(self.yaw))

        glEnable(GL_TEXTURE_2D)
        glEnable(GL_BLEND)
        glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)


        glDepthMask(GL_TRUE)
        sh.set1f("uAlphaCut", 0.5)
        sh.set1f("uWobble", 0.0)
        sh.set1f("uGlow", 0.0)
        sh.set1f("uAlpha", 1.0)
        sh.set3("uColor", PROP_SHADE)
        self._draw_lava()
        self._draw_lucky_blocks()

        glDepthMask(GL_FALSE)
        sh.set1f("uAlphaCut", 0.03)

        pl = self.level_now()
        jobs = []
        for cell, kind in self.maze.items.items():
            if kind == "web" or abs(cell[2] - pl) > 1:
                continue
            wx, wz = self.maze.cell_center(cell)
            d = (wx - self.px) ** 2 + (wz - self.pz) ** 2
            if d < 3000.0:
                jobs.append((d, kind, wx, wz, cell))
        goal = self.maze.goal
        gx, gz = self.maze.cell_center(goal)
        jobs.append(((gx - self.px) ** 2 + (gz - self.pz) ** 2,
                     "@goal", gx, gz, goal))
        jobs.sort(key=lambda j: -j[0])

        for (d, kind, wx, wz, cell) in jobs:
            by = Maze.base(cell[2])
            if kind == "@goal":
                self._draw_glow(wx, by + 1.40, wz, 4.2, (1.0, 0.80, 0.40),
                                0.42, right)
                self._draw_sprite(self.tex["goal"], wx, by + 1.40, wz, 2.2, 2.6,
                                  right, (1.0, 0.96, 0.86), 0.62, 0.030,
                                  billboard=True, halo=0.0)
            else:
                info = ITEM_DEFS[kind]
                if info["flat"]:
                    sh.set3("uColor", info["color"])
                    sh.set1f("uAlpha", 0.95)
                    sh.set1f("uGlow", info["glow"])
                    sh.set1f("uWobble", info["wobble"])
                    glBindTexture(GL_TEXTURE_2D, self.tex[info["tex"]])
                    facing = self.maze.item_dirs.get(cell)
                    glEnable(GL_POLYGON_OFFSET_FILL)
                    glPolygonOffset(-1.0, -4.0)
                    if facing is None:
                        self._quad_decal(wx, by + info["y"], wz, info["size"])
                    else:
                        self._quad_decal_dir(wx, by + info["y"], wz, info["size"],
                                             facing[0], facing[1])
                    glDisable(GL_POLYGON_OFFSET_FILL)
                else:
                    bob = math.sin(t * 2.0 + wx * 0.7 + wz * 0.4) * 0.13
                    self._draw_sprite(self.tex[info["tex"]],
                                      wx, by + info["y"] + bob, wz,
                                      info["size"], info["size"], right,
                                      info["color"], info["glow"],
                                      info["wobble"], billboard=True, halo=1.8)


        flick = 0.85 + 0.15 * math.sin(t * 8.4)
        for i, (tx, ty, tz) in enumerate(self.maze.torches):
            if (tx - self.px) ** 2 + (tz - self.pz) ** 2 > 420.0:
                continue
            if abs(ty - self.py) > LEVEL_H * 1.2:
                continue
            self._draw_sprite(self.tex["torch"], tx, ty, tz, 0.42, 0.90,
                              right, (1.0, 0.95, 0.88), 0.35, 0.0,
                              billboard=True, halo=0.0)
            wob = 0.88 + 0.12 * math.sin(t * 9.1 + i * 1.7)
            self._draw_glow(tx, ty + 0.30, tz, 1.45 * wob,
                            (1.0, 0.72, 0.34), 0.60 * flick, right)


        for block in self.maze.lava:
            if abs(block[2] - pl) > 1:
                continue
            lx = (block[0] + 0.5) * BLOCK
            lz = (block[1] + 0.5) * BLOCK
            if (lx - self.px) ** 2 + (lz - self.pz) ** 2 > 900.0:
                continue
            q = 0.85 + 0.15 * math.sin(t * 2.3 + block[0] * 0.9 + block[1] * 1.3)
            self._draw_glow(lx, Maze.base(block[2]) + 0.15, lz, 2.6,
                            (0.35, 0.75, 1.0), 0.42 * q, right)

        for w in self.wraiths:
            wx, wy, wz = w.pos
            wy += math.sin(t * 2.2 + len(w.name)) * 0.09
            wc = self.wraith_color(w)
            self._draw_glow(wx, wy, wz, 2.0 + 0.5 * w.flash, wc,
                            0.55 + 0.25 * math.sin(t * 3.1), right)
            self._draw_sprite(self.tex[w.tex], wx, wy, wz, 0.72, 0.92, right,
                              wc, 0.55 + 0.35 * w.flash, 0.014,
                              billboard=True, halo=0.0)

        for c in self.maze.lucky:
            lx, lz = self.maze.cell_center(c)
            if (lx - self.px) ** 2 + (lz - self.pz) ** 2 > 900.0:
                continue
            rc = rainbow(t * 2.0 + c[0] + c[1])
            pulse = 0.75 + 0.25 * math.sin(t * 3.0 + c[0])
            self._draw_glow(lx, Maze.base(c[2]) + 0.55, lz, 2.6 * pulse, rc, 0.55, right)

        self._draw_hint_markers(right, t)

        glDepthMask(GL_TRUE)
        glDisable(GL_BLEND)
        glBindTexture(GL_TEXTURE_2D, 0)

    def _draw_lava(self):
        sh = self.sprite
        t = self.time_total
        sh.set1f("uAlphaCut", 0.0)
        sh.set1f("uWobble", 0.0)
        sh.set1f("uGlow", 0.18)
        sh.set1f("uAlpha", 1.0)
        sh.set3f("uColor", 1.05, 1.08, 1.12)
        glBindTexture(GL_TEXTURE_2D, self.tex["lava"])
        su, sv = t * 0.045, t * 0.020
        glBegin(GL_QUADS)
        for block in self.maze.lava:
            y = Maze.base(block[2]) + LAVA_SURFACE
            lx = (block[0] + 0.5) * BLOCK
            lz = (block[1] + 0.5) * BLOCK
            if (lx - self.px) ** 2 + (lz - self.pz) ** 2 > 1600.0:
                continue
            x0, x1, z0, z1 = self.maze.lava_rect(block)
            for (x, z) in ((x0, z0), (x1, z0), (x1, z1), (x0, z1)):
                glTexCoord2f(x / 1.2 + su, z / 1.2 + sv)
                glVertex3f(x, y, z)
        glEnd()
        sh.set1f("uGlow", 0.0)
        sh.set3("uColor", PROP_SHADE)

    def _draw_lucky_blocks(self):
        sh = self.sprite
        t = self.time_total
        sh.set1f("uAlphaCut", 0.0)
        sh.set1f("uWobble", 0.0)
        sh.set1f("uGlow", 0.35)
        sh.set1f("uAlpha", 1.0)
        glBindTexture(GL_TEXTURE_2D, self.tex["lucky"])
        h = LUCKY_SIZE * 0.5
        for c in self.maze.lucky:
            cx, cz = self.maze.cell_center(c)
            if (cx - self.px) ** 2 + (cz - self.pz) ** 2 > 1600.0:
                continue
            rc = rainbow(t * 2.0 + c[0] + c[1])
            sh.set3f("uColor", 0.45 + rc[0] * 0.75, 0.45 + rc[1] * 0.75, 0.45 + rc[2] * 0.75)
            y0 = Maze.base(c[2])
            y1 = y0 + LUCKY_SIZE
            x0, x1, z0, z1 = cx - h, cx + h, cz - h, cz + h
            glBegin(GL_QUADS)
            for quad in (((x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)),
                         ((x1, y0, z0), (x0, y0, z0), (x0, y1, z0), (x1, y1, z0)),
                         ((x1, y0, z1), (x1, y0, z0), (x1, y1, z0), (x1, y1, z1)),
                         ((x0, y0, z0), (x0, y0, z1), (x0, y1, z1), (x0, y1, z0)),
                         ((x0, y1, z1), (x1, y1, z1), (x1, y1, z0), (x0, y1, z0))):
                for (v, uv) in zip(quad, ((0, 0), (1, 0), (1, 1), (0, 1))):
                    glTexCoord2f(uv[0], uv[1])
                    glVertex3f(v[0], v[1], v[2])
            glEnd()
        sh.set1f("uGlow", 0.0)
        sh.set3("uColor", PROP_SHADE)

    def _draw_glow(self, x, y, z, size, color, alpha, right):
        sh = self.sprite
        glBindTexture(GL_TEXTURE_2D, self.tex["glow"])
        glBlendFunc(GL_SRC_ALPHA, GL_ONE)
        sh.set3("uColor", color)
        sh.set1f("uAlpha", alpha)
        sh.set1f("uGlow", 0.0)
        sh.set1f("uWobble", 0.0)
        self._quad_billboard(x, y, z, size, size, right)
        glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)

    def _draw_sprite(self, tex, x, y, z, w, h, right, color, glow, wobble,
                     billboard=True, halo=0.0):
        sh = self.sprite
        glBindTexture(GL_TEXTURE_2D, tex)
        if halo > 0.0:
            glBlendFunc(GL_SRC_ALPHA, GL_ONE)
            sh.set3("uColor", color)
            sh.set1f("uAlpha", 0.30)
            sh.set1f("uGlow", glow)
            sh.set1f("uWobble", wobble)
            self._quad_billboard(x, y, z, w * halo, h * halo, right)
            glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
        sh.set3("uColor", color)
        sh.set1f("uAlpha", 1.0)
        sh.set1f("uGlow", glow)
        sh.set1f("uWobble", wobble)
        if billboard:
            self._quad_billboard(x, y, z, w, h, right)
        else:
            self._quad_decal(x, y, z, w)

    def _draw_hint_markers(self, right, t):
        if self.hint_timer <= 0.0 or not self.hint_path:
            return
        sh = self.sprite
        fade = clamp(self.hint_timer / 1.2, 0.0, 1.0)
        glBindTexture(GL_TEXTURE_2D, self.tex["hint"])
        glBlendFunc(GL_SRC_ALPHA, GL_ONE)
        sh.set3("uColor", (0.45, 1.00, 1.00))
        sh.set1f("uGlow", 0.7)
        sh.set1f("uWobble", 0.0)
        for i, cell in enumerate(self.hint_path[:26]):
            wx, wz = self.maze.cell_center(cell)
            if (wx - self.px) ** 2 + (wz - self.pz) ** 2 > 1600.0:
                continue
            phase = t * 3.0 - i * 0.45
            sh.set1f("uAlpha", fade * (0.50 + 0.35 * math.sin(phase)) *
                     (1.0 - i / 38.0))
            y = Maze.base(cell[2]) + 0.80 + 0.14 * math.sin(phase)
            self._quad_billboard(wx, y, wz, 0.85, 0.85, right)
        glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)


    def draw_hud(self):
        w, h = WINDOW_W, WINDOW_H
        begin_2d(w, h)


        if self.slow_timer > 0.0:
            draw_rect(0, 0, w, h, (0.30, 0.46, 0.70, 0.10))
        elif self.speed_timer > 0.0:
            draw_rect(0, 0, w, h, (0.85, 0.72, 0.30, 0.07))


        gray = (165, 165, 175)
        lines = [
            ("TIME    %s" % fmt_time(self.elapsed), (255, 232, 140)),
            ("POS     x %5.1f   z %5.1f" % (self.px, self.pz), (235, 235, 240)),
            ("HINTS   %d   DEATHS %d   FPS %3d"
             % (self.hints, self.deaths, int(self.fps)), gray),
        ]
        if self.best is not None:
            lines.append(("BEST    %s" % fmt_time(self.best), (160, 220, 255)))
        status = []
        if self.speed_timer > 0.0:
            status.append("HASTE %.1f" % self.speed_timer)
        if self.slow_timer > 0.0:
            status.append("SLOWED %.1f" % self.slow_timer)
        if self.hint_timer > 0.0:
            status.append("COMPASS %.1f" % self.hint_timer)
        if self.air_factor() > 0.0:
            status.append("AIRBORNE")
        if self.shield_timer > 0.0:
            status.append("SHIELD %.1f" % self.shield_timer)
        if status:
            lines.append(("STATUS  " + "  ".join(status), (236, 214, 160)))
        if self.time_total >= self._info_due:
            self._info_due = self.time_total + 0.05
            self.info_panel.set_lines(lines)
        self.info_panel.draw(16, 16)


        size, gap = 46, 5
        x0 = 24
        y0 = h - size - 28
        low = self.hp <= 4
        beat = 1.0 + (0.10 * math.sin(self.time_total * 9.0) if low else 0.0)
        alpha = 1.0
        if self.invuln > 0.0:
            alpha = 0.45 + 0.55 * abs(math.sin(self.time_total * 20.0))
        for i in range(5):
            half = self.hp - i * 2
            if half >= 2:
                tex = self.tex["hud_full"]
            elif half == 1:
                tex = self.tex["hud_half"]
            else:
                tex = self.tex["hud_empty"]
            s = size * (beat if half > 0 else 1.0)
            cx = x0 + i * (size + gap) + size * 0.5
            cy = y0 + size * 0.5
            draw_tex_rect(self.tex["hud_empty"], cx - size * 0.5,
                          cy - size * 0.5, size, size, (0.5, 0.5, 0.55, 0.9))
            draw_tex_rect(tex, cx - s * 0.5, cy - s * 0.5, s, s,
                          (1.0, 1.0, 1.0, alpha))


        ngold = (self.gold_hp + GOLD_HEART_VALUE - 1) // GOLD_HEART_VALUE
        for i in range(ngold):
            rem = self.gold_hp - i * GOLD_HEART_VALUE
            tex = self.tex["hud_gold"] if rem >= GOLD_HEART_VALUE else self.tex["hud_gold_half"]
            cx = x0 + (5 + i) * (size + gap) + size * 0.5
            cy = y0 + size * 0.5
            draw_tex_rect(tex, cx - size * 0.5, cy - size * 0.5, size, size,
                          (1.0, 1.0, 1.0, alpha))

        hx = x0 + (5 + ngold) * (size + gap) + 16
        for i in range(self.totems):
            bob = 3.0 * math.sin(self.time_total * 3.0 + i * 0.6)
            draw_tex_rect(self.tex["totem"], hx, y0 + 2 + bob, 30, 38,
                          (1.0, 1.0, 1.0, 1.0))
            hx += 32
        if self.totems:
            hx += 12
        for i in range(min(self.hints, 6)):
            draw_tex_rect(self.tex["hint"], hx + i * 28, y0 + size - 28,
                          26, 26, (1.0, 1.0, 1.0, 0.95))


        cxp, cyp = w // 2, h // 2
        draw_rect(cxp - 10, cyp - 1, 20, 2, (1.0, 1.0, 1.0, 0.55))
        draw_rect(cxp - 1, cyp - 10, 2, 20, (1.0, 1.0, 1.0, 0.55))


        if self.msgs:
            self.msg_panel.set_lines([(m[0], m[1]) for m in self.msgs])
            fade = clamp(self.msgs[-1][2] / 0.8, 0.0, 1.0)
            self.msg_panel.draw(w // 2 - self.msg_panel.w // 2,
                                h - 170 - self.msg_panel.h, fade)


        self.help_panel.set_lines([
            ("~ hide menu   WASD move   mouse look   SPACE jump   SHIFT sprint   E lucky block", (175, 175, 185)),
            ("F compass  C ceiling  M map  H hud  -/= volume  0 mute  R restart  N new maze  ESC quit",
             (150, 150, 162)),
        ])
        if self.show_help:
            self.help_panel.draw(w - self.help_panel.w - 16,
                                 h - self.help_panel.h - 46 - 28 - 14)

        if self.show_map:
            self.draw_minimap(w, h)

        if self.won:
            draw_rect(0, 0, w, h, (0.02, 0.02, 0.05, 0.55))
            hearts_left = (self.hp + 1) // 2
            self.over_panel.set_lines([("MAZE COMPLETE", (255, 228, 120))])
            self.over_panel.draw(w // 2 - self.over_panel.w // 2, h // 2 - 150)
            self.win_panel.set_lines([
                ("Time      %s" % fmt_time(self.win_time), (255, 255, 255)),
                ("Best      %s" % fmt_time(self.best), (160, 220, 255)),
                ("Deaths    %d          Hearts left  %d / 5"
                 % (self.deaths, hearts_left), (215, 215, 225)),
                ("", (200, 200, 200)),
                ("[R] replay this maze     [N] new maze     [ESC] quit",
                 (255, 225, 150)),
            ])
            self.win_panel.draw(w // 2 - self.win_panel.w // 2, h // 2 - 40)

        end_2d()

    def draw_minimap(self, w, h):
        size = 232
        margin = 16
        x0 = w - size - margin
        y0 = margin
        gw, gh = self.maze.gw, self.maze.gh
        s = float(size) / max(gw, gh)
        pl = self.level_now()

        key = (id(self.maze), len(self.explored), w, h, pl)
        if key != self.map_key:
            if self.map_list is None:
                self.map_list = glGenLists(1)
            glNewList(self.map_list, GL_COMPILE)
            draw_rect(x0 - 5, y0 - 5, size + 10, size + 10, (0.02, 0.03, 0.03, 0.80))
            draw_rect(x0, y0, size, size, (0.07, 0.07, 0.09, 0.85))
            for (gx, gz, l) in self.explored:
                if l != pl or not (0 <= gx < gw and 0 <= gz < gh):
                    continue
                if self.maze.solid(gx, gz, l):
                    col = (0.34, 0.36, 0.40, 0.98)
                elif (gx, gz, l) in self.maze.lava:
                    col = (0.30, 0.66, 1.00, 0.98)
                elif (gx, gz) in self.maze.roof:
                    col = (0.50, 0.44, 0.36, 0.92)
                else:
                    col = (0.72, 0.74, 0.78, 0.92)
                draw_rect(x0 + gx * s, y0 + gz * s, s + 0.7, s + 0.7, col)
            for (cx, cz, l) in self.maze.shafts:
                if l == pl or l + 1 == pl:
                    gx, gz = Maze.g((cx, cz, l))
                    col = (0.80, 0.58, 0.30, 0.95) if l == pl else (0.55, 0.40, 0.22, 0.95)
                    draw_rect(x0 + (gx + 0.15) * s, y0 + (gz + 0.15) * s,
                              s * 0.7, s * 0.7, col)
            glEndList()
            self.map_key = key
        glCallList(self.map_list)

        if self.hint_timer > 0.0:
            for cell in self.hint_path:
                if cell[2] != pl:
                    continue
                cgx, cgz = Maze.g(cell)
                draw_rect(x0 + (cgx + 0.28) * s, y0 + (cgz + 0.28) * s,
                          s * 0.45, s * 0.45, (0.35, 1.0, 1.0, 0.75))

        if self.maze.goal[2] == pl:
            ggx, ggz = Maze.g(self.maze.goal)
            draw_rect(x0 + ggx * s, y0 + ggz * s, s, s, (1.00, 0.78, 0.30, 0.98))
        if self.maze.start[2] == pl:
            sgx, sgz = Maze.g(self.maze.start)
            draw_rect(x0 + sgx * s, y0 + sgz * s, s, s, (0.62, 0.80, 0.95, 0.9))

        for c in self.maze.lucky:
            if c[2] != pl:
                continue
            gx, gz = Maze.g(c)
            if (gx, gz, c[2]) not in self.explored:
                continue
            rc = rainbow(self.time_total * 3.0)
            draw_rect(x0 + (gx + 0.2) * s, y0 + (gz + 0.2) * s, s * 0.6, s * 0.6,
                      (rc[0], rc[1], rc[2], 1.0))

        for wr in self.wraiths:
            wl = int(clamp((wr.pos[1] - WISP_HEIGHT + 0.5) // LEVEL_H, 0, LEVELS - 1))
            if wl != pl:
                continue
            ex = x0 + (wr.pos[0] / BLOCK) * s
            ey = y0 + (wr.pos[2] / BLOCK) * s
            wc = self.wraith_color(wr)
            draw_rect(ex - 4.0, ey - 4.0, 8, 8, (wc[0], wc[1], wc[2], 1.0))

        mx = x0 + (self.px / BLOCK) * s
        my = y0 + (self.pz / BLOCK) * s
        fx, fy = math.sin(self.yaw), -math.cos(self.yaw)
        px_, py_ = -fy, fx
        draw_tri([(mx + fx * 9.0, my + fy * 9.0),
                  (mx - fx * 4.0 + px_ * 5.5, my - fy * 4.0 + py_ * 5.5),
                  (mx - fx * 4.0 - px_ * 5.5, my - fy * 4.0 - py_ * 5.5)],
                 (1.0, 0.92, 0.35, 1.0))

    def draw(self):
        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
        glMatrixMode(GL_MODELVIEW)
        glLoadIdentity()

        d = self.camera_dir()
        sx = sy = 0.0
        if self.shake > 0.0:
            sx = (random.random() - 0.5) * self.shake * 0.10
            sy = (random.random() - 0.5) * self.shake * 0.10
        set_look_at(self.px, self.py, self.pz,
                    self.px + d[0] + sx, self.py + d[1] + sy, self.pz + d[2],
                    0.0, 1.0, 0.0)

        if not self.show_ceiling or self.py >= Maze.base(LEVELS - 1) + WALL_H - 0.05:
            self.draw_sky()
        self.draw_world()
        self.draw_sprites()
        glUseProgram(0)

        if self.show_hud:
            self.draw_hud()


def main():
    game = Game()
    clock = pygame.time.Clock()
    print("ready - good luck")
    while game.running:
        dt = clock.tick(120) / 1000.0
        dt = dt if dt < 0.05 else 0.05
        game.fps = clock.get_fps()
        game.handle_events()
        game.update(dt)
        game.draw()
        pygame.display.flip()
    pygame.quit()


if __name__ == "__main__":
    main()

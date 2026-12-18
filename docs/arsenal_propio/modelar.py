"""Mallas y render ortográfico originales, sin modelos ni texturas de entrada."""
import hashlib
import math

import numpy as np
from PIL import Image

TAU = 2 * math.pi
STEEL = {
    'Colonial': ((91, 108, 124), (139, 150, 153), (39, 49, 60), (190, 149, 78)),
    'Cylon': ((145, 149, 158), (180, 188, 199), (43, 43, 52), (199, 50, 45)),
    'Industrial': ((142, 119, 78), (190, 145, 61), (51, 55, 54), (225, 171, 66)),
    'Independiente': ((109, 121, 111), (150, 160, 139), (42, 52, 52), (121, 187, 158)),
}


def seed(label):
    return int.from_bytes(hashlib.blake2s(label.encode(), digest_size=4).digest(), 'little')


def sides(n, rx, ry, angle=0):
    return [(rx * math.cos(angle + TAU * i/n), ry * math.sin(angle + TAU * i/n)) for i in range(n)]


def plate(w, l, c=.22, taper=0):
    return [(-w+c, -l), (w-c, -l), (w, -l+c), (w, l-c-taper),
            (w-c-taper, l), (-w+c+taper, l), (-w, l-c-taper), (-w, -l+c)]


class Mesh:
    def __init__(self):
        self.faces = []

    def prism(self, ring, at, height, metal, bevel=.10, axis='z'):
        """Extrusión convexa con biseles en ambas tapas."""
        x, y, z = at
        edge = min(max(abs(u) for u, _ in ring), max(abs(v) for _, v in ring))
        b = min(edge * .38, bevel, height * .30)
        inset = 1 - b / max(edge, .001)

        def vertex(u, v, h):
            if axis == 'y':
                return x+u, y+h, z-v
            return x+u, y+v, z+h

        layers = [[vertex(u*f, v*f, h) for u, v in ring]
                  for h, f in [(0, inset), (b, 1), (height-b, 1), (height, inset)]]
        self.faces.append((layers[-1], metal))
        self.faces.append((layers[0][::-1], metal))
        for low, high in zip(layers, layers[1:]):
            for i, j in enumerate(range(1, len(ring)+1)):
                j %= len(ring)
                self.faces.append(([low[i], low[j], high[j], high[i]], metal))

    def box(self, at, w, length, height, metal, bevel=.10, taper=0):
        self.prism(plate(w, length, min(w, length)*.28, taper), at, height, metal, bevel)

    def cyl(self, at, r, height, metal, n=16, axis='z'):
        self.prism(sides(n, r, r, math.pi/n), at, height, metal, r*.16, axis)



def laser_chassis(spec):
    """Cabezal óptico largo, peine de respaldo y un diafragma de salida."""
    mesh = Mesh()
    armor, rim, recess, accent = STEEL[spec['faction']]
    name = spec['chassis']
    dual = 'Dual' in name
    large = name.startswith('R4')
    if name.startswith('G2'):
        accent = (100, 191, 130)
    else:
        accent = (204, 69, 65)
    width = 1.22 if large else (.86 if spec['heavy'] else .72)
    rear = .82 if large else .61
    front = 2.16 + large*.14
    r = .32 if large else .22

    mesh.cyl((0., -.49, 0.), width*.91, .25, recess, 14)
    mesh.box((0., -.47, .22), width, rear, .30, armor, .10, taper=.095)
    mesh.box((0., -.71, .50), width*.70, rear*.62, .25, armor, .08)
    for side in (-1, 1):
        mesh.box((side*width*.70, -.38, .40), width*.28, rear*.66, .44, rim, .10)
        mesh.box((side*width*.70, -.56, .88), width*.21, .26, .075, recess, .04)
        for i in range(3):
            mesh.box((side*width*.70, -.69+i*.13, .948), width*.12, .035, .022, rim, .014)
        if dual:
            mesh.cyl((side*r*.86, -.61, .63), r*.62, front+.10, armor, 10, 'y')
            mesh.cyl((side*r*.86, .84, .63), r*.72, .28, recess, 10, 'y')
    mesh.cyl((0., -.51, .68), r*.76, front+.35, rim, 14, 'y')
    mesh.cyl((0., front-.35, .68), r*1.18, .27, armor, 14, 'y')
    mesh.cyl((0., front-.078, .68), r*.76, .043, recess, 16, 'y')
    mesh.cyl((0., front-.034, .68), r*.30, .023, accent, 12, 'y')
    return mesh


def mining_chassis(spec):
    mesh = Mesh()
    armor, rim, recess, accent = STEEL[spec['faction']]
    cylon = spec['faction'] == 'Cylon'
    cap = (220, 117, 120) if cylon else (112, 180, 201)
    guard = (145, 60, 62) if cylon else (187, 145, 70)
    mesh.cyl((0, -.27, 0), 1.06, .21, recess, 16)
    mesh.box((0, -.63, .21), .40, .83, .31, recess)
    mesh.cyl((.15, -.79, .55), .24, 2.42, armor, 12, 'y')
    mesh.cyl((.15, 1.43, .55), .30, .24, rim, 12, 'y')
    mesh.cyl((.15, 1.67, .55), .225, .075, recess, 12, 'y')
    mesh.cyl((.15, 1.75, .55), .105, .012, cap, 10, 'y')
    for sign in (-1, 1):
        if cylon:
            ring = sides(10, .31, .84, .17)
            mesh.prism(ring, (sign*.84, -.30, .27), .52, armor, .22)
            mesh.box((sign*.83, -.53, .80), .12, .24, .06, guard, .08)
        else:
            mesh.box((sign*.94, -.33, .25), .19, .86, .42, rim, .10)
            mesh.box((sign*.66, .34, .26), .40, .20, .45, armor, .10)
            mesh.box((sign*.94, -.27, .68), .12, .37, .046, guard, .048)
        mesh.box((sign*.43, -.40, .29), .08, .48, .27, recess, .04)
    return mesh

def chassis(spec, display=False):
    if spec['kind'] == 'mining':
        return mining_chassis(spec)
    if spec['kind'] == 'beam' and not spec['fixed']:
        return laser_chassis(spec)
    mesh = Mesh()
    armor, rim, recess, accent = STEEL[spec['faction']]
    dark = (16, 22, 29)
    silver = (172, 177, 179)
    k = seed(spec['chassis'])
    colonial = spec['faction'] == 'Colonial'
    cylon = spec['faction'] == 'Cylon'
    industrial = spec['faction'] == 'Industrial'
    heavy = spec['heavy']
    missile = spec['kind'] == 'missile'
    tool = spec['kind'] in {'mining', 'tractor'}
    fixed = spec['fixed']
    nose_x, nose_y = spec['mouth']
    b = (1.22 if heavy else 1.02) * (.89 + (k % 9)*.027)
    rear = 1.43 + (k % 8)*.072 + heavy*.33
    z = 1.14 if heavy else .86
    shoulder = 1.04 + ((k >> 7) % 7) * .042
    width = (1.34 if missile else 1.42) * (.92 + ((k >> 4) % 9)*.025)
    shoulder_y = -.59 + ((k >> 8) % 5)*.15
    if fixed:
        nose_y, rear, width = 2.02, 2.24, width*.67

    if missile and fixed:
        radius = .62 + (k % 5)*.058
        length = 1.25 + (k % 7)*.12
        for sign in (-1, 1):
            mesh.box((sign*radius*.88, -.6, .22), .19, length, .37, recess)
            mesh.box((sign*radius*.81, -.68, .51), .16, length*.68, .24, rim)
            mesh.box((sign*radius*.81, -1.1, .74), .11, .31, .04, armor)
        mesh.cyl((0, -length, radius), radius, length*2.14, armor, 14 if cylon else 10, 'y')
        for fraction in (-.73, .22, .96):
            mesh.cyl((0, length*fraction, radius), radius*1.12, .17, rim, 14, 'y')
        mesh.cyl((0, length*1.12+.01, radius), radius*.76, .06, dark, 16, 'y')
        mesh.cyl((0, length*1.12+.07, radius), radius*.46, .045, recess, 14, 'y')
        mesh.cyl((0, length*1.12+.11, radius), radius*.33, .049,
                 accent if spec['warhead'] == 'shield' else silver,
                 14 if spec['warhead'] == 'shield' else 5, 'y')
        return mesh

    if missile:
        # Al abrir una celda, la tobera activa queda justo en el eje de giro.
        rear, b = 1.71 + (k % 5)*.11, width*.9
        mesh.cyl((0, -.25, 0), b, .40, recess, 16 if cylon else 10)
        mesh.cyl((0, -.25, .31), b*.82, .19, rim, 16 if cylon else 10)
        cells = 2 + ((k >> 6) % 3)
        for sign in (-1, 1):
            px = sign*width*.70
            for i in range(cells):
                py = .97 - i * 2.2/(cells-1)
                mesh.box((px, py, .40), width*.36, .32, z, armor, .18)
                mesh.cyl((px, py, z+.36), width*.23, .11, recess, 8)
                mesh.cyl((px, py, z+.44), width*.15, .10, rim, 8)
            mesh.box((sign*width*.95, -.22, .41), .21, rear*.83, .44, recess)
            handle = accent if display else rim
            mesh.box((sign*width*.95, -.49, .84), .12, .49, .12, handle)
        mesh.cyl((nose_x, nose_y, .47), width*.30, .43, rim, 12)
        mesh.cyl((nose_x, nose_y, .88), width*.22, .08, dark, 16)
        mesh.cyl((nose_x, nose_y, .90), width*.11, .035, recess, 12)
        mesh.box((0, -1.25, .46), width*.33, rear*.34, .34, armor)
        if display:
            # Identificador grabado en relieve, visible en tienda.
            shield = spec['warhead'] == 'shield'
            mesh.cyl((0, -1.25, .80), .21, .045, accent if shield else silver, 10 if shield else 4)
        return mesh

    if not fixed:
        mesh.cyl((0, -.27, 0), b, .33 if heavy else .26, recess, 20 if cylon else 12)
        mesh.cyl((0, -.27, .22), b*.89, .15, rim, 20 if cylon else 12)
        mesh.cyl((0, -.27, .33), b*.84, .15, recess, 20 if cylon else 12)

    if industrial:
        mesh.box((0, -rear+.45, .28), width*.88, .32, .36, armor)
        for sign in (-1, 1):
            for sy in (-rear+.27, .62):
                mesh.box((sign*width*.78, sy, .36), .25, .30, .47, recess)
            mesh.box((sign*width*.78, -.5, .78), .16, rear*.68, .21, armor)
            mesh.box((sign*width*.78, -.94, .99), .12, .21, .045, accent)
            mesh.box((sign*width*.60, -1.03, .57), .14, .55, .25, rim)
    elif cylon:
        ring = sides(16, width, rear*.90, math.pi/16)
        mesh.prism(ring, (0, -.38, .32), z*.62, recess, .25)
        splits = 2 + (k % 3)
        for i in range(splits):
            sy = -.10 - i * rear/(splits+.45)
            for sign in (-1, 1):
                flank = width*(.69 + .09*math.cos(i))
                panel = sides(8, width*(.28-.033*i), .49 - i*.025, math.pi/8)
                mesh.prism(panel, (sign*flank, sy, .53+i*.06), z*.68-i*.075,
                           rim if i % 2 == 0 else armor, .22)
        mesh.box((0, -rear*.81, .66), width*.46, .36, z*.38, armor)
        mesh.box((0, -rear*.94, .66+z*.38), .23, .062, .046, accent)
    else:
        mesh.box((0, -.54, .28), width*.8, rear*.80, z*.60, recess, .18)
        for sign in (-1, 1):
            mesh.box((sign*width*.64, shoulder_y, .39), width*.36, shoulder,
                     z*(.88 + (k % 4)*.06), armor, .20, taper=.12+(k % 4)*.031)
            mesh.box((sign*width*.67, -rear*.79, z*.45), .24, .43, .40, rim)
            mesh.box((sign*width*.29, -.33, .53), .10, .69, .47, silver)
            for i in range(2 + k % 3):
                mesh.box((sign*width*.69, -.25-i*.30, z*(.88+(k % 4)*.06)+.39),
                         width*.10, .047, .045, recess, .018)
            side_top = z*(.88 + (k % 4)*.06)+.39
            mesh.box((sign*width*.67, shoulder_y+.63, side_top), .24, .23, .065, rim, .047)
            for u in (.51, .82):
                mesh.cyl((sign*width*u, shoulder_y+.62, side_top+.054), .045, .023, recess, 8)
            mesh.cyl((sign*width*.67, -rear*.80, z*.45+.39), .095, .045, recess, 6)
            mesh.box((sign*width*.74, shoulder_y-.64, side_top), .16, .11, .058,
                     accent if display else rim, .025)
            mesh.box((sign*width*.39, -.87, .54), .085, .37, .23, recess, .04)

    # Una sola boca. Las piezas a los lados son guías, blindajes o brazos.
    muzzle_z = .83 + heavy*.28
    neck = nose_y
    muzzle = (.34 if heavy else .24) if not tool else (.35 if industrial else .31)
    barrel_start = min(-.88, neck-.18)
    mesh.cyl((nose_x, barrel_start, muzzle_z), muzzle*.82, max(.18, neck-barrel_start), rim, 12, 'y')
    mesh.cyl((nose_x, neck-.46, muzzle_z), muzzle*1.08, .30, recess, 12, 'y')
    mesh.cyl((nose_x, neck-.22, muzzle_z), muzzle, .22, armor, 12, 'y')
    mesh.cyl((nose_x, neck-.014, muzzle_z), muzzle*.66, .018, dark, 16, 'y')
    # El borde de la boca se proyecta en el píxel del origen físico.
    mesh.box((nose_x, neck-.16, muzzle_z+muzzle*.84), muzzle*.72, .11, .049,
             accent if cylon or tool else silver, .018)
    if spec['premium'] and display:
        for sign in (-1, 1):
            mesh.box((sign*.44, -1.02, z+.30), .13, .72, .24, rim, .047)
            mesh.box((sign*.44, -1.31, z+.54), .12, .17, .06, accent)
    return mesh


def ordnance(spec):
    mesh = Mesh()
    body, light, dark, amber = STEEL[spec['faction']]
    shield = spec['warhead'] == 'shield'
    marker = (80, 175, 214) if shield else (204, 113, 64)
    k = seed(spec['chassis'])
    radius = .37 + (k % 6) * .053
    count = 3 if spec['kind'] == 'magazine' else 1
    if count > 1:
        mesh.box((0, 0, 0), 1.56, 1.81, .28, dark, .14)
        for sign in (-1, 1):
            mesh.box((sign*1.39, 0, .30), .16, 1.75, .35, body)
            mesh.box((0, sign*1.49, .47), 1.54, .19, .23, light)
            mesh.box((sign*1.40, .48, .63), .12, .35, .06, marker)
    for i in range(count):
        x = (i-(count-1)/2) * .93
        r = min(radius, .39) if count > 1 else radius
        z = r + (count > 1)*.28
        for section in range(6):
            y = .70 + section*.14
            taper = (1-.115*section) if shield else (1-.155*section)
            mesh.cyl((x, y, z), r*taper, .145, marker if section <= 1 else light, 16, 'y')
        mesh.cyl((x, -1.43, z), r, 2.15, body, 16, 'y')
        mesh.cyl((x, -.64 if shield else .32, z), r*1.055, .17, marker, 16, 'y')
        mesh.cyl((x, -1.66, z), r*.73, .23, dark, 12, 'y')
        for sign in (-1, 1):
            mesh.box((x+sign*r*.93, -1.02 if shield else -.85, z*.68),
                     r*.44, .34 if shield else .49, .12, light)
            if shield:
                mesh.box((x+sign*r*.91, .38, z*.69), r*.36, .26, .12, marker)
    return mesh


def raster(mesh, size, mode, mouth=(0, 0), offset=(0, 0)):
    """Z-buffer ortográfico, luz de estudio y reflexión anisótropa del metal."""
    w, h = size
    direction = np.array((0., 0., 1.) if mode == 'mount' else (4.1, 6.7, 5.8))
    direction /= np.linalg.norm(direction)
    right = np.array((1., 0., 0.)) if mode == 'mount' else np.cross((0., 0., 1.), direction)
    right /= np.linalg.norm(right)
    up = np.cross(direction, right)
    if mode == 'mount' and mouth[1]:
        extent = max(-p[1] for face, _ in mesh.faces for p in face)
        advance = min(offset[1], h*.46)
        rear_scale = min(1, h*.43 * mouth[1] / (max(.1, extent) * advance))
        mesh.faces = [([(x, y*(rear_scale if y < 0 else 1), z) for x, y, z in face], metal)
                      for face, metal in mesh.faces]
    points = np.array([p for face, _ in mesh.faces for p in face])
    basis = np.array((right, -up, direction))
    projected = points @ basis.T
    if mode == 'mount':
        # Dimensiones lógicas. El centro se conserva también en @2x.
        left = max(.6, -projected[:,0].min())
        rightmost = max(.6, projected[:,0].max())
        geometric = [(.47*w)/left, (.47*w)/rightmost]
        target_x, target_y = w/2 + offset[0], h/2 - offset[1]
        if mouth[1] > 0:
            # Traslación solo del eje de tiro. El pivote sigue en (0, 0).
            scale_y = min(offset[1], h*.46) / mouth[1]
        else:
            scale_y = min(w, h)*.235
        scale_x = min(geometric)
        if mouth[0]:
            scale_x = min(scale_x, offset[0] / mouth[0])
        shift = np.array((w/2, h/2))
        scale = np.array((scale_x, min(scale_y, h*.46/max(.4, projected[:,1].max()))))
        if mouth[1] > 0:
            scale[1] = scale_y
        if offset[0] and not mouth[0]:
            shift[0] = target_x
    else:
        lo, hi = projected[:,:2].min(0), projected[:,:2].max(0)
        scale = np.repeat(min((w*.84)/(hi[0]-lo[0]), (h*.84)/(hi[1]-lo[1])), 2)
        shift = (w/2, h/2) - (lo+hi)*.5*scale

    pixels = np.zeros((h, w, 4), np.uint8)
    depths = np.full((h, w), -np.inf, dtype=np.float32)
    light = np.array((-.46, .31, .83))
    light /= np.linalg.norm(light)
    fill = np.array((.55, -.34, .74))
    highlight = light + direction
    highlight /= np.linalg.norm(highlight)
    for poly, metal in mesh.faces:
        a = np.asarray(poly, dtype=float)
        normal = np.cross(a[1]-a[0], a[2]-a[0])
        length = np.linalg.norm(normal)
        if length < 1e-8:
            continue
        normal /= length
        if normal.dot(direction) < 1e-5:
            continue
        p = a @ basis.T
        p[:,:2] = p[:,:2]*scale + shift
        x1 = max(0, int(p[:,0].min()))
        x2 = min(w, math.ceil(p[:,0].max())+1)
        y1 = max(0, int(p[:,1].min()))
        y2 = min(h, math.ceil(p[:,1].max())+1)
        if x2 <= x1 or y2 <= y1:
            continue
        yy, xx = np.ogrid[y1:y2, x1:x2]
        xx, yy = xx+.5, yy+.5
        inside = np.ones((y2-y1, x2-x1), dtype=bool)
        for left, right in zip(p, np.roll(p, -1, axis=0)):
            inside &= (right[0]-left[0])*(yy-left[1]) - (right[1]-left[1])*(xx-left[0]) <= 1e-5
        n = basis @ normal
        plane = p[0,2] - ((xx-p[0,0])*n[0]/scale[0] + (yy-p[0,1])*n[1]/scale[1])/n[2]
        cell = depths[y1:y2, x1:x2]
        visible = inside & (plane > cell)
        if not visible.any():
            continue
        cell[visible] = plane[visible]
        illumination = .46 + .58*max(0., normal.dot(light)) + .16*max(0., normal.dot(fill))
        specular = 37*max(0., normal.dot(highlight))**20
        occlusion = np.clip(.80 + .16*plane[visible], .64, 1.04)
        brushed = 1.4*np.sin(yy*1.28 + np.sin(xx*.37)) + .8*np.sin(xx*.43+yy*.41)
        vals = illumination*occlusion[:,None]*np.array(metal) + specular + brushed[visible,None]
        pixels[y1:y2, x1:x2][visible] = np.column_stack((np.clip(vals, 0, 255), np.full(len(vals), 255)))
    return Image.fromarray(pixels)

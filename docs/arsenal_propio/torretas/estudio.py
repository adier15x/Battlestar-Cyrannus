"""Taller de miniaturas. Blender 4.3, Cycles CPU. El eje local +Y apunta a la boca."""
import math
import random
import sys
from pathlib import Path

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parent
ARGS = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
scene = bpy.context.scene
pi = math.pi


def metal(name, color, metallic=.65, rough=.35, varnish=False):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nodes, link = mat.node_tree.nodes, mat.node_tree.links.new
    shader = nodes.get('Principled BSDF')
    rgb = tuple((int(color[i:i+2], 16) / 255.) ** 2.2 for i in (0, 2, 4))
    shader.inputs['Metallic'].default_value = metallic
    shader.inputs['Roughness'].default_value = rough
    coord = nodes.new('ShaderNodeTexCoord')
    noise = nodes.new('ShaderNodeTexNoise')
    noise.inputs['Scale'].default_value = 28
    noise.inputs['Detail'].default_value = 4
    link(coord.outputs['Object'], noise.inputs['Vector'])
    ramp = nodes.new('ShaderNodeValToRGB')
    for stop, k, position in zip(ramp.color_ramp.elements, (.29 if varnish else .54, 1.23), (.34, .62)):
        stop.color = (*[v*k for v in rgb], 1.)
        stop.position = position
    link(noise.outputs['Fac'], ramp.inputs[0])
    link(ramp.outputs[0], shader.inputs['Base Color'])
    bump = nodes.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value = .22 if varnish else .1
    bump.inputs['Distance'].default_value = .012
    link(noise.outputs['Fac'], bump.inputs['Height'])
    link(bump.outputs[0], shader.inputs['Normal'])
    if name == 'Diodo':
        shader.inputs['Emission Color'].default_value = (1, .005, .001, 1)
        shader.inputs['Emission Strength'].default_value = 3.
    return mat


def finish(col, edge, angle=0, smooth=False):
    ob = bpy.context.object
    ob.name = col.name
    ob.data.materials.append(col)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    ob.rotation_euler.x = angle
    if smooth:
        for f in ob.data.polygons:
            f.use_smooth = True
    if edge:
        bevel = ob.modifiers.new('Fresado', 'BEVEL')
        bevel.width, bevel.segments = edge, 4
        bevel.harden_normals = True
        ob.modifiers.new('Normales', 'WEIGHTED_NORMAL')
    return ob


def box(x, y, z, w, l, h, mat, edge=.035, slope=0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x, y, z))
    bpy.context.object.scale = (w, l, h)
    return finish(mat, edge, slope)


def pin(x, y, z, r, length, mat, axis='Z', edge=.018):
    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=r, depth=length, location=(x, y, z))
    ob = finish(mat, edge, smooth=True)
    if axis == 'X':
        ob.rotation_euler.y = pi/2
    if axis == 'Y':
        ob.rotation_euler.x = -pi/2 + angle
    return ob


def tube(start, end, radius, mat, x=0, dz=0):
    mid = (end+start)/2
    return pin(x, mid*math.cos(angle)-dz*math.sin(angle),
               height+mid*math.sin(angle)+dz*math.cos(angle), radius, end-start, mat, 'Y')


def turntable():
    for r, z, h, m in [(1.26, .1, .2, black), (1.18, .23, .09, chrome),
                        (1.12, .32, .14, dark), (1.16, .43, .11, steel)]:
        pin(0, -.25, z, r, h, m)
    for i in range(16):
        a = i*pi/8
        box(1.19*math.sin(a), 1.19*math.cos(a)-.25, .13, .24, .21, .18, steel, .025).rotation_euler.z = -a
    box(0, -.34, .57, 2.56, 1.98, .34, dark, .15)
    pin(0, 0, 1.13, .37, 2.67, black, 'X')


def falcon(rear):
    shift = -.46 if rear else 0
    width = .64 if rear else .45
    box(0, -.42+shift, 1.13, 2.55, 1.96, .89, steel, .22)
    box(0, -.41+shift, 1.54, 1.28, 1.83, .39, ivory, .12)
    box(0, .56+shift, height, 2*width, .94, .76, dark, .17, angle)
    for s in [-1, 1]:
        box(s*1.04, -.4+shift, 1.08, .89, 2.1, .93, ivory, .19)
        pin(s*1.47, .03, 1.12, .37, .14, steel, 'X')
    tube(.1, 4.18, .195, chrome)
    tube(.64+shift, 1.67+shift, .31, steel)
    tube(3.62, 4.22, .28, steel)
    tube(4.21, 4.24, .197, black)



def bolts(x, ys, z, radius=.045):
    for y in ys:
        pin(x, y, z, radius, .022, black, edge=.004)
        pin(x, y, z+.012, radius*.68, .017, chrome, edge=.004)


def bearing(s, x, y, z, r, paint):
    for i, (m, factor) in enumerate(((black, 1.), (steel, .86), (paint, .69), (dark, .44), (chrome, .23))):
        pin(s*(x+.045*i), y, z, r*factor, .08, m, 'X', .012)
    for a in range(6):
        pin(s*(x+.09), y+r*.78*math.sin(a*pi/3), z+r*.78*math.cos(a*pi/3), .029, .04, chrome, 'X', .006)


def muzzle(r, length, m):
    # Labio con rebaje concéntrico y ánima ennegrecida.
    tube(3.45, length, r, m)
    tube(length-.15, length+.03, r*1.06, chrome)
    tube(length+.025, length+.048, r*.84, black)
    tube(length+.043, length+.059, r*.63, steel)
    tube(length+.058, length+.066, r*.55, black)


def rails(s, x, z, accent):
    box(s*x, -.65, z, .43, 2.15, .21, black, .08)
    pin(s*x, -.65, z+.14, .127, 2.0, chrome, 'Y', .02).rotation_euler.x = pi/2
    for y in (-1.53, -.04, .24):
        box(s*x, y, z+.1, .44, .2, .4, accent, .055)
        bolts(s*x, [y], z+.302)


def colonial(premium):
    box(0, -.79, 1.08, 2.72, 2.4, .83, dark, .24)
    box(0, -.78, 1.52, 1.28, 2.44, .35, steel, .11)
    box(0, -.86, 1.67, 1.14, 1.99, .16, ivory, .07)
    for i in range(5):
        box(0, -1.64+i*.127, 1.746, .77, .077, .05, black, .018)
    box(0, -.51, 1.75, .8, .78, .048, steel, .022)
    box(0, -.52, 1.78, .68, .65, .04, ivory, .017)
    for s in (-1, 1):
        x = 1.075*s
        box(x, -.66, 1.15, .85, 2.42, .92, steel, .19)
        for y, length in [(-1.27, 1.14), (-.02, 1.26)]:
            box(x, y, 1.26, .91, length, .92, ivory, .14)
            box(x, y, 1.697, .66, length-.27, .09, ivory, .04)
            bolts(x+s*.24, [y-length*.29, y+length*.29], 1.745)
        box(x, -.99, 1.746, .65, .21, .016, red, .005)
        box(s*1.538, -.99, 1.27, .025, .21, .63, red, .01)
        for j in range(3):
            box(s*1.532, -1.59+j*.137, 1.26, .03, .074, .46, dark, .013, -.15)
        bearing(s, 1.525, .04, 1.16, .405, ivory)
        if premium:
            rails(s, .86, 1.82, red)
    pin(0, .3, height, .53, 1.26, steel, 'X')
    box(0, .64, height+.1, 1.07, .83, .94, dark, .2, angle)
    tube(.24, 4.2, .202, chrome)
    tube(.77, 1.71, .39, ivory)
    for y, m in ((1.08, steel), (1.5, red), (1.74, dark), (1.92, steel), (3.08, dark), (3.37, steel)):
        tube(y, y+.1, .405 if y<1.7 else .295, m)
    tube(2, 2.7, .229, steel)
    muzzle(.282, 4.27, dark)
    for s in (-1, 1):
        for y in (3.62, 3.82):
            tube(y, y+.10, .063, black, s*.263)


def shell(x, sections, mat):
    # Estaciones longitudinales (y, z, semiancho, semialto, deriva lateral).
    verts, faces = [], []
    n = 32
    for y, z, w, h, drift in sections:
        for j in range(n):
            a = 2*pi*j/n
            verts.append((x + drift + w*math.cos(a), y, z + h*math.sin(a)))
    for i in range(0, len(verts)-n, n):
        for j in range(n):
            a, b = i+j, i+(j+1)%n
            faces.append((a, a+n, b+n, b))
    faces.extend([tuple(range(n)), tuple(reversed(range(len(verts)-n, len(verts))))])
    mesh = bpy.data.meshes.new('Coraza')
    mesh.from_pydata(verts, [], faces)
    ob = bpy.data.objects.new('Coraza', mesh)
    scene.collection.objects.link(ob)
    ob.data.materials.append(mat)
    for p in mesh.polygons:
        p.use_smooth = True
    ob.modifiers.new('Tensión', 'SUBSURF').levels = 2


def cylon(premium):
    shell(0, [(-2.35, 1.09, .11, .14, 0), (-1.43, 1.35, 1.21, .69, 0),
              (0, 1.33, 1.04, .84, 0), (1.25, 1.38, .39, .41, 0)], dark)
    for s in (-1, 1):
        bearing(s, 1.32, -.44, 1.12, .55, chrome)
        for i, mat in enumerate((steel, black, chrome)):
            z = .88 + i*.255
            shell(0, [(-2.26+.14*i, z-.06, .055, .04, s*.47),
                      (-1.6, z+.29, .43, .36, s*1.12),
                      (-.58, z+.37, .66, .51, s*1.23),
                      (.58, z+.07, .47, .31, s*1.04),
                      (1.25, z-.04, .24, .25, s*.6),
                      (1.76, z-.02, .036, .046, s*.4)], mat)
        if premium:
            rails(s, .76, 1.98, steel)
        for y in (-1.38, -1.14, -.9, -.66):
            box(s*.4, y, 1.92+(y+1)*.2, .45, .1, .13, steel, .04, .13)
    shell(0, [(-1.95, 1.46, .15, .1, 0), (-1.48, 1.81, .63, .27, 0),
              (-.31, 1.93, .66, .34, 0), (.96, 1.69, .22, .14, 0)], chrome)
    box(0, -.42, 2.194, 1.04, .28, .09, black, .04, -.12)
    box(0, -.42, 2.246, .85, .095, .045, led, .02, -.12)
    tube(.15, 4.22, .245, dark)
    for i in range(6):
        tube(.82+i*.19, .906+i*.19, .48-i*.031, steel)
    for s in (-1, 1):
        shell(0, [(.8, 1.43, .14, .29, s*.36), (1.7, 1.54, .185, .32, s*.34),
                  (2.75, 1.66, .09, .22, s*.25), (3.34, 1.76, .035, .08, s*.26)], chrome)
    tube(2.81, 3.33, .26, chrome)
    tube(3.15, 3.22, .27, led)
    tube(3.28, 3.81, .34, black)
    muzzle(.386, 4.17, steel)
    for i in range(3):
        tube(3.53+i*.14, 3.59+i*.14, .395, chrome)


def industrial():
    box(0, -.51, 1, 2.92, 2.53, .81, steel, .12)
    box(0, -.7, 1.5, 1.08, 2.37, .62, dark, .13)
    for j in range(6):
        box(0, -1.61+.218*j, 1.8, .92, .114, .105, steel, .04)
    for s in (-1, 1):
        x = s*1.43
        rails(s, .826, 1.48, steel)
        box(x, -.53, 1.09, .54, 2.84, 1.14, dark, .12)
        box(x, -.42, 1.21, .55, 2.72, 1.13, yellow, .12)
        box(x, -.4, 1.78, .39, 2.27, .075, yellow, .031)
        for j in range(3):
            box(x, -.99+.33*j, 1.827, .41, .17, .032, black, .01).rotation_euler.z = .43*s
        bolts(x, [-1.41, .5, .64], 1.82, .066)
        bearing(s, 1.74, .28, 1.13, .462, yellow)
        for i in range(13):
            box(s*1.71, -1.32+.078*i, 1.14, .028, .042, .54, steel, .008)
        for i in range(24):
            box(x+s*.19, random.uniform(-1.56, .62), 1.813, random.uniform(.023, .085),
                random.uniform(.02, .11), .025, steel, .009)
        for i in range(2):
            tube(.26, 1.55, .154, dark, s*.51, -.24+i*.38)
            tube(1.46, 2.35, .096, chrome, s*.51, -.24+i*.38)
    tube(0, 4.3, .31, steel)
    tube(.22, 1.37, .52, yellow)
    tube(1.34, 2.18, .43, black)
    for i in range(6):
        tube(1.35+.137*i, 1.429+.137*i, .456, steel)
    box(0, 2.23, height+.35, 1.32, .33, .9, yellow, .105, angle)
    tube(2.41, 2.89, .375, chrome)
    tube(2.9, 3.48, .367, dark)
    muzzle(.462, 4.31, steel)
    for i in range(3):
        tube(3.52+i*.197, 3.65+i*.197, .469, yellow if i==1 else black)


def studio():
    bpy.ops.object.camera_add(location=(-10, -8, 8.8))
    scene.camera = cam = bpy.context.object
    aim = Vector((0, .84, 1.03))
    cam.rotation_euler = (aim-cam.location).to_track_quat('-Z', 'Y').to_euler()
    cam.data.type = 'ORTHO'
    cam.data.ortho_scale = 6.95
    for pos, power, size, color in [((-4, 4, 8), 1150, 4, (1, .92, .79)),
                                    ((4, -1, 5), 950, 3, (.73, .83, 1)),
                                    ((-4, -5, 3), 380, 4, (.84, .88, 1))]:
        bpy.ops.object.light_add(type='AREA', location=pos)
        light = bpy.context.object
        light.rotation_euler = (aim-light.location).to_track_quat('-Z', 'Y').to_euler()
        light.data.energy, light.data.size, light.data.color = power, size, color
    scene.world.use_nodes = True
    scene.world.node_tree.nodes['Background'].inputs[0].default_value = (.25, .29, .36, 1)
    scene.render.engine = 'CYCLES'
    scene.cycles.samples = 24
    scene.cycles.use_denoising = False
    scene.cycles.max_bounces = 4
    scene.render.film_transparent = True
    scene.render.resolution_percentage = 100
    scene.render.resolution_x = scene.render.resolution_y = 540
    scene.render.image_settings.color_mode = 'RGBA'
    scene.view_settings.view_transform = 'AgX'
    scene.view_settings.look = 'AgX - Medium High Contrast'


def paleta():
    global black, dark, steel, chrome, ivory, red, yellow, led
    black = metal('Interior', '18191d', .24)
    dark = metal('Acero pavonado', '343842')
    steel = metal('Titanio', '727578', .8)
    chrome = metal('Cromo', 'c6cbd1', .91, .24)
    ivory = metal('Cerámica', 'd6ccba', .36, .45, True)
    red = metal('Pintura', 'aa2420', .3, .39, True)
    yellow = metal('Protección', 'ffac18', .22, .44, True)
    led = metal('Diodo', 'ff1203')


if __name__ == '__main__':
    paleta()
    angle, height = .155, 1.16
    for model in ARGS or ['A', 'B']:
        bpy.ops.object.select_all(action='SELECT')
        bpy.ops.object.delete()
        height = 1.16
        random.seed(42)
        studio()
        turntable()
        if model in ('A', 'B'):
            falcon(model == 'A')
        else:
            scene.cycles.samples = 48
            scene.camera.data.ortho_scale = 6.65
            if model.startswith('falcon'):
                colonial(model.endswith('-p'))
            elif model.startswith('jugulator'):
                height = 1.27
                cylon(model.endswith('-p'))
            elif model == 'honey':
                industrial()
            else:
                raise ValueError(model)
        scene.render.filepath = str(ROOT / (model + '.png'))
        bpy.ops.render.render(write_still=True)

"""Blender 4.3. Cámara ortográfica cenital para los modelos del catálogo."""
import math
import random
import sys
from pathlib import Path
import bpy
from mathutils import Vector

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import estudio as m
from segunda import modelos as dos
from tercera import modelos as tres
from cuarta import modelos as c
from quinta import modelos as cinco
from sexta import modelos as seis
from septima import modelos as s


BALISTICAS = {
    'claw': dos.claw, 'biter': dos.biter, 'tempest': dos.tempest, 'crippler': dos.crippler,
    'hurricane': tres.hurricane, 'eagle': tres.eagle, 'slicer': tres.slicer, 'blitzer': tres.blitzer,
    'mole': tres.mole, 'saber': c.saber, 'talon': c.talon, 'cyclone': c.cyclone,
    'mauler': c.mauler, 'shredder': c.shredder, 'eradicator': c.eradicator, 'gutter': c.gutter,
}
MISILES = {
    'thunderbolt': c.thunderbolt, 'punisher': c.punisher, 'mangonel': c.mangonel,
    'heavy-colonial': cinco.pesado, 'trebuchet': cinco.trebuchet, 'support': cinco.soporte_cylon,
    'heavy-cylon': cinco.pesado_cylon, 'eviscerator': cinco.eviscerator,
    'deluge': seis.deluge, 'pegasus': seis.pegasus, 'saturation': seis.saturation, 'basestar': seis.basestar,
}
LASERES = {key: name for key, (group, name) in s.jobs.items()
           if name.endswith(' Turret') and group in ('laseres','mineria')}


def remos():
    """Emisor tractor. Tambor cerámico, brazos de estiba y bobina de cobre."""
    m.box(0,-1.15,1.21,2.62,1.94,1.35,m.dark,.25)
    m.box(0,-1.41,1.87,1.84,1.26,.56,m.ivory,.15)
    for i in range(4):
        m.box(0,-1.73+.21*i,2.16,1.021,.102,.049,m.dark,.022)
    m.pin(0,-.59,1.78,.39,2.63,m.steel,'X')
    m.pin(0,-.59,1.78,.453,1.136,s.copper,'X')
    for side in (-1,1):
        m.box(1.28*side,.62,1.12,.59,3.86,.92,m.steel,.21)
        m.box(1.34*side,.62,1.58,.396,3.25,.33,m.yellow,.105)
        for y in (-.83,1.978):
            m.pin(1.34*side,y,1.64,.347,.32,m.dark)
            m.pin(1.34*side,y,1.826,.22,.092,m.chrome)
    for r,h,mat in [(1.334,1.09,m.dark),(1.255,1.39,m.chrome),(1.118,1.45,m.black),
                    (.91,1.523,s.teal),(.818,1.56,m.dark),(.605,1.611,m.steel)]:
        m.pin(0,1.229,h,r,.203,mat)
    for i in range(8):
        a=i*m.pi/4
        m.box(1.059*math.sin(a),1.229+1.059*math.cos(a),1.68,.527,.285,.24,
              m.ivory,.065).rotation_euler.z=-a
    m.tube(1.7,2.799,.306,m.dark)
    m.tube(2.582,2.82,.228,c.cyan)


def construir(nombre):
    m.angle, m.height = .155, 1.16
    if nombre in LASERES:
        s.cannon(LASERES[nombre])
        return
    m.turntable()
    if nombre == 'falcon':
        m.colonial(False)
        # Bandas anchas y manguito más grueso para la lectura a distancia.
        for x in (-1.075, 1.075):
            m.box(x, -.99, 1.77, .79, .445, .045, m.red, .019)
            # Cantoneras, ranuras y cierres sobredimensionados para la vista superior.
            m.box(x, -.045, 1.716, .74, 1.00, .225, m.ivory, .11)
            m.box(x, -1.53, 1.733, .69, .57, .177, m.steel, .064)
            for y in (-1.64,-1.42):
                m.box(x, y, 1.815, .464, .109, .049, m.black, .013)
        m.box(0, -.475, 1.779, 1.03, 1.131, .099, m.dark, .048)
        m.box(0, -.475, 1.872, .843, .968, .256, m.ivory, .12)
        m.tube(1.345,1.68,.421,m.red)
        m.tube(2.01,3.04,.26,m.chrome)
    elif nombre == 'jugulator':
        m.height = 1.27
        m.cylon(False)
        m.box(0, -.42, 2.287, 1.16, .39, .084, m.black, .04, -.12)
        m.box(0, -.42, 2.347, .95, .202, .06, m.led, .025, -.12)
    elif nombre == 'honey':
        m.industrial()
    elif nombre == 'remos':
        remos()
    elif nombre == 'augur':
        m.height = 1.39
        dos.augur()
    elif nombre in BALISTICAS:
        m.height = 1.28 if nombre in ('claw','tempest','biter','crippler') else 1.35
        BALISTICAS[nombre](False)
    else:
        m.height = 1.35
        MISILES[nombre]('hull')


def render(nombre):
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete()
    random.seed(42)
    m.studio()
    construir(nombre)
    scene = m.scene
    cam = scene.camera
    cam.location = (0, .8, 14)
    cam.rotation_euler = (0, 0, 0)
    cam.data.ortho_scale = 12 if nombre in MISILES and nombre not in ("thunderbolt","punisher") else 9.5
    cam.data.shift_x = cam.data.shift_y = 0
    # Reflejo lineal en los tubos y contraluz en el faldón.
    for light in scene.objects:
        if light.type == 'LIGHT':
            light.data.energy *= .62 if light.location.x < 0 else .32
    for xyz, power, w, h in [((-5,2,4),590,1.0,6), ((1,-5,3),150,4,.5)]:
        bpy.ops.object.light_add(type='AREA', location=xyz)
        light = bpy.context.object
        light.rotation_euler = (Vector((0,0,1.15))-light.location).to_track_quat('-Z','Y').to_euler()
        light.data.shape = 'RECTANGLE'
        light.data.energy, light.data.size, light.data.size_y = power,w,h
    scene.render.resolution_x = scene.render.resolution_y = 384
    scene.cycles.samples = 18
    scene.cycles.max_bounces = 3
    scene.view_settings.exposure = -.91
    scene.render.filepath = str(HERE/'plantas'/(nombre+'.png'))
    bpy.ops.render.render(write_still=True)


catalogo = ['falcon','jugulator','honey','augur','remos', *BALISTICAS, *MISILES, *LASERES]
assert len(set(catalogo)) == len(catalogo) == 42, catalogo
for key in m.ARGS or catalogo:
    render(key)

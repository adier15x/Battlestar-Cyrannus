"""Carabina del Archivo. Escena original para Blender 4.3, eje óptico +Y."""
from pathlib import Path
import sys
import bpy
from mathutils import Vector

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import estudio as m
from estudio import pin, tube, box
from segunda.modelos import black, dark, chrome, graphite, nickel, brass, ivory
from cuarta.modelos import luminous, encuadrar


def panel(profile, width, mat, x=0., bevel=.045):
    """Extrusión del perfil lateral YZ. Los huecos se dejan entre las piezas."""
    if sum(a*d-b*c for (a,b),(c,d) in zip(profile,profile[1:]+profile[:1])) < 0:
        profile = profile[::-1]
    n = len(profile)
    points = [(u,y,z) for u in (x-width/2, x+width/2) for y,z in profile]
    faces = [tuple(reversed(range(n))), tuple(range(n,2*n))]
    for i in range(n):
        j = (i+1)%n
        faces.append((i,j,n+j,n+i))
    mesh = bpy.data.meshes.new('Carabina')
    mesh.from_pydata(points, [], faces)
    mesh.update()
    obj = bpy.data.objects.new(mat.name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(mat)
    mod = obj.modifiers.new('Bisel', 'BEVEL')
    mod.width, mod.segments, mod.harden_normals = bevel, 4, True
    obj.modifiers.new('Normales', 'WEIGHTED_NORMAL')


def model():
    violet = luminous('8232ff', (.34,.06,1.), 1.7)
    core = luminous('c997ff', (.73,.47,1.), 3.6)
    gold = m.metal('Oro viejo', 'dc9941', .73, .26)
    case = m.metal('Cerámica del Archivo','f3e9d9',.38,.32,True)
    m.angle, m.height = 0., 0.
    # Culata abierta, talonera y dos travesaños.
    panel([(-3.49,.32),(-3.1,.29),(-3.27,-1.03),(-3.56,-1.16),(-3.62,-.98)],.57,black)
    panel([(-3.36,.27),(-1.45,.37),(-1.52,-.14),(-3.43,-.26)],.45,graphite)
    panel([(-3.36,-1.01),(-3.24,-.69),(-1.36,-.21),(-1.43,-.48)],.35,brass)
    panel([(-3.36,.32),(-2.96,.42),(-1.9,.38),(-2.13,.09),(-3.38,.035)],.58,case)
    panel([(-3.38,.13),(-3.02,.07),(-3.19,-.83),(-3.49,-1.02)],.6,gold)
    # Asa posterior, alojamiento de la célula y arco inferior.
    panel([(-1.39,-.38),(-.7,-.38),(-1.15,-1.7),(-1.77,-1.62)],.53,black,.0,.08)
    panel([(-1.16,-1.58),(-1.11,-1.81),(-1.88,-1.76),(-1.76,-1.51)],.62,brass)
    panel([(-1.1,-1.13),(-.11,-1.12),(.17,-.44),(-.04,-.42),(-.24,-.97),(-1.1,-.96)],.24,nickel)
    panel([(-.74,-.41),(-.44,-.44),(-.63,-.81),(-.77,-.79),(-.61,-.61)],.14,gold,.0,.02)
    panel([(.12,-.31),(.69,-.33),(.97,-1.37),(.35,-1.46)],.54,graphite)
    panel([(.28,-1.34),(.96,-1.24),(1.06,-1.46),(.33,-1.58)],.59,nickel)
    panel([(-2.1,.37),(-1.96,-.25),(-1.6,-.54),(.93,-.62),(1.43,.02),(1.16,.42)],.73,dark)
    # Carcasa marfil con la placa de archivo y la guía superior dorada.
    panel([(-2.27,.04),(-1.91,.56),(.53,.56),(.81,.31),(.48,-.13),(-1.92,-.18)],.86,case)
    panel([(-1.96,-.09),(-1.59,-.54),(-.02,-.59),(.41,-.07)],.83,gold)
    box(0,-.37,.57,.42,2.67,.12,brass)
    for side in (-1,1):
        panel([(-1.6,-.1),(-1.9,.32),(-1.55,.32),(-1.29,-.1)],.036,gold,.437*side,.012)
        panel([(-1.34,.27),(.11,.27),(.28,.105),(-1.23,.105)],.038,black,.438*side,.014)
        for i in range(4):
            box(.462*side,-1.08+.241*i,.186,.034,.157,.074,violet,.009)
        for y,z in [(-1.85,.13),(-.12,-.29),(.35,.37),(-3.26,-.077)]:
            pin(.436*side if y>-3 else .31*side,y,z,.063,.034,graphite,'X')
        for i in range(4):
            box(.27*side,-1.213-.064*i,-.87-.176*i,.045,.34,.065,graphite,.012,.15)
        box(.28*side,.569,-.937,.032,.103,.549,violet,.008,.239)
    # Óptica sobre dos patas y visor violeta.
    for y in (-.96,-.38):
        box(0,y,.743,.41,.19,.32,graphite)
    for a,b,r,mat in [(-1.27,-.12,.2,graphite),(-1.24,-1.07,.24,gold),(-.54,-.14,.25,case),
                      (-.22,-.067,.267,brass),(-.065,-.039,.208,black),(-.04,-.033,.158,violet)]:
        tube(a,b,r,mat,dz=.964)
    # Emisor segmentado suspendido entre dos guardas escalonadas.
    tube(.36,3.19,.289,graphite)
    for i in range(6):
        y = 1.13+.294*i
        tube(y,y+.123,.335,violet)
        tube(y+.121,y+.269,.367,nickel)
    for a,b,r,mat in [(2.84,3.28,.408,black),(2.86,3.04,.438,gold),(3.16,3.28,.474,chrome),
                      (3.28,3.31,.383,black),(3.31,3.33,.277,violet),(3.33,3.34,.156,core)]:
        tube(a,b,r,mat)
    panel([(.21,.53),(.71,-.28),(1.38,-.13),(1.64,.51),(1.3,.62)],.934,gold)
    panel([(.51,-.1),(.65,-.67),(1.68,-.53),(2.32,-.18),(2.1,.02)],.893,case)
    for side in (-1,1):
        box(.283*side,2.0,.478,.154,1.86,.143,brass,.03)
        for i in range(3):
            box(.451*side,.98+.211*i,-.29,.037,.084,.282,dark,.014,-.38)
        pin(.469*side,.94,.21,.212,.054,black,'X')
        pin(.501*side,.94,.21,.153,.042,violet,'X')
        pin(.526*side,.94,.21,.084,.031,chrome,'X')


if __name__ == '__main__':
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete()
    m.studio()
    model()
    cam = m.scene.camera
    cam.location = (-11,4.7,4.2)
    cam.rotation_euler = (Vector((0,0,0))-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.rotation_euler.rotate_axis('Z', .821)
    encuadrar()
    # Dejar libres el nombre de la celda y la indicación de cantidad.
    cam.data.ortho_scale *= .88/.818
    cam.data.shift_x *= .818/.88
    cam.data.shift_y = cam.data.shift_y*.818/.88 + .047
    m.scene.cycles.samples = 64
    m.scene.render.resolution_x = m.scene.render.resolution_y = 720
    m.scene.render.filepath = str(HERE/'carabina.png')
    bpy.ops.render.render(write_still=True)

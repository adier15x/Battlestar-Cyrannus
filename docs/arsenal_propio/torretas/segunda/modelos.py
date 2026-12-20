"""Cinco chasis nuevos. Ejecutar con Blender 4.3 desde la raíz del complemento."""
import math
from pathlib import Path
import sys

import bpy

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import estudio as m
from estudio import bearing, bolts, box, pin, rails, shell, tube

m.paleta()
black, dark, steel, chrome = m.black, m.dark, m.steel, m.chrome
ivory, red, yellow, led = m.ivory, m.red, m.yellow, m.led
graphite = m.metal('Grafito satinado', '445169', .83, .25)
nickel = m.metal('Níquel cepillado', '929ba7', .86, .29)
brass = m.metal('Latón', 'bd813f', .8, .31)
oxide = m.metal('Imprimación', '7b1e1c', .36, .44, True)


def plate(side, outline, z, thickness, material, bevel=.05):
    """Placa de espesor constante, con perfil en planta y cantos redondeados."""
    xy = [(side*x, y) for x, y in outline]
    if sum(a*d-b*c for (a,b),(c,d) in zip(xy, xy[1:]+xy[:1])) < 0:
        xy.reverse()
    n = len(xy)
    verts = [(x,y,h) for h in (z,z+thickness) for x,y in xy]
    faces = [tuple(reversed(range(n))), tuple(range(n, 2*n))]
    for i in range(n):
        j = (i+1)%n
        faces.append((i,j,n+j,n+i))
    mesh = bpy.data.meshes.new('Perfil')
    mesh.from_pydata(verts, [], faces)
    ob = bpy.data.objects.new('Placa', mesh)
    bpy.context.scene.collection.objects.link(ob)
    ob.data.materials.append(material)
    mod = ob.modifiers.new('Fresado', 'BEVEL')
    mod.width, mod.segments, mod.harden_normals = bevel, 4, True
    ob.modifiers.new('Normales', 'WEIGHTED_NORMAL')


def collar(y, width, r, material):
    tube(y, y+width, r, material)


def bore(y, r):
    collar(y, .11, r, nickel)
    collar(y+.10, .036, .81*r, black)
    collar(y+.13, .026, .63*r, chrome)
    collar(y+.15, .025, .55*r, black)


def claw(p):
    # Horquilla adelantada y freno de boca corto, con dos salidas laterales.
    box(0,-.56,1.11,2.36,2.1,1.04,dark,.22)
    box(0,-.44,1.55,.96,2.16,.39,steel,.16)
    for s in (-1,1):
        jaw = [(.52,-1.48),(1.25,-1.32),(1.55,-.4),(1.42,.49),(.82,1.34),(.59,.44)]
        plate(s,jaw,.76,.92,ivory,.118)
        plate(s,[(.6,-.62),(1.48,-.54),(1.49,-.26),(.61,-.34)],1.68,.024,red,.009)
        bearing(s,1.46,.02,1.14,.35,red)
        for y in (-1.12,-.98,-.84):
            box(.96*s,y,1.682,.54,.075,.042,dark,.016).rotation_euler.z = s*.19
        bolts(s*.88,[.4,.69],1.68)
        if p:
            rails(s,.835,1.77,oxide)
    box(0,-1.54,1.17,1.28,.58,.81,steel,.16)
    for i in range(4):
        box(0,-1.854,1.02+.106*i,.89,.086,.055,black,.012)
    box(0,-.81,1.77,.63,.92,.13,ivory,.05)
    box(0,-.81,1.84,.134,.87,.016,red,.006)
    tube(.0,3.63,.236,chrome)
    for y,w,r,col in [(.32,.84,.452,steel),(.58,.21,.47,red),(1.15,.68,.346,dark),
                       (1.85,.15,.33,steel),(2.48,.13,.286,red),(2.7,.93,.345,steel)]:
        collar(y,w,r,col)
    for y in (1.29,1.48,1.67):
        collar(y,.078,.375,nickel)
    for s in (-1,1):
        for y in (2.96,3.27):
            tube(y,y+.176,.113,black,s*.298,.051)
    bore(3.6,.37)


def tempest(p):
    # Dos cajas de alimentación alrededor de una recámara ancha y dos recuperadores.
    box(0,-.63,1.16,3.02,2.58,1.16,steel,.25)
    box(0,-.93,1.68,1.31,2.13,.43,dark,.15)
    box(0,-1.05,1.86,1.16,1.64,.26,ivory,.075)
    for y in (-1.64,-1.48,-1.32,-1.16,-1):
        box(0,y,2.003,.85,.085,.047,black,.018)
    for s in (-1,1):
        x = s*1.31
        box(x,-.75,1.23,1.06,2.4,1.22,oxide,.19)
        for y,l in [(-1.53,.74),(-.32,1.04),(.27,.21)]:
            box(x,y,1.37,1.11,l,1.22,ivory,.097)
        box(x,-.993,1.84,1.03,.288,.268,red,.046)
        box(s*1.84,-.993,1.39,.065,.278,.99,red,.018)
        for y in (-1.67,-1.48,-1.29):
            box(s*1.861,y,1.39,.06,.112,.641,black,.029,.21)
        for y in (-.71,-.55,-.39,-.23):
            box(x,y,1.988,.713,.09,.045,steel,.016)
        bearing(s,1.84,-.05,1.21,.424,steel)
        bolts(x,[-1.68,-1.39,.24],1.995,.064)
        tube(.17,1.64,.224,steel,s*.624,.01)
        tube(1.57,2.34,.147,chrome,s*.624,.01)
        tube(1.41,1.61,.246,red,s*.624,.01)
        if p:
            rails(s,1.06,2.064,red)
        box(x,-1.953,1.27,.76,.075,.87,dark,.036)
        for z in (.98,1.17,1.36,1.55):
            box(x,-2.006,z,.63,.12,.104,nickel,.032,.26)
    box(0,-1.961,1.265,1.18,.15,.63,black,.072)
    for s in (-1,1):
        pin(s*.318,-2.017,1.277,.223,.138,steel,'Y')
        pin(s*.318,-2.096,1.277,.157,.047,black,'Y')
        pin(s*.318,-2.129,1.277,.117,.027,brass,'Y')
    tube(0,3.89,.334,chrome)
    collar(.18,1,.55,ivory)
    for i in range(5):
        collar(1.15+.18*i,.123,.48,dark)
    box(0,2.16,m.height+.34,1.59,.36,.85,steel,.117,m.angle)
    collar(2.38,.52,.381,red)
    collar(2.56,.23,.389,ivory)
    collar(3.12,.81,.467,dark)
    for y in (3.22,3.54):
        collar(y,.123,.494,nickel)
    bore(3.86,.49)


def crescent(s, sections, mat):
    shell(0,[(y,z,w,h,s*dx) for y,z,w,h,dx in sections],mat)


def biter(p):
    # Dos mandíbulas plateadas y un cierre lenticular sobre el tubo.
    shell(0,[(-1.98,1.22,.24,.13,0),(-1.22,1.1,1.39,.73,0),
             (.1,1.14,1.34,.81,0),(1.42,1.33,.39,.37,0)],graphite)
    for s in (-1,1):
        bearing(s,1.31,-.36,1.12,.4,graphite)
        jaw = [(-1.73,1.26,.048,.072,.46),(-1.42,1.61,.43,.24,.94),
               (-.52,1.65,.561,.484,1.08),(.51,1.49,.46,.43,1.20),
               (1.34,1.56,.3,.32,1.02),(2.08,1.69,.027,.04,.52)]
        crescent(s,[(y,z-.36,w*.88,h*.84,x) for y,z,w,h,x in jaw],steel)
        crescent(s,jaw,chrome)
        crescent(s,[(-1.4,1.37,.03,.061,.5),(-1.05,1.89,.13,.136,.58),
                    (-.14,1.85,.12,.13,.63),(.78,1.61,.03,.018,.76)],led)
        if p:
            rails(s,.94,2.01,graphite)
    shell(0,[(-1.75,1.41,.13,.13,0),(-.91,1.83,.67,.38,0),
             (.0,1.87,.54,.31,0),(.94,1.57,.16,.16,0)],nickel)
    shell(0,[(-1.39,1.91,.038,.02,0),(-.78,2.17,.205,.13,0),
             (-.05,2.123,.143,.09,0),(.54,1.84,.02,.03,0)],led)
    tube(.33,3.55,.306,graphite)
    for i in range(7):
        collar(1.22+i*.191,.095,.412-i*.012,chrome)
    collar(2.58,.126,.325,led)
    collar(2.71,.82,.402,steel)
    for s in (-1,1):
        tube(2.82,3.39,.095,black,s*.36,.034)
    bore(3.49,.419)


def crippler(p):
    # Una espina mecanizada sobresale de dos aletas en flecha.
    shell(0,[(-2.39,1.2,.155,.121,0),(-1.13,1.24,1.33,.897,0),
             (.12,1.22,1.07,.736,0),(1.68,1.55,.321,.29,0)],graphite)
    for s in (-1,1):
        bearing(s,1.29,-.4,1.12,.476,steel)
        for i,col in enumerate((nickel,black,chrome)):
            crescent(s,[(-2.21+.27*i,1.02+.25*i,.052,.052,1.66-.14*i),
                        (-1.28,1.06+i*.24,.416,.386,1.413-.15*i),
                        (-.22,1.15+i*.24,.415,.416,1.16-.15*i),
                        (.78,1.26+i*.21,.328,.255,.675-.09*i),
                        (1.8,1.44+i*.18,.049,.031,.325)],col)
        crescent(s,[(-2.07,1.24,.042,.066,.72),(-1.33,1.714,.122,.167,.652),
                    (-.48,1.85,.088,.092,.502),(.82,1.72,.018,.023,.32)],led)
        if p:
            rails(s,.77,1.93,graphite)
    shell(0,[(-2.54,1.3,.075,.07,0),(-1.51,1.72,.445,.45,0),(-.31,1.87,.45,.451,0),
             (.97,1.65,.276,.241,0),(2,1.713,.06,.037,0)],chrome)
    for j in range(4):
        y = -.967+j*.245
        box(0,y,2.151+.06*math.sin(j*.91),.674,.098,.075,black,.037)
    tube(.3,4.86,.204,chrome)
    collar(.67,1.11,.362,black)
    for i in range(7):
        collar(1.61+.158*i,.087,.348-.009*i,nickel)
    for s in (-1,1):
        tube(2.43,4.11,.071,graphite,s*.208)
    for y in (2.61,3.6,4.01,4.16,4.6):
        collar(y,.085,.304,steel)
    collar(4.24,.37,.281,graphite)
    collar(4.29,.064,.294,led)
    bore(4.81,.29)


def safety(side):
    # La franja se pinta sobre la propia superficie, incluso en la transición curva.
    mat = yellow.copy()
    nodes, link = mat.node_tree.nodes, mat.node_tree.links.new
    dot = nodes.new('ShaderNodeVectorMath')
    dot.operation = 'DOT_PRODUCT'
    dot.inputs[1].default_value = (side*.43, 1., 0.)
    link(nodes.get('Texture Coordinate').outputs['Object'], dot.inputs[0])
    band = nodes.new('ShaderNodeMapRange')
    band.inputs[1].default_value, band.inputs[2].default_value = -.38, .82
    link(dot.outputs['Value'], band.inputs[0])
    ramp = nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.interpolation = 'CONSTANT'
    ramp.color_ramp.elements[0].color = (1,1,1,1)
    for pos in (.13,.43,.73):
        ramp.color_ramp.elements.new(pos).color = (.024,.026,.036,1)
        ramp.color_ramp.elements.new(pos+.14).color = (1,1,1,1)
    link(band.outputs[0], ramp.inputs[0])
    mix = nodes.new('ShaderNodeMixRGB')
    mix.blend_type = 'MULTIPLY'
    mix.inputs[0].default_value = 1
    color = nodes.get('Principled BSDF').inputs['Base Color']
    link(color.links[0].from_socket, mix.inputs[1])
    link(ramp.outputs[0], mix.inputs[2])
    link(mix.outputs[0], color)
    return mat


def augur():
    # Cuna Cylon abierta, tambor estriado y resguardos de la corredera.
    box(0,-.69,1.08,2.71,2.49,.88,graphite,.21)
    tube(-1.96,3.94,.42,dark)
    for j in range(8):
        collar(-1.91+j*.23,.145,.611,brass if j%3==0 else steel)
    for s in (-1,1):
        bearing(s,1.645,-.39,1.12,.45,yellow)
        guard = [(-2.09,1.23,.102,.124,.74),(-1.48,1.38,.427,.562,1.21),
                 (-.41,1.46,.452,.593,1.32),(.74,1.43,.302,.39,1.15),
                 (1.44,1.39,.092,.147,.765)]
        crescent(s,guard,safety(s))
        crescent(s,[(y,z-.47,w,h*.63,x) for y,z,w,h,x in guard],steel)
        box(s*1.18,-1.51,1.67,.535,.61,.171,steel,.075,.41)
        for i in range(3):
            box(s*1.18,-1.684+.148*i,1.688+.068*i,.405,.078,.08,dark,.021,.41)
        tube(-1.91,1.29,.15,steel,s*.743,.338)
        tube(1.26,2.36,.093,chrome,s*.743,.338)
        for y in (-1.64,-.07,.97):
            tube(y,y+.164,.207,yellow,s*.743,.338)
    collar(-2.02,.167,.496,nickel)
    collar(-2.08,.08,.35,black)
    collar(-2.12,.055,.217,brass)
    collar(.03,1.36,.523,nickel)
    collar(.31,.522,.538,yellow)
    for i in range(8):
        collar(1.22+.145*i,.078,.547,brass if i%2 else steel)
    box(0,2.31,1.773,1.779,.33,.724,yellow,.125,m.angle)
    collar(2.564,.459,.457,chrome)
    collar(3.02,.919,.55,graphite)
    for i in range(10):
        a = i*math.pi/5
        tube(3.12,3.77,.096,yellow,.513*math.sin(a),.513*math.cos(a))
    bore(3.884,.592)


if __name__ == '__main__':
    designs = {'claw': (claw,6.08), 'tempest': (tempest,6.81), 'biter': (biter,5.97),
               'crippler': (crippler,7.34), 'augur': (augur,6.79)}
    all_models = [name+suffix for name in designs for suffix in ('','-p') if not (name=='augur' and suffix)]
    for key in m.ARGS or all_models:
        if key not in all_models:
            raise ValueError(key)
        bpy.ops.object.select_all(action='SELECT')
        bpy.ops.object.delete()
        m.studio()
        build, scale = designs[key.removesuffix('-p')]
        m.angle = .155
        m.height = 1.39 if build == augur else 1.28
        m.scene.camera.data.ortho_scale = scale
        m.scene.cycles.samples = 64
        m.turntable()
        if build == augur:
            build()
        else:
            build(key.endswith('-p'))
        m.scene.render.filepath = str(HERE / (key+'.png'))
        bpy.ops.render.render(write_still=True)

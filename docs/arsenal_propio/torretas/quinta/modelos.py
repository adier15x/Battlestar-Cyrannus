"""Serie 05. Lanzamisiles de escolta y asedio. Blender 4.3, avance local +Y."""
from pathlib import Path
import math
import sys

import bpy
from mathutils import Vector

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import estudio as m
from estudio import bearing, box, pin, shell, tube
from segunda.modelos import black, dark, steel, chrome, ivory, red, graphite, nickel, crescent
from tercera.modelos import jacket
from cuarta.modelos import amber, cyan, ruby, missile_skin, vane, pod, encuadrar


def frente(x, y, z, giro):
    cam = m.scene.camera
    cam.location = (x,y,z)
    cam.rotation_euler = (Vector((0,0,1.8))-cam.location).to_track_quat('-Z','Y').to_euler()
    # Alinear la dirección de salida con la diagonal de la cuadrícula de tienda.
    cam.rotation_euler.rotate_axis('Z', giro)


def morro(v, x, z, y, r, largo, metal, punta):
    """Ojiva sobre un collar negro, con una banda ancha o dos estrechas."""
    tube(y-r*.96,y+.035,r,black,x,z)
    for a,b in ([(-.78,-.23)] if v=='shield' else [(-.84,-.54),(-.4,-.1)]):
        tube(y+a*r,y+b*r,r*1.022,cyan if v=='shield' else amber,x,z)
    missile_skin(x,z,[(y+largo*t,r*f) for t,f in
                      [(0,1),(.23,.957),(.5,.77),(.86,.255)]],metal)
    missile_skin(x,z,[(y+.857*largo,.26*r),(y+largo,.016)],punta)


def soporte(z, ancho):
    box(0,-.21,z*.5+.18,2.17,1.54,z-.39,graphite,.24)
    pin(0,0,z,.474,ancho,steel,'X')


def pesado(v):
    # Contenedores octogonales sobre un brazo común. La vista frontal descubre las ojivas.
    m.angle, m.height = .46, 1.934
    frente(-10,6.5,8.7,.239)
    soporte(1.73,3.62)
    jacket(.02,2.28,.712,1.11,graphite,.09,bevel=.153)
    jacket(.373,1.683,.682,.6,ivory,.791,bevel=.096)
    for j,r,mat in [(0,.292,steel),(.11,.23,black),(.14,.164,cyan if v=='shield' else amber)]:
        tube(1.185+j,1.32+j,r,mat,0,.785)
    for s in (-1,1):
        x=s*1.342
        for a,b,r,mat in [(-1.58,-1.31,1.03,steel),(-1.31,1.635,1.084,ivory),
                          (-.94,-.70,1.108,red),(-.61,-.54,1.108,red),
                          (1.62,1.825,1.14,red),(1.818,2.016,1.128,graphite),
                          (2.009,2.103,1.048,nickel)]:
            missile_skin(x,0,[(a,r),(b,r)],mat,8)
        tube(2.091,2.135,.872,black,x)
        tube(2.128,2.19,.769,steel,x)
        tube(2.188,2.209,.687,graphite,x)
        morro(v,x,0,2.723,.59,1.799,ivory,steel)
        jacket(.38,2.322,.725,.145,steel,1.025,x,.052)
        for i in range(6):
            jacket(.323+i*.177,.105,.588,.056,dark,1.099,x,.018)
        jacket(-.077,1.496,.14,.837,graphite,.0,s*2.364,.055)
        bearing(s,2.413,0,1.934,.47,red)
        for dx in (-.37,.37):
            tube(-1.58,1.73,.096,steel,x+dx,-.975)


def trebuchet(v):
    # Misil largo de asedio y dos brazos elevadores. Cola en cruz con aletas de gran cuerda.
    m.angle, m.height = .397, 2.069
    soporte(1.391,2.847)
    jacket(.245,4.52,2.152,.584,dark,-.49,bevel=.142)
    jacket(.377,4.755,1.81,.232,nickel,-.805,bevel=.07)
    for s in (-1,1):
        x=s*1.095
        jacket(.441,3.983,.596,.925,ivory,-.296,x,.135)
        jacket(1.883,.338,.616,.958,red,-.295,x,.077)
        jacket(2.204,.151,.623,.962,graphite,-.295,x,.043)
        tube(-1.75,2.475,.136,steel,x,.175)
        tube(-.705,.795,.178,red,x,.175)
        tube(.833,2.356,.152,chrome,x,.175)
        bearing(s,1.37,-.093,1.47,.479,steel)
        for j in range(4):
            jacket(.67+.21*j,.123,.095,.515,graphite,-.249,1.372*s,.038)
    z=.448
    tube(-2.307,3.033,.726,ivory,0,z)
    for y,w,r,mat in [(-2.584,.347,.716,steel),(-2.651,.081,.609,black),
                      (-2.689,.065,.445,nickel),(-2.718,.065,.354,dark),
                      (-2.289,.526,.765,graphite),(-1.758,.173,.748,red),
                      (-.412,.338,.762,steel),(.004,.081,.759,red),
                      (1.73,.265,.761,steel),(2.042,.126,.754,nickel)]:
        tube(y,y+w,r,mat,0,z)
    for a in (0,math.pi/2,-math.pi/2):
        vane(0,z,[(-2.237,.696),(-2.62,1.612),(-2.041,1.57),(-.59,.69)],red,a)
        vane(0,z,[(-2.226,.671),(-2.038,.971),(-1.833,.969),(-1.361,.682)],steel,a+.091)
    for a in (-.91,.91):
        vane(0,z,[(.526,.695),(.224,1.069),(.627,1.06),(1.51,.709)],graphite,a)
    morro(v,0,z,2.913,.726,2.124,ivory,red)


def soporte_cylon(v):
    # Ala de escolta baja con tres dardos, el central más adelantado.
    m.angle, m.height = .235, 1.56
    shell(0,[(-2.18,1.1,.14,.11,0),(-1.14,1.05,1.919,.605,0),
             (.3,1.28,1.865,.604,0),(1.852,1.725,.1,.142,0)],nickel)
    for s in (-1,1):
        pod(s,[(-2.12,1.517,.05,.091,2.701),(-1.478,1.44,.51,.321,2.046),
               (-.744,1.472,.664,.475,1.793),(.531,1.642,.765,.434,1.328),
               (1.586,1.82,.114,.14,.887)],chrome,.31)
        crescent(s,[(-2.001,1.58,.052,.062,2.58),(-1.284,1.729,.217,.156,2.118),
                    (-.258,1.864,.253,.149,1.71),(1.046,1.956,.035,.032,1.28)],black)
        crescent(s,[(-1.903,1.643,.024,.024,2.554),(-1.227,1.833,.115,.103,2.096),
                    (-.513,1.965,.134,.107,1.863),(.699,2.05,.023,.026,1.406)],ruby)
        bearing(s,1.514,-.19,1.117,.301,graphite)
    for i in (-1,0,1):
        x, z = i*.84, .456 if i else .822
        end = 1.381 if i else 2.117
        tube(-1.534,end,.302,graphite,x,z)
        tube(-1.348,end-.286,.329,nickel,x,z)
        for j,mat in enumerate((black,chrome,graphite,ruby,black)):
            tube(-1.354-.118*j,-1.211-.118*j,.376-.032*j,mat,x,z)
        tube(-.809,-.439,.375,chrome,x,z)
        tube(-.251,-.119,.34,dark,x,z)
        for a in (-.62,.62):
            vane(x,z,[(-1.411,.309),(-1.574,.636),(-1.295,.631),(-.636,.308)],steel,a)
        morro(v,x,z,end,.325,1.183,chrome,graphite)


def pesado_cylon(v):
    # Dos lanzadores superpuestos en una quilla vertical, con cuernos de protección.
    m.angle, m.height = .42, 2.22
    frente(-10,6.3,11.4,.336)
    soporte(1.589,2.755)
    for z in (-.646,.646):
        tube(-1.481,1.742,.682,graphite,0,z)
        missile_skin(0,z,[(-1.737,.387),(-1.325,.728),(-.661,.822),
                          (.248,.798),(1.496,.749)],nickel)
        for y,l,r,mat in [(.943,.318,.794,black),(1.099,.071,.801,ruby),
                          (1.267,.374,.786,chrome),(1.636,.094,.717,black),
                          (1.705,.061,.631,steel)]:
            tube(y,y+l,r,mat,0,z)
        morro(v,0,z,2.248,.496,1.625,graphite,chrome)
    for s in (-1,1):
        pod(s,[(-2.127,2.909,.026,.034,1.607),(-1.52,2.47,.493,.737,1.251),
               (-.523,2.126,.604,1.054,1.012),(.663,2.04,.466,.924,1.013),
               (2.251,2.071,.036,.048,1.716)],chrome,.261)
        bearing(s,1.476,-.181,1.883,.456,graphite)
        crescent(s,[(-1.758,2.754,.044,.046,1.561),(-.418,2.547,.191,.287,1.501),
                    (.433,2.462,.171,.311,1.393),(1.808,2.202,.038,.041,1.584)],graphite)
        crescent(s,[(-1.422,2.802,.013,.025,1.609),(-.357,2.616,.098,.13,1.629),
                    (.632,2.443,.11,.126,1.529),(1.668,2.237,.017,.021,1.581)],ruby)
        for j in range(3):
            y = -1.16+.381*j
            crescent(s,[(y-.427,3.576,.02,.028,.465),(y,3.401,.114,.113,.497),
                        (y+.336,3.071,.138,.168,.795),(y+.617,2.851,.031,.036,.983)],chrome)


def eviscerator(v):
    # Un proyectil de asedio acanalado, con aletas en hoz y costillas de sujeción.
    m.angle, m.height = .21, 1.962
    shell(0,[(-2.29,1.086,.186,.182,0),(-1.114,1.024,1.754,.777,0),
             (.235,1.23,1.563,.65,0),(2.73,1.681,.076,.129,0)],graphite)
    z=.274
    tube(-2.474,2.107,.7,black,0,z)
    for y,l,r,mat in [(-2.599,.191,.621,nickel),(-2.657,.08,.543,dark),
                      (-2.681,.04,.419,ruby),(-2.7,.033,.265,black),
                      (-2.424,.348,.764,steel),(-1.96,2.648,.712,graphite),
                      (.732,.56,.726,nickel),(1.313,.288,.72,chrome)]:
        tube(y,y+l,r,mat,0,z)
    morro(v,0,z,2.172,.701,2.764,chrome,black)
    for s in (-1,1):
        # Dos hojas muy barridas salen del anillo de cola.
        pod(s,[(-3.369,2.496,.019,.021,2.642),(-2.744,2.287,.285,.28,1.989),
               (-1.526,2.098,.556,.561,1.133),(-.532,2.177,.567,.573,.977),
               (.96,2.68,.126,.088,.699)],chrome,.225)
        crescent(s,[(-3.217,2.565,.033,.038,2.483),(-2.528,2.514,.193,.11,1.909),
                    (-1.397,2.643,.25,.179,1.137),(-.482,2.737,.081,.038,.881)],black)
        crescent(s,[(-3.067,2.566,.018,.027,2.364),(-2.524,2.582,.095,.101,1.953),
                    (-1.474,2.771,.147,.122,1.179),(-.719,2.769,.023,.024,.953)],ruby)
        for j in range(3):
            y, x = .34+j*.51, 1.749-.147*j
            pod(s,[(y-1.456,1.635,.031,.028,x+.202),(y-.666,1.644,.309,.35,x),
                   (y,1.791,.35,.483,x-.347),(y+.505,2.146,.204,.263,.795),
                   (y+.697,2.429,.067,.04,.578)],nickel if j==1 else chrome,.158)
        vane(0,z,[(-2.054,.661),(-2.643,1.402),(-1.861,1.284),(.611,.688)],graphite,.428*s)
        vane(0,z,[(.733,.667),(.265,1.027),(.652,1.041),(1.52,.684)],chrome,1.179*s)
    for i in range(4):
        tube(-1.673+i*.481,-1.523+i*.481,.765,steel,0,z)


if __name__ == '__main__':
    modelos = {'heavy-colonial':pesado, 'trebuchet':trebuchet, 'support':soporte_cylon,
               'heavy-cylon':pesado_cylon, 'eviscerator':eviscerator}
    jobs = {name+'-'+v:(build,v) for name,build in modelos.items() for v in ('shield','hull')}
    for key in m.ARGS or jobs:
        build, v = jobs[key]
        bpy.ops.object.select_all(action='SELECT')
        bpy.ops.object.delete()
        m.studio()
        m.scene.cycles.samples = 64
        m.turntable()
        build(v)
        encuadrar()
        if build == trebuchet:
            # Reservar la franja del rótulo en la cuadrícula de 180 píxeles.
            cam = m.scene.camera.data
            cam.ortho_scale *= .88/.817
            cam.shift_x *= .817/.88
            cam.shift_y = cam.shift_y*.817/.88 + .045
        m.scene.render.filepath = str(HERE / (key+'.png'))
        bpy.ops.render.render(write_still=True)

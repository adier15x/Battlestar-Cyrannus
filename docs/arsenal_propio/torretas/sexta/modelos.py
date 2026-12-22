"""Baterías XL. Ejecutar con Blender 4.3. El eje local +Y apunta al objetivo."""
import math
from pathlib import Path
import sys

import bpy

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import estudio as m
from estudio import bearing, box, pin, shell, tube
from segunda.modelos import black, dark, steel, chrome, ivory, red, graphite, nickel, crescent
from tercera.modelos import jacket
from cuarta.modelos import amber, cyan, ruby, missile_skin, vane, pod, encuadrar
from quinta.modelos import frente, morro, soporte


def deluge(v):
    # Tres tubos de sección hexagonal. El superior queda algo adelantado.
    m.angle, m.height = .538, 2.029
    frente(-8.63,9.34,8.137,.245)
    soporte(1.593,3.467)
    jacket(-.083,2.323,2.68,1.076,graphite,.279,bevel=.236)
    jacket(.304,2.072,2.58,.38,steel,-.641,bevel=.084)
    for i in (0,1,-1):
        x,z = .984*i, 1.146 if not i else -.361
        y = 2.162 if not i else 1.805
        for a,b,r,mat in [(-1.618,-1.252,.967,graphite),(-1.252,y-.616,.992,ivory),
                          (-1.095,-.723,1.013,red),(-.621,-.536,1.013,red),
                          (y-.62,y-.427,1.005,steel),(y-.422,y-.168,1.018,red),
                          (y-.166,y,.982,graphite)]:
            missile_skin(x,z,[(a,r),(b,r)],mat,6)
        tube(y-.028,y+.055,.789,nickel,x,z)
        tube(y+.046,y+.11,.699,black,x,z)
        tube(y+.099,y+.279,.582,steel,x,z)
        morro(v,x,z,y+.764,.521,1.62,ivory,red)
        if not i:
            for side in (-1,1):
                jacket(.18,2.81,.077,.473,nickel,z,x+side*.867,.026)
                for j in range(5):
                    jacket(-.282+j*.23,.13,.087,.34,black,z,side*.914,.026)
            tube(-1.671,1.452,.108,steel,0,z+.973)
        else:
            bearing(i,1.849,.19,1.735,.442,red)
            jacket(.89,.794,.123,.567,ivory,z,i*1.871,.047)
            for j in range(3):
                jacket(.661+j*.217,.102,.059,.403,graphite,z,i*1.938,.022)


def pegasus(v):
    # Dos lanzas de precisión sobre carriles separados por un puente de puntería.
    m.angle, m.height = .326, 1.935
    frente(-10,4.69,9.454,.433)
    soporte(1.283,4.156)
    jacket(-.416,2.632,3.955,.707,graphite,-.408,bevel=.175)
    jacket(-.493,2.579,.86,1.951,ivory,.429,bevel=.197)
    jacket(-.316,1.932,.971,.521,red,1.286,bevel=.106)
    jacket(-.224,1.211,.793,.393,graphite,1.598,bevel=.094)
    jacket(-.859,.085,.575,.187,cyan if v=='shield' else amber,1.596,bevel=.032)
    for j in range(4):
        jacket(-1.18+.178*j,.095,.584,.071,nickel,1.548,bevel=.027)
    for s in (-1,1):
        x,z = s*1.438,.474
        jacket(.377,4.79,1.589,.702,dark,-.374,x,.155)
        jacket(.91,3.827,1.423,.42,ivory,-.345,x,.084)
        jacket(-.249,2.416,1.761,.956,ivory,-.049,x,.178)
        jacket(.54,.315,1.799,.974,red,-.041,x,.08)
        for dx in (-.651,.651):
            tube(-1.698,2.936,.14,steel,x+dx,-.019)
            tube(2.115,2.636,.157,red,x+dx,-.019)
        bearing(s,2.29,-.137,1.59,.524,steel)
        for j in range(4):
            jacket(-1.294+j*.164,.085,.082,.479,black,-.084,2.314*s,.021)
        tube(-2.051,3.067,.553,ivory,x,z)
        for y,w,r,mat in [(-2.459,.46,.578,nickel),(-2.534,.153,.5,black),
                          (-2.574,.074,.378,steel),(-2.603,.05,.28,graphite),
                          (-2.023,.398,.573,red),(-.507,.224,.594,graphite),
                          (.713,.102,.577,red),(1.992,.357,.576,nickel),
                          (2.371,.121,.571,steel)]:
            tube(y,y+w,r,mat,x,z)
        morro(v,x,z,3.065,.554,2.259,nickel,red)
        # Deflectores en los hombros y timones laterales de gran envergadura.
        for j in range(3):
            jacket(1.273+j*.381,.242,.433,.841,ivory,-.034,2.143*s,.057)
        vane(x,z,[(-1.564,.523),(-2.477,1.925),(-1.752,1.916),(.669,.522)],ivory,s*1.498)
        vane(x,z,[(-2.477,1.925),(-2.555,2.135),(-1.987,2.134),(-1.752,1.916)],red,s*1.498)
        vane(x,z,[(-1.986,.511),(-2.469,1.341),(-1.925,1.328),(-.656,.528)],red)
        vane(x,z,[(1.092,.515),(.887,.918),(1.216,.912),(1.901,.525)],graphite)


def saturation(v):
    # Corona de cuatro dardos distribuidos en rombo alrededor de una óptica roja.
    m.angle, m.height = .576, 2.339
    frente(-8.95,10.705,9.52,.303)
    soporte(1.632,2.587)
    tube(-1.812,1.227,1.148,graphite)
    tube(1.094,2.387,.411,black)
    tube(2.376,2.529,.334,chrome)
    tube(2.516,2.621,.234,ruby)
    for x,z in ((0,1.105),(0,-1.105),(-1.145,0),(1.145,0)):
        missile_skin(x,z,[(-1.889,.209),(-1.436,.539),(-.866,.734),
                          (.323,.772),(1.629,.672)],nickel)
        for y,w,r,mat in [(.334,.483,.779,graphite),(.762,.103,.766,ruby),
                          (.887,.424,.759,chrome),(1.31,.325,.729,steel),
                          (1.611,.116,.704,dark),(1.715,.12,.662,chrome),
                          (1.823,.117,.598,black)]:
            tube(y,y+w,r,mat,x,z)
        morro(v,x,z,2.389,.476,1.727,graphite,chrome)
    for s in (-1,1):
        # Caperuza y surco lateral que rodean la montura de elevación.
        pod(s,[(-2.429,2.084,.029,.024,1.636),(-1.675,1.924,.671,.564,1.257),
               (-.589,1.785,.822,.94,1.304),(.434,1.777,.811,.753,1.422),
               (1.732,2.396,.135,.143,1.843),(2.276,2.938,.018,.022,1.992)],chrome,.253)
        crescent(s,[(-1.991,2.238,.061,.041,1.614),(-1.089,2.241,.291,.224,1.739),
                    (.051,2.144,.25,.189,1.941),(1.586,2.43,.034,.028,1.976)],graphite)
        crescent(s,[(-1.843,2.322,.028,.027,1.643),(-1.007,2.336,.197,.159,1.831),
                    (.08,2.236,.174,.133,2.046),(1.299,2.439,.025,.026,2.024)],ruby)
        bearing(s,1.989,-.357,1.617,.473,graphite)
        for j in range(3):
            y = -2.119+j*.399
            crescent(s,[(y-.632,2.671,.022,.019,1.059),(y,2.874,.208,.199,.863),
                        (y+.514,2.876,.283,.214,.732),(y+.916,2.845,.072,.071,.384)],chrome)


def basestar(v):
    # Dos torpedos largos en cunas de media luna. Una cresta central enlaza los costados.
    m.angle, m.height = .231, 1.676
    shell(0,[(-2.372,1.341,.073,.112,0),(-1.151,1.122,1.81,.763,0),
             (.293,1.291,1.78,.764,0),(2.23,1.484,.097,.149,0)],graphite)
    shell(0,[(-2.94,2.611,.015,.028,0),(-1.721,2.474,.324,.613,0),
             (-.627,2.291,.52,.937,0),(.588,2.274,.383,.747,0),
             (2.799,2.593,.016,.025,0)],chrome)
    shell(0,[(-2.751,2.643,.016,.021,0),(-1.398,3.113,.143,.152,0),
             (-.426,3.267,.137,.123,0),(1.66,2.791,.052,.038,0)],ruby)
    for s in (-1,1):
        x,z = s*1.185,.526
        tube(-2.411,2.609,.565,graphite,x,z)
        for y,w,r,mat in [(-2.673,.283,.642,steel),(-2.722,.116,.578,black),
                          (-2.785,.097,.421,ruby),(-2.807,.063,.304,graphite),
                          (-2.436,.226,.66,nickel),(-2.214,.139,.658,black),
                          (-2.075,1.859,.632,chrome),(-.177,.178,.635,black),
                          (.027,1.236,.621,nickel),(1.386,.494,.581,chrome),
                          (1.94,.216,.588,graphite)]:
            tube(y,y+w,r,mat,x,z)
        for j in range(4):
            tube(-1.897+j*.198,-1.787+j*.198,.659,steel,x,z)
        morro(v,x,z,2.663,.568,2.412,chrome,graphite)
        vane(x,z,[(-1.833,.576),(-2.559,1.202),(-1.889,1.176),(-.105,.582)],graphite,s*.467)
        vane(x,z,[(.699,.57),(.393,1.091),(.878,1.039),(1.872,.538)],steel,s*1.041)
        # Dos arcos exteriores y una branquia roja dejan al aire los morros.
        pod(s,[(-2.663,2.042,.024,.023,2.957),(-1.682,1.831,.573,.441,2.377),
               (-.466,1.674,.826,.644,1.981),(.892,1.691,.571,.599,1.962),
               (2.215,2.13,.288,.259,2.255),(3.104,2.691,.019,.017,2.652)],chrome,.257)
        crescent(s,[(-2.343,2.167,.049,.053,2.799),(-1.094,2.278,.31,.233,2.341),
                    (.355,2.207,.273,.189,2.133),(2.416,2.353,.026,.031,2.409)],black)
        crescent(s,[(-2.119,2.268,.037,.033,2.67),(-1.107,2.444,.174,.132,2.278),
                    (.274,2.334,.161,.132,2.167),(1.868,2.371,.029,.033,2.225)],ruby)
        bearing(s,1.731,-.112,1.129,.373,nickel)


if __name__ == '__main__':
    modelos = {'deluge':deluge, 'pegasus':pegasus, 'saturation':saturation, 'basestar':basestar}
    jobs = {name+'-'+v:(build,v) for name,build in modelos.items() for v in ('shield','hull')}
    for key in m.ARGS or jobs:
        build, variant = jobs[key]
        bpy.ops.object.select_all(action='SELECT')
        bpy.ops.object.delete()
        m.studio()
        m.scene.cycles.samples = 64
        m.turntable()
        build(variant)
        encuadrar()
        # Dejar el 14 % superior libre para que el rótulo de tienda no toque la ojiva.
        cam = m.scene.camera.data
        cam.ortho_scale *= .88/.813
        cam.shift_x *= .813/.88
        cam.shift_y = cam.shift_y*.813/.88 + .047
        m.scene.render.filepath = str(HERE / (key+'.png'))
        bpy.ops.render.render(write_still=True)

"""Cuarta serie de Cyrannus. Ejecutar desde Blender 4.3 con -P."""
import math
from pathlib import Path
import sys

import bpy

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import estudio as m
from estudio import bearing, bolts, box, pin, rails, shell, tube
from segunda.modelos import (black, dark, steel, chrome, ivory, red, yellow, graphite,
                             nickel, brass, oxide, plate, bore, collar, crescent, safety)
from tercera.modelos import jacket


def luminous(color, rgb, power):
    mat = m.metal('Cristal',color,.55,.196)
    shader = mat.node_tree.nodes.get('Principled BSDF')
    shader.inputs['Emission Color'].default_value = (*rgb,1)
    shader.inputs['Emission Strength'].default_value = power
    return mat


ruby = luminous('ae0813',(1,.001,.001),.39)
cyan = luminous('057baf',(.012,.59,1),.8)
amber = luminous('c44c10',(1,.165,.002),.7)


def vent(x, y, z, n, w, mat=steel):
    box(x,y,z,w+.1,.143*n,.081,black,.036)
    for i in range(n):
        box(x,y+(i-(n-1)/2)*.142,z+.051,w,.075,.06,mat,.02,.28)


def lock(y, z, x, r, mat):
    for i, (size,metal) in enumerate(((1,dark),(.824,chrome),(.66,black),(.42,mat))):
        pin(x,y-.035*i,z,r*size,.081,metal,'Y')


def saber(p):
    # Recámara corta y alimentación asimétrica a babor.
    box(0,-.422,1.034,2.491,2.32,.916,steel,.227)
    box(0,-.688,1.487,1.217,2.157,.706,graphite,.15)
    box(0,-.421,1.791,1.022,1.504,.268,ivory,.092)
    vent(0,-.74,1.927,4,.637)
    for s in (-1,1):
        x = .945*s
        box(x,-.259,1.212,.722,1.972,1.129,ivory,.14)
        box(x,.141,1.221,.744,.412,1.16,red,.061)
        box(x,.425,1.221,.737,.094,1.152,red,.031)
        bearing(s,1.285,.16,1.142,.352,nickel)
        bolts(x,[-.908,-.4],1.789)
        if p:
            rails(s,.885,1.876,oxide)
    box(-1.077,-1.113,1.184,1.06,1.067,1.179,dark,.145)
    box(-1.091,-1.183,1.237,1.086,.835,1.081,ivory,.101)
    box(-1.092,-1.225,1.229,1.103,.197,1.11,red,.08)
    lock(-1.761,1.46,0,.331,brass)
    for i in range(4):
        box(-1.629,-1.452+i*.164,1.207,.058,.083,.573,black,.024,.16)
    tube(.0,3.297,.27,chrome)
    jacket(.682,.957,.956,.843,steel,bevel=.137)
    for i in range(4):
        collar(1.116+.153*i,.082,.443-i*.018,nickel)
    collar(1.825,.316,.315,red)
    jacket(2.824,1.021,.787,.715,graphite,bevel=.116)
    for i in range(3):
        jacket(2.551+i*.228,.112,.593,.747,black,bevel=.032)
    bore(3.322,.361)


def talon(p):
    # Pinzas de blindaje con puntas rojas. Tubo pesado protegido por un manguito.
    box(0,-.485,1.111,3.116,2.117,1.14,steel,.22)
    tube(-1.702,3.84,.459,graphite)
    collar(-1.765,2.56,.7,steel)
    collar(-1.334,.309,.729,red)
    collar(-.96,1.082,.718,ivory)
    lock(-1.799,1.094,0,.544,brass)
    for s in (-1,1):
        outline=[(.582,-1.364),(1.412,-1.632),(1.821,-1.22),(1.674,.61),
                 (.883,1.7),(.915,.377),(.671,-.041)]
        plate(s,outline,.695,1.119,ivory,.12)
        plate(s,[(.945,1.592),(1.396,.943),(.955,.68)],1.809,.027,red,.009)
        plate(s,[(.716,-.29),(1.683,.258),(1.701,-.021),(.708,-.58)],1.812,.022,red,.007)
        bearing(s,1.729,-.062,1.193,.446,red)
        vent(s*1.192,-1.009,1.815,4,.578)
        if p:
            rails(s,1.0,1.961,red)
    collar(.551,1.273,.588,nickel)
    for i in range(6):
        collar(.67+i*.183,.107,.632,steel)
    collar(1.936,.197,.482,red)
    collar(2.47,1.268,.586,ivory)
    for i in range(10):
        a = i*math.pi/5
        tube(2.676,3.493,.089,dark,.548*math.cos(a),.548*math.sin(a))
    collar(3.613,.121,.6,red)
    bore(3.741,.591)


def cyclone(p):
    # Cuatro tubos en cruz, contrapesos anulares y caja de transmisión elevada.
    box(0,-.648,1.084,2.942,2.823,.992,graphite,.234)
    box(0,-.814,1.547,1.474,2.53,.992,ivory,.172)
    vent(0,-1.37,2.042,6,1.039)
    box(0,-.52,1.941,1.495,.287,.222,red,.053)
    for s in (-1,1):
        x=1.236*s
        tube(-1.706,.827,.669,steel,x)
        for y,w,r,c in [(-1.677,.486,.695,ivory),(-1.155,.307,.702,oxide),(-.799,1.097,.694,ivory),
                        (.277,.303,.669,red),(.547,.281,.653,graphite)]:
            tube(y,y+w,r,c,x)
        lock(-1.893,1.079,x,.604,brass)
        bearing(s,1.875,-.19,1.301,.426,steel)
        if p:
            rails(s,1.066,2.019,red)
    lock(-2.056,1.188,0,.336,nickel)
    jacket(.751,.692,1.585,1.184,graphite,bevel=.156)
    collar(.894,.582,.76,steel)
    collar(1.366,.143,.774,red)
    tube(1.49,3.885,.153,chrome)
    for i in range(4):
        a=(i+.5)*math.pi/2
        x, z=.437*math.cos(a),.437*math.sin(a)
        tube(1.45,4.231,.21,nickel,x,z)
        tube(1.55,2.19,.253,steel,x,z)
        tube(3.711,4.324,.254,graphite,x,z)
        tube(4.077,4.215,.271,chrome,x,z)
        tube(4.32,4.352,.193,black,x,z)
    for y in (2.268,3.365):
        jacket(y,.294,1.289,1.289,dark,bevel=.122)
        jacket(y,.137,1.322,1.322,red if y>3 else chrome,bevel=.066)


def pod(s, path, material=chrome, drop=.251):
    crescent(s,[(y,z-drop,w*.969,h*.913,x) for y,z,w,h,x in path],graphite)
    crescent(s,path,material)


def mauler(p):
    # Dos volutas envuelven la recámara corta. El sensor queda a ras de la culata.
    shell(0,[(-1.911,1.233,.144,.316,0),(-1.33,1.18,1.326,.926,0),
             (.328,1.136,1.413,.828,0),(1.109,1.412,.626,.515,0)],steel)
    for s in (-1,1):
        bearing(s,1.401,-.217,1.106,.327,graphite)
        pod(s,[(-1.96,1.23,.086,.109,.286),(-1.389,1.292,.461,.617,1.056),
               (-.489,1.486,.649,.697,1.166),(.586,1.491,.489,.471,1.047),
               (1.42,1.534,.031,.056,.647)])
        crescent(s,[(-1.586,1.619,.019,.056,.753),(-.806,2.064,.163,.147,.992),
                    (.133,2.037,.119,.123,1.067),(.98,1.767,.016,.023,.796)],graphite)
        if p:
            rails(s,.856,2.063,steel)
    pod(1,[(-1.708,1.553,.192,.236,0),(-1.141,1.998,.531,.351,0),
           (.221,1.849,.509,.437,0),(1.395,1.606,.111,.066,0)],nickel)
    shell(0,[(-1.647,1.814,.044,.038,0),(-1.394,2.07,.346,.199,0),
             (-.859,2.215,.301,.157,0),(-.372,2.248,.034,.021,0)],ruby)
    tube(.31,3.34,.418,dark)
    collar(.73,.708,.521,chrome)
    for i in range(4):
        collar(1.49+i*.153,.097,.496,steel)
    collar(2.126,.149,.431,ruby)
    collar(2.348,.837,.533,graphite)
    for i in range(8):
        a = i*math.pi/4
        tube(2.376,3.19,.116,nickel,.464*math.sin(a),.464*math.cos(a))
    bore(3.189,.576)


def shredder(p):
    # Laminillas oblicuas superpuestas y guarda partida a lo largo del tubo.
    shell(0,[(-1.906,1.166,.159,.167,0),(-1.042,1.249,1.364,.826,0),
             (.081,1.172,1.246,.818,0),(1.922,1.528,.218,.226,0)],graphite)
    for s in (-1,1):
        bearing(s,1.378,-.442,1.104,.317,steel)
        for j in range(3):
            y=-2.042+j*.716
            x=1.177+j*.184
            pod(s,[(y,1.124,.027,.067,x),(y+.556,1.403,.47,.34,x-.021),
                   (y+1.095,1.672,.527,.396,.894),(y+1.683,1.701,.29,.221,.472),
                   (y+2.206,1.634,.032,.026,.256)],chrome,.159)
        crescent(s,[(-1.927,1.15,.024,.024,.684),(-1.196,1.812,.179,.125,.608),
                    (.22,1.998,.105,.097,.388),(1.274,1.771,.024,.021,.353)],ruby)
        if p:
            rails(s,.74,1.996,graphite)
    shell(0,[(-2.124,1.167,.056,.037,0),(-1.439,1.692,.476,.327,0),
             (.49,2.117,.478,.264,0),(1.891,1.662,.135,.069,0)],nickel)
    tube(.33,4.175,.219,black)
    for i in range(6):
        collar(.991+i*.204,.131,.37-i*.009,nickel)
    for s in (-1,1):
        tube(2.184,3.843,.142,chrome,s*.219)
        tube(2.282,3.32,.044,ruby,s*.233,.146)
    collar(3.549,.173,.386,graphite)
    collar(3.761,.349,.339,steel)
    bore(4.122,.366)


def eradicator(p):
    # Cápsulas suspendidas sobre un ariete blindado.
    shell(0,[(-2.226,1.184,.37,.237,0),(-1.066,1.12,1.802,.83,0),
             (.21,1.289,1.71,.992,0),(1.533,1.493,.461,.511,0)],dark)
    for s in (-1,1):
        bearing(s,1.714,-.327,1.14,.468,nickel)
        pod(s,[(-2.109,1.147,.286,.279,.999),(-1.638,1.44,.819,.643,1.083),
               (-.337,1.51,.843,.776,1.152),(.742,1.53,.591,.51,1.064),
               (2.252,1.744,.071,.122,.846)])
        pod(s,[(-2.292,1.31,.039,.08,1.54),(-1.54,1.696,.423,.364,1.595),
               (-.348,1.841,.416,.342,1.639),(1.171,1.688,.04,.044,1.114)],steel,.182)
        crescent(s,[(-1.877,1.361,.018,.019,.965),(-1.426,2.015,.318,.186,1.162),
                    (-.411,2.207,.295,.149,1.253),(.92,1.954,.022,.02,.959)],ruby)
        if p:
            rails(s,.73,2.154,graphite)
    shell(0,[(-2.478,1.346,.124,.117,0),(-1.31,1.907,.731,.706,0),
             (.516,1.878,.693,.684,0),(1.812,1.52,.288,.336,0)],nickel)
    for i in range(6):
        y=-1.208+i*.286
        box(0,y,2.516-.176*(y+.45)**2,.674,.106,.084,black,.036,-.29*(y+.45))
    tube(.41,3.744,.527,dark)
    for i in range(5):
        collar(1.123+i*.194,.105,.69,steel)
    collar(2.22,.157,.587,ruby)
    collar(2.421,1.193,.688,nickel)
    for y in (2.533,2.692,3.16,3.321):
        collar(y,.084,.708,graphite)
    for s in (-1,1):
        tube(2.815,3.069,.113,black,s*.674)
    bore(3.617,.733)


def gutter(_):
    # Horquilla de minería Cylon con tuberías de retorno de cobre.
    box(0,-.328,1.021,2.527,2.257,.969,graphite,.221)
    tube(-1.82,3.561,.385,black)
    for i in range(6):
        collar(-1.646+i*.256,.148,.478,steel)
    lock(-1.772,1.089,0,.391,brass)
    for s in (-1,1):
        bearing(s,1.496,-.406,1.1,.37,steel)
        pod(s,[(-1.917,1.134,.123,.133,.328),(-1.226,1.311,.449,.563,1.178),
               (-.257,1.436,.469,.667,1.331),(.916,1.431,.302,.472,1.228),
               (1.991,1.648,.092,.121,.726)],safety(s))
        tube(-1.257,1.801,.132,brass,s*.666,.413)
        for y in (-1.191,-.392,.964,1.597):
            tube(y,y+.144,.187,steel,s*.666,.413)
        tube(-1.464,1.721,.116,chrome,s*.721,.074)
        jacket(-1.301,.356,.52,.808,steel,.231,s*.671)
        lock(-1.533,1.601,s*.696,.18,yellow)
    collar(.13,1.437,.417,chrome)
    for y in (.191,.403,1.09,1.306):
        collar(y,.098,.462,graphite)
    jacket(1.874,.36,1.718,.789,yellow,.219,bevel=.11)
    collar(2.105,.641,.316,chrome)
    collar(2.69,.516,.491,yellow)
    collar(3.115,.539,.56,graphite)
    for i in range(10):
        a=i*math.pi/5
        tube(3.169,3.739,.101,steel,.532*math.sin(a),.532*math.cos(a))
    bore(3.636,.471)


def missile_skin(x, z, sections, mat, facets=48):
    """Perfil de revolución en coordenadas locales del carril inclinado."""
    verts, faces = [], []
    for y, radius in sections:
        for j in range(facets):
            a = math.tau*(j+.5)/facets
            verts.append((radius*math.cos(a), y, radius*math.sin(a)))
    for i in range(len(sections)-1):
        for j in range(facets):
            a, b = i*facets+j, i*facets+(j+1)%facets
            faces.append((a, a+facets, b+facets, b))
    faces += [tuple(range(facets)),tuple(reversed(range(len(verts)-facets,len(verts))))]
    mesh = bpy.data.meshes.new('Perfil de la ojiva')
    mesh.from_pydata(verts, [], faces)
    ob = bpy.data.objects.new('Ojiva', mesh)
    bpy.context.scene.collection.objects.link(ob)
    ob.rotation_euler.x = m.angle
    ob.location = (x,-z*math.sin(m.angle),m.height+z*math.cos(m.angle))
    ob.data.materials.append(mat)
    if facets > 12:
        for poly in mesh.polygons[:-2]:
            poly.use_smooth = True


def vane(x, z, profile, mat, azimuth=0):
    """Aleta con espesor, girada alrededor del eje del misil."""
    vertices = [(u,y,r) for u in (-.039,.039) for y,r in profile]
    n = len(profile)
    faces = [tuple(reversed(range(n))),tuple(range(n,2*n))]
    for i in range(n):
        j = (i+1)%n
        faces.append((i,j,j+n,i+n))
    mesh = bpy.data.meshes.new('Aleta')
    mesh.from_pydata(vertices,[],faces)
    ob = bpy.data.objects.new('Aleta',mesh)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = (x,-z*math.sin(m.angle),m.height+z*math.cos(m.angle))
    ob.rotation_mode = 'YXZ'
    ob.rotation_euler = (m.angle,azimuth,0)
    ob.data.materials.append(mat)
    bevel = ob.modifiers.new('Arista','BEVEL')
    bevel.width, bevel.segments = .025, 3
    ob.modifiers.new('Normales','WEIGHTED_NORMAL')


def bands(x, z, y, radius, version):
    if version == 'shield':
        tube(y,y+.262,radius,cyan,x,z)
        tube(y+.312,y+.372,radius,chrome,x,z)
    else:
        for start in (y,y+.23):
            tube(start,start+.14,radius,amber,x,z)


def thunderbolt(v):
    # Dos carriles abiertos con misiles de aletas plegadas sobre una cuna articulada.
    m.angle, m.height = .266, 1.667
    box(0,-.203,.973,2.59,1.96,.75,steel,.21)
    jacket(-.115,2.642,3.13,.681,graphite,-.581,bevel=.159)
    jacket(-.31,2.496,.63,1.23,ivory,.154,bevel=.124)
    jacket(-.907,.506,.689,.382,dark,.72,bevel=.096)
    jacket(-1.15,.068,.437,.153,cyan if v=='shield' else amber,.752)
    for j in range(5):
        jacket(-.428+.143*j,.068,.422,.068,steel,.775,bevel=.023)
    for s in (-1,1):
        x = s*.964
        # Mordazas y guía inferior.
        jacket(.403,4.093,1.117,.425,steel,-.407,x,.091)
        jacket(1.231,2.748,.798,.262,ivory,-.418,x,.074)
        for side in (-1,1):
            tube(-1.443,2.481,.108,nickel,x+side*.501,-.169)
            tube(1.831,2.073,.122,red,x+side*.501,-.169)
        jacket(-.607,2.23,1.415,.903,ivory,-.136,x,.159)
        jacket(-.032,.274,1.442,.925,red,-.133,x,.091)
        jacket(.233,.082,1.437,.921,red,-.13,x,.033)
        bearing(s,1.691,-.462,1.348,.425,steel)
        jacket(-1.75,.279,1.203,.898,graphite,-.071,x,.124)
        for j in range(4):
            jacket(-1.509+.142*j,.08,.079,.38,black,-.157,1.668*s,.023)
        # Una ojiva larga sobresale de cada guía. Anillos de identificación en el morro.
        z=.335
        tube(-1.647,2.443,.414,ivory,x,z)
        tube(-1.696,-.779,.448,steel,x,z)
        for y in (-1.54,-1.345,-1.15):
            tube(y,y+.108,.457,nickel,x,z)
        for y in (-.807,.451,1.799):
            tube(y,y+.088,.422,graphite,x,z)
        tube(2.212,2.827,.423,graphite,x,z)
        bands(x,z,2.319,.431,v)
        missile_skin(x,z,[(2.814,.416),(3.147,.39),(3.523,.284),(3.907,.105)],ivory)
        missile_skin(x,z,[(3.897,.108),(4.104,.01)],nickel)
        for a in (0,s*math.pi/2):
            vane(x,z,[(-1.344,.399),(-1.691,.894),(-1.111,.868),(-.317,.394)],red,a)
            vane(x,z,[(.98,.398),(.868,.674),(1.122,.667),(1.762,.4)],steel,a)
        for y,w,r,mat in [(-1.86,.17,.475,graphite),(-2.012,.177,.428,nickel),
                          (-2.05,.051,.353,black),(-2.083,.044,.229,steel),(-2.097,.022,.167,black)]:
            tube(y,y+w,r,mat,x,z)


def mangonel(v):
    # Desde el cuarto delantero se ven ambas matrices de bocas y el soporte de giro.
    from mathutils import Vector
    m.angle, m.height = math.radians(44), 2.14
    cam = m.scene.camera
    cam.location = (-10,8.1,9.21)
    cam.rotation_euler = (Vector((0,0,1.68))-cam.location).to_track_quat('-Z','Y').to_euler()
    box(0,-.092,1.272,2.254,1.594,1.32,steel,.213)
    box(0,.722,1.205,1.648,.342,.844,ivory,.105)
    for j in range(4):
        box(0,.903,.978+.139*j,1.08,.082,.078,graphite,.018)
    pin(0,0,2.019,.534,3.791,black,'X')
    jacket(.539,2.566,.682,.797,graphite,-.031,bevel=.129)
    jacket(1.906,.561,.732,.563,nickel,.066,bevel=.113)
    tube(2.181,2.234,.243,black,0,.066)
    tube(2.233,2.259,.162,cyan if v=='shield' else amber,0,.066)
    for s in (-1,1):
        x=s*1.381
        # Dos bloques de seis celdas con contramarcos hexagonales.
        jacket(.489,3.186,2.135,1.668,dark,.013,x,.22)
        jacket(-.644,.781,2.203,1.744,steel,.013,x,.163)
        jacket(.811,1.973,2.232,1.783,ivory,.014,x,.164)
        jacket(1.211,.336,2.257,1.807,red,.014,x,.087)
        jacket(1.539,.092,2.247,1.794,red,.014,x,.043)
        jacket(1.987,.438,2.28,1.854,nickel,.014,x,.161)
        jacket(2.19,.182,2.106,1.656,black,.014,x,.087)
        for j in range(5):
            jacket(-.124+.157*j,.088,1.244,.053,graphite,.906,x,.022)
        jacket(.768,.368,.816,.074,graphite,.908,x,.028)
        for k in range(1 if v=='shield' else 2):
            jacket(.768,.244,.62 if v=='shield' else .23,.036,
                   cyan if v=='shield' else amber,.951,x+(.352*k-.176 if v=='hull' else 0),.012)
        bearing(s,2.467,-.037,2.061,.497,red)
        for i in range(4):
            jacket(.354+i*.16,.084,.061,.784,steel,.032,s*2.491,.016)
        for j in range(3):
            for k in range(2):
                dx, dz = x+(j-1)*.662,.015+(k-.5)*.739
                missile_skin(dx,dz,[(2.251,.366),(2.354,.366),(2.384,.33)],steel,6)
                tube(2.368,2.394,.302,chrome,dx,dz)
                tube(2.392,2.406,.263,black,dx,dz)
                if (j+k)%2 == 0:
                    tube(2.405,2.414,.197,cyan if v=='shield' else amber,dx,dz)
                    missile_skin(dx,dz,[(2.41,.171),(2.55,.136),(2.719,.017)],nickel)
                else:
                    tube(2.405,2.411,.191,graphite,dx,dz)
                    tube(2.41,2.417,.148,black,dx,dz)


def punisher(v):
    # Un torpedo central con aletas de cuchillo entre dos caparazones abiertos.
    m.angle, m.height = .279, 1.698
    shell(0,[(-2.218,.988,.19,.212,0),(-1.462,1.074,1.354,.663,0),
             (.335,1.201,1.666,.69,0),(1.829,1.442,.382,.272,0)],graphite)
    for s in (-1,1):
        bearing(s,1.468,-.24,1.12,.407,steel)
        outer=[(-2.577,1.511,.03,.047,1.677),(-1.935,1.634,.401,.451,1.35),
               (-.804,1.663,.654,.727,1.282),(.292,1.814,.632,.676,1.479),
               (1.366,1.955,.416,.392,1.393),(2.951,2.543,.028,.027,.788)]
        pod(s,outer,chrome,.313)
        crescent(s,[(-2.382,1.617,.047,.046,1.574),(-1.43,2.052,.25,.207,1.219),
                    (-.313,2.296,.254,.207,1.278),(.949,2.294,.101,.09,1.451),
                    (1.926,2.32,.022,.017,1.287)],graphite)
        crescent(s,[(-2.091,1.882,.016,.017,1.421),(-1.334,2.214,.129,.146,1.265),
                    (-.345,2.455,.138,.126,1.309),(1.286,2.37,.016,.016,1.408)],ruby)
        crescent(s,[(-2.271,1.047,.052,.019,1.012),(-1.138,1.255,.564,.356,1.436),
                    (.199,1.419,.527,.477,1.653),(1.699,1.994,.05,.037,1.592)],nickel)
        tube(-1.236,2.013,.123,steel,s*.671,.186)
    z=.603
    tube(-1.869,2.566,.567,graphite,0,z)
    for i in range(5):
        tube(-1.573+i*.193,-1.465+i*.193,.619,nickel,0,z)
    for y,w,r,mat in [(-1.943,.367,.618,steel),(-2.04,.126,.528,chrome),(-2.064,.045,.466,black),
                      (-2.087,.039,.315,ruby),(-2.112,.038,.231,black),(-.651,1.731,.598,nickel),
                      (1.186,.843,.578,steel),(2.085,.581,.566,black)]:
        tube(y,y+w,r,mat,0,z)
    bands(0,z,2.189,.576,v)
    missile_skin(0,z,[(2.659,.566),(3.016,.535),(3.478,.414),(4.17,.172)],chrome)
    missile_skin(0,z,[(4.168,.173),(4.571,.018)],graphite)
    for a in (-.776,.776):
        vane(0,z,[(-1.696,.543),(-2.032,1.002),(-1.083,.975),(.217,.556)],steel,a)
        vane(0,z,[(.698,.525),(.313,1.073),(.844,1.023),(1.967,.549)],chrome,a)


def encuadrar():
    # Ajustar la cámara al volumen real en la vista ortográfica, sin recortar el PNG.
    from mathutils import Vector
    bpy.context.view_layer.update()
    cam = m.scene.camera
    view = cam.matrix_world.inverted()
    points = []
    for ob in m.scene.objects:
        if ob.type == 'MESH':
            transform = view @ ob.matrix_world
            points.extend(transform @ v.co for v in ob.data.vertices)
    lo = Vector((min(v.x for v in points),min(v.y for v in points)))
    hi = Vector((max(v.x for v in points),max(v.y for v in points)))
    cam.data.ortho_scale = max(hi-lo)/.88
    cam.data.shift_x, cam.data.shift_y = (lo+hi)*(.5/cam.data.ortho_scale)


if __name__ == '__main__':
    designs = {'saber':(saber,5.88), 'talon':(talon,6.51), 'cyclone':(cyclone,7.29),
               'mauler':(mauler,5.97), 'shredder':(shredder,6.48), 'eradicator':(eradicator,6.83),
               'gutter':(gutter,6.21), 'thunderbolt':(thunderbolt,6.38),
               'mangonel':(mangonel,6.19), 'punisher':(punisher,5.39)}
    jobs = {}
    for name, (builder, scale) in designs.items():
        if name in ('thunderbolt','mangonel','punisher'):
            for variant in ('shield','hull'):
                jobs[name+'-'+variant] = (builder, scale, variant)
        else:
            jobs[name] = (builder, scale, False)
            if name != 'gutter':
                jobs[name+'-p'] = (builder, scale, True)
    for key in m.ARGS or jobs:
        build, scale, variant = jobs[key]
        bpy.ops.object.select_all(action='SELECT')
        bpy.ops.object.delete()
        m.studio()
        m.angle, m.height = .155, 1.35
        m.scene.camera.data.ortho_scale = scale
        m.scene.camera.data.shift_x = .053 if build == eradicator else 0.
        m.scene.cycles.samples = 64
        m.turntable()
        build(variant)
        if variant in ('shield', 'hull'):
            encuadrar()
        m.scene.render.filepath = str(HERE / (key+'.png'))
        bpy.ops.render.render(write_still=True)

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


def well(x,y,z,r):
    # Un pozo vertical abierto con paredes, reborde y sombra interior.
    for mat,inner,outer,h in [(steel,.69,1,.134),(chrome,.77,.92,.184),(black,.54,.77,.088)]:
        verts,faces=[],[]
        for i in range(48):
            angle=i*math.pi/24
            for radius,dz in ((inner,-.25),(outer,-.25),(outer,h),(inner,h)):
                verts.append((x+r*radius*math.cos(angle),y+r*radius*math.sin(angle),z+dz))
        for i in range(48):
            for j in range(4):
                k=(j+1)%4
                a,b=4*i,4*((i+1)%48)
                faces.append((a+j,b+j,b+k,a+k))
        mesh=bpy.data.meshes.new('Pozo')
        mesh.from_pydata(verts,[],faces)
        ob=bpy.data.objects.new('Boca vertical',mesh)
        bpy.context.scene.collection.objects.link(ob)
        ob.data.materials.append(mat)
        bevel=ob.modifiers.new('Labio','BEVEL')
        bevel.width,bevel.segments=.018,3
        ob.modifiers.new('Normales','WEIGHTED_NORMAL')
    pin(x,y,z-.13,r*.72,.078,black)


def payload(variant,x,y,z,r):
    # Conector circular y junta azul para escudos. Cuña ámbar para casco.
    pin(x,y,z,r,.122,graphite)
    if variant=='shield':
        pin(x,y,z+.061,r*.794,.087,cyan)
        pin(x,y,z+.106,r*.468,.054,black)
        pin(x,y,z+.134,r*.213,.028,chrome)
    else:
        for i,mat in enumerate((amber,black)):
            a=(1.112 if i==0 else .579)*r
            box(x,y,z+.082+i*.047,a,a,.079,mat,.024).rotation_euler.z=math.pi/4


def thunderbolt(v):
    # Batería de escolta. Dos casetes cilíndricos flanquean el pozo central.
    box(0,-.153,1.066,3.078,2.701,.896,graphite,.246)
    box(0,.174,1.384,1.619,2.786,.729,ivory,.127)
    well(0,0,1.891,.768)
    for s in (-1,1):
        x=s*1.32
        tube(-1.622,2.189,.487,graphite,x)
        for y,w,r,mat in [(-1.558,.43,.538,steel),(-1.107,.854,.578,ivory),(-.216,.287,.581,red),
                          (.112,1.362,.579,ivory),(1.487,.212,.554,red),(1.73,.409,.532,steel)]:
            tube(y,y+w,r,mat,x)
        lock(-1.633,1.121,x,.498,steel)
        bearing(s,1.864,.018,1.261,.371,red)
        payload(v,x,-.631,1.834,.331)
        for y in (.327,.526,.725,.924):
            jacket(y,.126,.697,.067,steel,.564,x,.027)
        tube(2.193,2.255,.38,black,x)
        tube(2.23,2.338,.328,nickel,x)
    vent(0,1.174,1.743,4,.967)
    box(0,-1.178,1.628,1.355,.731,.391,steel,.083)
    payload(v,0,-1.214,1.852,.335)


def mangonel(v):
    # Correderas paralelas y dos bandejas con tres celdas por lado.
    box(0,-.136,.996,3.201,2.936,.927,steel,.19)
    box(0,-.011,1.309,1.559,3.364,.757,dark,.124)
    well(0,0,1.749,.727)
    for s in (-1,1):
        x=s*1.281
        box(x,-.347,1.283,1.006,3.036,.934,ivory,.183)
        box(x,-.33,1.699,.815,2.716,.184,graphite,.089)
        box(x,-1.421,1.217,1.036,.231,.962,red,.06)
        for i in range(3):
            y=.49-i*.821
            payload(v,x,y,1.819,.354)
        bearing(s,1.791,-.117,1.19,.368,nickel)
        box(x,-1.862,1.293,.708,.086,.547,black,.044)
        for i in range(3):
            box(x,-1.922,1.151+i*.158,.592,.103,.081,chrome,.022,.29)
        tube(.831,2.363,.235,graphite,s*.637,.173)
        tube(1.186,2.21,.251,ivory,s*.637,.173)
        tube(2.005,2.211,.264,red,s*.637,.173)
    vent(0,1.135,1.696,4,.684)
    box(0,-1.196,1.677,1.432,.752,.183,ivory,.062)
    box(0,-1.196,1.774,.222,.653,.023,red,.009)


def punisher(v):
    # Nervios curvos, depósitos en media luna y espolón delantero.
    shell(0,[(-1.89,1.097,.244,.211,0),(-1.314,1.092,1.683,.576,0),
             (.192,1.142,1.641,.637,0),(2.641,1.428,.146,.133,0)],graphite)
    well(0,0,1.826,.863)
    for s in (-1,1):
        bearing(s,1.556,-.069,1.076,.401,steel)
        blade=[(-1.957,1.231,.047,.061,.562),(-1.414,1.486,.52,.521,1.196),
               (-.39,1.451,.637,.589,1.433),(.837,1.503,.421,.444,1.462),
               (2.442,1.579,.034,.051,.476)]
        pod(s,blade,chrome)
        for x,y,z,r in ((1.244,-1.05,1.986,.317),(1.424,-.257,2.041,.366),(1.387,.557,1.98,.298)):
            payload(v,s*x,y,z,r)
        crescent(s,[(-1.994,1.172,.056,.062,.447),(-1.446,1.708,.167,.131,.765),
                    (-.794,1.804,.076,.085,.948),(-.481,1.806,.017,.019,1.097)],ruby)
    shell(0,[(.697,1.326,.421,.251,0),(1.127,1.596,.678,.466,0),
             (1.979,1.517,.429,.32,0),(2.711,1.496,.052,.052,0)],nickel)
    shell(0,[(.981,1.749,.131,.058,0),(1.363,1.969,.211,.14,0),
             (2.338,1.711,.023,.021,0)],ruby)
    for i in range(4):
        box(0,-1.133-.181*i,1.681-i*.098,.973-i*.128,.122,.089,steel,.029,.403)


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
        # Centrar los volúmenes anchos sin mover el pivote del montaje.
        m.scene.camera.data.shift_x = {thunderbolt:.076, mangonel:.13, punisher:.108,
                                       eradicator:.053}.get(build,0.)
        m.scene.cycles.samples = 64
        m.turntable()
        build(variant)
        m.scene.render.filepath = str(HERE / (key+'.png'))
        bpy.ops.render.render(write_still=True)

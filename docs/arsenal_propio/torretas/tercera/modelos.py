"""Tercera serie. Blender 4.3, eje +Y y cámara de la primera serie."""
import math
from pathlib import Path
import sys

import bpy

sys.dont_write_bytecode = True

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import estudio as m
from estudio import bearing, bolts, box, pin, rails, shell, tube
from segunda.modelos import (black, dark, steel, chrome, ivory, red, yellow, led, graphite,
                             nickel, brass, oxide, plate, bore, collar, crescent)


def jacket(y, length, width, height, material, dz=0, x=0, bevel=.055):
    """Carcasa que acompaña la elevación del cañón."""
    c, s = math.cos(m.angle), math.sin(m.angle)
    return box(x,y*c-dz*s,m.height+y*s+dz*c,width,length,height,material,bevel,m.angle)


def hurricane(p):
    # Rotor de seis tubos sujetos por dos abrazaderas. Alimentación transversal.
    box(0,-.49,1.08,2.66,2.18,1.02,dark,.21)
    tube(-1.83,1.15,.64,graphite)
    for y,w,r,mat in [(-1.89,.19,.59,steel),(-1.69,1.48,.71,ivory),
                     (-1.42,.18,.73,red),(-.17,.59,.721,nickel),(.41,.46,.69,ivory),
                     (.73,.19,.71,red),(.94,.26,.615,black)]:
        collar(y,w,r,mat)
    for y,r,mat in [(-1.96,.473,black),(-2.01,.365,chrome),(-2.048,.286,dark),(-2.083,.133,brass)]:
        collar(y,.081,r,mat)
    for i in range(5):
        jacket(-1.11+i*.155,.085,.65,.068,black,.695,bevel=.024)
    for s in (-1,1):
        pin(s*1.12,-.74,1.22,.766,.781,oxide,'X')
        for x,w,r,mat in [(1.09,.681,.79,ivory),(1.44,.111,.76,steel),
                          (1.526,.089,.664,red),(1.581,.082,.508,ivory)]:
            pin(s*x,-.74,1.22,r,w,mat,'X')
        bearing(s,1.59,-.74,1.22,.394,graphite)
        for j in range(8):
            a = j*math.pi/4
            pin(1.581*s,-.74+.599*math.sin(a),1.22+.599*math.cos(a),.042,.047,chrome,'X')
        box(s*1.048,.35,1.22,.677,.97,.94,ivory,.146)
        box(s*1.043,.39,1.694,.58,.24,.053,red,.016)
        for y in (.06,.19):
            box(s*1.04,y,1.691,.427,.072,.062,black,.016)
        if p:
            rails(s,.871,1.976,red)
    tube(1.05,3.59,.119,black)
    for k in range(6):
        a = math.pi*k/3
        x, z = .363*math.cos(a), .363*math.sin(a)
        tube(1.1,3.86,.142,steel,x,z)
        tube(1.27,1.87,.163,chrome,x,z)
        tube(3.56,3.93,.162,nickel,x,z)
        tube(3.93,3.953,.116,black,x,z)
    for y in (1.21,2.03,3.281):
        collar(y,.251,.553,dark)
        collar(y+.02,.06,.581,chrome)
        collar(y+.14,.091,.566,red if y>3 else steel)


def eagle(p):
    # Alas angulares con doble franja, tubo largo y freno rectangular perforado.
    box(0,-.64,1.15,2.53,2.49,1.04,steel,.23)
    box(0,-.98,1.52,1.08,2.426,.83,graphite,.157)
    box(0,-.85,1.86,.81,2.15,.24,ivory,.073)
    for i in range(5):
        box(0,-1.73+.157*i,1.989,.579,.083,.052,dark,.021)
    for i in range(4):
        box(0,-2.192,1.314+.113*i,.731,.135,.056,nickel,.023,.37)
    for s in (-1,1):
        wing = [(.514,.94),(.82,.84),(1.934,-.757),(1.759,-1.783),(.541,-1.53)]
        plate(s,wing,.75,.701,graphite,.091)
        plate(s,wing,1.38,.507,ivory,.102)
        for y,w in [(-.849,.241),(-.452,.088)]:
            plate(s,[(.546,y),(1.756,y-.475),(1.787,y-.475+w),(.546,y+w)],1.881,.023,red,.009)
        for i in range(4):
            box(s*(1.11+.121*i),-1.43,1.89,.065,.331,.047,steel,.013).rotation_euler.z=s*.2
        bearing(s,1.33,-.041,1.175,.439,red)
        bolts(s*.823,[-1.33,-.176,.252],1.89,.054)
        if p:
            rails(s,.796,1.958,oxide)
        tube(.24,2.17,.136,steel,s*.474)
        tube(1.17,1.46,.148,red,s*.474)
        for y in (.811,1.573,1.811):
            tube(y,y+.083,.163,chrome,s*.474)
    tube(0,4.909,.215,chrome)
    jacket(.506,1.074,1.171,.947,ivory,bevel=.151)
    jacket(.71,.237,1.188,.967,red,bevel=.125)
    collar(.99,1.292,.373,graphite)
    for j in range(6):
        collar(1.128+.164*j,.071,.397,nickel)
    jacket(2.203,.286,1.205,.69,steel,bevel=.079)
    collar(2.41,.625,.309,ivory)
    collar(2.867,.119,.322,red)
    for y in (3.08,3.918,4.13):
        collar(y,.091,.281,dark)
    jacket(4.639,.926,.671,.621,nickel,bevel=.092)
    for i in range(3):
        y=4.36+i*.196
        jacket(y,.111,.696,.292,black,.041,bevel=.028)
    bore(5.087,.306)


def slicer(p):
    # Caja fusiforme y dos cuchillas por delante del anillo de elevación.
    shell(0,[(-2.28,1.23,.08,.103,0),(-1.13,1.08,1.261,.74,0),
             (.31,1.12,1.228,.822,0),(1.77,1.55,.281,.308,0)],graphite)
    for s in (-1,1):
        bearing(s,1.192,-.11,1.083,.349,steel)
        blade = [(-2.11,1.29,.05,.06,.196),(-1.37,1.38,.4,.448,.85),
                 (-.41,1.392,.559,.583,1.164),(.64,1.46,.375,.318,1.119),
                 (1.99,1.652,.181,.161,.96),(2.819,1.824,.018,.016,.577)]
        crescent(s,[(y,z-.28,w*.965,h*.814,x) for y,z,w,h,x in blade],dark)
        crescent(s,blade,chrome)
        crescent(s,[(-2.16,1.239,.023,.052,.282),(-1.42,1.716,.169,.167,.562),
                    (-.44,1.81,.146,.125,.668),(.757,1.66,.015,.014,.682)],black)
        crescent(s,[(-1.873,1.442,.025,.024,.433),(-1.383,1.78,.11,.078,.62),
                    (-.463,1.885,.09,.083,.714),(.158,1.781,.008,.017,.729)],led)
        if p:
            rails(s,.94,1.889,graphite)
    shell(0,[(-2.26,1.176,.044,.029,0),(-1.04,1.803,.568,.359,0),
             (.146,1.931,.516,.329,0),(1.717,1.61,.148,.161,0)],nickel)
    shell(0,[(-1.931,1.52,.026,.047,0),(-.577,2.114,.137,.131,0),
             (.118,2.183,.106,.101,0),(1.1,1.924,.012,.019,0)],chrome)
    tube(.43,4.61,.19,steel)
    for i in range(7):
        collar(.881+i*.187,.097,.428-.022*i,chrome)
    collar(2.27,.45,.26,black)
    collar(2.32,.136,.268,led)
    for s in (-1,1):
        tube(2.636,4.13,.071,chrome,s*.19)
    collar(4.062,.56,.28,graphite)
    for y in (4.11,4.26,4.41):
        collar(y,.057,.294,nickel)
    bore(4.56,.296)


def blitzer(p):
    # Tres escamas articuladas por costado y dos cámaras térmicas encastradas.
    core = m.metal('Cristal rubí', 'ad0920', .45, .235)
    bsdf = core.node_tree.nodes.get('Principled BSDF')
    bsdf.inputs['Emission Color'].default_value = (1.,.001,.002,1.)
    bsdf.inputs['Emission Strength'].default_value = .255
    shell(0,[(-2.1,1.187,.317,.158,0),(-1.51,1.264,1.497,.942,0),
             (-.01,1.18,1.776,.934,0),(1.17,1.41,.624,.601,0)],graphite)
    for s in (-1,1):
        bearing(s,1.603,-.31,1.135,.461,nickel)
        for i in range(3):
            y = -1.89+.716*i
            x = 1.176 if i==1 else 1.075
            layer = [(y,1.21,.061,.159,.602),(y+.14,1.535,.648,.487,x),
                     (y+.571,1.46,.789,.544,x+.046),(y+.919,1.51,.587,.329,x),
                     (y+1.549,1.488,.073,.061,x+.364)]
            crescent(s,[(v-.088,z-.118,w*1.034,h,dx) for v,z,w,h,dx in layer],black)
            crescent(s,layer,chrome)
        tube(-1.924,.669,.357,black,s*.542,.585)
        tube(-1.761,.501,.308,core,s*.542,.685)
        for y,r,mat in [(-1.995,.287,steel),(-2.046,.225,black),(-2.089,.15,core)]:
            tube(y,y+.092,r,mat,s*.542,.585)
        tube(-1.662,.168,.082,graphite,s*.781,.779)
        for y in (-1.875,-1.498,-.26,.144):
            tube(y,y+.182,.393,nickel,s*.542,.648)
        if p:
            rails(s,1.246,1.991,graphite)
    shell(0,[(-2.211,1.072,.108,.104,0),(-1.247,1.873,.42,.417,0),
             (.528,2.105,.321,.357,0),(1.93,1.722,.068,.059,0)],chrome)
    tube(.21,3.861,.418,graphite)
    for i in range(6):
        collar(1.042+.19*i,.102,.61-i*.019,nickel)
    collar(2.287,.154,.47,core)
    collar(2.433,.188,.497,chrome)
    collar(2.811,.958,.574,steel)
    for j in range(8):
        ang = j*math.pi/4
        tube(2.893,3.65,.09,black,.525*math.cos(ang),.525*math.sin(ang))
    collar(3.691,.126,.602,graphite)
    bore(3.808,.58)


def mole(_premium):
    # Martillo de percusión sobre dos guías, protegido por un bastidor de acero.
    box(0,-.414,1,2.77,2.18,.837,graphite,.17)
    tube(-1.692,3.62,.307,black)
    for s in (-1,1):
        x = s*1.121
        box(x,-.473,1.28,.883,2.516,1.135,yellow,.165)
        box(x,-1.506,1.499,.886,.454,.756,graphite,.103)
        for i in range(3):
            box(x,-1.757,1.32+.143*i,.568,.116,.081,steel,.02)
        bearing(s,1.52,-.32,1.171,.407,dark)
        for y in (-.936,-.559,-.182):
            box(x,y,1.851,.681,.171,.041,black,.016).rotation_euler.z=-s*.419
        bolts(x,[.318,.574],1.85,.061)
        tube(-1.71,.923,.185,steel,s*.631,.301)
        tube(.921,2.383,.112,chrome,s*.631,.301)
        for y in (-1.514,-.54,.552,.827):
            tube(y,y+.131,.217,yellow,s*.631,.301)
        jacket(2.171,.348,.413,.539,yellow,.271,s*.642)
    for i in range(9):
        collar(-1.647+.23*i,.142,.492,brass if i%3 else nickel)
    collar(-1.811,.135,.411,chrome)
    collar(-1.864,.081,.322,black)
    collar(-1.911,.058,.236,brass)
    collar(.46,1.26,.383,nickel)
    collar(.731,.691,.41,yellow)
    jacket(2.149,.34,1.477,.632,yellow,.074)
    collar(2.34,.81,.361,steel)
    for j in range(5):
        collar(2.381+j*.151,.073,.449,black)
    collar(3.141,.521,.557,yellow)
    collar(3.292,.201,.561,dark)
    bore(3.65,.554)


if __name__ == '__main__':
    designs = {'hurricane': (hurricane,6.43), 'eagle': (eagle,7.63),
               'slicer': (slicer,6.98), 'blitzer': (blitzer,6.82), 'mole': (mole,6.23)}
    for key in m.ARGS or [name+suffix for name in designs for suffix in ('','-p')
                          if not (name == 'mole' and suffix)]:
        if key == 'mole-p':
            raise ValueError(key)
        build, scale = designs[key.removesuffix('-p')]
        bpy.ops.object.select_all(action='SELECT')
        bpy.ops.object.delete()
        m.studio()
        m.angle, m.height = .155, 1.35
        m.scene.camera.data.ortho_scale = scale
        m.scene.cycles.samples = 64
        m.turntable()
        build(key.endswith('-p'))
        m.scene.render.filepath = str(HERE / (key+'.png'))
        bpy.ops.render.render(write_still=True)

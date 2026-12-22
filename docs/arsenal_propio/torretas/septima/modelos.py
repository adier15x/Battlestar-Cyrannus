"""Taller del arsenal fijo y de los últimos montajes. Blender 4.3, eje longitudinal +Y."""
from pathlib import Path
import math
import sys
import bpy

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import estudio as m
from estudio import bearing, box, pin, shell, tube
from segunda.modelos import (black, dark, steel, chrome, ivory, red, graphite, nickel,
                             crescent, brass, yellow, oxide, plate)
from tercera.modelos import jacket
from cuarta.modelos import amber, cyan, ruby, missile_skin, vane, pod, encuadrar, luminous
from quinta.modelos import frente, morro, soporte

green = luminous('38ae75',(.025,1,.311),.77)
violet = luminous('824fdc',(.372,.058,1),.83)
teal = m.metal('Esmalte marino','236877',.51,.28)
carbon = m.metal('Carbono','17202d',.67,.26)
copper = m.metal('Cobre','bc6034',.74,.28)
jobs = {}
for row in (HERE/'catalogo.tsv').read_text().splitlines():
    group, name, stem = row.split('\t')
    if group != "especiales":
        jobs[stem] = group, name


def ring(x, z, specs):
    for y,l,r,paint in specs:
        tube(y,y+l,r,paint,x,z)


def payload(name):
    return 'shield' if 'Shield' in name else 'hull'


def stripe(name):
    return cyan if 'Shield' in name else amber


def municion(name):
    # Tamaños en unidades de taller. La cámara se encuadra de nuevo para cada pieza.
    family = name.split()[1] if name.startswith('BSG ') else name.split()[0]
    r, tip, fins, metal, paint = {
        'Light':(.326,1.463,3,ivory,red), 'Medium':(.49,1.592,4,ivory,steel),
        'Heavy':(.652,1.36,4,nickel,red), 'XL':(.751,2.219,6,chrome,graphite),
        'Nuclear':(.861,1.195,4,ivory,yellow), 'Concussion':(.556,1.746,3,chrome,ruby),
        'Proton':(.679,1.83,4,graphite,red)}[family]
    m.angle, m.height = .167, 1.49
    if name.endswith(('Magazine','Rack')):
        frente(-9.8,8.4,9.11,.477)
        m.angle = .472
        count = {'Light':5,'Medium':4,'Heavy':3,'XL':2,'Nuclear':1,'Concussion':3}[family]
        w = 2.11*r*count+.411
        col = stripe(name) if name.startswith('BSG') else ruby
        for z in (-r,r):
            for i in range(count):
                x = (i-(count-1)*.5)*2.08*r
                ring(x,z,[(-1.648,3.154,r,steel),(1.491,.138,.927*r,carbon),
                          (1.623,.098,.743*r,col),(1.693,.116,.519*r,graphite)])
                missile_skin(x,z,[(1.801,.435*r),(1.941,.392*r),(2.035,.154*r)],nickel)
        for side in (-1,1):
            jacket(0,3.442,.307,4*r+.52,dark,0,side*w/2,.083)
            jacket(.114,2.802,.133,4*r+.172,metal,0,side*(w/2+.181),.041)
            for j in range(4):
                jacket(-.817+.371*j,.173,.098,2.986*r,graphite,0,side*(w/2+.249),.031)
            jacket(0,3.453,w,.23,metal,side*(2*r+.113),bevel=.067)
            for y in (-1.229,1.238):
                jacket(y,.296,w+.67,.266,paint,side*(2*r+.128),bevel=.047)
        jacket(-.131,1.552,w*.509,.152,carbon,2*r+.259,bevel=.041)
        for i in range(1 if 'Shield' in name else 2):
            jacket(-.346+i*.539,.283,w*.382,.054,col,2*r+.341,bevel=.022)
        return
    ring(0,0,[(-2.619,.32,r*.94,steel),(-2.67,.081,r*.762,black),(-2.71,.073,r*.49,graphite),
              (-2.311,3.923,r,metal),(-2.318,.528,r*1.044,graphite),(-1.711,.146,r*1.056,paint),
              (-.73,.139,r*1.032,steel),(.332,.252,r*1.066,carbon),(.397,.083,r*1.083,paint)])
    if name.startswith('BSG'):
        morro(payload(name),0,0,1.588,r,tip,metal,graphite)
    else:
        tube(1.074,1.628,r*1.034,paint)
        missile_skin(0,0,[(1.613,r),(2.041,r*.941),(1.618+tip,.019)],metal)
    for i in range(fins):
        a = math.tau*i/fins
        vane(0,0,[(-2.16,r*.942),(-2.497,r+.638),(-1.909,r+.618),(-.771,r*.947)],paint,a)
        if family in ('XL','Medium','Proton'):
            vane(0,0,[(.642,r*.976),(.382,r+.331),(.827,r+.336),(1.183,r*.973)],steel,a)
    if family in ('Heavy','Nuclear','Concussion'):
        for i in range(6):
            tube(-1.391,.183,.069,graphite,r*math.sin(i*math.pi/3),r*math.cos(i*math.pi/3))


# Número de bocas, longitud, calibre visual y acabado del conjunto posterior.
profiles = {
    'Aggressor':(2,3.96,.238,'garras'), 'Disabler':(1,4.67,.259,'arco'),
    'Lasher':(3,3.54,.181,'aletas'), 'Ravager':(1,3.58,.418,'garras'),
    'Fang':(1,4.66,.246,'caja'), 'Hawk':(2,4.18,.237,'alas'),
    'Storm':(1,3.32,.384,'tambor'), 'Tornado':(4,3.851,.146,'tambor'),
    'Gopher':(1,3.61,.299,'taladro'), 'Gouger':(2,3.234,.257,'pala'),
    'R1':(1,3.911,.215,'caja'), 'R2':(1,4.437,.302,'alas'),
    'R2Dual':(2,4.112,.251,'caja'), 'R2Heavy':(1,4.286,.482,'tambor'),
    'G2':(1,3.66,.365,'bobina'), 'G2Dual':(2,3.718,.296,'bobina'),
    'GI1':(1,4.421,.253,'arco'), 'R4Dual':(2,4.817,.368,'alas'),
    'BC Cylon':(2,4.216,.244,'aletas'), 'BC col':(1,2.798,.511,'taladro'),
    'BC cyl':(1,2.984,.469,'arco'), 'Archive':(1,5.195,.319,'reliquia'),
    'Undertow Extraction':(1,3.159,.527,'pala'), 'Undertow Siphon':(2,3.928,.233,'taladro'),
}


def cannon(name):
    code = ' '.join(name.split()[:2]) if name.startswith(('BC ','Undertow')) else name.split()[0].removesuffix('-P')
    count,length,r,form = profiles[code]
    turret = name.endswith('Turret')
    cyl = form in ('garras','aletas','arco')
    laser = 'Autocannon' not in name
    mine = 'Mining' in name or 'Industrial' in name
    paint = yellow if mine else teal if 'Undertow' in name else brass if code=='Archive' else red
    light = green if code.startswith('G') else cyan if mine else violet if code=='Archive' else amber if code.startswith('Under') else ruby
    m.angle, m.height = (.276,1.683) if turret else (.119,1.22)
    if laser or form in ('tambor','pala'):
        frente(-10,4.238,8.355,.548 if turret else .721)
    if turret:
        m.turntable()
        soporte(1.193,2.681)
    else:
        jacket(-.386,3.494,1.121,.519,carbon,-.696,bevel=.123)
        for s in [-1,1]:
            jacket(-.357,3.804,.189,.158,nickel,-.944,s*.405)
    jacket(-.466,2.849,1.664,1.141,graphite,bevel=.188)
    jacket(.694,.687,1.642,1.247,steel,bevel=.151)
    jacket(-1.853,.277,1.349,.938,carbon,bevel=.081)
    for j in range(4):
        jacket(-2.006,.115,1.035,.097,nickel,-.292+j*.182,bevel=.033)
    for side in (-1,1):
        if cyl:
            x = 1.185 if form=='garras' else .982
            hi = m.height
            for j in range(3 if form=='aletas' else 1):
                y = -.592*j
                path = [(-2.422+y*.5,hi+.092,.022,.049,1.365+j*.143),
                        (-1.406+y*.5,hi+.068,.617,.591,x+j*.19),
                        (-.252+y,hi+.252,.664,.618,x+j*.141),
                        (1.019+y,hi+.279,.473,.469,x+.173),
                        ((2.941 if form=='garras' else 1.971)+y,hi+.532,.027,.031,.82+j*.348)]
                pod(side,path,chrome if j!=1 else nickel,.278)
            crescent(side,[(-2.173,hi+.354,.03,.033,1.297),(-1.113,hi+.719,.232,.157,x),
                           (.036,hi+.908,.181,.131,x), (1.426,hi+.689,.029,.026,x+.08)],carbon)
            crescent(side,[(-1.969,hi+.412,.011,.011,1.279),(-1.068,hi+.803,.118,.104,x),
                           (-.041,hi+.983,.098,.092,x), (1.131,hi+.783,.025,.018,x+.072)],ruby)
        elif form in ('tambor','bobina','taladro'):
            x=side*1.071
            ring(x,0,[(-1.818,2.649,.553,steel),(-1.91,.173,.481,carbon),(-1.951,.083,.299,paint),
                      (-1.577,.55,.591,paint),(.315,.479,.591,paint),(.719,.257,.521,graphite)])
            for j in range(5):
                tube(-1.038+j*.249,-.859+j*.249,.591,light if form=='bobina' and j%2 else nickel,x)
            if form=='taladro':
                tube(-.462,1.894,.146,copper,x,.566)
        elif form in ('alas','pala','reliquia'):
            y=1.966 if form=='pala' else .884
            plate(side,[(.516,-1.979),(1.372,-1.53),(1.512,y),(.911,y+.792),(.524,.715)],
                  m.height-.435,1.135,paint if form!='alas' else ivory,.139)
            plate(side,[(.656,-.732),(1.433,-.892),(1.486,-.564),(.674,-.413)],
                  m.height+.696,.046,paint if form=='alas' else graphite,.013)
            for j in range(3):
                box(1.117*side,-1.504+.195*j,m.height+.706,.562,.086,.061,graphite,.019)
            tube(.673,length-.489,.112,brass if form=='reliquia' else nickel,side*.873,.286)
        else:
            x=side*(1.224 if side<0 else .886)
            jacket(-.561,2.237,.814,1.172,ivory,.026,x,.161)
            jacket(.151,.281,.821,1.188,paint,.025,x,.083)
            for j in range(5):
                jacket(-1.25+.211*j,.115,.522,.049,graphite,.617,x,.021)
        if turret:
            bearing(side,1.456,-.197,1.318,.366,steel if cyl else paint)
        if '-P ' in name:
            x = side*.687
            jacket(-.094,3.528,.248,.243,carbon,.817,x,.049)
            tube(-1.819,1.872,.134,brass,x,.971)
            for y in (-1.473,.793):
                tube(y,y+.342,.172,chrome,x,.971)
    jacket(-.314,1.969,.874,.341,steel if cyl else ivory,.644,bevel=.098)
    for j in range(4):
        jacket(-.962+.271*j,.105,.56,.079,light if laser else black,.814)
    for i in range(count):
        x=(i-(count-1)/2)*(.395 if count>2 else .948)
        ring(x,0,[(.737,length-.78,r,graphite),(1.039,.478,1.228*r,nickel),
                  (length-.636,.568,r*1.246,steel),(length-.17,.159,r*1.302,nickel),
                  (length-.022,.074,r*.987,black),(length+.038,.045,r*.662,light if laser else dark)])
        if laser:
            n=4 if length<3.1 else 6
            for j in range(n):
                y=1.393+(length-2.06)*j/n
                tube(y,y+(length-2.06)*.519/n,r*1.148,chrome if j%2 else light,x)
            tube(length-.391,length-.243,r*1.286,light,x)
        elif count<3:
            tube(1.714,length-.804,r*1.107,chrome,x)
            for j in range(3):
                y=length-.581+.134*j
                tube(y,y+.068,r*1.266,carbon,x)
    if count>=3:
        for y in (1.43,2.644):
            jacket(y,.178,1.784,.723,steel,bevel=.084)


# Perfil de la ilustración, no del inventario. Cada par comparte su caja y raíles.
# Nombre abreviado, disposición, calibre visual, largo de la punta, carenado.
systems = {
    'Lightning':('par',.324,1.43,'riel'), 'Longbow':('solo',.433,2.13,'alas'),
    'Nova':('tres',.381,1.079,'caja'), 'Crossbow':('par',.47,1.674,'alas'),
    'Wasp':('seis',.237,.85,'caja'), 'Zephyr':('tres',.312,1.621,'riel'),
    'Hornet':('cuatro',.338,1.121,'caja'), 'AC-M':('solo',.846,1.573,'bunker'),
    'Thunderbolt':('par',.469,1.546,'riel'), 'Mangonel':('seis',.356,1.28,'bunker'),
    'Colonial Heavy':('par',.612,1.636,'caja'), 'Trebuchet':('solo',.721,2.194,'riel'),
    'Deluge':('delta',.501,1.498,'bunker'), 'Pegasus':('par',.541,2.001,'alas'),
    'Proton':('solo',.623,1.827,'caja'), 'Bereaver':('par',.343,1.309,'pinza'),
    'Long-Range':('solo',.384,2.266,'aleta'), 'Breach':('tres',.392,1.063,'hueso'),
    'Masher':('par',.425,1.642,'hueso'), 'Wyvern':('delta',.314,1.34,'pinza'),
    'Azazel':('tres',.314,1.716,'aleta'), 'Hydra':('seis',.268,1.014,'manto'),
    'Cylon Nuclear':('solo',.809,1.695,'manto'), 'Medium Support':('tres',.373,1.258,'pinza'),
    'Punisher':('solo',.574,1.833,'hueso'), 'Cylon Heavy':('vertical',.501,1.423,'manto'),
    'Eviscerator':('solo',.702,2.214,'aleta'), 'Saturation':('rombo',.443,1.561,'manto'),
    'Basestar':('par',.526,2.183,'pinza'), 'Concussion':('cuatro',.351,1.073,'hueso'),
}


def launcher(name):
    code, = [k for k in systems if k in name]
    layout,r,nose,style = systems[code]
    cyl = name.startswith(('Cylon','Concussion'))
    fixed = ' Tube ' in name
    rack = style in ('caja','bunker','manto') or layout in ('delta','vertical','cuatro','seis')
    main = chrome if cyl else ivory
    color = stripe(name) if '(' in name else ruby
    jacket_color = graphite if cyl else red
    slots = {
        'solo':[(0,0)],'par':[(-1,0),(1,0)],'vertical':[(0,-1),(0,1)],
        'tres':[(-2,0),(0,0),(2,0)],'delta':[(-1,-.74),(1,-.74),(0,1.04)],
        'cuatro':[(x,z) for x in (-1,1) for z in (-1,1)],
        'seis':[(x,z) for x in (-2,0,2) for z in (-1,1)],
        'rombo':[(-1.47,0),(1.47,0),(0,-1.47),(0,1.47)]}[layout]
    step = 1.309*r+.078
    w = max(x for x,z in slots)*step+1.247*r
    low = min(z for x,z in slots)*step-1.184*r
    top = max(z for x,z in slots)*step+1.184*r
    m.angle, m.height = (.391 if rack else .147), 1.651
    if rack:
        frente(-9,9.247,8.631,.464)
    # Patines planos para el anclaje al casco y pasador de conexión posterior.
    jacket(-.091,3.925,2*w+.794,.464,carbon,low-.136,bevel=.117)
    jacket(-1.732,.556,2*w+.553,top-low+.421,graphite,(top+low)/2,bevel=.112)
    for s in (-1,1):
        jacket(-.136,4.566,.267,.226,nickel,low-.416,s*.74*w)
        jacket(.787,1.001,.281,.24,jacket_color,low-.413,s*.74*w)
    if fixed:
        jacket(-2.1,.419,2*w+.777,top-low+.49,steel,(low+top)/2,bevel=.093)
        jacket(-2.32,.087,w*1.184,.312,black,(low+top)/2)
        for j in range(3):
            jacket(-2.382,.109,.197,.127,color,(low+top)/2,(j-1)*w*.271)
    for a,b in slots:
        x,z = a*step,b*step
        y = (1.896 if rack else 2.469)+(.327 if layout in ('tres','delta') and not a else 0)
        if rack:
            end = y-r*.848
            for start,stop,sz,mat in [(-1.785,.087,1.318,steel),(.077,end-.384,1.32,main),
                    (end-.386,end-.191,1.337,ruby if cyl else red),(end-.185,end,1.316,graphite)]:
                missile_skin(x,z,[(start,r*sz),(stop,r*sz)],mat,8 if cyl else 6)
            tube(end-.015,end+.055,1.118*r,nickel,x,z)
            tube(end+.043,end+.099,1.038*r,black,x,z)
        else:
            jacket(.087,3.942,r*1.824,.234,steel,z-r*.947,x,.052)
            ring(x,z,[(-2.27,y+2.22,r,main),(-2.419,.531,r*1.131,graphite),
                      (-2.463,.085,.878*r,black),(-2.492,.054,.602*r,ruby if cyl else nickel),
                      (-2.516,.047,.391*r,dark),(-1.321,.343,1.179*r,jacket_color),
                      (.129,.397,1.148*r,steel),(.573,.153,1.072*r,carbon)])
            for t in (-1,1):
                tube(-.926,1.943,.074,nickel,x+t*r*1.091,z-.163)
            vane(x,z,[(-1.615,.932*r),(-2.237,r+.611),(-1.743,r+.599),(-.41,.948*r)],graphite if cyl else red)
        if code in ('Proton','Concussion'):
            tube(y-.94*r,y,r,ruby,x,z)
            missile_skin(x,z,[(y,r),(y+.371*nose,.898*r),(y+nose,.021)],nickel)
        else:
            morro(payload(name),x,z,y,r,nose,graphite if cyl else ivory,chrome if cyl else red)
    for s in (-1,1):
        if cyl:
            h=m.height+low+.425
            tail={'pinza':.69,'aleta':1.319,'manto':.264,'hueso':.351}[style]
            tip=2.947 if style=='pinza' else 1.896
            pod(s,[(-2.716,h+.381,.022,.035,w+tail),(-1.734,h+.11,.492,.424,w+.291),
                   (-.394,h+.193,.512,.567,w+.322),(.976,h+.359,.423,.488,w+.381),
                   (tip,h+.742,.022,.033,w+.094)],chrome,.227)
            crescent(s,[(-2.32,h+.487,.025,.024,w+tail*.784),(-1.561,h+.536,.163,.144,w+.467),
                        (.131,h+.769,.189,.133,w+.526),(1.678,h+.792,.013,.014,w+.384)],ruby)
            if style in ('hueso','manto'):
                for i in range(3 if style=='hueso' else 2):
                    y=-1.083+.462*i
                    crescent(s,[(y-.927,h+.434,.031,.059,w+.967),(y-.357,h+.391,.203,.217,w+.649),
                                (y,h+.561,.164,.232,w+.173),(y+.397,h+.784,.017,.033,w-.078)],nickel)
        else:
            x=s*(w+.194)
            jacket(-.163,3.397,.435,.844,ivory,low+.234,x,.11)
            jacket(.772,.299,.462,.867,red,low+.234,x,.071)
            for i in range(4):
                jacket(-1.312+.219*i,.123,.052,.491,graphite,low+.259,x+.218*s,.013)
            if style=='alas':
                vane(x,low+.29,[(-1.497,.15),(-2.019,1.271),(-1.417,1.206),(.75,.171)],nickel,s*1.248)
            elif style=='bunker':
                jacket(-.419,2.716,.426,top-low+.289,ivory,(low+top)/2,x,.149)
                jacket(.18,.416,.462,top-low+.316,red,(low+top)/2,x,.061)
            else:
                tube(-1.363,1.579,.137,steel,x,low+.721)
                tube(.846,1.282,.159,red,x,low+.721)
    if rack:
        jacket(-.858,1.567,1.789*w,.315,graphite,top+.117,bevel=.084)
        for j in range(4):
            jacket(-1.396+.282*j,.137,1.387*w,.107,chrome if cyl else nickel,top+.284,bevel=.025)


def render(key):
    group, name = jobs[key]
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete()
    m.studio()
    m.scene.render.resolution_x = m.scene.render.resolution_y = 432
    m.scene.cycles.samples = 18
    m.scene.cycles.max_bounces = 3
    if group in ('ojivas','cargadores'):
        municion(name)
    elif group in ('laseres','mineria','autocanones'):
        cannon(name)
    else:
        launcher(name)
    encuadrar()
    cam = m.scene.camera.data
    # Dos franjas para el nombre y el indicador de equipo instalado.
    scale = .803
    cam.ortho_scale *= .88/scale
    cam.shift_x *= scale/.88
    cam.shift_y = cam.shift_y*scale/.88+.018
    m.scene.render.filepath = str(HERE/'maestros'/(key+'.png'))
    bpy.ops.render.render(write_still=True)


if __name__ == '__main__':
    for key,(group,_) in jobs.items():
        if not m.ARGS or group in m.ARGS or key in m.ARGS:
            render(key)

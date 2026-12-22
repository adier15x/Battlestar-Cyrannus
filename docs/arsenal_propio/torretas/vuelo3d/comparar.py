"""Comparación sin conexión a partir de dos ejecuciones de banco42.py."""
from pathlib import Path
from collections import Counter
from base64 import b64encode
from io import BytesIO
import sys
import json
from PIL import Image, ImageChops
from math import hypot

here=Path(__file__).resolve().parent
repo=here.parents[3]
old,new,out=map(Path,sys.argv[1:4])
out.mkdir(exist_ok=True)
jobs=json.loads((here.parents[1]/'recursos.json').read_text())
files={j['id']:r for r,j in jobs.items() if j['method']=='store'}
names={n:(g,k) for g,n,k in [row.split('\t') for row in (here/'catalogo.tsv').read_text().splitlines()]}
marks=('PUERTO','CASO','BOCA','SALVA','CARGA','FABRICA','FALLOS')
def rows(folder):
    return [r.split(',') for r in (folder/'log').read_text().splitlines() if r.partition(',')[0] in marks]
log=rows(new)
assert log==rows(old) and log[-1]==['FALLOS','0']
print(Counter(r[0] for r in log))
assert len(names)==71
for name,(group,key) in names.items():
    if group=='especial':
        tests=[r for r in log if r[0]=='CASO' and r[3]==name]
        assert all(float(r[11])<.001 for r in tests)
        if key=='remos':
            assert all(int(r[14])==1 for r in tests)
        angles={r[4] for r in tests}
    else:
        tests=[r for r in log if r[0]=='BOCA' and '-'+name+'-' in r[1]]
        assert all(float(r[2])<.001 for r in tests)
        angles={r[1].split('-')[-1] for r in tests}
    assert angles=={'0','45','90','180','270'},name

def uri(im):
    buf=BytesIO()
    im.save(buf,'PNG')
    return 'data:image/png;base64,'+b64encode(buf.getvalue()).decode()

def item(route,j):
    name=j['id']
    g,key=names[name]
    if g=='especial':
        stem=key+'-0'
        hull=next(r[2] for r in log if r[0]=='CASO' and r[1]==stem+'-0')
    else:
        stem=next(p.name[:-len('-0-reposo.ppm')] for p in (new/'raw/normal').glob('*-'+name+'-0-reposo.ppm'))
        hull=stem.removesuffix('-'+name)
    src=files.get(name,'outfit/cyrannus_expansion/industrial_remos')
    shop=Image.open(repo/'images'/(src+'@2x.png')).convert('RGBA')
    shop=shop.crop(shop.getbbox())
    shop.thumbnail((205,180),Image.Resampling.LANCZOS)
    kind={'ballistic':'Cañones','missile':'Misiles','beam':'Láseres','tractor':'Industriales','mining':'Industriales'}[j['kind']]
    if j['faction']=='Industrial' or key=='undertow':
        kind='Industriales'
    title=j['chassis'].replace(' Cannon Battery','').replace(' Industrial','').replace(' Medium','').replace(' Heavy','') if j['kind']=='ballistic' else j['chassis'].replace(' Battery','').replace(' Turret','')
    if key=='remos':title='Tractora Remos'
    if key=='undertow':title='Extractora Undertow'
    shots=[]
    for angle,tag in [(0,'reposo'),(45,'giro'),(45,'uso' if g=='especial' else 'disparo'),(0,'normal')]:
        pair=[]
        for d in [old,new]:
            file=d/'raw'/('normal' if tag=='normal' else '.')/(stem+f'-{angle}-'+('reposo' if tag=='normal' else tag)+'.ppm')
            a=Image.open(file)
            assert a.size==(128,128)
            pair.append(a.crop((28,28,100,100)) if tag!='normal' else a.copy())
        if tag=='reposo':
            assert ImageChops.difference(*pair).getbbox(),name
        shots.append([uri(a) for a in pair])
    # Medición conservadora hasta la esquina de cada píxel opaco.
    radii=[]
    for scale,suffix in [(1,''),(2,'@2x')]:
        a=Image.open(repo/'images'/(route+suffix+'.png'))
        radii.append(max(hypot(abs(x+.5-a.width/2)+.5,abs(y+.5-a.height/2)+.5)/scale/2
                         for y in range(a.height) for x in range(a.width) if a.getpixel((x,y))[3]>=128))
    if g=='especial':
        sep=min(float(r[10]) for r in log if r[0]=='CASO' and r[3]==name)
    else:
        sep=min(float(r[7]) for r in log if r[0]=='PUERTO' and '-'+name+'-' in r[1])
    assert 2*max(radii)<sep,(name,radii,sep)
    print(name,'%.3f %.3f'%(max(radii),sep))
    return dict(title=title,name=name,kind=kind,hull=hull,shop=uri(shop),shots=shots,stem=stem)
entries=[item(r,j) for r,j in jobs.items() if j['method']=='mount']
assert len(entries)==42
entries.sort(key=lambda e:(['Cañones','Misiles','Láseres','Industriales'].index(e['kind']),e['title']))
template=(here/'galeria.html').read_text()
(out/'Galeria-42.html').write_text(template.replace('/*DATOS*/',json.dumps(entries,ensure_ascii=False)))

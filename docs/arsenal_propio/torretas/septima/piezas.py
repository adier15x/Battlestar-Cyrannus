"""Píxeles nativos. Cada fila comienza en el borde izquierdo, mirando al norte."""
from pathlib import Path
from PIL import Image

CATALOGO = [line.split('\t') for line in Path(__file__).with_name('catalogo.tsv').read_text().splitlines()]
FICHAS = {name: stem for group, name, stem in CATALOGO if group != 'especiales'}
SEPTIMA = {name.removesuffix(' (Hull)').removesuffix(' (Shield)').replace('-P ', ' '): stem
           for name, stem in FICHAS.items()}
SEPTIMA['BSG Industrial Torreta tractora de estiba Remos'] = 'remos'

TONOS = dict(k='0b101c', a='33435c', s='7b94aa', c='cfdcec', w='fff4dc',
             t='f9ae29', b='94522b', r='ef3534', g='23ec86', l='59f5ff')
# Los dos raíles convergen sobre la única salida del juego.
LASER = {
    'BC': """
..crc..
.csksc.
.ck.ka.
.sk.ks.
.sa.as.
.sk.ks.
.ck.kc.
.ck.kc.
.sc.cs.
.cs.sa.
acsksca
sca.aks
cca.akc
sca.aks
acskcsa
kscrcak
.kscak.
..krk..
""",
    'G2Dual': """
..cgc..
.ackca.
.ck.ka.
.ck.ka.
.ck.ka.
.sk.ks.
.gk.kg.
.ak.ka.
.ck.ka.
.ck.ka.
.wskcw.
.wa.as.
kcsksak
cwakacs
wwsgscs
swakaca
ascgcak
kaskask
.kk.kk.
""",
    'R2': """
..krk..
..kwk..
..kck..
..kck..
..ksk..
..kwk..
..kck..
..ksk..
..kwk..
..kck..
..ksk..
..crc..
.kscsk.
.kwcak.
.wwask.
kwwrcck
.cwack.
.swack.
.kcsak.
..kak..
""",
    'R2Dual': """
..crc..
.ksksk.
.ck.ka.
.ck.ka.
.sk.ks.
.ck.ka.
.ck.ka.
.sk.ks.
.ck.ka.
.rk.kr.
.wk.ks.
.wk.ks.
cwc.sca
wwa.asa
cwrkrar
cwc.sca
kscscak
.kakak.
""",
    'R2Heavy': """
..krk..
..wca..
..wca..
.kscwk.
..wca..
..wca..
.kwcck.
..csa..
..wca..
.kwcck.
.cwask.
.wwrck.
kwwrcck
cwsksca
wwckcws
cwsrsca
cwckcsa
swckcaa
.wsaak.
.srkra.
.kk.kk.
""",
    'R4Dual': """
.....crrc.....
....cwkkcs....
....ws..sc....
....cs..sa....
....cs..sa....
....ws..sc....
....cs..sa....
....cs..sa....
....rs..sr....
....ws..sc....
....cs..sa....
...kwc..csk...
...cws..swa...
..cwwa..acsa..
..wwsk..kscs..
.swrak..karsk.
.cwscckksccsa.
kwcaskrrksacsk
swckacwwcakcsa
.cwsaskkaswca.
.awaak..kacsa.
..ask....kaa..
"""
}
MINERIA = {
    'col': """
......clc...
......wsk...
.....kwsk...
.....kwsk...
.....kwsk...
..ct..tba...
..ttk.csk...
.kcak.wsa...
.cttkcwcsak.
.wbsaatsctk.
.wtkasskawb.
.sckalckawb.
.ttkasskctb.
.kctkaaktak.
..swaakacs..
..kbk..kkk..
""",
    'cyl': """
......clc...
......csa...
......csa...
......rsa...
...c..csa...
..cs..csa...
.csk.acsa...
.srk.scsk.c.
.craacsk.ac.
.kscccsksck.
..scalkaca..
..kcaskcrs..
...srkarka..
...acskck...
....kack....
.....kk.....
"""
}
REMOS = """
..tc...ll...ct..
..wt..klsk..tw..
..ctk..ca..ktc..
..ktb..ca..btk..
...ctk.cc.ktc...
...ktaaccaatk...
..sccsallascca..
..cwskkllkkscs..
..tsklkaaklkct..
..tbklaaaklkab..
..takklcclkkat..
..kscsakkascck..
...cwtcssctca...
....kttkkttk....
.....kk..kk.....
"""


def vuelo(name, size, offset):
    key = name.split()[0]
    if name.endswith('Remos'):
        rows, y = REMOS, 2
    elif 'Mining' in name:
        rows, y = MINERIA[name.split()[1]], 3
    else:
        rows, y = LASER[key], 2
    canvas = Image.new('RGBA', size)
    for j, row in enumerate(rows.strip().splitlines(), y):
        if len(row) != size[0]:
            raise ValueError((name, row, len(row)))
        for i, tone in enumerate(row):
            if tone != '.':
                canvas.putpixel((i, j), (*bytes.fromhex(TONOS[tone]), 255))
    origin = int(size[0]/2+offset[0]), int(size[1]/2-offset[1])
    if not canvas.getpixel(origin)[3] or y != origin[1]:
        raise ValueError('Revisar boca de ' + name)
    return canvas

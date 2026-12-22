"""Draw a schematic graph of a hypothetical catchment and six observation checks.

The network and verification sites are specified in data/catchment.json.
Coordinates are schematic SVG layout in points. No map or site photos are used.
"""
import argparse
import csv
import json
from pathlib import Path
import figures as f
from check import ROOT, check

N, S, B, R, T, L, W = f.ink, f.slate, f.blue, f.high_ink, f.sea, f.line, f.white
TINT = {'pair':'#e3f2ef','summary':'#e6f1fa','target':'#fcece1'}
INK = {'pair':T,'summary':B,'target':'#96401f'}
SEA, EDGE, SHORE = '#91d3e6', '#409bb7', '#d2e9eb'
THIN='#dbe6ec'
OCHRE='#ad602c'
TITLE='A freshwater network and the evidence needed to check its forecasts'
DESC=('Schematic catchment. Paired observations at a reservoir and in wells, '
      'different summaries at a flood gauge and a wastewater plant, and tests '
      'at a closed intake and on a swimming day distinguish alternative outcomes. '
      'All connections and numerical comparisons here are hypothetical.')


def load(folder):
    def read(key):
        with (folder/(key+'.csv')).open(encoding='utf-8',newline='') as stream:
            return list(csv.DictReader(stream))
    x=json.loads((ROOT/'data/catchment.json').read_text(encoding='utf-8'))
    check(x['status'].startswith('Hypothetical') and x['links']==dict(
          surface_water=['headwaters',1,3,5,'return_point',6],
          supply_when_open=[5,'supply'],supply_when_closed=['reserves','supply'],
          wastewater_return=['supply',4,'return_point'],paired_wells=[2,'shallow','deep']),
          'update the schematic for a different network')
    sites={s['number']:s for s in x['sites']}
    check(list(sites)==list(range(1,7)) and [s['input'] for s in sites.values()]==[
          'reservoir_decisions','a','b','c','d','trial_forecasts'], 'site order')
    pairs = read('contrasts')
    tab = {}
    for panel in 'abcd':
        rows=[r for r in pairs if r['panel']==panel]
        check([r['answer'] for r in rows]==['1','0'] and rows[0]['retained']==rows[1]['retained'],panel)
    for r in read('contrasts_readings'):
        tab.setdefault((r['panel'],r['case']),{}).setdefault(r['variable'],[]).append((r['index'],float(r['value'])))
    tab[1]={r['delivery']:r for r in read('reservoir_decisions')}
    check(tab[1]['late']['thursday']=='' and tab[1]['late']['tuesday_onset_by_deadline']=='Unresolved'
          and tab[1]['early']['tuesday_onset_by_deadline']=='Confirmed','scheduling deadline')
    tab[6]={r['scenario']:[int(s['full_high']) for s in read('trial_forecasts') if
            s['method']=='replay' and s['plan']=='MW' and s['scenario']==r['scenario']]
            for r in read('trial_decisions') if r['method']=='replay' and r['plan']=='MW'}
    return sites,tab


def tag(g, sites, n, x, y, label=None, fs=8, radius=6):
    rec=sites[n]
    c=INK[rec['group']]
    g.d(x,y,radius,c,W,.7)
    g.mid(x,y+2.45,str(n),7.25,W,True)
    if label is None: label=rec['name']
    g.t(x+radius+3,y+2.72,label,fs,c,True)


def arrow(g,x,y,angle=0,size=1,col=W):
    with g.group(transform=f'translate({x} {y}) rotate({angle}) scale({size})'):
        g.p('M-4 -3 L4 0 -4 3 -2.5 0Z',col)


def wave(g,x,y,n=3,col=EDGE):
    g.path('M'+str(x)+' '+str(y)+' q2.6 -1.7 5.2 0 t5.2 0'*n,col,.64)


def ellipse(g,x,y,rx,ry,fill,c=N,lw=.7):
    f.el(g.g,'ellipse',cx=x,cy=y,rx=rx,ry=ry,fill=fill,stroke=c,stroke_width=lw)


def pipe(g,path,colour,stop=False):
    g.path(path,W,4.9)
    g.path(path,colour,2.55,'2.4 2.9' if stop else None)


def supply(g, x, y, scale=1):
    with g.group(transform=f'translate({x} {y}) scale({scale})'):
        g.l(-18,0,20,0,N,.75)
        for left,ww,hh in [(-16,9,12),(-8,11,22),(3,7,15),(10,8,9)]:
            g.rect(left,-hh,ww,hh,'#e0ebec',N,.78)
            g.rect(left+ww-2.1,-hh,1.8,hh,'#91b6c2')
            for u in range(left+2,left+ww-2,3):
                for v in range(-hh+3,-2,4):
                    g.rect(u,v,1.5,1.9,S)


def tank(g,x,y,sz):
    with g.group(transform=f'translate({x} {y}) scale({sz})'):
        g.p('M-10 -4v-13h20v13C10 1 -10 1 -10 -4Z','#e6f3f6',S,.85)
        g.p('M-9.2 -9q4 -1.5 9 0t9 0v4.7C9 0 -9.2 0 -9.2 -4.3Z',SEA)
        ellipse(g,0,-17,10,3.4,W,S,.8)
        g.path('M4 -12v7 M7 -12v7 M4 -10h3 M4 -7h3',S,.65)


def settler(g,x,y,sz=1):
    with g.group(transform=f'translate({x} {y}) scale({sz})'):
        g.p('M-11 0 v4 C-10 11 10 11 11 4 V0Z','#bad0d5',S,.85)
        ellipse(g,0,0,11,5.6,'#dcf1f0',S,.85)
        ellipse(g,0,0,8.2,3.85,'#8ecabd',T,.6)
        g.l(-8,-3.8,8,3.8,S,1)
        g.d(0,0,1.65,W,S,.8)


def groundwater(g):
    # A vertical section is drawn below two observation wells. No exchange is inferred.
    g.p('M8 111H173Q180 111 183 119L199 172Q200 178 194 178H8Z','#f5f0df')
    g.p('M8 125Q65 119 103 126T188 133L201 179H8Z','#d6ebec')
    g.p('M8 143Q30 147 95 141T193 150L195 157Q137 143 88 151T8 151Z','#c7bc9d')
    g.p('M8 166Q61 157 102 165T198 168L202 179H8Z','#b2dbe4')
    g.path('M8 111H173Q180 111 183 119',T,1.25)
    g.path('M8 125Q65 119 103 126T188 133',EDGE,.72,'3 2')
    g.path('M8 166Q61 157 102 165T198 168',EDGE,.6)
    for x,h in [(65,28),(105,61)]:
        g.rect(x-3.5,104,7,h+6,W,S,.92)
        g.rect(x-2.4,125,4.8,h-16,SEA)
        g.rect(x-5,103,10,3.4,S,r=.45)
        for yy in (h+101,h+104,h+107):
            g.l(x-3.5,yy,x+3.5,yy,N,.62)
        g.l(x-6.5,h+104,x-11,h+104,T,.72)
    g.t(13,134.3,'Shallow',7.15,T,True)
    g.t(71,160,'Deep',7.15,T,True)
    g.path('M87 161 L94 165',T,.7)


def system(g,sites):
    g.t(5,10,'a',9,N,True)
    g.t(20,10,'One hypothetical catchment',8.75,N,True)
    for x,col,label in [(227,EDGE,'River'),(290,B,'Water supply'),(400,T,'Wastewater')]:
        g.l(x,7.5,x+17,7.5,col,2)
        arrow(g,x+18,7.5,0,.95,col)
        g.t(x+26,10,label,7.6,S)
    g.l(6,17,504,17,N,.68)
    f.sample(g,157,7.5,True,.83,'sample-key')
    g.t(166,10,'Water test',7.6,S)
    with g.group('river-system'):
        # Water routing is schematic. Curved reaches join the topological nodes.
        for d,w in [
          ('M7 32Q16 34 17 43T31 54Q37 53 43 66',3.1),
          ('M7 73C13 65 22 69 30 54',1.9),
          ('M22 27Q19 42 17 43',1.1),
          ('M8 51Q15 49 18 44',1.1),
          ('M30 82Q40 78 46 69',1.6),
          ('M140 24C140 39 148 38 151 50S147 66 162 81',2.7),
          ('M157 30C160 40 151 40 151 50M128 36Q130 42 146 42',1.35),
          ('M212 167C211 153 231 151 233 125S243 107 253 97',2.15),
          ('M226 169Q225 153 217 151 M207 136Q218 130 227 141',1.2),
          ('M502 79Q492 93 478 95T457 125',2.3),
          ('M475 78Q472 90 483 95',1.4)]:
            g.path(d,SHORE,w+2.3)
            g.path(d,EDGE,w)
        # Storage reservoir, dam and depth instrument.
        lake='M36 59C41 53 50 55 54 58Q64 60 58 49C73 49 74 63 89 59C97 57 107 58 116 62L116 81Q104 88 88 82T62 82Q44 91 47 76C29 73 29 65 36 59Z'
        g.p(lake,'#c4e9f1',EDGE,1)
        g.p('M48 61Q70 65 79 63T116 66L116 78C88 82 84 72 67 77S55 72 44 68Z',SEA)
        g.p('M79 67L116 67V77L84 75Z','#56acc8')
        wave(g,44,68,2)
        g.l(85,50,85,76,N,1.05)
        g.d(85,61,2.3,T,W,.68)
        g.d(85,75,2.3,T,W,.68)
        g.rect(80,48,10,4.2,W,N,.75,r=.9)
        route='M115 72 C136 68 142 88 166 80 S188 59 210 66 C229 72 223 94 248 94 S286 73 304 84 S310 114 342 115 S367 86 394 101 S393 136 430 137'
        for color,w in [(SHORE,17.2),(EDGE,11.5),(SEA,10.1)]:
            g.path(route,color,w)
        for x,y,angle in [(139,76,23),(217,71,44),(278,85,-18),(329,113,13),(391,99,32),(415,135,20)]:
            arrow(g,x,y,angle,1.05,N)
        g.p('M112 57L121 60L122 83L112 86Z','#d8e2df',S,.9)
        for y in (61,67,73,79):
            g.l(112,y,119,y+1,S,.66)
        # Flood staff gauge
        g.rect(188,48,6.3,22.7,W,N,.85,r=.8)
        for i in range(7):
            g.l(188.4,50.6+i*2.78,191.2+(i%2)*2,50.6+i*2.78,R if i==4 else B,1.18 if i==4 else .8)
        g.p('M423 129C436 115 438 105 459 113C472 117 483 111 495 119C508 125 501 137 497 143C491 152 503 161 488 167Q470 172 452 164C439 155 426 166 421 150Q417 139 423 129Z','#c3eaf2',EDGE,1)
        g.p('M427 135C433 128 440 112 458 119C472 126 485 115 494 126C501 134 488 148 492 154T476 164Q452 153 438 153T427 135Z',SEA)
        wave(g,452,128,2)
        wave(g,465,140,2)
        wave(g,445,145,1)
        g.path('M430 156Q448 155 454 161T487 168','#e5c27c',4.1)
        g.l(461,163,461,146,N,1)
        g.p('M461 146l11 3.4 -11 3.4Z',OCHRE)
    with g.group('paired-wells'):
        groundwater(g)
    with g.group('supply-and-return'):
        # Closed intake, stored supply, use and return below the withdrawal.
        pipe(g,'M249 94V53H315',B,True)
        g.rect(242,91,14,5.8,W,N,.8,r=1)
        for x in (245,249,253):
            g.l(x,92.3,x,95.6,S,.8)
        g.d(249,70,6.2,W,R,1.05)
        g.path('M246 67l6 6M246 73l6 -6',R,1.4)
        pipe(g,'M287 45V53H326',B)
        arrow(g,307,53,0,1,B)
        tank(g,287,45,.89)
        g.t(264,24,'Reserves',7.45,S,True)
        supply(g,343,58)
        g.mid(343,70,'Water users',7.45,S,True)
        pipe(g,'M361 53H416',T)
        arrow(g,386,53,0,1.08,T)
        pipe(g,'M433 59V83H394V100',T)
        arrow(g,409,83,180,1.04,T)
        arrow(g,394,96,90,1,T)
        settler(g,421,50,.98)
        settler(g,444,50,.98)
        settler(g,432.5,59,1.03)
        g.l(248.9,100,248.9,111,B,.67)
        f.sample(g,401,83,True,.9,'effluent-test')
        f.sample(g,236,91,True,.9,'river-test')
        f.sample(g,298,53,True,.9,'supply-test')
        f.sample(g,450,153,True,.9,'beach-test')
        g.t(413,95,'Effluent',7.25,T)
    with g.group('site-names'):
        tag(g,sites,1,49,33)
        tag(g,sites,2,23,99)
        tag(g,sites,3,178,33)
        tag(g,sites,4,396,32)
        tag(g,sites,5,249,118)
        tag(g,sites,6,421,178)
        g.l(191,39,191,47,B,.6)
        g.l(85,39,85,48,T,.6)
        g.l(435,38,435,44,S,.6)
        g.t(260,132,'Closed during alert',7.35,S)


def point(g,x,y,k,r=2.45):
    if k==0: g.d(x,y,r,R,W,.5)
    elif k==1:
        g.p(f.pts([(x,y-r),(x+r,y),(x,y+r),(x-r,y)],True),W,T,1)
    else:
        g.rect(x-r,y-r,2*r,2*r,B,W,.5)


def series(g,xy,i):
    g.path(f.pts(xy),(R,T)[i],1.45,(None,'3.6 2')[i])


def evidence(g, sites, tab):
    g.l(6,190,504,190,N,.75)
    g.t(6,203,'b',9,N,True)
    g.t(20,203,'What to keep for each check',8.75,N,True)
    for k,(x,txt) in enumerate([(203,'Case I'),(284,'Case II'),(371,'Same reading')]):
        if k<2: series(g,[(x,200.5),(x+18,200.5)],k)
        point(g,x+9,200.5,k,2.68)
        g.t(x+23,203,txt,7.5,(R,T,B)[k],True)
    xs=[6.,174.,342.]
    for x,key,title in zip(xs,('pair','summary','target'),('Pair the readings','Choose the summary','Match time and place')):
        g.rect(x,209,162,18,TINT[key])
        g.rect(x,209,162,1.55,INK[key])
        g.mid(x+81,221.8,title,8.65,INK[key],True)
        g.l(x+1,311,x+161,311,INK[key],.52)
    for xx in (171,339): g.l(xx,230,xx,391,L,.53)

    with g.group('check-1'):
        x,y=xs[0],238
        tag(g,sites,1,x+6,y,'Stratification onset',8.05,5.5)
        days=['tuesday','wednesday','thursday']
        check([tab[1]['early'][k] for k in days]==['1']*3 and tab[1]['early']['decision_time']=='Friday morning','profiles')
        for i,k in enumerate(days):
            xx=x+57+i*33
            g.mid(xx,y+14,k[:3].title(),7.35,S)
            g.l(xx,y+24,xx,y+40,B,1.2)
            for yy in (y+24,y+40):
                point(g, xx, yy, 2, 2.77)
        g.t(x+2,y+26.4,'Surface',7.25,S)
        g.t(x+2,y+42.4,'Deep',7.25,S)
        g.l(x+138,y+10,x+138,y+47,S,.73,'2 2')
        g.mid(x+151,y+14,'Fri',7.3,S,True)
        g.d(x+151,y+31,6.3,W,N,.9)
        g.path(f.pts([(x+151,y+27),(x+151,y+31),(x+154,y+32.5)]),N,1)
        g.mid(x+81,y+62,'Three profiles by Friday morning',7.65,INK[sites[1]['group']],True)
    with g.group('check-2'):
        x,y=xs[0],322
        tag(g,sites,2,x+6,y,'Reversal in head difference',8.05,5.5)
        heads=[[v for _,v in tab['a',c]['daily_mean_head']] for c in ('I','II')]
        check(heads==[[10,9.9],[10,10.1]],'well readings')
        tx=x+46
        g.t(x+2,y+14.5,'Head (m)',7.3,S)
        for xx,lab in ((tx,'Shallow'),(x+117,'Deep')):
            g.mid(xx,y+49,lab,7.3,S)
        g.l(x+21,y+27,x+143,y+27,L,.65,'2 2')
        for k,head in enumerate(heads):
            yy=y+27-(head[1]-10)*128
            series(g,[(tx,y+27),(x+117,yy)],k)
            point(g,x+117,yy,k,2.65)
            g.t(x+125,yy+2.38,str(head[1]),7.5,(R,T)[k],True)
        g.t(tx-7,y+24,'10.0',7.5,B,True,'end')
        point(g,tx,y+27,2,2.9)
        g.mid(x+81,y+62,'Both heads on the same day',7.65,INK[sites[2]['group']],True)

    with g.group('check-3'):
        x,y=xs[1],238
        tag(g,sites,3,x+6,y,'Warning lead time',8.05,5.5)
        rec=[[(int(t),v) for t,v in tab['b', k]['stage_by_hour']] for k in ('I','II')]
        check([max(rows, key=lambda r:r[1]) for rows in rec]==[(10,4.0)]*2,'same crests')
        scale=lambda v:y+40-(v-2)*14
        at=lambda h:x+27+(h-6)*24.2
        for v in [3,4]:
            yy=scale(v)
            g.t(x+21,yy+2.3,f'{v} m',7.3,S,False,'end')
            g.l(at(6),yy,at(11),yy,S if v==3 else THIN,.57,'2 2' if v==3 else None)
        # Label the warning, both crossings and the common peak.
        for hh in (6,7,9,10):
            colour = {7:R,9:T}.get(hh,S)
            g.mid(at(hh),y+49,f'{hh:02}:00',7.25,colour,hh in (7,9))
        for k,rows in enumerate(rec):
            clr=(R,T)[k]
            t=min(t for t,v in rows if v>=3)
            check(t==[7,9][k], 'first crossing')
            g.l(at(t),scale(3),at(t),scale(2),clr,.74,'2 2')
            series(g,[(at(h),scale(v)) for h,v in rows],k)
            point(g,at(t),scale(3),k,2.55)
            if k==0: g.t(at(t)-3,scale(3)-5,f'{t-6} h',7.4,clr,True,'end')
            else: g.t(at(t)+5,scale(3)+10,f'{t-6} h',7.4,clr,True)
        point(g,at(10),scale(4),2,2.7)
        g.mid(x+81,y+62,'First time the river reaches 3 m',7.65,INK[sites[3]['group']],True)
    with g.group('check-4'):
        x,y=xs[1],322
        tag(g,sites,4,x+6,y,'Ammonium in effluent',8.05,5.5)
        vals=[[v for _,v in tab['c',k]['ammonium_N_by_hour']] for k in ('I','II')]
        check(all(len(r)==24 and abs(sum(r)-24)<1e-8 for r in vals),'equal means')
        left=x+15
        px=lambda t:left+t*5.9
        py=lambda v:y+45-10.4*v
        g.t(x+1,y+14,'mg N/L',7.3,S)
        g.t(x+10,py(2)+2.1,2,7.3,S,False,'end')
        g.l(left,py(2),px(23),py(2),S,.62,'2 2')
        for i,r in enumerate(vals):
            series(g,[(px(t),py(v)) for t,v in enumerate(r)],i)
            j=r.index(max(r)) if i==0 else 19
            point(g,px(j),py(r[j]),i,2.5)
            g.t(px(j)+4.6,py(r[j])-1.4,f'{r[j]:.1f}',7.4,(R,T)[i],True)
        for t in (0,6,12,18,23):
            g.mid(px(t),y+49,f'{t:02}:00',7.3,S)
        g.mid(x+81,y+62,'Highest hourly reading',7.65,INK[sites[4]['group']],True)
    with g.group('check-5'):
        x,y=xs[2],238
        tag(g,sites,5,x+6,y,'Detection during closure',8.05,5.5)
        river=[[int(v) for _,v in tab['d',k]['river_by_check']] for k in ('I','II')]
        supply=[[int(v) for _,v in tab['d',k]['supply_by_check']] for k in ('I','II')]
        check(supply==[[0]*5]*2 and [sum(r) for r in river]==[2,0],'intake checks')
        for i,(lab,row) in enumerate([('River',river[0]),('River',river[1]),('Reserves',supply[0])]):
            yy=y+15+i*14
            if i==2:g.rect(x,yy-6,162,12,TINT['summary'])
            point(g,x+6,yy,i,2.3)
            g.t(x+13,yy+2.35,lab,7.35,(R,T,B)[i],True)
            for j,v in enumerate(row):
                xx=x+65+j*21.75
                if v:g.d(xx,yy,5.7,R)
                g.mid(xx,yy+2.9,'+' if v else '−',9.5,W if v else (R,T,B)[i],True)
        g.mid(x+81,y+62,'River water at the intake',7.65,INK[sites[5]['group']],True)
    with g.group('check-6'):
        x,y=xs[2],322
        tag(g,sites,6,x+6,y,'A missed exceedance',8.05,5.5)
        check(tab[6]=={'High Tuesday':[0,1,0],'Low Tuesday':[0,0,0]},'swim-day comparison')
        g.rect(x+70,y+6.4,42,45.3,'#fcf0e7')
        for j,day in enumerate(('Mon','Tue','Wed')):
            g.mid(x+43+j*48,y+15,day,7.35,(S,R,S)[j],j==1)
        for i,row in enumerate([tab[6][k] for k in ('High Tuesday','Low Tuesday')]):
            yy=y+28+i*14
            point(g,x+7,yy,i,2.55)
            for j,v in enumerate(row):
                g.mid(x+43+j*48,yy+2.42,'High' if v else 'Low',7.75,R if v else (T if j==1 else B),j==1)
        g.mid(x+81,y+62,'Sample on the morning of the swim',7.65,INK[sites[6]['group']],True)


def catchment_figure(folder):
    sites, tab=load(folder)
    g=f.Canvas(393,TITLE,DESC)
    with g.group('water-network'):
        system(g,sites)
    with g.group('evidence-needed'):
        evidence(g,sites,tab)
    return g


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--tables',type=Path,default=ROOT/'tables')
    parser.add_argument('--out',type=Path,default=ROOT/'new figures')
    parser.add_argument('--dpi',type=int,default=600)
    args=parser.parse_args()
    args.out.mkdir(exist_ok=True,parents=True)
    catchment_figure(args.tables).save(args.out,1,args.dpi)

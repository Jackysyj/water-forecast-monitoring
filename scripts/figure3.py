"""Draw the beach and reservoir decision examples using the recomputed tables."""
import argparse,csv
from pathlib import Path
import figures as f
from check import check
ROOT=Path(__file__).resolve().parents[1]
DAYS=('Monday','Tuesday','Wednesday')
MW,MT='MW','MT'
ARCHIVE,REPLAY='archive','replay'
ICE='#eaf3fa'
WARN='#92421c'
COOL='#e5f3ef'
WARM='#fff1e6'
SCENARIOS=['High Tuesday','Low Tuesday']
TITLE="The observations that let a manager act in time"
DESC=("A hypothetical Beach swim on Tuesday. Both forecasts predict low counts. "
      "A shared miss that morning calls for daily testing on Monday to Wednesday of the following week. "
      "With tests on Monday and Wednesday, a high and a low Tuesday produce identical evidence. "
      "With tests on Monday and Tuesday the two cases give different decisions, matching the full record. "
      "In the high Tuesday case, a report hidden after the fact leaves a clue in Wednesday's old forecast. "
      "Not taking the sample removes the clue. "
      "In a separate hypothetical reservoir example, Thursday completes a three-day density sequence. "
      "If that last pair of readings arrives after staffing decisions on Friday, the missed onset "
      "cannot be established by the deadline.")
def keyed(tables, name, columns):
    """Do not let ordering or a duplicate key select a plotting value."""
    with (tables / (name + '.csv')).open(encoding='utf-8', newline='') as src:
        reader = csv.DictReader(src)
        index = {}
        for row in reader:
            key = tuple(row[c] for c in columns)
            check(key not in index, (name, 'duplicate', key))
            index[key] = row
        return index


def label(v):
    return {'1': 'High', '0': 'Low', '': 'Omitted'}[v]


def color(v):
    return {'1': f.high_ink, '0': f.ink, '': f.slate}[v]


def arrow(g, x1, x2, y, color, dashed=False, name=None):
    """A route carries one source or decision forward, never a numeric scale."""
    with g.group(name):
        g.l(x1, y, x2 - 2.5, y, color, .92, '2.7 2' if dashed else None)
        g.p(f.pts([(x2, y), (x2 - 4.25, y - 2), (x2 - 4.25, y + 2)], True), color)


def clock(g, x, y, name, z=1):
    with g.group(name, transform=f'translate({x} {y}) scale({z})'):
        g.d(0, 0, 5.35, f.white, f.blue, .95)
        g.path('M-4.2 0h.7M4.2 0h-.7M0 4.2v-.7', f.blue, .78)
        g.path('M0 0v-4.15', f.ink, .86, id=name + '-minute')
        g.path('M0 0v-2.75', f.ink, 1.5, id=name + '-hour')
        g.d(0, 0, .96, f.blue)


def report(g, x, y, crossed):
    """A crossed report denotes withholding an existing laboratory result."""
    with g.group(transform=f'translate({x} {y})'):
        if crossed:
            g.p('M-5.2 -7.3H1L5.2 -3.1V7.3H-5.2Z', f.white, f.slate, .85)
            g.path('M1 -7.3V-3.1H5.2M-2.9 -1H2.9M-2.9 1.5H2.9M-2.9 4H.8', f.slate, .78)
        else:
            f.sample(g, 0, 0, True, 1)
        g.path('M-6.6 6.8L6.6 -6.8', f.white, 2.5)
        g.path('M-6.6 6.8L6.6 -6.8', f.high_ink, 1.38)


def swimmer(g,x,y):
    with g.group('group-swim', transform=f'translate({x} {y})'):
        g.d(5,-3,2.45,f.sea)
        g.path('M-7 2L0-1L-4-5L-8-3',f.sea,1.8)
        g.path('M0-1L4 1',f.sea,2)
        g.path('M-10 3q2 -1.9 4 0t4 0t4 0t4 0t4 0M-10 6q2 -1.9 4 0t4 0t4 0t4 0t4 0',f.blue,1.05)

def weather(g,x,y):
    with g.group('weather',transform=f'translate({x} {y})'):
        g.d(2,-2,3.25,f.gold,f.slate,.6)
        g.path('M2-7v-1M6-6l1-1M7-2h1M-2-6l-1-1',f.slate,.8)
        g.p('M-6 4a2.6 2.6 0 0 1 -.4-5a4 4 0 0 1 7.9.4a2.6 2.6 0 0 1 .6 5Z',f.white,f.blue,1)
        g.path('M-5 6l-.6 1M-2 6l-.6 1M1 6l-.6 1',f.blue,.85)

def forward(g,x,y):
    with g.group('carry',transform=f'translate({x} {y})'):
        g.path('M-8 2.5q2.2-6 10-6h2',f.blue,1.6)
        g.path('M1-7l3.5 3.5L1 0',f.blue,1.4)
        g.d(4,4,1.5,f.sea)
        g.d(-2,4,1.5,f.blue)

def compare(g,rows,dec):
    g.t(6,13.4,'a',8.7,f.ink,True,id='panel-a')
    swimmer(g,30,10.4)
    g.t(46,13.4,'Beach swim on Tuesday',8.25,f.ink,True)
    weather(g,195,10.5)
    g.t(208,13.4,'Weather model',7.7,f.slate)
    forward(g,348,10.5)
    g.t(362,13.4,'Carry-forward rule',7.7,f.slate)
    for j,k in enumerate(('weather_high','carried_high')):
        values={rows[case,plan,REPLAY,'Tuesday'][k] for case in SCENARIOS for plan in (MW,MT)}
        check(values=={'0'},'Tuesday forecasts')
        x=(278,444)[j]
        g.rect(x,3.5,31,14,ICE,r=2)
        g.mid(x+15.5,13.4,label(values.pop()),8,f.blue,True,id='tue-pred-'+str(j))
    g.l(6,21,504,21,f.muted,.62)
    clock(g,12.5,32,'thurs',.9)
    g.t(22,34.8,'Thursday noon',7.55,f.ink,True)
    g.t(85,34.8,"Set next week’s testing schedule",7.5,f.slate)
    f.sample(g,365,32,True,.77,'available')
    g.t(373,34.8,'Test result',7.25,f.slate)
    f.sample(g,434,32,False,.98,'absent')
    g.t(441,34.8,'Test omitted',7.25,f.slate)
    for n,plan in enumerate(('all',MW,MT)):
        x=6+n*168
        g.rect(x,42,162,17,(f.ink,'#fbe5d6','#ddf0eb')[n])
        g.mid(x+81,53.7,('Full trial record','Monday and Wednesday','Monday and Tuesday')[n],
              7.8,(f.white,WARN,f.sea)[n],True,id='plan-'+plan)
        for k,d in enumerate(('Mon','Tue','Wed','Next week')):
            g.mid(x+[15,44,73,130][k],69.9,d,7.1,f.slate,k==1)
        g.l(x,74,x+162,74,f.line)
        for j,case in enumerate(SCENARIOS):
            prefix=plan+'-'+str(j)
            p=MW if n==0 else plan
            decision=dec[case,p,REPLAY]['retained' if n else 'full']
            y=86+j*30
            if n:g.rect(x,y-10.6,162,21.4,COOL if n==2 else WARM,r=1.0)
            for k,d in enumerate(DAYS):
                row=rows[case,p,REPLAY,d]
                v=row['retained_high' if n else 'full_high']
                xx=x+15+29*k
                f.sample(g,xx-8.4 if v else xx,y-.2,bool(v),.79 if v else 1.04,prefix+'-vial-'+str(k))
                if v:g.mid(xx+4,y+2.45,label(v),7.2,color(v),bool(k==1 or v=='1'),id=prefix+'-result-'+str(k))
            arrow(g,x+89,x+98,y,(f.slate,WARN,f.sea)[n],name=prefix+'-arrow')
            g.mid(x+130,y+2.55,decision,7.65,(f.ink,WARN,f.sea)[n],True,id=prefix+'-action')
        g.l(x,101,x+162,101,f.line)
    g.l(6,132,504,132,f.muted,.70)

def mechanism(g,rows,dec):
    g.t(6,146,'b',8.7,f.ink,True,id='panel-b')
    g.t(20,146,'Monday and Wednesday tests, Tuesday high',8.1,f.ink,True)
    g.t(504,146,'Both reviews omit Tuesday’s report',7.45,f.slate,False,'end')
    g.l(6,152,504,152,f.line)
    for i,(x,txt) in enumerate([(64,'Tuesday'),(189,'Latest test used'),(308,'Wednesday carry-forward forecast'),(452,'Thursday noon')]):
        g.mid(x,164,txt,7.4,f.slate,id='time-heading-'+str(i))
    clock(g,414,161.2,'clock-b',.75)
    g.rect(258,170,100,63,ICE,r=1.2,id='wednesday-field')
    for i,mode in enumerate((ARCHIVE,REPLAY)):
        row=rows[SCENARIOS[0],MW,mode,'Wednesday']
        d=dec[SCENARIOS[0],MW,mode]
        y=184+34*i
        prefix='timing-'+mode+'-'
        col=f.blue if i else WARN
        report(g,16,y,not i)
        g.t(30,y-1.2,'Skip the test' if i else 'Hide the report only',7.55,f.ink,True,id=prefix+'method')
        g.t(30,y+9,'Proposed schedule' if i else 'Incorrect replay',7.2,col,False,id=prefix+'type')
        for j,(x1,x2) in enumerate(((119,143),(226,252),(364,388))):
            arrow(g,x1,x2,y,col,not i,prefix+'arrow-'+str(j))
        f.sample(g,159,y,True,1,prefix+'sample')
        src=row['source']
        value=label(row['carried_high'])
        g.t(170,y-1.4,src,7.6,f.ink,True,id=prefix+'source')
        g.t(170,y+9,value,7.55,color(row['carried_high']),True,id=prefix+'value')
        g.mid(308,y-1.5,value,8,color(row['carried_high']),True,id=prefix+'forecast')
        g.mid(308,y+9,'Recomputed' if i else 'Old forecast',7.25,f.blue,id=prefix+'version')
        g.mid(450,y-1.4,'No Tuesday result' if i else 'Appears resolved',7.55,col,True,id=prefix+'status')
        g.mid(450,y+9,'Unresolved' if i else 'Daily',7.35,f.ink,id=prefix+'decision')
        check(d['retained']==('Unresolved' if i else 'Daily'),'review outcomes')
    g.l(6,201,504,201,f.line)

def depth_pair(g,x,y,value,ident):
    """Two linked points represent a near-surface and a deep observation."""
    with g.group(ident,transform=f'translate({x} {y})'):
        open_pair = value == ''
        c = f.slate if open_pair else (f.sea if value=='1' else f.blue)
        g.rect(-6.4,-8.1,12.8,16.2,f.white if open_pair else ICE,r=1.1)
        g.path('M-5 -6 Q-2.5 -7.5 0 -6 T5 -6',c,.69)
        g.l(0,-3.6,0,5,c,.83,'1.2 1.4' if open_pair else None)
        for yi in (-3.5,5):
            g.d(0,yi,1.55,f.white if open_pair else c,c,.73)

def reservoir(g,tables):
    by=keyed(tables,'reservoir_decisions',('delivery',))
    check(set(by)=={('early',),('late',)},'early / late')
    g.l(6,237,504,237,f.muted,.74)
    g.t(6,251,'c',8.7,f.ink,True,id='panel-c')
    g.t(20,251,'Reservoir stratification',8.1,f.ink,True)
    g.t(148,251,'Monday forecast',7.5,f.slate)
    g.rect(209,240.6,49,14,ICE,r=1.7)
    g.mid(233.5,250.8,'No onset',7.8,f.blue,True)
    g.mid(307,251,'Density criterion',7.5,f.slate,True)
    clock(g,365,248.3,'clock-c',.83)
    g.t(376,251,'Friday morning',7.55,f.ink,True)
    g.t(435,251,'Assign crews',7.45,f.slate)
    g.l(6,258,504,258,f.line)
    g.mid(54,270,'Thursday data',7.35,f.slate)
    g.mid(426,270,'Evidence of Tuesday onset',7.35,f.slate)
    xs=[125,185,245,305]
    days=['monday','tuesday','wednesday','thursday']
    for j,day in enumerate(days):
        g.mid(xs[j],270,day.title(),7.4,f.slate,j>0)
    g.l(6,275,504,275,f.line)
    g.l(347,262,347,329,f.slate,.78,'2 2')
    for i,k in enumerate(['early','late']):
        y=288.5+i*27
        row=by[(k,)]
        check(row['monday_forecast_onset']=='0' and row['full_record_tuesday_onset']=='1','forecast / outcome')
        check(row['decision_time']=='Friday morning','clock')
        c= f.sea if i==0 else WARN
        g.rect(6,y-9.5,93,19,COOL if i==0 else WARM,r=1.0)
        g.mid(52.5,y+2.45,('On time','Late')[i],7.7,c,True,id='link-'+k)
        for j,day in enumerate(days):
            v=row[day]
            depth_pair(g,xs[j]-10,y,v,f'profile-{k}-{day}')
            txt={'0':'Below','1':'Met','':'Due later'}[v]
            g.t(xs[j]-.9,y+2.5,txt,7.45,{'0':f.blue,'1':f.sea,'':WARN}[v],v=='1')
        arrow(g,354,375,y,c)
        g.mid(436,y+2.7,row['tuesday_onset_by_deadline'],8,c,True,id='known-'+k)
    g.l(6,302,504,302,f.line)


def decision_figure(tables):
    rows=keyed(tables,'trial_forecasts',('scenario','plan','method','day'))
    dec=keyed(tables,'trial_decisions',('scenario','plan','method'))
    check(len(rows)==18 and len(dec)==6, 'two contrasting cases')
    g=f.Canvas(330,TITLE,DESC)
    compare(g,rows,dec)
    mechanism(g,rows,dec)
    reservoir(g,tables)
    return g

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--tables',type=Path,default=ROOT/'tables')
    parser.add_argument('--out',type=Path,default=ROOT/'new figures')
    parser.add_argument('--dpi',type=int,default=600)
    args=parser.parse_args()
    args.out.mkdir(exist_ok=True,parents=True)
    decision_figure(args.tables).save(args.out,3,args.dpi)

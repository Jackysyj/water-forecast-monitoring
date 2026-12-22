"""Draw all three figures, or select one with --only. The Edgewater panel is drawn here.

Set FIGURE_FONTS to a directory with Arial regular and bold if needed.
All SVG distances and font sizes are in points at the final width of 180 mm.
"""
import argparse
import subprocess
import sys
import tempfile
import io
import os
import xml.etree.ElementTree as ET
from contextlib import contextmanager
from functools import lru_cache
from pathlib import Path

import resvg_py
from PIL import Image, ImageFont
from check import compute, check

W=180*72/25.4
ink = '#123146'
slate = '#36596c'
muted = '#627c89'
line = '#b5cad2'
sea = '#006267'
blue = '#135a8e'
rust = '#ba4927'
high_ink = '#ac3f21'
gold = '#f6c66d'
peach = '#fff1e8'
white = '#ffffff'
LIGHT_BLUE = '#edf3f8'
LIGHT_PINK = '#fff4ed'
WARNING = '#914118'
NS='http://www.w3.org/2000/svg'
ET.register_namespace('',NS)

def num(v):
    if isinstance(v,float):
        return f'{v:.6f}'.rstrip('0').rstrip('.')
    return str(v)

def pts(pairs,close=False):
    return 'M'+' L'.join(num(x)+' '+num(y) for x,y in pairs)+('Z' if close else '')

def el(parent,tag,**attrs):
    return ET.SubElement(parent,'{'+NS+'}'+tag,
        {k.replace('_','-'):num(v) for k,v in attrs.items() if v is not None})

def fontfile(bold):
    files=['Arial Bold.ttf','arialbd.ttf'] if bold else ['Arial.ttf','arial.ttf']
    roots=[Path(os.environ.get('FIGURE_FONTS','.')),Path('/System/Library/Fonts/Supplemental'),
           Path('/Library/Fonts'),Path('C:/Windows/Fonts')]
    for root in roots:
        for name in files:
            if (root/name).is_file():
                return str(root/name)
    raise FileNotFoundError('Set FIGURE_FONTS to a folder with Arial and Arial Bold')

fonts=[fontfile(i) for i in (False,True)]

@lru_cache(maxsize=None)
def font(bold,size):
    return ImageFont.truetype(fonts[int(bold)],round(32*size))

class Canvas:
    def __init__(self,h,title,description):
        self.h=h
        self.boxes=[]
        self.r=ET.Element('{'+NS+'}svg',{
            'width':'180mm','height':f'{h*25.4/72:.8f}mm',
            'viewBox':f'0 0 {W:.9f} {h}','role':'img','aria-labelledby':'title desc',
            'stroke-linejoin':'round','stroke-linecap':'round'})
        el(self.r,'title',id='title').text=title
        el(self.r,'desc',id='desc').text=description
        self.g=self.r
        self.rect(0,0,W,h,white)

    @contextmanager
    def group(self,name=None,**kw):
        old=self.g
        self.g=el(old,'g',id=kw.pop('id',name),**kw)
        try:
            yield self.g
        finally:
            self.g=old

    def rect(self,x,y,w,h,c,s=None,lw=.6,r=None,**kw):
        return el(self.g,'rect',x=x,y=y,width=w,height=h,fill=c,
                  stroke=s,stroke_width=lw if s else None,rx=r,**kw)

    def p(self,d,c='none',s=None,lw=.6,**kw):
        return el(self.g,'path',d=d,fill=c,stroke=s,stroke_width=lw if s else None,**kw)

    def path(self,d,c=ink,lw=.6,dash=None,**kw):
        return self.p(d,'none',c,lw,stroke_dasharray=dash,**kw)

    def l(self,x,y,a,b,c=ink,lw=.6,dash=None,**kw):
        return self.path(pts([(x,y),(a,b)]),c,lw,dash,**kw)

    def d(self,x,y,r,c,s=None,lw=.6,**kw):
        return el(self.g,'circle',cx=x,cy=y,r=r,fill=c,stroke=s,stroke_width=lw if s else None,**kw)

    def t(self,x,y,txt,size=7,c=ink,b=False,a='start',**kw):
        txt=str(txt)
        f=font(b,size)
        w=f.getlength(txt)/32
        x0=x-{'start':0,'middle':w/2,'end':w}[a]
        left,top,right,bottom=f.getbbox(txt,anchor='ls')
        box=(x0+left/32,y+top/32,x0+right/32,y+bottom/32)
        check(box[0]>.6 and box[2]<W-.6 and box[1]>.5 and box[3]<self.h-.5,('label outside',txt,box))
        for o,u in self.boxes:
            dx=min(box[2],o[2])-max(box[0],o[0])
            dy=min(box[3],o[3])-max(box[1],o[1])
            check(dx<-.28 or dy<-.28,('overlap',txt,u,box,o))
        self.boxes.append((box,txt))
        el(self.g,'text',x=x,y=y,font_family='Arial',font_weight=700 if b else 400,
           font_size=size,fill=c,text_anchor=a,**kw).text=txt

    def mid(self,x,y,txt,size=7,c=ink,b=False,**kw):
        self.t(x,y,txt,size,c,b,'middle',**kw)

    def panel(self, y, k, txt):
        self.t(6, y, k, 8, ink, True)
        self.t(20, y, txt, 8, ink, True)

    def save(self,out,n,dpi):
        ids=[v.get('id') for v in self.r.iter() if v.get('id')]
        check(len(ids)==len(set(ids)),'duplicate SVG ID')
        ET.indent(self.r,space='  ')
        svg=ET.tostring(self.r,encoding='unicode')+'\n'
        (out/f'Fig{n}.svg').write_bytes(svg.encode('utf-8'))
        raw=resvg_py.svg_to_bytes(svg_string=svg,background=white,dpi=dpi,
            skip_system_fonts=True,font_files=fonts,font_family='Arial')
        im=Image.open(io.BytesIO(raw)).convert('RGB')
        check(all(abs(p-v*dpi/72)<1.1 for p,v in zip(im.size,(W,self.h))),'physical size')
        im.save(out/f'Fig{n}.png',dpi=(dpi,dpi),compress_level=7)
        dimensions=im.size
        print(f'Fig{n}   {len(self.boxes)} editable labels   {dimensions} pixels at {dpi} dpi')


def sample(g, x, y, present, z=1, name=None):
    """A vial or ring distinguishes a result that is available from one that is omitted."""
    with g.group(name, transform=f'translate({num(x)} {num(y)}) scale({num(z)})'):
        if present:
            g.p('M-3 -4.8v8.8a3 3 0 0 0 6 0v-8.8Z', white, blue, .95)
            g.p('M-1.9 -0.9Q-1.1 -1.35 0 -0.9T1.9 -0.9V4a1.9 1.9 0 0 1 -3.8 0Z', sea)
            g.rect(-3.9, -7.5, 7.8, 3.1, blue, r=.58)
        else:
            g.d(0, 0, 3.24, white, muted, 1.05)


def result(g, x, y, hit, z=1, name=None):
    """A cross or tick denotes the classification of one exceedance."""
    with g.group(name, transform=f'translate({num(x)} {num(y)}) scale({num(z)})'):
        if hit:
            g.d(0, 0, 6.8, sea)
            g.path('M-3.25 0L-1 2.47L3.3 -2.6', white, 1.73)
        else:
            g.d(0, 0, 6.35, peach, rust, .9)
            g.path('M-2.23 -2.23L2.23 2.23M-2.23 2.23L2.23 -2.23', rust, 1.55)


def archive_key(g, y):
    """Panel 1c concerns which existing laboratory results an analyst consults."""
    for checked, x, label in [(False, 363, 'Result skipped'), (True, 438, 'Result checked')]:
        role = 'consulted' if checked else 'skipped'
        sample(g, x, y-2.6, checked, .9 if checked else .95, 'archive-icon-'+role)
        g.t(x+9, y, label, 7.55, slate, id='archive-key-'+role)
        right = g.boxes[-1][0][2]
        limit = W-7 if checked else 438-11
        check(right <= limit, 'space around archive key')


def bar_code(g, key, x, y, scale, name):
    # A compact shape makes the two dark colours distinguishable in monochrome.
    with g.group(name, transform=f'translate({num(x)} {num(y)}) scale({num(scale)})'):
        if key == 'correct':
            g.path('M-2.9 0L-1 2L2.9 -2.4', white, 1.2)
        elif key == 'FP':
            g.path('M0 -2.8L3 2.4L-3 2.4Z', ink, 1.05)
        else:
            g.path('M-2.05 -2.05L2.05 2.05M-2.05 2.05L2.05 -2.05', white, 1.15)


def edgewater_figure(c):
    rules = [(c['ohio']['Edgewater_2a_'+k], t)
             for k, t in [('Nowcast', 'Ohio Nowcast'), ('Persistence', 'Previous day')]]
    shared, unique = c['example']['exceedance_groups']
    groups = shared, unique
    total = sum(d['mornings'] for d in groups)
    check(total == rules[0][0]['pos'] == rules[1][0]['pos'], 'column count')
    g = Canvas(265, 'The mornings both rules missed at Edgewater',
        'At Edgewater beach, 18 June to 18 July 2008, the Ohio Nowcast classified 19 of '
        '31 mornings correctly and the previous-day rule classified 14 correctly. The two rules '
        'missed the same eight mornings above the standard. The previous-day rule '
        'alone detected two. Samples were taken on all 31 mornings. Consulting archived '
        'laboratory results only where the two rules disagree would '
        'leave no direct check of the eight shared misses. The columns group outcomes '
        'without identifying dates.')
    start = 87
    unit = 11.6
    end = start + unit * rules[0][0]['n']
    summary = 480

    with g.group('all-mornings'):
        g.panel(13, 'a', 'Edgewater, Lake Erie')
        g.t(112, 13, '18 June–18 July 2008', 7.6, slate)
        g.rect(198,3.0,98,14.5,'#e0f1ec',r=2.0)
        g.mid(247,13.0,f"Nowcast +{c['example']['more_correct']} correct calls",7.35,sea,True)
        classes = [('correct', 'Correct', sea), ('FP', 'False alarm', gold), ('FN', 'Miss', rust)]
        for (key, label, colour), x in zip(classes, (303, 369, 453)):
            g.rect(x, 5.6, 9, 9, colour, id='legend-'+key)
            bar_code(g, key, x+4.5, 10.1, 1, 'legend-mark-'+key)
            g.t(x+13, 13, label, 7.55, slate)
        g.l(6, 20, 504, 20, line)
        g.t(20, 33, 'Forecast rule', 7.4, slate)
        g.mid((start+end)/2, 33, 'All 31 mornings', 7.4, slate)
        g.mid(summary, 33, 'Correct', 7.4, slate)
        for i, (d, label) in enumerate(rules):
            y = 48 + 23*i
            with g.group(f'classification-{i}'):
                g.t(20, y+2.7, label, 7.65, ink, True)
                x = start
                for key, title, colour in classes:
                    width = d[key]*unit
                    g.rect(x, y-8, width, 16, colour, white, .55, id=f'bar-{i}-{key}')
                    mark_x = x + width/2 - (3.25 + font(True, 8).getlength(str(d[key]))/32)/2
                    bar_code(g, key, mark_x, y, 1.1, f'bar-mark-{i}-{key}')
                    g.mid(x+width/2+4.82, y+2.8, d[key], 8, ink if key == 'FP' else white, True,
                          id=f'label-{i}-{key}')
                    x += width
                check(abs(x-end) < 1e-6, 'all mornings included')
                g.mid(summary, y+2.8, f"{d['correct']}/{d['n']}", 8, sea, True, id=f'correct-{i}')

    # These are counts within the exceedance group. Only these joint outcomes are identified.
    xx = [[103+34.2*j for j in range(shared['mornings'])],
          [391+37*j for j in range(unique['mornings'])]]
    bounds = [(87, 358.4), (374, end)]
    with g.group('above-standard'):
        g.panel(99, 'b', f'{total} mornings above the standard')
        for hit, label, x in [(False, 'Missed', 363), (True, 'Detected', 438)]:
            result(g, x, 96.3, hit, .8)
            g.t(x+9, 99, label, 7.55, slate)
        g.l(6, 106, 504, 106, line)
        g.t(20, 120, 'Forecast rule', 7.4, slate)
        g.mid(summary, 120, 'Detected', 7.4, slate)
        for j, ((left,right), d) in enumerate(zip(bounds, groups)):
            col = rust if j == 0 else slate
            g.mid((left+right)/2, 120, str(d['mornings'])+(' missed by both' if j==0 else ' flagged by one'),
                  7.7, col, True, id=f'group-{j}')
            g.path(pts([(left,129), (left,125), (right,125), (right,129)]), col, .8)
            for x in xx[j]:
                g.l(x, 142, x, 168, line, .8)
        for i, ((d,label), field) in enumerate(zip(rules, ('nowcast','previous'))):
            y = 141+27*i
            g.t(20, y+2.7, label, 7.65, ink, True)
            g.mid(summary, y+2.8, f"{d['TP']}/{d['pos']}", 8, ink, True, id=f'detected-{i}')
            with g.group(f'detection-row-{i}'):
                for j, (xs, outcome) in enumerate(zip(xx, groups)):
                    for k, x in enumerate(xs):
                        result(g, x, y, outcome[field], 1.21, f'detection-{i}-{j}-{k}')

    with g.group('hypothetical-checks'):
        g.panel(195, 'c', 'If a review checks only disagreements')
        g.t(192, 195, 'Same 10 exceedances', 7.6, slate)
        archive_key(g, 195)
        g.l(6, 202, 504, 202, line)
        g.t(20, 226, 'Results checked', 7.65, ink, True, id='archive-row')
        g.mid(summary, 215, 'Checked', 7.4, slate, id='archive-total-heading')
        checked = sum(d['checked_on_disagreement'] for d in groups)
        g.mid(summary, 229, f'{checked}/{total}', 8, ink, True, id='checked-total')
        for j, ((left,right), xs, d) in enumerate(zip(bounds, xx, groups)):
            kept = d['checked_on_disagreement']
            with g.group(f'checks-{j}'):
                for k, x in enumerate(xs):
                    sample(g, x, 223, k < kept, 1.33, f'check-{j}-{k}')
                col = rust if j == 0 else blue
                g.path(pts([(left,237), (left,241), (right,241), (right,237)]), col, .8)
                label = (f"{kept} of {d['mornings']} shared misses checked" if j == 0
                         else f"{kept} of {d['mornings']} checked")
                g.mid((left+right)/2, 254, label, 8, col, True, id=f'checked-{j}')
    return g


def draw_companion(n, out, dpi, tables):
    sys.stdout.flush()
    program = Path(__file__).with_name(f'figure{n}.py')
    subprocess.run([sys.executable, '-B', str(program), '--out', str(out),
                    '--dpi', str(dpi), '--tables', str(tables)], check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, default=Path('new figures'), help='output directory')
    parser.add_argument('--dpi', type=int, default=600)
    parser.add_argument('--only', type=int, choices=(1, 2, 3))
    parser.add_argument('--tables', type=Path, help='draw Figs. 1 and 3 from this directory instead of regenerating the tables')
    args = parser.parse_args()
    if args.dpi < 1:
        parser.error('dpi must be positive')
    args.out.mkdir(exist_ok=True, parents=True)
    if args.only in (None, 2):
        edgewater_figure(compute()).save(args.out, 2, args.dpi)
    def draw(tables):
        for n in (1, 3):
            if args.only in (None, n):
                draw_companion(n, args.out, args.dpi, tables)
    if args.only != 2:
        if args.tables is not None:
            draw(args.tables)
        else:
            # Fresh exports also work with only the inputs and the scripts present.
            from reproduce import regenerate
            with tempfile.TemporaryDirectory() as scratch:
                tables = Path(scratch)
                for name, content in regenerate().items():
                    (tables/name).write_bytes(content)
                draw(tables)


if __name__ == '__main__':
    main()

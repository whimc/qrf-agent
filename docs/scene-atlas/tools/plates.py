"""Static SVG plates and a print-friendly atlas. No script or external dependencies."""
import json,base64,html,textwrap
from pathlib import Path
base=Path(__file__).resolve().parents[1]
atlas=json.loads((base/'atlas.json').read_text())
maps=json.loads((base/'maps/index.json').read_text())
colors=['#feef67','#ffffff','#ffaf71','#a0eaff','#dbb6ff']
def frame(title,n,sub):
    return ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1260 870" width="1260" height="870" font-family="Arial, sans-serif" fill="#143c37">',
      '<rect width="1260" height="870" fill="#fafaf4"/><rect width="1260" height="9" fill="#123e37"/>',
      f'<text x="40" y="51" font-size="18" letter-spacing="2" font-weight="bold">WHIMC  /  STAFF REVIEW     •     {n:02}</text>',
      f'<text x="40" y="100" font-size="40" font-weight="bold">{html.escape(title)}</text>',
      f'<text x="1220" y="55" text-anchor="end" font-size="18">{html.escape(sub)}</text>']
def label(x,y,t,pt=20,color='#143c37',bold=False):
    weight='bold' if bold else 'normal'
    return f'<text x="{x}" y="{y}" fill="{color}" font-weight="{weight}" font-size="{pt}">{html.escape(t)}</text>'
def paragraph(x,y,t,cols=46,pt=20):
    for line in textwrap.wrap(t,width=cols):
        s.append(label(x,y,line,pt));y+=pt+6
    return y
def rect(x,y,a,b,c):
    return f'<rect x="{x}" y="{y}" width="{a}" height="{b}" fill="{c}"/>'
def export(i):
    (base/f'maps/plate-{i:02}.svg').write_text(''.join(s)+'</svg>')
for i,m in enumerate(maps,1):
    uid=m['world'];w=atlas['worlds'][uid]
    x,z,X,Z=m['bounds']
    s=frame(m['name'],i,'NORTH ↑   /   +X east   /   +Z south')
    s.append(rect(40,129,685,665,'#193e3a'))
    scale=min(680/(X+1-x),660/(Z+1-z))
    L=382.5-scale*(X+1+x)/2;T=461.5-scale*(Z+1+z)/2
    im=base64.b64encode((base/m['src']).read_bytes()).decode()
    s.append(f'<defs><clipPath id="crop"><rect x="{L+scale*x}" y="{T+scale*z}" width="{(X+1-x)*scale}" height="{(Z+1-z)*scale}"/></clipPath></defs><g clip-path="url(#crop)"><image x="{L+scale*x}" y="{T+scale*z}" width="{(X+1-x)*scale}" height="{(Z+1-z)*scale}" style="image-rendering:pixelated" href="data:image/png;base64,{im}"/>')
    def outline(points,col,trial=False):
        pts=' '.join(f'{L+a*scale},{T+b*scale}' for a,b in points)
        extra='stroke-dasharray="9 6"' if trial else ''
        for width,c in [(6,'#19302e'),(3,col)]:
            s.append(f'<polygon points="{pts}" stroke="{c}" stroke-linejoin="round" stroke-width="{width}" fill="none" {extra}/>')
    def bbox(a,c,A,C):return [(a,c),(A+1,c),(A+1,C+1),(a,C+1)]
    labels=[]
    for j,id in enumerate(m['ids']):
        r=w['regions'][id];g=r['geometry']
        if g['type']=='cuboid':
            a,b=g['min'],g['max'];lo=a['y'];hi=b['y'];pts=bbox(a['x'],a['z'],b['x'],b['z'])
        else:
            pts=[(p['x']+.5,p['z']+.5) for p in g['points']];lo=g['min-y'];hi=g['max-y']
        outline(pts,colors[j])
        labels.append((r['literal'],lo,hi,r['sample']))
    if 'trial' in m:
        a,b,c,A,B,C=m['trial']['box'];outline(bbox(a,c,A,C),'#4ceeff',True)
    for pin in m['pins']:
        a,_,b=pin['xyz']
        s.append(f'<circle cx="{L+(a+.5)*scale}" cy="{T+(b+.5)*scale}" r="6" fill="#ff8347" stroke="#182b24" stroke-width="2"/>')
    s.append('</g>')
    s.append(label(760,153,'CONTEXT  /  INCLUSIVE FEET Y',17,'#497365',True))
    y=194
    for j,(name,lo,hi,sample) in enumerate(labels):
        s.extend([rect(760,y-18,32,18,'#19302e'),rect(765,y-12,22,6,colors[j]),label(806,y,name,18 if len(name)>35 else 20,bold=True),label(806,y+27,f'Y {lo}–{hi}    ·    sample   '+',  '.join(map(str,sample)),18,'#49655c')])
        y+=68
    if 'trial' in m:
        y=paragraph(760,y,'Cyan dashes · unapproved stop at Y '+str(m['trial']['box'][1])+'.',44,19)+8
    if m['pins']:y=paragraph(760,y,'Orange dots mark reference positions.',44,19)+8
    y=paragraph(760,y,m['note'],45,19)+10
    if i==24:y=paragraph(760,y,'The three gateway footprints coincide. See the vertical section on sheet 28.',44,19)
    if y<580:
        s.append(label(760,y+12,'STAFF CHECK',17,'#497365',True))
        y=paragraph(760,y+46,w['regions'][m['ids'][0]]['check'],46,19)
    assert y<836,(i,y)
    s.extend([label(40,836,f'X {x} … {X}     /     Z {z} … {Z}     /     {w["name"]}',18),label(760,836,uid,17,'#497365')])
    export(i)
s=frame('Time travel shaft · vertical section',28,'TILTED EARTH   /   ONE SHAFT, THREE DIRECTIONS')
s.extend([label(40,155,'X −1011 to −1007    /    Z 432 to 436    /    TiltedMelting',22,bold=True),rect(157,191,185,615,'#133d39')])
def Y(y):return 191+(310-y)*615/359
for y in [310,250,200,150,100,50,0,-49]:
    s.extend([label(62,Y(y)+6,f'Y {y}',17),rect(135,Y(y),22,1,'#32605a')])
for y in [288,230,83]:
    s.append(rect(222,Y(y),55,4,'#ff9562'))
for k,low,high,entry,marked,source,dest,xyz in [('zero',235,237,299,213,'Melting','Warm','190, 83, 174'),('one',90,94,231,374,'Warm','Frozen','384, 81, −410'),('two',-39,-36,84,610,'Frozen','Melting','413, 69, −505')]:
    s.extend([rect(157,Y(high),185,Y(low)-Y(high)+3,'#c694fa'),rect(157,Y(entry),185,3,'#dbf792'),
              label(384,marked,f'{source} → {dest}',25,bold=True),label(384,marked+32,'Entry at Y '+str(entry)+'   ·   time'+k,20),
              label(384,marked+60,f'Gateway at Y {low}…{high}   ·   warp{k}',20),label(384,marked+88,f'Check feet at {xyz}',20)])
s.append(rect(790,197,1,587,'#a4bcb0'))
y=211
for heading,para in [('One continuous scene','The three seasonal paths share a WorldGuard shaft. A Melting UUID in this column does not establish arrival in the thaw.'),('What to preserve','The platform cue, slow falling, speed and month holograms are part of the lesson. Keep the trail quiet until the confirmed exit.'),('Read the section','Green shows configured entries, violet shows gateway bands and orange marks center-column barriers. The paths are disabled pending staging checks.')]:
    s.append(label(824,y,heading,22,bold=True));y=paragraph(824,y+34,para,39,19)+34
s.append(label(40,845,'Shaft UUID    496e2a66-2aad-45d9-a657-04ab306428e2     /     No travel approval',18))
export(28)
doc='''<!doctype html><meta charset="utf-8"><title>WHIMC · Map sheets</title><style>body{margin:0;background:#d9e3df}img{width:100%;max-width:1260px;display:block;margin:1rem auto} @page{size:landscape;margin:8mm}@media print{img{margin:0;max-height:95vh;break-inside:avoid;break-after:page}img:last-child{break-after:auto}}</style>'''
for n in range(1,29):doc+=f'<img src="plate-{n:02}.svg" alt="Sheet {n}" id="sheet-{n}">'
(base/'maps/print.html').write_text(doc)

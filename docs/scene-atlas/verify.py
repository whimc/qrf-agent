"""Run with python3 -B verify.py from any directory. Offline. No external dependencies."""
from pathlib import Path
import json, itertools, re, hashlib, sys, os
from resolve import atlas, root, resolve, contains, limits, final_hop
import xml.etree.ElementTree as ET
def load(file):return json.loads((root/file).read_text())
tests=load('coordinate-tests.json')
old=load('existing-context.json')
public=load('waypoint-comparison.json')['worlds']
diff=load('worldguard-additions.review.json')
assert len(public)==21 and sum(len(w['public']) for w in public.values())==163
assert not atlas['approved_routes'] and diff['apply'] is False
assert set(diff['worlds'])==set(atlas['worlds'])==set(old['worlds'])
for t in tests:
    r=resolve(t['world'],t['xyz'])
    assert r.get('region')==t['expected'],(t,r)
    if not t['expected']:assert r['literal'] is None and r['theme'] is None
    assert not set(r).intersection({'route','quest','interaction','arrival'})
    if 'shaft' in (r.get('region') or ''):assert 'Melting' not in r['world']
print(len(tests),'coordinate cases passed')
def orient(p,q,r):
    return (q[0]-p[0])*(r[1]-p[1])-(q[1]-p[1])*(r[0]-p[0])
def crosses(a,b,c,d):
    for i in [0,1]:
        if max(a[i],b[i])<min(c[i],d[i]) or max(c[i],d[i])<min(a[i],b[i]):return False
    return orient(a,b,c)*orient(a,b,d)<=0 and orient(c,d,a)*orient(c,d,b)<=0
def valid(g):
    x,y,z,X,Y,Z=limits(g)
    assert x<=X and y<=Y and z<=Z
    if g['type']=='cuboid':return
    p=[(a['x'],a['z']) for a in g['points']]
    assert len(p)==len(set(p))>=3
    edges=list(zip(p,p[1:]+p[:1]))
    assert sum(a*d-b*c for (a,b),(c,d) in edges)!=0
    for (a,b),(c,d) in itertools.combinations(edges,2):
        if len({a,b,c,d})==4:assert not crosses(a,b,c,d),(a,b,c,d)
def cells(g):
    x,y,z,X,Y,Z=limits(g)
    for a in range(x,X+1):
        for c in range(z,Z+1):
            if contains(g,a,y,c):
                yield a,y,c
                yield a,Y,c
n=0
maps=load('maps/index.json')
for sheet,m in enumerate(maps,1):
    plate=ET.parse(root/f'maps/plate-{sheet:02}.svg')
    if m.get('trial'):
        assert 'unapproved stop at Y '+str(m['trial']['box'][1])+'.' in ''.join(plate.getroot().itertext())
    assert (root/m['src']).is_file()
    assert all(k in atlas['worlds'][m['world']]['regions'] for k in m['ids'])
html=(root/'index.html').read_text()
embedded=json.loads(re.search(r'id="atlas">(.*?)</script>',html,re.S)[1])
assert embedded['worlds']==atlas['worlds'] and len(embedded['maps'])==len(maps)
for u,w in atlas['worlds'].items():
    additions=diff['worlds'][u]
    assert not additions['remove'] and not additions['replace']
    assert additions['baseline_sha256']==old['source_sha256'][additions['path']]
    existing=old['worlds'][u]['regions']
    assert set(w['regions'])==set(additions['add'])=={id for m in maps if m['world']==u for id in m['ids']}
    for id,r in w['regions'].items():
        n+=1
        assert set(r['existing_wg_refs'])<=set(existing)
        assert id not in existing and id.startswith('scene-') and re.fullmatch('[a-z0-9-]+',id)
        g=r['geometry']
        valid(g)
        assert additions['add'][id]==dict(**g,priority=-10,owners={},members={},flags={'passthrough':'allow'})
        assert '?' not in r['column'].values()
        q=resolve(u,r['sample'])
        assert q.get('region')==id,(id,q)
        p=r['parent']
        if p:
            parent=w['regions'][p]
            assert parent['rank']<r['rank'] and all(contains(parent['geometry'],*c) for c in cells(g)),id
            assert parent['literal'] in q['parents']
        if r['confidence']=='low':assert q['theme'] is None
        assert q['literal'] not in existing
        if 'coast-' in id:assert r['requires']=='bare_surface'
print(n,'samples, shapes, parent boundaries and add-only definitions passed across',len(maps),'maps')
for k,tr in atlas['transfers'].items():
    assert not tr['approved']
    assert tr['existing_journey_scene']==[tr['intermediate_uuid'],'timetraveltunnel']
    scene=old['worlds'][tr['intermediate_uuid']]['regions']['timetraveltunnel']
    assert contains(scene,*tr['intermediate_xyz']) and not contains(scene,*tr['configured_floor_xyz'])
    u=tr['final_uuid']
    assert tr['source_uuid']==old['portals'][k]['source_uuid']
    shaft=tr['intermediate_uuid']
    assert resolve(shaft,tr['intermediate_xyz'])['region']=='scene-shaft'
    src=atlas['worlds'][shaft]['regions'][tr['next_region']]['sample']
    dst=tr['configured_floor_xyz']
    kwargs=dict(trigger=tr['next_trigger'],from_uuid=shaft,from_xyz=src,successful=True,stable=True,verified=True)
    assert final_hop(u,dst,**kwargs)
    for bad in [dict(successful=False),dict(stable=False),dict(verified=False),dict(trigger=k),dict(from_uuid='unknown'),dict(from_xyz=tr['intermediate_xyz'])]:
        assert not final_hop(u,dst,**{**kwargs,**bad})
    assert not final_hop(u,tr['intermediate_xyz'],**kwargs)
    assert not final_hop('unknown',dst,**kwargs)
print('3 simulated final hops and 24 rejection cases passed')
keys=load('journey-candidates.json')['candidates']
assert set(keys)=={'poi-coast_south','poi-greenhouse','poi-rabbits'}
assert [s for s in (root/'journey-subset.review.yml').read_text().splitlines() if s.strip() and not s.startswith('#')]==['waypoints: {}']
count=0
for key,d in keys.items():
    u=d['entry']['world']
    pub=public[u]['public'][key]
    assert not d['approved'] and pub['name']==d['name'] and pub['marker']==d['marker']
    assert atlas['worlds'][u]['regions'][d['region']]['journey_candidate']==key
    x,y,z,X,Y,Z=d['entry']['cuboids'][0]
    assert set(itertools.product(range(x,X+1),range(y,Y+1),range(z,Z+1)))=={tuple(t['feet']) for t in d['checks']}
    for t in d['checks']:
        count+=1
        assert t['unblocked_target_indexes'] and resolve(u,t['feet'])['region']==d['region']
        assert contains(old['worlds'][u]['regions']['perimeter'],*t['feet'])
print(count,'review-only goal cells checked against saved evidence. Zero approved goals.')
if '--sources' in sys.argv:
    paths = ["WHIMC_SERVER_ROOT", "WHIMC_WAYPOINT_SQL", "WHIMC_WAYPOINT_REVIEW"]
    if not all(os.environ.get(key) for key in paths):
        raise SystemExit("For --sources set " + ", ".join(paths) + " as described in README.md.")
    server, export, review = (Path(os.environ[key]).expanduser() for key in paths)
    for file,expected in old['source_sha256'].items():
        assert hashlib.sha256((server/file).read_bytes()).hexdigest()==expected,file
    print(len(old['source_sha256']),'local source checksums matched')
    for f,name in [(export,'journey_waypoints.sql'),(review,'active-waypoint-review.json')]:
        assert hashlib.sha256(f.read_bytes()).hexdigest()==load('waypoint-comparison.json')['sources_sha256'][name],f.name
    records=json.loads(review.read_text())['waypoints']
    assert len(records)==163
    for t in records:
        row=public[t['world_uuid']]['public'][t['name_id']]
        assert (row['name'],row['marker'])==(t['label'],t['marker'])
    print('Both public source checksums and all 163 JSON records matched')

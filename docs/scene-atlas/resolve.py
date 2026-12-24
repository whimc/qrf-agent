"""Offline review of one supplied position. No calls to Journey, chat, databases or plugins."""
import json,math
from pathlib import Path
root=Path(__file__).resolve().parent
atlas=json.loads((root/'atlas.json').read_text())
def limits(g):
    if g['type']=='cuboid':
        return tuple(g[side][axis] for side in ('min','max') for axis in 'xyz')
    assert g['type']=='poly2d'
    xs=[p['x'] for p in g['points']]
    zs=[p['z'] for p in g['points']]
    return min(xs),g['min-y'],min(zs),max(xs),g['max-y'],max(zs)
def volume(g):
    x,y,z,X,Y,Z=limits(g)
    return (X-x+1)*(Y-y+1)*(Z-z+1)
def contains(g,x,y,z):
    a,b,c,A,B,C=limits(g)
    if not(a<=x<=A and b<=y<=B and c<=z<=C):return False
    if g['type']=='cuboid':return True
    pts=[(p['x'],p['z']) for p in g['points']]
    inside=False
    for (x1,z1),(x2,z2) in zip(pts,pts[1:]+pts[:1]):
        cross=(x2-x1)*(z-z1)-(z2-z1)*(x-x1)
        if cross==0 and min(x1,x2)<=x<=max(x1,x2) and min(z1,z2)<=z<=max(z1,z2):
            return True
        if (z1>z)!=(z2>z) and (cross>0)==(z2>z1):
            inside=not inside
    return inside

surface_file=root/atlas['bare_surface']['source']
surfaces=json.loads(surface_file.read_text())['rows'] if surface_file.exists() else {}
def exposed(x,y,z):
    return any(lo<=x<=hi and y-h in (1,2) for lo,hi,h in surfaces.get(str(z),[]))
def resolve(uuid,xyz):
    w=atlas['worlds'].get(uuid)
    if not w:return {'world':'Unknown world','literal':None,'theme':None,'parents':[]}
    x,y,z=map(math.floor,xyz)
    matches={i:r for i,r in w['regions'].items() if contains(r['geometry'],x,y,z)
             and ('requires' not in r or (r['requires']=='bare_surface' and exposed(x,y,z)))}
    if not matches:return {'world':w['label'],'literal':None,'theme':None,'parents':[]}
    key=min(matches,key=lambda i:(-matches[i]['rank'],volume(matches[i]['geometry']),i))
    r=matches[key]
    parents=[]
    p=r['parent']
    while p in matches:
        parents.append(matches[p]['literal'])
        p=matches[p]['parent']
    # These fields are for review. Only the curated world, literal, parents and theme are spoken.
    return dict(world='Tilted Earth · in transit' if r['kind']=='transit' else w['label'],
                literal=r['literal'],parents=parents,theme=None if r['confidence']=='low' else r['theme'],region=key)
def final_hop(uuid,xyz,*,trigger,from_uuid,from_xyz,successful,stable,verified):
    """Hypothetical trusted callback only. No state, elapsed time, first-leg inference or route dispatch."""
    if not (verified and successful and stable):return False
    for tr in atlas['transfers'].values():
        if (trigger,from_uuid,uuid)!=(tr['next_trigger'],tr['intermediate_uuid'],tr['final_uuid']):continue
        if resolve(from_uuid,from_xyz).get('region')!=tr['next_region']:continue
        return (resolve(uuid,xyz).get('region')==tr['landing']
                and list(map(math.floor,xyz))==tr['configured_floor_xyz'])
    return False

if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('uuid')
    p.add_argument('xyz',nargs=3,type=float,metavar='coordinate')
    a=p.parse_args()
    print(json.dumps(resolve(a.uuid,a.xyz),indent=2,ensure_ascii=False))

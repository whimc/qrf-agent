"""Generate a diff as data and survey selected possible goals, never touch active YAML."""
from catalog import *
import math,sys,hashlib
sys.path.insert(0,str(base))
from resolve import resolve,contains
wp=json.loads((base/'waypoint-comparison.json').read_text())['worlds']
diff=dict(format='add-only review manifest, not a region store',apply=False,
    warning='Prefer detached geometry. No registrations requested. A native prism cannot enforce the extra coast surface test. Even passthrough can be logged. See safeguards.md.',
    worlds={})
for u,world in worlddata.items():
    w=world['name']
    rel='plugins/WorldGuard/worlds/'+w+'/regions.yml'
    wd=dict(path=rel,baseline_sha256=hashlib.sha256((worlds.parent/rel).read_bytes()).hexdigest(),add={},remove=[],replace=[])
    for id,r in world['regions'].items():
        assert id not in data['worlds'][u]['regions']
        wd['add'][id]=dict(**r['geometry'],flags={'passthrough':'allow'},priority=-10,owners={},members={})
    diff['worlds'][u]=wd
save('worldguard-additions.review.json',diff)

# Evaluate static block occlusion by voxel crossings, excluding target itself.
clear=small|{'glow_lichen','carrots','potatoes','beetroots','wheat','sugar_cane','dandelion','oxeye_daisy','water','azure_bluet','cyan_carpet','stone_pressure_plate'}
def sight(w,feet,target):
    x,y,z=feet
    a=np.array([x+.5,y+1.62,z+.5])
    b=np.array(target)
    cuts={0.,1.}
    for lo,hi in zip(a,b):
        for k in range(math.floor(min(lo,hi))+1,math.ceil(max(lo,hi))):
            cuts.add((k-lo)/(hi-lo))
    cuts=sorted(cuts)
    end=tuple(map(math.floor,b))
    cells=set()
    for u,v in zip(cuts,cuts[1:]):
        p=tuple(map(math.floor,a+(b-a)*((u+v)/2)))
        if p in cells or p==end:continue
        cells.add(p)
        mat=block(w,*p)
        if mat not in clear and 'glass' not in mat:
            return [*p,mat]
    return None
def probe(w,start,target,what):
    hit=sight(w,start,target)
    return dict(world=ids[w],from_feet=start,target_xyz=target,subject=what,first_obstruction=hit)
probes=[
    probe(N,(-3,74,4),(-2.5,75.1,13.5),'Greenhouse sunflower from reception, door treated as shut'),
    probe(N,(-2,74,10),(-2.5,75.1,13.5),'Sunflower from garden aisle'),
    probe(N,(-7,74,0),(-2.7,75.45,.7),'Carl position'),
    probe(N,(-2,74,10),(-.7034,75.45,12.8351),'Tanya position'),
    probe(N,(-102,74,52),(-101.7123,75.45,53.1485),'Kwali position'),
    probe(W,(404,81,-450),(399.42,82.4,-450.48),'Ornithologist from stair side with door closed'),
    probe(W,(400,81,-450),(399.42,82.4,-450.48),'Ornithologist from lab side'),
    probe(F,(348,69,-96),(346.83,67.9,-98.32),'Bear position around den bend'),
    probe(F,(330,74,-250),(331.7,72.35,-247.37),'Rabbit position below snowy lip'),
    probe(M,(350,85,-342),(347.35,86.3,-341.53),'Spring bird position over rail'),
    probe(W,(401,73,-457),(401.5,74.5,-457.5),'Warm time gateway'),
]
for k,geom,(x,y,z),why in coasts:
    dx,dz={'north':(0,-1),'east':(1,0),'south':(0,1),'west':(-1,0)}[k]
    tx=x+dx*12
    tz=z+dz*12
    ty=max(a for a in range(50,105) if block(N,tx,a,tz) not in small)
    probes.append(probe(N,(x,y,z),(tx+.5,ty+.97,tz+.5),f'{k} · {block(N,tx,ty,tz)} 12 blocks outward'))
# Named landmarks are intentionally independent of the exported marker's Y coordinate.
cases=[
    (N,'coast-south',[-3,78,279,3,78,282],['coarse_dirt','dirt'],[(.5,77.97,285.5),(.5,76.97,288.5)],'Bare southern ground on the near lip at Z 285. The ground below the lip at Z 288 is screened. No open water requirement assumed. Never permit automatic point fallback to Z 335.'),
    (N,'greenhouse',[-3,74,8,-2,74,10],['smooth_stone','grass_block'],[(-2.5,75.1,13.5),(-7.5,75.2,11.5)],'View toward sunflowers or bamboo from the aisle south of the door. Room visit only. No plant contact, NPC or quest condition.'),
    (W,'meadow',[121,72,109,124,72,110],['grass_block'],[(121.7553,72.35,108.7192),(123.9636,72.35,106.497)],'View toward saved #165 or #164 locations. Confirm grass visibility in game. Actual animal presence, observation and quest credit are independent.')]
targets={}
for w,k,box6,support,points,condition in cases:
    u=ids[w];r=worlddata[u]['regions']['scene-'+k];key=r['journey_candidate']
    pub=wp[u]['public'][key]
    a,b,c,A,B,C=box6
    check=[]
    for x in range(a,A+1):
        for y in range(b,B+1):
            for z in range(c,C+1):
                p=(x,y,z);below=block(w,x,y-1,z)
                assert below in support and {block(w,x,y,z),block(w,x,y+1,z)}<=clear
                assert resolve(u,p)['region']=='scene-'+k
                view=[i for i,v in enumerate(points) if sight(w,p,v) is None]
                check.append(dict(feet=p,support=below,unblocked_target_indexes=view))
    print(key,len(check),sum(bool(v['unblocked_target_indexes']) for v in check))
    assert all(v["unblocked_target_indexes"] for v in check)
    targets[key]=dict(approved=False,name=pub['name'],marker=pub['marker'],guide_aliases=pub.get('guide_aliases',[]),
        region='scene-'+k,entry=dict(world=u,cuboids=[box6]),question=condition,
        ray_targets=points,blocks_checked=len(check),clear_to_one_or_more=sum(bool(v['unblocked_target_indexes']) for v in check),checks=check)
save('journey-candidates.json',dict(status='Review only. No deployment keys. entry represents one possible 1.5.0-preview.2 value for the exact outer public ID. Require separate educator and technical approval per UUID and ID.',candidates=targets))
lines=['# Offline, deliberately empty approval set. Does not disable existing Journey point routes.',
       '# No approved IDs. The preview has no per-goal enabled switch. Do not load this file.',
       'waypoints: {}','','# Non-operative review examples below. Each proposed value belongs under waypoints.',
       '# Hold all three. See journey-candidates.json for every cell and its sight test.']
for key,r in targets.items():
    lines+=['#   '+key+':','#     world: '+r['entry']['world'],'#     cuboids:','#       - '+json.dumps(r['entry']['cuboids'][0])]
(base/'journey-subset.review.yml').write_text('\n'.join(lines)+'\n')
save('sight-tests.json',dict(method='Origin = block center plus 1.62 above feet Y. Traverse the interior of each voxel crossed by the straight line. Exclude edge-only touches. Stop at first opaque voxel before target voxel. Glass, water, common plants, plates and air treated as transparent. Treat doors as closed and partial solid blocks as full. No entity collision, pose, actual gaze, render distance or active state. Null obstruction only supports a candidate view.',probes=probes))
for p in probes:print(p['subject'],p['first_obstruction'])

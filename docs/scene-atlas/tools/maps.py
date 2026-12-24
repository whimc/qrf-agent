"""Plot original categorical maps from local block data. Run after catalog.py."""
from terrain import *
from PIL import Image, ImageDraw, ImageFont
import json, math, itertools,sys,base64
sys.path.insert(0,str(base))
from resolve import atlas,contains,limits
from catalog import save
context=json.loads((base/'existing-context.json').read_text())
wp=json.loads((base/'waypoint-comparison.json').read_text())['worlds']
maps=[]
def rgb(b):
    if b=='?':return '383a43'
    if b in air:return 'dfdcd0'
    if b=='water':return '367ea1'
    if b in ('dirt','coarse_dirt'):return 'a17555' if b=='dirt' else 'cd9965'
    if b=='grass_block':return '85a45d'
    if 'snow' in b:return 'd9e7eb'
    if 'ice' in b:return '71bfd2'
    if 'leaves' in b:return '335d45'
    if 'glass' in b:return '55c5ba'
    if 'door' in b and 'trapdoor' not in b:return 'ca5133'
    if 'plate' in b:return 'e89158'
    if 'gateway' in b:return '9154bc'
    if 'concrete' in b:return '333d4d' if 'white' not in b else '53596a'
    if 'bars' in b or 'fence' in b or 'wall' in b:return '383b45'
    if b in ('podzol','farmland','dirt_path','mycelium'):return '8d694d'
    if b in ('stone','cobblestone','gravel','andesite','granite','diorite','clay'):return '818789'
    if b in ('sand','hay_block','yellow_carpet'):return 'e5c782'
    if 'wood' in b or 'log' in b or 'spruce' in b:return '614733'
    if 'quartz' in b or 'iron_block' in b or 'smooth_stone' in b:return 'adbabd'
    if 'carpet' in b:return '539db8'
    if b in ('bamboo','sunflower','carrots','potatoes','sugar_cane','beetroots','wheat'):return '4d8342'
    if 'head' in b or 'bed' in b or b in ('chest','composter','barrel','bookshelf','lectern'):return '9b6038'
    if 'mushroom' in b or 'fungus' in b:return 'b96540'
    return '93ae75'
def colors(t):
    return np.array([list(bytes.fromhex(rgb(b))) for b in blocks])[t]
def coast_mask(h,t,bounds):
    x0,z0,X,Z=bounds
    bare=np.isin(t,[blocks.index(i) for i in atlas['bare_surface']['allowed']])
    rows={}
    for j,r in enumerate(bare):
        runs=[]
        for key,grp in itertools.groupby(range(len(r)),lambda i:int(h[j,i]) if r[i] else None):
            xs=list(grp)
            if key is not None:runs.append([x0+xs[0],x0+xs[-1],key])
        if runs:rows[z0+j]=runs
    (base/'coast-surfaces.json').write_text(json.dumps(dict(world=ids[N],format='Z to sorted inclusive [first X,last X,exposed block Y]. Check the scene geometry too.',bounds=bounds,rows=rows),separators=(',',':'))+'\n')
    stats={}
    for k,r in atlas['worlds'][ids[N]]['regions'].items():
        if 'coast-' not in k:continue
        g=r['geometry']
        x,y,z,X,Y,Z=limits(g)
        pts=[(i-x0,j-z0) for j in range(z,Z+1) for i in range(x,X+1) if contains(g,i,y,j)]
        ii,jj=np.array(pts).T
        ht=h[jj,ii]
        ok=bare[jj,ii]&(ht+1>=y)&(ht+1<=Y)
        pin=wp[ids[N]]['public'][k.replace('scene-coast-','poi-coast_')]['marker']
        a,b,c=pin
        stats[k]=dict(columns=len(pts),top_materials=dict(Counter(blocks[i] for i in t[jj,ii]).most_common()),accepted_standing_columns=int(ok.sum()),accepted_percent=round(float(100*ok.mean()),2),feet_y_range=[int(ht[ok].min()+1),int(ht[ok].max()+1)],pin=pin,pin_block=block(N,a,b,c),pin_surface_feet_y=int(h[c-z0,a-x0]+1))
    save('coast-survey.json',stats)
def plot(w,title,bounds,levels,keys,note,pub=(),npcs=(),custom=()):
    x,z,X,Z=bounds
    u=ids[w]
    file=f'maps/{len(maps)+1:02d}.png'
    regs=['scene-'+key for key in keys.split()]
    pins=[]
    for id in pub:
        d=wp[u]['public'][id]
        pins.append(dict(label=d['name']+' · '+id,xyz=d['marker']))
    for id in npcs:
        d=context['worlds'][u]['citizens'][str(id)]
        pins.append(dict(label=d['name']+' · #'+str(id),xyz=list(map(math.floor,d['xyz']))))
    for label,xyz in custom:pins.append(dict(label=label,xyz=xyz))
    for p in pins:assert x<=p['xyz'][0]<=X and z<=p['xyz'][2]<=Z,(title,p)
    iscut=isinstance(levels,int)
    if iscut:
        v=volume(w,*bounds,levels-1,levels)
        t=v[-1]
        c=colors(t)
        see=np.isin(t,[i for i,b in enumerate(blocks) if b in small])
        c=np.where(see[:,:,None],colors(v[0])*.65+np.array([255,252,241])*.35,c)
        c=np.where(np.isin(t,[i for i,b in enumerate(blocks) if b in air])[:,:,None] & np.isin(v[0],[i for i,b in enumerate(blocks) if b in air])[:,:,None],[202,202,184],c)
        note=f'Cut at Y {levels}. Pale cells reveal the layer below. '+note
    else:
        v=volume(w,*bounds,*levels)
        h,t=surface(v,levels[0],small|{'glow_lichen','azure_bluet','oxeye_daisy','orange_tulip','red_tulip','sea_pickle'})
        if not maps:coast_mask(h,t,bounds)
        relief=h-np.roll(h,1,0)+.6*(h-np.roll(h,1,1))
        relief[0,:]=0
        relief[:,0]=0
        c=colors(t)*np.clip(1+relief[:,:,None]*.11,.69,1.18)
        note=f'Overhead Y {levels[0]}–{levels[1]}. '+note
    im=Image.fromarray(c.clip(0,255).astype('uint8'))
    if im.width<160:
        m=32
        im=im.resize((im.width*m,im.height*m),Image.Resampling.NEAREST)
        d=ImageDraw.Draw(im,'RGBA')
        for i in range(0,im.width,m):d.line((i,0,i,im.height),(19,38,25,48))
        for j in range(0,im.height,m):d.line((0,j,im.width,j),(19,38,25,48))
    if not maps:
        d=ImageDraw.Draw(im)
        for i in range(-432,418,12):d.line((i-x,292-z,i+6-x,292-z),'#952826',width=3)
    if title.endswith('South coast sight lines'):
        d=ImageDraw.Draw(im)
        for i in range(0,im.width,30):d.line((i,(293-z)*32,i+17,(293-z)*32),'#952826',width=5)
    im.save(base/file)
    maps.append(dict(name=title,world=u,src=file,bounds=bounds,ids=regs,note=note,pins=pins))
plot(N,'No Moon · Four coasts',(-450,-450,430,360),(50,132),'coast-north coast-east coast-south coast-west valley',
     'Tan is bare soil, green is vegetation and blue is water. Dashed red shows the south limit at Z 292. Pins retain exported heights. The outlines also require a bare surface at feet level.',['poi-coast_'+i for i in ['north','east','south','west']]+['poi-valley'])
plot(N,'No Moon · Welcome Center',(-14,-6,4,18),74,'greenhouse reception glass-door station','Dark walls, red doors and orange plates. Glass starts above the low walls. The north side is reception. Crops and water fill the south wing.',['poi-welcome_center','poi-greenhouse'],[108,109])
plot(N,'No Moon · Power control',(-109,45,-91,61),74,'control-room power','Enter from the north. The iron equipment and angled wall shape the work area.',['poi-turbine_control'],[193])
plot(N,'No Moon · Underground gallery',(-60,-51,-36,-20),58,'gallery','White concrete appears slate, the west gateway purple. Staff access needs confirmation.',npcs=[284,288,293])
plot(W,'Warm · Rabbit meadow',(106,96,136,119),(63,78),'meadow','The grass rises to the southeast. Dark wood marks the western edge. Pin markers can cover NPC points.',['poi-rabbits'],[164,165,166])
plot(W,'Warm · Bear clearing',(336,34,364,57),(65,78),'bear-pond','Compare the pond margin with the open bank between trees.',['poi-bears'],[168,169,170])
plot(W,'Warm · Sandy inlet',(201,-96,227,-72),(56,68),'shallows','Compare the narrow water channel with the Melting inlet at the same X/Z.',['poi-axolotls'],[232,233,234])
plot(W,'Warm · Summit',(265,334,288,355),(161,200),'summit','Gray rock and gravel form the crest. Look for a view of the protected nesting site.',['poi-birds'],[235,236,237,238])
plot(W,'Warm · Helipad walkway',(343,-350,364,-333),85,'zoology','The deck ends before the helicopter launch. Confirm the route up from the south.',npcs=[216])
plot(W,'Warm · Tower and time gateway',(393,-463,411,-443),73,'tower-base time-approach time-plane','Purple is the north gateway. The mechanic stands at ground level, below the researchers.',['poi-research_lab_and_time_travel'],[239])
for w,y in [(W,81),(F,89),(M,87)]:
    plot(w,w[6:]+' · Tower floor',(394,-460,409,-445),y,'lab tower','Red marks the door. The stairwell is southeast. Placeholder NPC records need review.' if w!=W else 'Red marks the iron door. The stairwell is southeast. The public Herpetologist pin is far outside this view.',npcs={W:[206,208],F:[209,210],M:[214,215]}[w])
plot(F,'Frozen · Bear den',(339,-105,355,-91),67,'bear-den','The hay and podzol chamber lies under the snow. Compare with the next view.',['poi-hibernating-bears'],[174,187])
plot(F,'Frozen · Bear den opening',(339,-105,355,-91),71,'bear-cut','The opening steps toward the southeast. The lower room has a separate Y range.',npcs=[173])
plot(F,'Frozen · Rabbit burrow',(325,-255,338,-242),72,'burrow','Wood borders a small pocket in snow. Check headroom before suggesting entry.',['poi-burrowing-rabbits'],[171,172])
plot(F,'Frozen · Burrow opening',(325,-255,338,-242),74,'burrow-lip','The slit shifts west with height. The sample stands on a snow block beside the opening.')
plot(M,'Melting · Thawing inlet',(201,-96,227,-72),(56,68),'thaw-pond','Pale blue ice fragments surround open water near the bear records.',['poi-fishing-bears'],[178,180,385])
plot(M,'Melting · Woodland',(348,-85,373,-64),68,'thaw-wood','The opening ends at timber to the south. Check around the berry bushes.',npcs=[176,177])
plot(M,'Melting · Spring bird overlook',(343,-350,364,-333),85,'bird-rail','The public pin sits on the west railing. Check the view from the two-block-wide deck.',['poi-spring-birds'],[386,387])
for w in W,F,M:
    plot(w,w[6:]+' · Time platform',(182,169,197,183),83,
        'platform hub-edge hub-plane landing' if w==W else 'platform time-approach time-plane',
        {W:'The final stone row can quit a quest. The purple gateway leads toward the Hub.',F:'The last row approaches the gateway toward Melting.',M:'The winter label conflicts with the configured path toward Warm.'}[w],
        {W:[],F:['poi-travel-to-spring'],M:['poi-travel-to-winter']}[w],[154] if w==W else [])
plot(M,'Transit · Three shaft levels',(-1014,429,-1004,439),90,'shaft shaft-zero shaft-one shaft-two','All three gateways share this footprint. Select each Y band from the list. The shaft is in Melting even during a trip to Frozen or Warm.',custom=[(k,[-1009,y,434]) for k,y in [('timezero',299),('timeone',231),('timetwo',84)]])
plot(F,'Frozen · Snowfield landing',(373,-420,397,-400),(55,104),'landing','Provisional snowfield around the configured exit. No transfer can be inferred from position.')
plot(M,'Melting · Shore landing',(401,-515,425,-494),(51,98),'landing','The snowy rise is a separate location in the same world as the shaft. Confirm the last teleport.')
plot(N,'No Moon · South coast sight lines',(-16,268,16,295),(61,89),'coast-south','Unapproved study area. The ground at Z 285 is visible from the small test box. The drop to Z 288 hides the farther target. The red line marks the limit at Z 292.',custom=[('Near lip · visible in the model',[0,77,285]),('Below lip · screened',[0,76,288])])
if (base/'journey-candidates.json').exists():
    goals=json.loads((base/'journey-candidates.json').read_text())['candidates']
    for m in maps:
        for key,goal in goals.items():
            if goal['entry']['world']==m['world'] and goal['region'] in m['ids']:
                m['trial']=dict(id=key,box=goal['entry']['cuboids'][0])
for uid,world in atlas['worlds'].items():
    assert set(world['regions'])=={i for m in maps if m['world']==uid for i in m['ids']}
save('maps/index.json',maps)
def render():
    pages=[dict(m,src='data:image/png;base64,'+base64.b64encode((base/m['src']).read_bytes()).decode('ascii')) for m in maps]
    data=json.dumps(dict(worlds=atlas['worlds'],maps=pages),ensure_ascii=False).replace('<',r'\u003c')
    (base/'index.html').write_text((base/'tools/viewer.html').read_text().replace('__DATA__',data))
render()

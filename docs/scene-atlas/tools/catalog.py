"""Hand-traced scene boundaries for this snapshot. Outputs are detached proposals."""
from terrain import *
import json
from pathlib import Path

def box(x,y,z,X,Y,Z):
    return dict(type='cuboid',min=dict(x=x,y=y,z=z),max=dict(x=X,y=Y,z=Z))
def poly(y,Y,*xz):
    return {'type':'poly2d','min-y':y,'max-y':Y,'points':[dict(x=x,z=z) for x,z in xz]}
def save(path,obj):
    (base/path).write_text(json.dumps(obj,indent=2,ensure_ascii=False)+'\n')

worlddata={ids[w]:dict(name=w,label=label,regions={}) for w,label in zip(names,['No Moon','Tilted Earth · Warm','Tilted Earth · Frozen','Tilted Earth · Melting'])}
atlas=dict(version=1,status='offline review only',approved_routes=[],units='Minecraft blocks, X east, Y up, Z south. Floor each feet coordinate, including negatives. Heights and edges inclusive.',
    guides={'N':'plugins/WHIMC-QRF-Agent/llm-context/nomoon/5. No Moon Guide.docx','T':'plugins/WHIMC-QRF-Agent/llm-context/tilted/7. Tilted Earth Guide.docx','locator':'One-based w:p order in word/document.xml, including empty paragraphs, tables and contents. See README.md for section names.'},
    policy={'key':['world UUID','region ID'],'resolution':'Filter on exact UUID and geometry. Highest rank wins, then smallest inclusive bounding volume, then ascending ID. Include matching semantic parents only. For low confidence, omit the specific theme. Require the bare_surface check where indicated. Suppress all unmapped WG IDs. In the Melting shaft suppress season and habitat dialogue.','unknown':'General world label for a known UUID, otherwise unknown. No nearest-pin fallback.','meaning':'Context describes a possible lesson. Occupancy cannot confirm attention, interaction, observation, quest progress or transit.','routing':'No authorization inferred. journey_candidate is a review reference only. Require separate approval for exact UUID and public ID.','confidence':'Geometry confidence for the local snapshot. High = enclosing blocks or configured threshold. Medium = traced terrain or functional zone. Low = ambiguous use or access. No live verification.'},worlds=worlddata)

def add(w,key,literal,theme,guide,geometry,sample,evidence,check,kind='habitat',rank=40,parent=None,confidence='medium',wg=(),goal=None):
    regions=worlddata[ids[w]]['regions']
    id='scene-'+key
    assert id not in regions
    x,y,z=sample
    rec=dict(literal=literal,theme=theme,guide=('N ' if w==N else 'T ')+guide,geometry=geometry,sample=sample,
        evidence=evidence,check=check,kind=kind,rank=rank,parent='scene-'+parent if parent else None,
        confidence=confidence,existing_wg_refs=list(wg),column={'below':block(w,x,y-1,z),'feet':block(w,x,y,z),'head':block(w,x,y+1,z)})
    if goal:rec['journey_candidate']=goal
    if key.startswith('coast-'):rec['requires']='bare_surface'
    regions[id]=rec
    return rec

coasts=[
('north',poly(64,84,(-300,-416),(-254,-420),(-211,-401),(-167,-386),(-130,-396),(-70,-432),(-20,-432),(13,-414),(52,-422),(89,-410),(141,-433),(182,-425),(235,-431),(284,-411),(319,-390),(259,-281),(189,-266),(108,-287),(50,-292),(-10,-313),(-79,-335),(-137,-351),(-215,-355),(-275,-347)),(-5,76,-350),
 'The north sight probe grazes soil at Z −361. The bare shelf narrows at the bay around X −170 and widens east of the low saddle near X 0. The inland edge steps south along the dirt scarp. At X −5 the grass returns near Z −300.'),
('east',poly(64,82,(261,-279),(321,-388),(365,-366),(384,-300),(415,-253),(415,-200),(386,-170),(404,-99),(416,-47),(416,50),(401,122),(394,173),(367,213),(286,183),(223,149),(240,88),(253,45),(279,12),(252,-37),(241,-85),(245,-162),(232,-207)),(320,79,-30),
 'Wide coarse-dirt bench east of the scarp. The outer trace pulls west at the rocky inlet near Z −170. The inner boundary detours around the green spur near Z 12.'),
('south',poly(69,82,(-274,201),(-220,205),(-175,219),(-122,266),(-67,261),(2,266),(68,257),(113,244),(154,214),(209,158),(277,186),(338,226),(321,291),(115,291),(-35,291),(-182,291),(-259,276)),(0,79,278),
 'South of the broken grass line at Z ≈250–260 near X 0, widening towards both shoulders. Clip at Z 291 before perimeter Z 292. The public pin at Z 335 lies beyond it. The view from Z 278 to ground at Z 290 is blocked by the lip at 287. Review the nearer exposed ground instead.'),
('west',poly(64,83,(-410,-302),(-340,-293),(-358,-255),(-372,-224),(-368,-190),(-350,-153),(-355,-112),(-361,-76),(-381,-53),(-363,-32),(-367,-11),(-345,15),(-320,46),(-348,81),(-342,122),(-315,156),(-276,198),(-274,273),(-309,275),(-343,243),(-398,229),(-395,155),(-403,55),(-403,-16),(-417,-77),(-403,-130),(-418,-216)),(-365,73,-30),
 'The western strip bends around the tree tongue near Z −50, a hollow near Z −120 and the grassy bay near Z 90. The inner edge leaves mixed grass patches for a staff walk.')]
for key,geom,sample,why in coasts:
    add(N,'coast-'+key,'Stripped '+key.title()+'ern Coast','Wind exposure and sparse vegetation compared with the sheltered valley','24–32, 64–69, 90–92, 107–111 · poi_coast_'+key,geom,sample,why,
        'Check the mixed fringe, corner handoff and sight line to bare ground. Decide if an ocean view is required. Treat this as broad context only.',kind='landscape',rank=20,wg=['perimeter','ocean'],goal='poi-coast_south' if key=='south' else None)
# Core only. Stay inside the wooded slopes. This semantic layer does not change science tools.
add(N,'valley','Sheltered valley floor','Short trees and crops in the lee of the hills','24–27, 107–111 · poi_valley',
    poly(69,77,(-154,-58),(-107,-86),(-42,-82),(12,-61),(51,-6),(51,44),(21,91),(-29,109),(-93,83),(-126,59),(-163,10)),(-88,75,6),
    'Low grass and crop mosaic around the two buildings. At the valley pin the ground is Y 74. The southwest turbine hill rises to Y 121 near the turbine pin. This trace samples the valley core.',
    'Walk the rising edges, paths and tree crowns. Give named interiors precedence. The public Y 81 is above the local valley floor.',kind='landscape',rank=10)
add(N,'station','Welcome Center building','Indoor shelter and observation tools','85–102, 145–157 · poi_welcome_center',box(-9,73,-2,-1,76,14),(-7,74,7),
    'Inset in X/Z from nomoon_house. Y 73 allows for fractional farmland in the garden. Iron, wool and garden floor at Y 73, concrete and glass shell at X −10/0 and Z −3/15. The desk recess at X −7 Z 7 stays in the building.',
    'Check interior partitions, the desk and outer shell. Roof and outside pressure plates must stay outside.',kind='building',rank=35,parent='valley',wg=['nomoon_house'],confidence='high')
add(N,'reception','Welcome Center reception','Carl S. and using the observation tool','85–99, 145–150',box(-9,74,-2,-1,76,5),(-7,74,0),
    'Citizens #108 stands on the north side. The outer iron doors occupy X −10 Z 1–2. The internal door line is Z 6. Iron floor at Y 73, supplies along the east wall.',
    'Test both door leaves and the alcove. Only a real dialogue event can establish a conversation with Carl.',kind='room',rank=60,parent='station',wg=['nomoon_house','shelf-nomoon','supplies-nomoon'],confidence='high')
add(N,'glass-door','Door between reception and the greenhouse','Comparing indoor spaces','97–102',box(-3,74,6,-2,75,6),(-3,74,6),
    'Paired iron doors at X −3/−2 over smooth stone. Pressure plates lie on both sides. The old greenhouse polygon includes part of this threshold.',
    'Test while open. Stop on the plate before passing through. No greenhouse credit on the threshold.',kind='threshold',rank=80,parent='station',wg=['nomoon-greenhouse','nomoon_house'],confidence='high')
add(N,'greenhouse','Greenhouse','Plant height, wind shelter and humidity','97–102, 130, 152–157 · poi_greenhouse',
    poly(73,76,(-4,7),(-1,7),(-1,14),(-9,14),(-9,10),(-4,10)),(-2,74,10),
    'Citizens #109 Tanya J. at the east planting bed. Enter past Z 6. Glass divider at X −5 through Z 9 and west return along Z 9. Water, bamboo, sugar cane and crops fill the south wing. Eave glass starts at Y 77. Include feet flooring to 73 on beds.',
    'Walk the L including its corner. The pin above the chest is conceptual. Check the plants from the aisle. Verify Tanya’s task through the interaction and quest plugins.',kind='room',rank=60,parent='station',wg=['nomoon_house','nomoon-greenhouse'],confidence='high',goal='poi-greenhouse')
add(N,'power','Wind Turbine Power Control building','How local wind affects energy choices','43, 97–99, 110, 159–164 · poi_turbine_control',
    poly(74,76,(-105,49),(-98,49),(-98,50),(-95,50),(-95,52),(-99,56),(-105,56)),(-96,74,50),
    'Quartz brick floor at Y 73 and glass/slab roof at Y 78. Iron doors at X −96/−95 Z 49. Follow the diagonal southeast wall, excluding the back hatch.',
    'Verify the north vestibule, machinery and rear door. Keep the distant turbine separate.',kind='building',rank=35,parent='valley')
add(N,'control-room','Kwali T.’s control room','Wind generation compared with solar power','43, 97–99, 159–164',
    poly(74,76,(-104,50),(-98,50),(-98,51),(-96,51),(-96,52),(-99,55),(-104,55)),(-102,74,52),
    'Open work area in front of the iron machinery at Z 56. Citizens #193 floors to (−102,74,53). The guide and public pin use (−101,74,52).',
    'Check the line of sight across the work floor and the inner edge near signs. This is a functional zone in an open room.',kind='room',rank=60,parent='power')
add(N,'gallery','Underground gallery','Choosing a guide for exploration','21–22, 142–143 · intended use unconfirmed',
    box(-55,58,-47,-40,61,-24),(-43,58,-34),
    'White concrete floor Y 57 and ceiling Y 63. East row of Citizens #284–291 and #293. West end gateway at X −56 Z −35/−34 is excluded. Geometric overlap with ocean does not make this room water.',
    'Confirm camp access and purpose of this separate space. Withhold the proposed lesson pending review.',kind='room',rank=60,confidence='low',wg=['ocean'])

# Habitats. Animal locations are evidence for candidate topics, never sightings.
animal='37, 101–104, 126'
add(W,'meadow','Rabbit meadow','Foraging on open grass in the warm season',animal,
    poly(70,74,(112,105),(117,102),(125,102),(130,105),(130,109),(126,112),(119,114),(114,112)),(121,72,110),
    'Grass rises from Y 69–70 in the northwest to Y 72 on the southeast. Edge set east of wood at X 111 and north of trees near Z 114. #164–166 span X 115–123, including one west of the Journey example.',
    'Check tall grass, the western rabbit and views from both slopes. Do not require a sighting for a location answer.',goal='poi-rabbits')
add(W,'bear-pond','Woodland pond and bear clearing','Water, shade and food during the warm season',animal,
    poly(69,73,(345,39),(349,37),(354,39),(357,44),(358,50),(355,52),(352,49),(348,48),(346,45)),(350,71,47),
    'Water patch narrows near X 350 Z 44. Trace the banks between the woods to the west, north and south. #168–170 stand by the pond and on the grass. #380–381 fish are in the water.',
    'Walk around the trees at Z 49–52. Check whether the southeast bear is visible from the bank.')
add(W,'shallows','Sandy axolotl shallows','Amphibian habitat at the water’s edge',animal+', 156–165',
    poly(61,65,(208,-89),(216,-90),(220,-85),(221,-81),(215,-76),(210,-76),(208,-81)),(214,63,-83),
    'The Y 62 sand spits pinch an inlet around X 213–216. Citizens #232–234 use salamander labels. The public name is Axolotls.',
    'Confirm species vocabulary and the quest’s swapped location labels. Check from dry sand before entering water.')
add(W,'summit','Rocky bird nesting ledge','Summer nesting and migration',animal+', 156, 165',
    poly(185,189,(273,342),(276,340),(280,342),(282,346),(279,348),(275,347),(273,345)),(277,187,345),
    'Gravel and stone cap near Y 186. Slopes drop several blocks to the west and south. #235–238 surround the protected eggs patch at X 277–278 Z 344–345.',
    'Inspect the rise without interacting with protected blocks. Check views from below. Do not imply the birds stay in winter.',wg=['eggs'])
add(F,'bear-cut','Snow opening above the bear den','Shelter under the snow',animal+' · poi_polarbearden',
    poly(69,73,(346,-99),(348,-99),(350,-96),(350,-93),(347,-93),(346,-96)),(348,69,-96),
    'The cut narrows at Y 69 near X 348 Z −96 and opens southeast at Y 72. #173 is outside the lower den. The snow surface is distinct from the chamber.',
    'Test the descent and sight into the chamber from the lip. Keep observers above the roof out of the den label.',wg=['polarbearden'])
add(F,'bear-den','Lower bear den','Winter shelter and hibernation',animal+' · poi_polarbearden',
    poly(67,68,(345,-100),(347,-100),(348,-99),(348,-97),(346,-97),(345,-98)),(346,67,-98),
    'Hay and podzol floor at Y 66, dirt roof in the north. #174 and #187 sit near Z −99. Narrowed the original protected range to the lower air pocket.',
    'Test room for a standing player and verify the opening. Looking down from the snow is a separate perspective.',wg=['polarbearden'],confidence='high')
add(F,'burrow-lip','Snow opening by the rabbit burrow','How snow cover can shelter small animals',animal+' · poi_rabbitden',
    poly(73,75,(329,-250),(331,-251),(333,-249),(333,-248),(331,-247),(329,-248)),(330,74,-250),
    'The opening shifts west as it rises. Snow and exposed wood frame the upper slit at X 330–331. #171–172 are below it.',
    'Check sight from the surface and footing. The sample is on the snowy rim above the tiny cavity.',wg=['rabbitden'],confidence='low')
add(F,'burrow','Rabbit burrow','A small cavity beneath winter snow',animal+' · poi_rabbitden',
    box(331,71,-249,332,72,-248),(331,72,-248),
    'Oak floor at Y 71 on the west, podzol at Y 70 on the east. Air at Y 72 forms a two-by-two pocket inside rabbitden at the two rabbit records.',
    'Confirm whether a camper fits or should observe from above. Keep context only even when the public marker is inside.',wg=['rabbitden'])
add(M,'thaw-pond','Thawing inlet by the fishing bears','Comparing open water, ice and access to food',animal,
    poly(61,65,(208,-89),(212,-91),(218,-90),(221,-86),(222,-81),(216,-77),(211,-77),(207,-82)),(218,63,-84),
    'Remnant ice and sand surround open water at Y 62 near #178 and #180 and fish #383–385. The same coordinates in Warm lead to a different animal scene.',
    'Compare the ice margin and the view from land. Do not claim a bear is fishing from coordinates alone.')
add(M,'thaw-wood','Woodland clearing in the thaw','Rabbit habitat as the snow retreats',animal,
    poly(67,70,(355,-80),(361,-80),(365,-77),(365,-73),(361,-71),(357,-72),(354,-75)),(360,68,-74),
    'Podzol floor near Y 67 with mushrooms and berry bushes, bounded by timber near Z −71 and the eastern wood edge. #176–177 at X 359–361. Quest custom14 includes an observation here.',
    'Confirm a safe view around berry bushes. No corresponding public rabbit marker for Melting.')
add(M,'bird-rail','Spring bird overlook','Birds returning during the thaw',animal+', 165',
    box(348,85,-342,354,87,-341),(350,85,-342),
    'Smooth stone walkway at Y 84 between iron rails. #386–387 perch to its west. The Spring birds marker at X 347 Z −341 is on the rail. The helicopter launch is farther east.',
    'Confirm sight over the railing. Do not guide onto it or assume the adjacent helicopter has been boarded.')
add(W,'zoology','Observation walkway by the helipad','The zoologist’s migration study','77, 89, 101–107, 165',
    box(348,85,-342,354,86,-341),(350,85,-342),
    'Two-block-wide stone deck next to #216. The east end stops before the pad, the protected helicopter and the launch volume.',
    'Verify the approach from the stair. Meeting the zoologist requires an interaction.')
for w,floor,who in [(W,81,'Citizens #206 and #208'),(F,89,'Placeholder records #209–210'),(M,87,'Placeholder records #214–215')]:
    add(w,'tower','Research tower upper floor','Studying life across extreme seasons','101–106, 146–162 · poi_tower',
        box(398,floor,-455,405,floor+2,-450),(403,floor,-450),
        f'The tower region includes exterior walls. Inset by one block. Slab floor at Y {floor-1}, iron door at X 402 Z −450. {who}.',
        'Test the landing separately from the room and roof. The outside pressure plate is present only in Warm. Confirm access.',kind='building',rank=35,wg=['tower'],confidence='high')
    add(w,'lab','Upper research room','Comparing bird and amphibian survival','101–106, 152–162 · poi_tower',
        poly(floor,floor+2,(398,-455),(405,-455),(405,-454),(401,-454),(401,-450),(398,-450)),
        (400,floor,-454),
        f'{who} on this level. Tables to the west and a separate stairwell southeast of the inner partition at X 402 and Z −453. The room ends before the iron door.',
        ('Resolve the guide and public Herpetologist pin at X −95 against #206 at X 400. Do not relocate the pin.' if w==W else 'Verify room access and the placeholder roles. Do not introduce an NPC by name here.')+(' Check the wooden divider and bunk annex.' if w==M else ''),kind='room',rank=60,parent='tower',wg=['tower'])
add(W,'tower-base','Ground level under the research tower','How scientists compare seasons','105–106, 146–150 · poi_tower',
    poly(72,76,(398,-456),(405,-456),(405,-452),(407,-450),(407,-447),(403,-447),(401,-449),(398,-449)),(405,73,-448),
    'Open undercroft between diorite supports and iron bars. The southeast corner includes #239. The combined lab and time travel pin is here below the lab, south of the gateway.',
    'Decide whether the goal is the mechanic, lab or gateway. Check the path blocks and stair foot.',kind='landmark')
# Incoming portal positions and outgoing approaches remain distinct, even for the same XYZ.
for w in W,F,M:
    add(w,'platform','Time machine platform','Seasonal contrasts on an Earth tilted 90 degrees','19–30, 95–105, 131, 140–144',
        box(186,83,172,193,85,179),(190,83,172),
        'Eight-by-eight smooth stone floor at Y 82. Central equipment at Z 175–178 and a gateway one block past the southern edge.'+(' Clara #154 stands in the northeast.' if w==W else ''),
        ('The southern strip can quit Measuring Migrations. Keep away during ordinary tests.' if w==W else 'Check the usable edges around the equipment and snow.'),kind='landmark',rank=30,confidence='high',wg=['sidequest-clear'] if w==W else [])
    if w==W:
        add(w,'hub-edge','Hub exit approach','Leaving the warm-season platform','77, 131',box(188,83,179,191,85,179),(189,83,179),
            'The sidequest-clear command area covers this row. In Warm the next plane at Z 180 goes toward hub-L1.',
            'Restricted test only. Entering can quit Measuring Migrations. Never present this as a seasonal route.',kind='approach',rank=70,parent='platform',wg=['sidequest-clear'],confidence='high')
        add(w,'hub-plane','Hub gateway','Exit from the warm-season platform','131',box(189,83,180,190,84,180),(189,83,180),
            'tiltedwarm2hub occupies this exact gateway. It is unrelated to the Warm tower gateway.',
            'Do not recommend leaving camp. Check applicable Hub restrictions with staff.',kind='trigger',rank=80,confidence='high')
for w,dest,key in [(W,'Frozen','tiltedwarm2frozen'),(F,'Melting','tiltedfrozen2melting'),(M,'Warm','tiltedmelting2warm')]:
    warm=w==W
    add(w,'time-approach','Time portal approach','Comparing light and temperature across seasons','94–105, 131',
        box(400,73,-457,403,75,-456) if warm else box(189,83,179,190,84,179),
        (401,73,-457) if warm else (189,83,179),
        ('Diorite sill under the tower sign, facing north.' if warm else 'Last smooth stone row before the gateway, facing south.')+f' {key} is intended to lead toward {dest}.',
        ('The public Travel to winter name conflicts with the chain toward Warm. ' if w==M else '')+'Check orientation, input and permissions. No season change on approach.',kind='approach',rank=70,parent=None if warm else 'platform')
    add(w,'time-plane','Time gateway','Transit between seasons','105, 131',
        box(400,73,-458,403,75,-458) if warm else box(189,83,180,190,84,180),
        (401,73,-458) if warm else (189,83,180),
        f'Exact {key} trigger in portalData.yml. The first configured target is in the Melting shaft.',
        'Check cancelled or denied transfer. Never equate entering a trigger with successful arrival.',kind='trigger',rank=80,confidence='high')
for w,geom,pos,ref,why in [
    (W,box(189,83,173,191,84,174),(190,83,174),'tiltedwarm','Smooth stone row north of the machinery, west of Clara. Shared with other arrivals.'),
    (F,poly(80,82,(382,-411),(385,-412),(386,-410),(385,-408),(382,-409)),(384,81,-410),'tiltedfrozen','Snow layer over snow block at Y 80, on the snowfield south of the tower.'),
    (M,poly(68,70,(412,-506),(415,-506),(417,-504),(415,-503),(412,-504)),(413,69,-505),'tiltedmelting','Snow on a low sandy rise by the shoreline. Same UUID as the tunnel, far outside its footprint.')]:
    add(w,'landing', {W:'North end of the time platform',F:'Snowfield below the tower',M:'Snowy rise by the thawing shore'}[w],
        'Compare ground cover, light and temperature','94–105, 131',geom,pos,
        f'Configured destination {ref}. '+why,
        'Provisional landing vicinity only. Require a successful matching transfer and checked final footing for an arrival statement. Re-survey this small patch on staging.',kind='landing',rank=65,parent='platform' if w==W else None,confidence='low')
add(M,'shaft','Time travel shaft','Months passing between seasons','105, 131',box(-1011,-49,432,-1007,310,436),(-1009,231,434),
    'Matches timetraveltunnel, including exit denial and effects. Gateway bands split the column. Barriers at center Y 83, 230 and 288 invalidate a walking interpretation.',
    'Suppress the Melting label. Check the intended Jump! cue, slow falling and month holograms with staff. No automatic navigation.',kind='transit',rank=90,wg=['timetraveltunnel'],confidence='high')
for key,y,lo,hi,label in [('zero',299,235,237,'upper'),('one',231,90,94,'middle'),('two',84,-39,-36,'lower')]:
    add(M,'shaft-'+key,'Time shaft, '+label+' gateway','Months passing between seasons','105, 131',
        box(-1011,lo,432,-1007,hi,436),(-1009,lo,434),
        f'warp{key} trigger below time{key} at feet block Y {y}. The preview.2 scene example and vertical order agree. Live behavior is unverified.',
        'No stable landing or route approval. Verify the exact post-teleport result in the destination world.',kind='transit',rank=95,parent='shaft',wg=['timetraveltunnel'],confidence='high')
atlas['bare_surface']=dict(source='coast-surfaces.json', rule='Require top material in allowed list and feet floor at surface block Y + 1 or + 2. Unknown columns fail closed. Apply in addition to WorldGuard geometry.',allowed=['coarse_dirt','dirt','stone','cobblestone'])
data=json.loads((base/'existing-context.json').read_text())
atlas['transfers']={}
for src,warp in data['transition_candidates']:
    portal=data['portals'][src]
    via=data['destinations'][portal['destination_key']]
    last=data['portals'][warp]
    final=data['destinations'][last['destination_key']]
    atlas['transfers'][src]=dict(approved=False,source_uuid=portal['source_uuid'],approach='scene-time-approach',trigger='scene-time-plane',intermediate_uuid=via['world_uuid'],existing_journey_scene=[via["world_uuid"],"timetraveltunnel"],intermediate_xyz=via['position_sample']['xyz'],next_trigger=warp,next_region='scene-shaft-'+warp[4:],final_uuid=final['world_uuid'],configured_floor_xyz=final['position_sample']['xyz'],landing='scene-landing',requires='Verified corresponding final hop, successful uncancelled teleport, current actual destination UUID and stable feet on verified landing. Do not infer the first hop from a later position.')
if __name__=='__main__':
    save('atlas.json',atlas)
    for u,d in worlddata.items():
        print(d['name'],len(d['regions']))
        for k,s in d['regions'].items():
            print(k,s['sample'],*s['column'].values())

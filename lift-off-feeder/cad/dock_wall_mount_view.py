"""Create the interactive wall-mount review from the shared CAD viewer."""

from pathlib import Path
import sys


page = Path(__file__).with_name('dock-thread-assembly.html').read_text()


def replace(original, replacement):
    global page
    if page.count(original) != 1:
        raise ValueError(f'Expected one viewer template occurrence of {original!r}')
    page = page.replace(original, replacement)


replace('Manual feeder · Bench assembly', 'Manual feeder · Direct drybox mount')
replace('Manual feeder bench assembly', 'Feeder mounted to the drybox wall')
replace('disabled>Assembled</button>', 'disabled>Cranking</button>')
replace('disabled>Exploded</button>', 'disabled>Exploded mount</button>')
replace('disabled>Filament section</button>', '''disabled>Filament cutaway</button>
    <button data-mode="storage" aria-pressed="false" disabled>Storage cutaway</button>
    <button data-mode="underside" aria-pressed="false" disabled>Base underside</button>
    <button id="turn" aria-pressed="false" disabled>Turn to feed</button>''')
replace('      <ul id="parts"></ul>', '''      <p id="explanation" aria-live="polite"></p>
      <ul id="parts"></ul>''')
replace('footer{margin-top:.75rem;font-size:.85rem}', '''footer{margin-top:.75rem;font-size:.85rem}
#explanation{font-size:.85rem;line-height:1.45;margin:.1rem 0 .75rem}
.part[hidden]{display:none}
.part[aria-pressed=false] .number{background:color-mix(in srgb,var(--part) 35%,white)}''')
replace('<footer><a href="dock-thread-puzzle.html">Inspect the head and base fit</a></footer>',
        '''<footer>
  <p>Push the lugs into the wall face, turn 90°, and pull the insert back into the seats before mounting the feeder. The locknut draws the housing against the wall O-ring.</p>
  <p>Fit an 18 × 2 mm O-ring into the exposed groove on the outlet neck. Remove the outlet PTFE tube for storage. Slide the winged filament stop onto the filament. Leave up to 20 mm past the collet, bend the tip sideways just beyond the stop, and tug gently to confirm it holds. Screw the original drybox cap over the ring once it clears the tip.</p>
  <!-- print-project -->
</footer>''')

start = page.index('const catalog=[')
catalog_end = '// End of template parts catalog.'
if page.count(catalog_end) != 1:
    raise ValueError('Expected one parts catalog end marker')
stop = page.index(catalog_end, start) + len(catalog_end)
page = page[:start] + '''const catalog=[
  ['thread-base','Rigid base and neck','PLA','#3c6b9d',[5,0,-13],[-34,0,-6]],
  ['wall-panel','Drybox wall section','Existing','#b8b1a4',[-22,0,0],[-48,0,21]],
  ['wall-nut','Drybox locknut','PLA','#73523d',[-41,0,0],[-52,0,-9]],
  ['wall-seal','Drybox face O-ring','22 × 2 mm','#bf3863',[-10,0,0],[-46,0,13]],
  ['wall-insert','Upright keyed wall insert','PLA','#559778',[-3,-8,21],[-52,0,4]],
  ['left-tube','Enclosed inlet liner','PTFE 4 mm','#aad9cb',[-12,0,33],[-36,0,0]],
  ['outlet-fitting','HANGLIFE PC4-M10','On hand','#727984',[0,0,0],[44,0,3.8]],
  ['right-tube','Outlet tube','PTFE 4 mm','#aad9cb',[0,0,0]],
  ['outlet-cap','Original drybox cap','PLA','#cf7050',[25,0,-3],[56,0,8]],
  ['outlet-gasket','Outlet neck O-ring','NBR 18 × 2 mm','#9e3c69',[13,0,8],[39.4,0,10]],
  ['filament-stop','Winged filament stop','PLA','#c59c4b',[6,0,14],[52,0,5]],
  ['storage-lid','Storage lid','PLA','#c16b2f',[0,0,0]],
  ['face-gasket','Captured lid gasket','TPU 95A','#9e3c69',[0,0,0]],
  ['thread-collar','Shortened collar','PLA','#c47b38',[0,0,0]],
  ['solid-head','Head with tighter journals','PLA','#7b62a4',[0,0,0]],
  ['thread-rotor','Crank arm','PLA','#c89a31',[0,0,0]],
  ['grip-shell','Finger grip','PLA','#718942',[0,0,0]],
  ['grip-pin','Grip pin','PLA','#a9ad55',[0,0,0]],
  ['headed-axle','Headed axle','PLA','#327c94',[0,0,0]],
  ['front-nut','Axle nut','PLA','#a44e63',[0,0,0]],
  ['wheel-hub','Keyed drive hub','PLA','#bd6739',[0,0,0],[0,0,14.6]],
  ['thread-tread','Drive tire','TPU 95A','#267e62',[0,0,0],[0,0,19.7]],
  ['bearing','693 bearing','On hand','#adb9c0',[0,0,0]],
  ['bearing-screw','M3 × 16 screw','On hand','#566575',[0,0,0]],
  ['bearing-nut','M3 hex nut','On hand','#7b8992',[0,0,0]],
  ['driver-plug','Bearing-port plug','TPU 95A','#9d4e92',[0,0,0]],
  ['filament','Filament','1.75 mm','#eb7d32',[0,0,0]],
];
const wallStack=new Set(['thread-base','wall-panel','wall-nut','wall-seal','wall-insert','left-tube']);
const outletStack=new Set(['outlet-fitting','outlet-cap','outlet-gasket','filament-stop']);
const sectionLabels=new Set([...wallStack,...outletStack,'wheel-hub','thread-tread']);
const lidParts=new Set(['storage-lid','face-gasket','outlet-cap','outlet-gasket','filament-stop']);
const operatingParts=new Set(['thread-collar','solid-head','thread-rotor','grip-shell','grip-pin',
  'headed-axle','front-nut','wheel-hub','thread-tread']);
const rotatingParts=new Set([...operatingParts].filter(id=>id!=='solid-head'&&id!=='thread-collar'));
const descriptions={
  assembled:'Viewed from the handle side, turn the crank counterclockwise to feed filament to the right. The curved arrow marks the crank direction. The straight arrow marks the filament direction.',
  section:'The nominal gap is 0.90 mm with the axle centered. The bearing seat is 0.20 mm higher than on the tested base. Filament travels from the drybox on the left. The raised outlet ramp brings a low filament tip to the flared tube entrance.',
  storage:'The raised top bar gives you a grip for turning the lid. The captured TPU bead stands 0.60 mm proud before compression. The side cap seals over the exposed O-ring and leaves 3 mm beyond a 20 mm filament tail.',
  exploded:'The green insert pushes into the blue neck and turns a quarter turn to lock. The outlet cap screws over the fitting after you remove the outlet tube.',
  underside:'The feeder base, neck, and wall flange sit on one plane. That gives the neck a continuous first layer all the way to the flange.',
};
function inView(id,mode){
  if(mode==='exploded')return wallStack.has(id)||outletStack.has(id);
  if(mode==='underside')return id==='thread-base';
  if(mode==='storage')return !operatingParts.has(id)&&id!=='right-tube';
  return id==='outlet-gasket'||!lidParts.has(id);
}
''' + page[stop:]

replace('const oblique=new T.Vector3(.78,-1.12,.92).normalize();',
        'const oblique=new T.Vector3(-.30,-1.12,.70).normalize();')
replace('const sectionDirection=new T.Vector3(.11,-1,.26).normalize();',
        '''const sectionDirection=new T.Vector3(-.06,-1,.12).normalize();
const undersideDirection=new T.Vector3(-.22,-.85,-1.3).normalize();''')
replace("new GLTFLoader().loadAsync('dock-thread-assembly.glb');", """new GLTFLoader().loadAsync('dock-square-wall-mount.glb');
  const gasket=assembly.getObjectByName('face-gasket');
  const seated=assembly.getObjectByName('gasket-seated');
  seated.geometry.computeVertexNormals();
  seated.geometry.computeBoundingBox();
  const freeGasket=gasket.geometry;
  seated.visible=false;
  const outletGasket=assembly.getObjectByName('outlet-gasket');
  const outletSeated=assembly.getObjectByName('outlet-gasket-seated');
  outletSeated.geometry.computeVertexNormals();
  outletSeated.geometry.computeBoundingBox();
  const outletFree=outletGasket.geometry;
  outletSeated.visible=false;
  const filament=assembly.getObjectByName('filament');
  const parkedFilament=assembly.getObjectByName('stored-filament');
  parkedFilament.geometry.computeVertexNormals();
  parkedFilament.geometry.computeBoundingBox();
  const liveFilament=filament.geometry;
  parkedFilament.visible=false;""")
replace("  let focused=null;", """  let focused=null;
  let turning=false;
  const turn=byId('turn');
  const xformAxis=new T.Vector3(0,1,0);
  const axleCenter=new T.Vector3(0,0,14.6);
  const slicedView=()=>mode==='section'||mode==='storage';
  const viewDirection=()=>mode==='underside'?undersideDirection:(slicedView()?sectionDirection:oblique);""")
replace('catalog.map(([id,name,material,color,offset],index)=>{',
        'catalog.map(([id,name,material,color,offset,anchor],index)=>{')
replace('center:mesh.geometry.boundingBox.getCenter(new T.Vector3()),',
        'center:anchor?new T.Vector3(...anchor):mesh.geometry.boundingBox.getCenter(new T.Vector3()),')
replace('      mesh.visible=!focused||focused===part;', '''      if(mesh===gasket){
        mesh.geometry=focused===part?freeGasket:seated.geometry;
        section.back.geometry=section.front.geometry=mesh.geometry;
      }
      if(mesh===outletGasket){
        mesh.geometry=focused===part||mode!=='storage'?outletFree:outletSeated.geometry;
        section.back.geometry=section.front.geometry=mesh.geometry;
      }
      if(mesh===filament){
        mesh.geometry=mode==='storage'?parkedFilament.geometry:liveFilament;
        section.back.geometry=section.front.geometry=mesh.geometry;
      }
      mesh.visible=inView(mesh.name,mode)&&(!focused||focused===part);
      button.hidden=!inView(mesh.name,mode);
      mesh.rotation.y=0;''')
replace("      const sliced=mode==='section'&&!focused;",
        "      const sliced=slicedView()&&!focused;")
replace("      marker.hidden=mode!=='exploded'||!mesh.visible||Boolean(focused);",
        "      marker.hidden=!(mode==='exploded'||(slicedView()&&sectionLabels.has(mesh.name)))||!mesh.visible||Boolean(focused);")
replace('    scene.updateMatrixWorld(true);', '''    turn.disabled=mode!=='assembled'||Boolean(focused);
    if(turn.disabled)turning=false;
    turn.setAttribute('aria-pressed',String(turning));
    byId('explanation').textContent=descriptions[mode];
    scene.updateMatrixWorld(true);''')
page = page.replace("mode==='section'?sectionDirection:oblique", "viewDirection()")
replace("  byId('fit').onclick=()=>fit(viewDirection());",
        """  turn.onclick=()=>{turning=!turning;layout();};
  byId('fit').onclick=()=>fit(viewDirection());""")
replace("  for(const button of document.querySelectorAll('button'))button.disabled=false;",
        "  for(const button of [...buttons,byId('fit'),byId('all')])button.disabled=false;")
replace('  renderer.setAnimationLoop(()=>{', '''  let angle=0;
  let previousFrame;
  renderer.setAnimationLoop((now)=>{
    if(turning){
      angle=(angle-Math.min(now-(previousFrame??now),50)*.00155)%(2*Math.PI);
      for(const {mesh} of parts){
        if(!rotatingParts.has(mesh.name))continue;
        mesh.rotation.y=angle;
        mesh.position.copy(axleCenter).applyAxisAngle(xformAxis,angle).negate().add(axleCenter);
      }
    }else{
      angle=0;
    }
    previousFrame=now;''')
replace('    for(const {mesh,marker,center} of parts){',
        '''    for(const {mesh,marker,center} of parts){
      if(!mesh.visible||(slicedView()&&!sectionLabels.has(mesh.name)))continue;''')
replace("    if(mode!=='exploded'||focused)return;", "    if((mode!=='exploded'&&!slicedView())||focused)return;")

Path(sys.argv[1]).write_text(page)

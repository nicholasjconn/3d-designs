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
    <button id="turn" aria-pressed="false" disabled>Turn crank</button>''')
replace('      <ul id="parts"></ul>', '''      <p id="explanation" aria-live="polite"></p>
      <ul id="parts"></ul>''')
replace('footer{margin-top:.75rem;font-size:.85rem}', '''footer{margin-top:.75rem;font-size:.85rem}
#explanation{font-size:.85rem;line-height:1.45;margin:.1rem 0 .75rem}
.part[hidden]{display:none}
.part[aria-pressed=false] .number{background:color-mix(in srgb,var(--part) 35%,white)}''')
replace('<footer><a href="dock-thread-puzzle.html">Inspect the head and base fit</a></footer>',
        '''<footer>
  <p>Bench test with the original base, collar, crank, grip, axle and axle nut.</p>
  <p>The sideways male wall thread needs a printed locknut fit test. The outlet seal for storage is pending.</p>
</footer>''')

start = page.index('const catalog=[')
stop = page.index('const scene=', start)
page = page[:start] + '''const catalog=[
  ['thread-base','Rigid base and neck','PLA','#3c6b9d',[5,0,-13],[-34,0,-6]],
  ['wall-panel','Drybox wall section','Existing','#b8b1a4',[-22,0,0],[-48,0,21]],
  ['wall-nut','Drybox locknut','PLA','#73523d',[-41,0,0],[-52,0,-9]],
  ['wall-seal','Drybox face O-ring','22 × 2 mm','#bf3863',[-10,0,0],[-46,0,13]],
  ['left-tube','Enclosed inlet liner','PTFE 4 mm','#aad9cb',[-12,0,33],[-36,0,0]],
  ['outlet-fitting','HANGLIFE PC4-M10','On hand','#727984',[0,0,0],[44,0,3.8]],
  ['right-tube','Outlet tube','PTFE 4 mm','#aad9cb',[0,0,0]],
  ['storage-lid','Storage lid','PLA','#c16b2f',[0,0,0]],
  ['face-gasket','Captured lid gasket','TPU 95A','#9e3c69',[0,0,0]],
  ['thread-collar','Shortened collar','PLA','#c47b38',[0,0,0]],
  ['solid-head','Head with tighter journals','PLA','#7b62a4',[0,0,0]],
  ['thread-rotor','Crank arm','PLA','#c89a31',[0,0,0]],
  ['grip-shell','Finger grip','PLA','#718942',[0,0,0]],
  ['grip-pin','Grip pin','PLA','#a9ad55',[0,0,0]],
  ['headed-axle','Headed axle','PLA','#327c94',[0,0,0]],
  ['front-nut','Axle nut','PLA','#a44e63',[0,0,0]],
  ['thread-tread','Drive wheel','TPU 95A','#267e62',[0,0,0],[0,0,19.7]],
  ['bearing','693 bearing','On hand','#adb9c0',[0,0,0]],
  ['bearing-screw','M3 × 16 screw','On hand','#566575',[0,0,0]],
  ['bearing-nut','M3 hex nut','On hand','#7b8992',[0,0,0]],
  ['driver-plug','Bearing-port plug','TPU 95A','#9d4e92',[0,0,0]],
  ['filament','Filament','1.75 mm','#eb7d32',[0,0,0]],
];
const wallStack=new Set(['thread-base','wall-panel','wall-nut','wall-seal','left-tube']);
const sectionLabels=new Set([...wallStack,'outlet-fitting','thread-tread']);
const lidParts=new Set(['storage-lid','face-gasket']);
const operatingParts=new Set(['thread-collar','solid-head','thread-rotor','grip-shell','grip-pin',
  'headed-axle','front-nut','thread-tread']);
const rotatingParts=new Set([...operatingParts].filter(id=>id!=='solid-head'&&id!=='thread-collar'));
const descriptions={
  assembled:'The blue neck bolts to the drybox wall. Your PC4-M10 fitting on the right grips the 4 mm outlet tube. Turn the crank to see the 4 mm nominal wall clearance.',
  section:'With the axle centered, the 95A TPU wheel leaves a 1.25 mm gap to the lower bearing. The PTFE tips sit at their original stops on both sides.',
  storage:'The blind lid replaces the crank head and presses its captured TPU gasket against the rim. The PC4-M10 bore still needs a closure for sealed storage.',
  exploded:'The threaded stem enters the wall from the feeder side. The O-ring sits in the flange and the printed PLA locknut tightens inside the drybox. Select a part to inspect it.',
  underside:'The feeder base, neck, and wall flange sit on one plane. That gives the neck a continuous first layer all the way to the flange.',
};
function inView(id,mode){
  if(mode==='exploded')return wallStack.has(id);
  if(mode==='underside')return id==='thread-base';
  if(mode==='storage')return !operatingParts.has(id);
  return !lidParts.has(id);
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
  seated.visible=false;""")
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
      angle=(angle+Math.min(now-(previousFrame??now),50)*.00155)%(2*Math.PI);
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

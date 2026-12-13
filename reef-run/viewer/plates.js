// H2D project placements in mm, then XYZ rotations in degrees. Filament estimates from the matching Studio slice.
const plates = [{"number":1,"label":"Lagoon and shark","seconds":27958,"grams":288.7,"materials":[["#fff5dc",8.13,0],["#122f50",268.44,1],["#26bfca",12.13,1]],
  "parts":{"Lagoon":[135.0,110.86,-0.0,0,0,90],
  "Jaw":[207.32979,18.98713,-18.1,0,0,0],
  "Shark":[211.51269,73.51542,-24.5,0,0,0],
  "Body":[279.925,153.99999,-18.1,0,0,0],
  "Tail":[283.29907,190.0,-23.2,0,0,0],
  "Hinge":[48.48574,261.09999,76.7296,-90,78,0],
  "Shoulder":[-2.0,291.0,37.25,180,0,0],
  "Elbow":[83.0,290.99999,37.5,180,0,0],
  "Guide-1":[189.885,290.99999,-4.45,0,0,0],
  "Guide-2":[204.885,290.99999,-4.45,0,0,0],
  "Guide-3":[219.885,290.99999,-4.45,0,0,0],
  "Follower":[237.885,257.0,-4.55,0,0,0],
  "Lifter":[-12.30495,207.75774,-3.65,0,0,0]}},
{"number":3,"label":"Guard and school","seconds":14974,"grams":103.25,"materials":[["#fff5dc",79.14,0],["#122f50",4.81,1],["#26bfca",1.6,1],["#ff773c",17.7,1]],
  "parts":{"Guard":[135.0,110.86,17.3,180,0,90],
  "Minnow-1":[268.09999,125.45,-19.85,0,0,0],
  "Minnow-2":[271.89999,159.45,-19.85,0,0,0],
  "Minnow-3":[268.09999,193.45,-19.85,0,0,0],
  "Lock-1":[390.99999,92.77417,24.5,180,0,0],
  "Lock-2":[247.99999,154.77417,24.5,180,0,0],
  "Lock-3":[125.99998,147.77417,24.5,180,0,0],
  "Lock-4":[390.99999,66.77417,24.5,180,0,0],
  "Lock-5":[247.99999,68.77418,24.5,180,0,0],
  "Lock-6":[125.99998,139.77418,24.5,180,0,0]}},
{"number":2,"label":"Water and reef","seconds":25389,"grams":206.54,"materials":[["#26bfca",149.88,0],["#fff5dc",30.06,1],["#ff773c",26.6,1]],
  "parts":{"Water":[137.0,118.0,-8.6,0,0,0],
  "Crank":[109.0,270.0,-8.6,0,0,0],
  "Runner-1":[268.00001,54.0,-8.6,0,0,0],
  "Runner-2":[268.00001,82.0,-8.6,0,0,0],
  "Runner-3":[268.00001,110.0,-8.6,0,0,0],
  "Wake-1":[206.0,244.99999,-18.45,0,0,0],
  "Wake-2":[206.0,270.99999,-18.45,0,0,0],
  "Wake-3":[206.0,296.99999,-18.45,0,0,0],
  "Reef":[273.0,174.0,-18.8,0,0,0]}}]

// OrbitControls also supports Shift-drag, right drag and two-finger pan.
function dragControls(camera,canvas,toolbar){
  const {T,OrbitControls}=REEF
  const ctrl=new OrbitControls(camera,canvas)
  ctrl.minZoom=.55
  ctrl.maxZoom=10
  const options=['Rotate','Pan'].map((label,i)=>{
    const button=document.createElement('button')
    button.textContent=label
    button.onclick=()=>select(i)
    toolbar.append(button)
    return button
  })
  function select(i){
    options.forEach((b,j)=>b.setAttribute('aria-pressed',i===j))
    ctrl.mouseButtons.LEFT=i?T.MOUSE.PAN:T.MOUSE.ROTATE
    ctrl.touches.ONE=i?T.TOUCH.PAN:T.TOUCH.ROTATE
    canvas.style.cursor=i?'move':'grab'
  }
  select(0)
  return ctrl
}

function plateViews(objects){
  const {T}=REEF
  const colors={'#122f50':'Dark Blue Matte','#fff5dc':'Jade White Basic',
                '#26bfca':'Turquoise Basic','#ff773c':'Mandarin Orange Matte'}
  const duration=seconds=>{
    const mins=Math.round(seconds/60)
    return Math.floor(mins/60)+' h '+mins%60+' min'
  }
  const total=key=>plates.reduce((n,p)=>n+p[key],0)
  const grams=n=>n.toFixed(1)+' g'
  document.querySelector('#total').textContent=duration(total('seconds'))+' · '+grams(total('grams'))+' PLA'
  const grid=document.querySelector('#beds')
  const dialog=document.querySelector('#detail')
  for(const plate of plates){
    const card=document.createElement('section')
    card.className='bed'
    const rows=plate.materials.map(([hex,g,nozzle])=>
      '<tr><td><i style="background:'+hex+'"></i>'+colors[hex]+'</td><td>'+
      (nozzle?'Right AMS':'Left')+'</td><td>'+g.toFixed(2)+' g</td></tr>').join('')
    const title='Plate '+plate.number+' · '+plate.label
    card.innerHTML='<small>Plate '+plate.number+' &nbsp; / &nbsp; '+Object.keys(plate.parts).length+
      ' parts</small><h3>'+plate.label+'</h3><div class="inspect"><div class="surface"></div>'+
      '<div class="tools"><div class="drag"></div><button class="home">Reset</button>'+
      '<button class="expand">Expand</button></div></div>'+
      '<div class="estimate">'+duration(plate.seconds)+'<span>'+grams(plate.grams)+'</span></div>'+
      '<table><thead><tr><th>PLA</th><th>Feed</th><th>Weight</th></tr></thead><tbody>'+rows+'</tbody></table>'
    grid.append(card)
    const inspect=card.querySelector('.inspect'),surface=card.querySelector('.surface')
    const renderer=new T.WebGLRenderer({alpha:true,antialias:true})
    renderer.setPixelRatio(Math.min(devicePixelRatio,2))
    renderer.domElement.setAttribute('aria-label',title+' in print orientation')
    surface.append(renderer.domElement)
    const scene=new T.Scene(),camera=new T.OrthographicCamera(-1,1,1,-1,.1,1800)
    camera.up.set(0,0,1)
    const ctrl=dragControls(camera,renderer.domElement,card.querySelector('.drag'))
    const light=new T.DirectionalLight(0xfff8eb,2.45)
    light.position.set(-270,-290,390)
    renderer.shadowMap.enabled=true
    renderer.shadowMap.type=T.PCFShadowMap
    light.castShadow=true
    light.shadow.mapSize.set(1024,1024)
    Object.assign(light.shadow.camera,{left:-256,right:256,top:256,bottom:-256,near:150,far:1050})
    light.shadow.normalBias=.09
    light.shadow.bias=-.00008
    scene.add(new T.HemisphereLight(0xffffff,0xdfeefc,1.95),light)

    // The animated scene already contains every colored volume in part-local coordinates.
    for(const obj of objects){
      const placement=plate.parts[obj.name]
      if(!placement)continue
      const [x,y,z,rx,ry,rz]=placement
      const part=new T.Mesh(obj.geometry,obj.material.clone())
      part.material.color.set(obj.userData.color)
      part.position.set(x-175,y-160,z)
      const rad=Math.PI/180
      part.rotation.set(rx*rad,ry*rad,rz*rad,'ZYX')
      part.castShadow=part.receiveShadow=true
      scene.add(part)
    }
    // The bed and its 20 mm grid disappear underneath to reveal face-down decoration.
    const bed=new T.Mesh(new T.PlaneGeometry(350,320),new T.MeshStandardMaterial({color:0x9bbcbf,roughness:1}))
    bed.receiveShadow=true
    bed.position.z=-.4
    const gridPoints=[]
    for(let x=-160;x<=160;x+=20)gridPoints.push(x,-160,0,x,160,0)
    for(let y=-160;y<=160;y+=20)gridPoints.push(-175,y,0,175,y,0)
    const lines=new T.BufferGeometry()
    lines.setAttribute('position',new T.Float32BufferAttribute(gridPoints,3))
    const marks=new T.LineSegments(lines,new T.LineBasicMaterial({color:0xd5e9e5}))
    marks.position.z=-.2
    scene.add(bed,marks)

    function render(){
      bed.visible=marks.visible=camera.position.z>ctrl.target.z
      renderer.render(scene,camera)
      renderer.shadowMap.autoUpdate=false
    }
    function size(){
      const w=surface.clientWidth,h=surface.clientHeight
      if(!w||!h)return
      const height=Math.max(382*h/w,330)
      camera.left=-height*w/h/2
      camera.right=-camera.left
      camera.top=height/2
      camera.bottom=-camera.top
      camera.updateProjectionMatrix()
      renderer.setSize(w,h,false)
      render()
    }
    function reset(){
      camera.position.set(0,-340,690)
      ctrl.target.set(0,0,7)
      camera.zoom=1
      camera.updateProjectionMatrix()
      ctrl.update()
      size()
    }
    reset()
    ctrl.addEventListener('change',render)
    new ResizeObserver(size).observe(surface)
    card.querySelector('.home').onclick=reset
    const expand=card.querySelector('.expand')
    expand.onclick=()=>{
      if(dialog.open){dialog.close();return}
      dialog.querySelector('h3').textContent=title
      dialog.append(inspect)
      expand.textContent='Close'
      dialog.showModal()
      expand.focus()
      size()
      dialog.onclose=()=>{
        card.querySelector('.estimate').before(inspect)
        expand.textContent='Expand'
        expand.focus({preventScroll:true})
        size()
      }
    }
  }
}

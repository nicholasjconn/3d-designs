// Generate the assembly views from the same meshes and joint transforms as the toy.
async function illustrator(){
 const {T}=REEF, scene=new T.Scene(),{setAngle,objects}=await loadReef(scene)
 const V=(...a)=>new T.Vector3(...a),Z=V(0,0,1),rad=Math.PI/180
 const cam=new T.OrthographicCamera(-1,1,1,-1,.1,2000)
 cam.up.copy(Z)
 const renderer=new T.WebGLRenderer({alpha:true,antialias:true})
 const key=new T.DirectionalLight(0xfff5e7,2.1)
 scene.add(key,new T.HemisphereLight(0xffffff,0xb3cfe5,1.87))
 const fill=new T.DirectionalLight(0xd4edff,1.18);scene.add(fill)
 const byName=Object.fromEntries(objects.map(o=>[o.name,o]))
 // Use lighter top faces and fine outlines to reveal the tracks and sockets.
 const base=byName.Lagoon,pos=base.geometry.attributes.position,colors=[]
 for(let i=0;i<pos.count;i++){
   const z=pos.getZ(i)
   const shade=z<4?'#112c49':z<8.3?'#58859d':'#395f7e'
   colors.push(...new T.Color(shade).toArray())
 }
 base.geometry.setAttribute('color',new T.Float32BufferAttribute(colors,3))
 base.material.vertexColors=true;base.material.color.set(0xffffff)
 for(const mesh of objects){
   if(!/^(Water|Lagoon|Wake|Runner|Crank|Jaw|Tail|Body)/.test(mesh.name))continue
   const ink=new T.LineBasicMaterial({color:mesh===base?0xafd8ee:0x003154,transparent:true,opacity:.56})
   mesh.add(new T.LineSegments(new T.EdgesGeometry(mesh.geometry,35),ink))
   Object.assign(mesh.material,{polygonOffset:true,polygonOffsetFactor:1,polygonOffsetUnits:1})
 }
 const canvas=document.createElement('canvas'),ctx=canvas.getContext('2d')
 // Use projected vertices for tight framing of the part trays and subassemblies.
 function fittedView(){
   const box=new T.Box3(),pt=V(),mat=new T.Matrix4()
   for(const obj of objects)if(obj.visible){
     const a=obj.geometry.attributes.position
     mat.multiplyMatrices(cam.matrixWorldInverse,obj.matrixWorld)
     for(let i=0;i<a.count;i++)box.expandByPoint(pt.fromBufferAttribute(a,i).applyMatrix4(mat))
   }
   const mid=box.getCenter(V()).applyMatrix4(cam.matrixWorld),s=box.getSize(V())
   return [mid,1.18*Math.max(s.x,s.y*canvas.width/canvas.height)]
 }
 function point(name,x,y,z){
   const p=V(x,y,z).applyMatrix4(byName[name].parent.matrixWorld).project(cam)
   return [(p.x+1)*canvas.width/2,(1-p.y)*canvas.height/2]
 }
 function arrow([x,y],[u,v]){
   const a=Math.atan2(v-y,u-x),len=Math.hypot(v-y,u-x),r=Math.min(canvas.width*.018,len*.27)
   if(r<2)return
   ctx.save();ctx.translate(x,y);ctx.rotate(a)
   ctx.beginPath();ctx.moveTo(0,-r*.43);ctx.lineTo(len-r*1.3,-r*.43)
   ctx.lineTo(len-r*1.3,-r);ctx.lineTo(len,0);ctx.lineTo(len-r*1.3,r)
   ctx.lineTo(len-r*1.3,r*.43);ctx.lineTo(0,r*.43);ctx.closePath()
   ctx.strokeStyle='white';ctx.lineWidth=r*.34;ctx.lineJoin='round';ctx.stroke()
   ctx.fillStyle='#ed4422';ctx.fill();ctx.restore()
 }
 function labels(){
   const w=canvas.width
   function dot([x,y],color,label){
     ctx.beginPath();ctx.arc(x,y,.021*w,0,2*Math.PI);ctx.fillStyle=color;ctx.fill()
     ctx.lineWidth=w*.004;ctx.strokeStyle='white';ctx.stroke()
     ctx.fillStyle='#062338';ctx.textAlign='center';ctx.font='bold '+w*.024+'px Arial';ctx.fillText(label,x,y+w*.008)
   }
   const start=point('Lagoon',0,0,18),p=point('Shoulder',65,0,18)
   ctx.beginPath();ctx.moveTo(...p);ctx.lineTo(...start);ctx.lineTo(...point('Lagoon',110,0,18))
   ctx.strokeStyle='#ffffff';ctx.lineWidth=.004*w;ctx.setLineDash([.011*w,.007*w]);ctx.stroke();ctx.setLineDash([])
   ctx.fillStyle='#fff';ctx.font='bold '+w*.033+'px Arial';ctx.textAlign='center'
   ctx.fillText('45°',start[0]+w*.11,start[1]-w*.029)
   dot(p,'#74eff4','S')
   dot(point('Elbow',-22,0,5),'#ff9050','E');dot(point('Follower',-18,0,5),'#ff9050','F')
   for(let i=1;i<=3;i++)dot(point('Guide-'+i,0,0,5),'#ffdb61',i)
 }
 return function draw(s,amount,w=1360,h=1020){
   if(canvas.width!==w||canvas.height!==h){canvas.width=w;canvas.height=h;renderer.setSize(w,h)}
   const angle=s.angle??45
   setAngle(angle)
   for(const o of objects){
     o.visible=s.show.includes(o.name)
     const offset=s.move?.[o.name]??0
     o.position.set(...(Array.isArray(offset)?offset:[0,0,offset])).multiplyScalar(amount)
   }
   scene.updateMatrixWorld(true)
   const yaw=(s.dir[0]+(s.world?0:angle))*rad,tilt=s.dir[1]*rad
   const dir=V(Math.cos(yaw)*Math.cos(tilt),Math.sin(yaw)*Math.cos(tilt),Math.sin(tilt))
   cam.position.copy(dir).multiplyScalar(600);cam.lookAt(0,0,0);cam.updateMatrixWorld(true)
   const [center,width]=s.focus?[V(...s.focus.slice(0,3)).applyAxisAngle(Z,s.world?0:rad*angle),s.focus[3]]:fittedView()
   cam.position.add(center);cam.updateMatrixWorld(true)
   Object.assign(cam,{left:-width/2,right:width/2,top:width*h/(2*w),bottom:-width*h/(2*w)})
   cam.updateProjectionMatrix()
   key.position.set(-.56,.93,1.33).applyQuaternion(cam.quaternion)
   fill.position.set(.88,.32,-.6).applyQuaternion(cam.quaternion)
   renderer.render(scene,cam)
   ctx.clearRect(0,0,w,h);ctx.drawImage(renderer.domElement,0,0)
   if(s.marks)labels()
   if(amount===1)for(const [n,x,y,z,...target] of s.arrows??[]){
     arrow(point(n,x,y,z),point(n,...(target.length===1?[x,y,...target]:target)))
   }
   return canvas.toDataURL('image/png')
 }
}

const pads=[[-87,61],[56,91],[178,52],[-87,-61],[56,-91],[178,-52]]
// The complete scene is local so index.html and assembly.html work offline.
async function loadReef(scene){
const {T}=window.REEF
const bytes=Uint8Array.from(atob(window.reefData),c=>c.charCodeAt(0))
const stream=new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'))
const {poses,parts}=await new Response(stream).json()
const groups={},objects=[]
for(let id of ['fixed','drive','sea',...Object.keys(poses[0])]){
 const g=groups[id]=new T.Group()
 if(id==='drive')g.position.x=138.28
 const driven=Object.hasOwn(poses[0],id)
 g.matrixAutoUpdate=!driven
 ;(driven?groups.sea:scene).add(g)
}
for(const p of parts){
 const geo=new T.BufferGeometry()
 geo.setAttribute('position',new T.Float32BufferAttribute(p.xyz,3));geo.setIndex(p.tri)
 const g=groups[p.group]
 if(p.group==="drive")geo.translate(-g.position.x,0,0)
 const mat=new T.MeshStandardMaterial({color:p.color,roughness:.64,flatShading:true})
 const obj=new T.Mesh(geo,mat);obj.castShadow=obj.receiveShadow=true;obj.name=p.name;obj.userData.group=p.group;obj.userData.color=p.color
 g.add(obj);objects.push(obj)
}
function setAngle(angle){
 const t=angle*Math.PI/180
 groups.sea.rotation.z=t;groups.drive.rotation.z=-2*t
 const sample=angle*4, i=Math.floor(sample),w=sample-i
 const a=poses[i%poses.length],b=poses[(i+1)%poses.length]
 for(const id of Object.keys(a)){
  const m=groups[id].matrix
  for(let j=0;j<3;j++)for(let k=0;k<4;k++)m.elements[k*4+j]=a[id][j][k]*(1-w)+b[id][j][k]*w
  groups[id].matrixWorldNeedsUpdate=true
 }
}
return {groups,objects,setAngle}
}

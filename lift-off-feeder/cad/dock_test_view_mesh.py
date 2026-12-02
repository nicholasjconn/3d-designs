"""Write assembly meshes to GLB."""

import json
import struct

import manifold3d as m
import numpy as np

COLORS={
    'base':'466f9b','head':'8055b2','collar':'b95c2b','axle':'ad3f52','hub':'4b8655',
    'spacer':'805d35','tread':'008579','keeper':'d33e8f','crank':'c39a25','bearing':'a5b1ba',
    'screw':'596a78','inlet':'d3e5e0','outlet':'d3e5e0','filament':'f06a30',
    'lower':'8055b2','upper':'396f88','slide':'bc6638','rotor':'bf9541',
    'bearing-screw':'596a78','bearing-nut':'778795','left-tube':'d3e5e0','right-tube':'bedad2',
    'head-screw--1':'596a78','head-screw-1':'596a78','head-nut--1':'778795','head-nut-1':'778795',
}


def native_mesh(solid):
    mesh=solid.to_mesh64()
    return mesh.vert_properties[:,:3],mesh.tri_verts


def export_glb(path,meshes):
    scene={'asset':{'version':'2.0'},'scene':0,'scenes':[{'nodes':list(range(len(meshes)))}],
           'nodes':[],'meshes':[],'buffers':[],'bufferViews':[],'accessors':[],'materials':[]}
    data=bytearray()
    for name,(vertices,faces) in meshes.items():
        vertices=vertices.astype('<f4');faces=faces.astype('<u4')
        index=len(scene['meshes'])
        scene['nodes'].append({'name':name,'mesh':index})
        color=tuple(int(COLORS[name][i:i+2],16)/255 for i in (0,2,4))
        rgb=[((v+.055)/1.055)**2.4 if v>.04045 else v/12.92 for v in color]
        scene['materials'].append({'name':name,'pbrMetallicRoughness':{'baseColorFactor':rgb+[1],
                                    'roughnessFactor':.70,'metallicFactor':.24 if name in ('bearing','screw') else 0},
                                    'doubleSided':True})
        position=len(scene['accessors'])
        scene['meshes'].append({'name':name,'primitives':[{'attributes':{'POSITION':position},'indices':position+1,'material':index}]})
        for array,component,count,kind,target in [(vertices,5126,len(vertices),'VEC3',34962),(faces,5125,faces.size,'SCALAR',34963)]:
            view=len(scene['bufferViews'])
            scene['bufferViews'].append({'buffer':0,'byteOffset':len(data),'byteLength':array.nbytes,'target':target})
            entry={'bufferView':view,'componentType':component,'count':count,'type':kind}
            if kind=='VEC3':
                entry.update(min=vertices.min(0).tolist(),max=vertices.max(0).tolist())
            scene['accessors'].append(entry)
            data.extend(array.tobytes())
    scene['buffers'].append({'byteLength':len(data)})
    header=json.dumps(scene,separators=(',',':')).encode()
    header+=b' '*(-len(header)%4)
    path.write_bytes(struct.pack('<4sII',b'glTF',2,28+len(header)+len(data))+
                     struct.pack('<I4s',len(header),b'JSON')+header+
                     struct.pack('<I4s',len(data),b'BIN\0')+data)



def reference_parts(path):
    raw=path.read_bytes()
    count=struct.unpack_from('<I',raw,12)[0]
    doc=json.loads(raw[20:20+count])
    blob=raw[28+count:]

    def unpack(index,dtype):
        accessor=doc['accessors'][index]
        view=doc['bufferViews'][accessor['bufferView']]
        return np.frombuffer(blob,dtype,offset=view['byteOffset']+accessor.get('byteOffset',0),
                             count=accessor['count']*(3 if dtype=='<f4' else 1)).reshape(-1,3)

    model={}
    for mesh in doc['meshes']:
        primitive=mesh['primitives'][0]
        vertices=unpack(primitive['attributes']['POSITION'],'<f4').astype(float)
        faces=unpack(primitive['indices'],'<u4').astype('uint64')
        model[mesh['name']]=m.Manifold(m.Mesh64(vertices,faces))
    return model



STL_FACES = np.dtype([('normal','<f4',(3,)),('coords','<f4',(3,3)),('attr','<u2')])


def write_part(path,shape):
    points,faces=native_mesh(shape)
    triangles=points[faces]
    normals=np.cross(triangles[:,1]-triangles[:,0],triangles[:,2]-triangles[:,0])
    areas=np.linalg.norm(normals,axis=1)
    nonzero=areas>1e-12
    data=np.zeros(nonzero.sum(),dtype=STL_FACES)
    data['normal']=normals[nonzero]/areas[nonzero,None]
    data['coords']=triangles[nonzero]
    with path.open('wb') as file:
        file.write(b'Threaded feeder PLA mechanical trial'.ljust(80,b'\0'))
        file.write(struct.pack('<I',len(data)))
        data.tofile(file)

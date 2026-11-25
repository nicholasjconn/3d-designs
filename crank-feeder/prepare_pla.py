"""Prepare and verify one unsliced H2D plate from the audited feeder meshes."""
import argparse
import json
from pathlib import Path
import sys
from xml.etree import ElementTree as ET
from zipfile import ZIP_DEFLATED, ZipFile

import numpy as np
from scipy.spatial import cKDTree
import trimesh

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--geometry', type=Path, required=True, help='Feeder CAD build directory')
parser.add_argument('--output', type=Path, required=True, help='New plate build directory')
parser.add_argument('--engineering-root', type=Path, required=True, help='Castle Harker checkout')
parser.add_argument('--bambu', type=Path, default=Path('/Applications/BambuStudio.app/Contents/MacOS/BambuStudio'))
args = parser.parse_args()
engineering = args.engineering_root.resolve()
sys.path[:0] = [str(engineering),str(engineering/'src')]
from shared.manufacturing import MESH_REPAIRS, _run, sha256
from systems.test_fixture.manufacturing.factory import load_factory

binary = args.bambu.resolve()
geometry = args.geometry.resolve()
destination = args.output.resolve()
destination.mkdir(parents=True, exist_ok=False)
job = destination / 'plate'
parts = {
    'crank-feeder-housing': (110, 151),
    'screw-cap': (219, 151),
    'keyed-wall-insert': (71, 76),
    'squeeze-arm': (111, 76),
    'drive-roller': (165, 76),
    'pivot-sleeve': (195, 76),
    'bearing-collar': (221, 76),
}
recipe = {
    'studio_version': '02.09.02.62',
    'presets': {
        'machine': 'Bambu Lab H2D 0.4 nozzle',
        'process': '0.20mm Standard @BBL H2D',
        'filament': 'Bambu PLA Basic @BBL H2D',
    },
    'plate': 'Textured PEI Plate',
    'filament_map': '1',
}
profiles, _ = load_factory(binary, recipe, destination / 'factory')
supports = {
    'enable_support': '1',
    'support_type': 'tree(auto)',
    'support_style': 'tree_slim',
    'support_on_build_plate_only': '0',
}
profiles['process'].update(supports)
core = '{http://schemas.microsoft.com/3dmanufacturing/core/2015/02}'
production = '{http://schemas.microsoft.com/3dmanufacturing/production/2015/06}'
ET.register_namespace('', core[1:-1])
model = ET.Element(core+'model', unit='millimeter')
resources = ET.SubElement(model,core+'resources')
build = ET.SubElement(model,core+'build')
sources = {}
for index, (name, (x, y)) in enumerate(parts.items(), 1):
    stl = geometry / (name+'.stl')
    sources[name] = sha256(stl)
    native = trimesh.load_mesh(stl,process=False)
    vertices, lookup = np.unique(native.vertices,axis=0,return_inverse=True)
    center = (vertices[:,:2].max(axis=0)+vertices[:,:2].min(axis=0))/2
    transform_offset = [x,y,0] - np.r_[center,vertices[:,2].min()]
    entry = ET.SubElement(resources,core+'object',id=str(index),type='model',name=name)
    mesh = ET.SubElement(entry,core+'mesh')
    positions = ET.SubElement(mesh,core+'vertices')
    for point in vertices:
        ET.SubElement(positions,core+'vertex',{k:format(value,'.11g') for k,value in zip('xyz',point)})
    triangles = ET.SubElement(mesh,core+'triangles')
    for face in lookup[native.faces]:
        ET.SubElement(triangles,core+'triangle',{k:str(value) for k,value in zip(('v1','v2','v3'),face)})
    ET.SubElement(build,core+'item',objectid=str(index),
                  transform='1 0 0 0 1 0 0 0 1 '+' '.join(map(str,transform_offset)))

# Bambu Studio 2.9.2 loses explicit positions on unsliced assemble-list
# export. A normal 3MF with build transforms preserves the print poses.
job.mkdir()
raw = job/'posed-layout.3mf'
with ZipFile(raw,'w',ZIP_DEFLATED) as archive:
    archive.writestr('[Content_Types].xml', '''<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
<Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>
</Types>''')
    archive.writestr('_rels/.rels', '''<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
<Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>
</Relationships>''')
    archive.writestr('3D/3dmodel.model',ET.tostring(model,encoding='utf-8',xml_declaration=True))
for kind, profile in profiles.items():
    (job/(kind+'.json')).write_text(json.dumps(profile,indent=2))
project = job/'Crank Feeder - PLA - Reduced Support.3mf'
_run([str(binary),'--datadir',str(job/'data'),'--debug','3',
      '--load-settings',f'{job/"machine.json"};{job/"process.json"}',
      '--load-filaments',str(job/'filament.json'),'--filament-colour','#898989',
      '--arrange','0','--orient','0','--export-3mf',project.name,'--outputdir',str(job),str(raw)],
     job,'export')

validated = {}

def transform(points, item):
    fields = [float(value) for value in item.get('transform', '1 0 0 0 1 0 0 0 1 0 0 0').split()]
    return points @ np.array(fields[:9]).reshape(3, 3) + fields[9:12]

def mesh_triangles(vertices, faces):
    return (vertices-vertices.min(axis=0))[faces]

def triangle_error(source, target):
    """Compare whole triangles up to vertex order, not just centroids."""
    centers = cKDTree(target.mean(axis=1))
    error = 0.
    for start in range(0,len(source),2048):
        chunk = source[start:start+2048]
        _, indices = centers.query(chunk.mean(axis=1),k=8)
        distances = np.linalg.norm(chunk[:,None,:,None,:]-target[indices][:,:,None,:,:],axis=4)
        a_to_b = distances.min(axis=3).max(axis=2)
        b_to_a = distances.min(axis=2).max(axis=2)
        error = max(error, np.maximum(a_to_b,b_to_a).min(axis=1).max())
    return float(error)

with ZipFile(project) as archive:
    assert archive.testzip() is None
    assert not any(name.endswith('.gcode') for name in archive.namelist())
    settings = json.loads(archive.read('Metadata/project_settings.config'))
    assert settings['printer_model'] == 'Bambu Lab H2D'
    assert settings['filament_settings_id'] == ['Bambu PLA Basic @BBL H2D']
    assert all(settings[key] == value for key, value in supports.items())
    configuration = ET.fromstring(archive.read('Metadata/model_settings.config'))
    root = ET.fromstring(archive.read('3D/3dmodel.model'))
    assert len(configuration.findall('plate')) == 1
    models = {entry.get('id'): entry for entry in root.findall(f'{core}resources/{core}object')}
    for item in root.findall(f'{core}build/{core}item'):
        ident = item.get('objectid')
        meta = configuration.find(f'object[@id="{ident}"]')
        part_settings = meta.find('part')
        name = Path(meta.find("metadata[@key='name']").get('value')).stem
        assert meta.find("metadata[@key='enable_support']") is None, name
        repairs = part_settings.find('mesh_stat')
        assert all(int(repairs.get(key, 0)) == 0 for key in MESH_REPAIRS), (name, repairs.attrib)
        component = models[ident].find(f'{core}components/{core}component')
        child = ET.fromstring(archive.read(component.get(production+'path').lstrip('/')))
        solid = child.find(f'{core}resources/{core}object[@id="{component.get("objectid")}"]/{core}mesh')
        points = np.array([[float(vertex.get(axis)) for axis in 'xyz'] for vertex in solid.find(core+'vertices')])
        faces = np.array([[int(triangle.get(axis)) for axis in ('v1', 'v2', 'v3')] for triangle in solid.find(core+'triangles')])
        points = transform(transform(points, component), item)
        native = trimesh.load_mesh(geometry / (name+'.stl'), process=False)
        assert len(faces) == len(native.faces), name
        expected = mesh_triangles(native.vertices, native.faces)
        actual = mesh_triangles(points, faces)
        error = max(triangle_error(expected,actual),triangle_error(actual,expected))
        assert error < .003, (name, error)
        lower, upper = points.min(axis=0), points.max(axis=0)
        assert abs(lower[2]) < .006 and upper[2] > 0, (name, lower, upper)
        assert lower[0] >= 25 and upper[0] <= 325 and lower[1] >= 0 and upper[1] <= 310, name
        for other in validated.values():
            assert np.any(lower[:2] >= np.array(other['upper'][:2])+7) or np.any(upper[:2] <= np.array(other['lower'][:2])-7), name
        validated[name] = {'lower': lower.tolist(), 'upper': upper.tolist(), 'triangle_position_error_mm': float(error)}
assert set(validated) == set(parts), validated.keys()
record = {
    'project': str(project),
    'project_sha256': sha256(project),
    'contains_executable_gcode': False,
    'source_meshes': sources,
    'parts': validated,
    'support_settings': {key: settings[key] for key in supports},
}
(job / 'plate-verification.json').write_text(json.dumps(record, indent=2)+'\n')
print(project)
print('Verified seven PLA objects, one H2D plate, exact poses, no mesh repairs or object-level support overrides.')

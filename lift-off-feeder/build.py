"""Rebuild the lift-off feeder and its oriented print meshes."""

from argparse import ArgumentParser
from pathlib import Path
import shutil
import subprocess
import sys

import manifold3d as m
import numpy as np
from cad.dock_test_view_mesh import STL_FACES, native_mesh, reference_parts, write_part


HERE = Path(__file__).resolve().parent
CAD = HERE / 'cad'
DRYBOX = HERE.parent / 'filament-drybox' / 'cad' / 'outlet.py'


def rebuild(script, *args):
    subprocess.run([sys.executable, str(CAD / script), *map(str, args)], check=True)


def export_assembled_part(part, rotation, destination, *, weld=False):
    oriented = part.rotate(rotation).simplify(.003)
    vertices, faces = native_mesh(oriented)
    vertices = vertices.astype(np.float32).astype(float)
    low, high = vertices.min(0), vertices.max(0)
    vertices -= [*((low[:2] + high[:2]) / 2), low[2]]

    if weld:
        # The mixed B-rep/mesh base has coincident vertices after GLB export.
        vertices, lookup = np.unique(vertices.round(5), axis=0, return_inverse=True)
        faces = lookup.reshape(-1)[faces]
        nondegenerate = ((faces[:, 0] != faces[:, 1]) & (faces[:, 1] != faces[:, 2]) &
                         (faces[:, 0] != faces[:, 2]))
        faces = faces[nondegenerate]
    solid = m.Manifold(m.Mesh64(vertices, faces.astype(np.uint64)))
    if solid.status() != m.Error.NoError or len(solid.decompose()) != 1:
        raise ValueError(f'Invalid assembled part for {destination}')
    write_part(destination, solid.simplify(.001) if weld else solid)


def verify_print_mesh(path, *, bodies=1):
    with path.open('rb') as stream:
        header = stream.read(84)
        count = int.from_bytes(header[80:84], 'little')
        if count == 0 or path.stat().st_size != 84 + count * STL_FACES.itemsize:
            raise ValueError(f'Invalid binary STL facet count for {path}')
        triangles = np.fromfile(stream, dtype=STL_FACES, count=count)['coords']
    vertices, indices = np.unique(triangles.reshape(-1, 3), axis=0, return_inverse=True)
    solid = m.Manifold(m.Mesh64(vertices.astype(float), indices.reshape(-1, 3).astype(np.uint64)))
    if solid.status() != m.Error.NoError or len(solid.decompose()) != bodies or solid.volume() <= 0:
        raise ValueError(f'Invalid print mesh {path}')
    if abs(vertices.min(0)[2]) > .002:
        raise ValueError(f'Print mesh does not sit at Z=0: {path}')


def main():
    if not __debug__:
        raise RuntimeError('Run the CAD build without Python optimization so fit checks are active')
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=HERE.parent / 'build' / 'lift-off-feeder' / 'geometry')
    out = parser.parse_args().output.resolve()
    out.mkdir(parents=True, exist_ok=False)
    bench = out / 'bench'
    assembly = out / 'assembly'
    assembly.mkdir()

    rebuild('dock_thread_rebuild.py', CAD / 'bearing-hardware.glb', bench,
            '--square-crank', '--blunt-ptfe-roof', '--print-feedback', '--storage-cap')
    rebuild('dock_wall_mount.py', bench / 'storage' / 'storage.glb', DRYBOX, assembly)
    rebuild('dock_wall_mount_view.py', assembly / 'index.html')

    print_dir = out / 'print'
    print_dir.mkdir()
    current = reference_parts(assembly / 'dock-square-wall-mount.glb')
    export_assembled_part(current['thread-base'], [0, 0, 0], print_dir / 'PLA drybox-mount base.stl',
                          weld=True)
    export_assembled_part(current['thread-collar'], [180, 0, 0], print_dir / 'PLA shortened docking collar.stl')
    export_assembled_part(current['wall-insert'], [0, 90, 0], print_dir / 'PLA keyed wall insert.stl',
                          weld=True)
    for name in ('PLA feeder head.stl', 'PLA drybox locknut.stl', 'PLA drive wheel hub.stl',
                 'TPU 95A drive tire.stl', 'PLA outlet storage cap.stl'):
        shutil.copyfile(assembly / name, print_dir / name)
    shutil.copyfile(bench / 'storage' / 'Storage lid.stl', print_dir / 'PLA storage lid.stl')
    shutil.copyfile(bench / 'storage' / 'TPU lid gasket.stl', print_dir / 'TPU lid gasket.stl')
    shutil.copyfile(bench / 'TPU bearing-port plug.stl', print_dir / 'TPU bearing-port plug.stl')

    for path in sorted(print_dir.glob('*.stl')):
        verify_print_mesh(path)
    grip_path = print_dir / 'PLA captive crank grip.stl'
    shutil.copyfile(bench / 'Captive crank grip.stl', grip_path)
    verify_print_mesh(grip_path, bodies=2)


if __name__ == '__main__':
    main()

"""Write the same triangulations to print files and the interactive preview."""

import base64
import gzip
import io
import json
from motion import poses, radians
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
import trimesh as tm
from manifold3d import Manifold as M

palette = {
    "navy": "#122f50",
    "aqua": "#26bfca",
    "white": "#ffffff",
    "sand": "#e8dbb7",
    "orange": "#ff773c",
}


def mesh(s):
    data = s.to_mesh()
    t = tm.Trimesh(data.vert_properties[:, :3], data.tri_verts, process=False)
    assert t.is_volume and s.volume() > 0
    return t


def write_mesh(archive, name, data):
    # Do not stamp a fresh modification time onto identical parts.
    archive.writestr(ZipInfo(name), data, compress_type=ZIP_DEFLATED)


def outputs(parts, output, masters):
    output.mkdir(exist_ok=True, parents=True)
    items = []
    with ZipFile(output / "parts.zip", "w", ZIP_DEFLATED) as archive:
        for name, group, solids, pose in parts:
            print_solids = []
            for color, solid in solids:
                if solid.is_empty():
                    raise ValueError(name)
                t = mesh(solid)
                if group != "test":
                    items.append(
                        dict(
                            name=name,
                            group=group,
                            color=palette[color],
                            xyz=t.vertices.round(5).ravel().tolist(),
                            tri=t.faces.ravel().tolist(),
                        )
                    )
                print_solids.append(solid)
            full = masters[name] if name in masters else M.compose(print_solids)
            expected = 2 if name == "Crank" else 1
            assert len(full.decompose()) == expected, (name, len(full.decompose()))
            assert abs(sum(s.volume() for s in print_solids) - full.volume()) < 0.001, (
                name
            )
            t = mesh(full.rotate(pose))
            t.apply_translation([0, 0, -t.bounds[0, 2]])
            assert (t.extents < [300, 320, 325]).all(), name
            stl = t.export(file_type="stl")

            reload = tm.load(io.BytesIO(stl), file_type="stl")
            assert (
                reload.is_volume and abs(reload.volume - t.volume) < 0.002 * t.volume
            ), name
            print(name, t.extents.round(2), round(t.volume / 1000, 2), "cm3")
            write_mesh(
                archive, ("Test/" if group == "test" else "STL/") + name + ".stl", stl
            )
            if len(set(c for c, s in solids)) > 1:
                for col in dict(solids):
                    combined = M.compose([s for c, s in solids if c == col])
                    m = mesh(combined.rotate(pose))
                    m.apply_translation([0, 0, -full.rotate(pose).bounding_box()[2]])
                    assert tm.load(
                        io.BytesIO(m.export(file_type="stl")), file_type="stl"
                    ).is_volume, (name, col)
                    write_mesh(
                        archive, "AMS/" + name + "/" + col + ".stl", m.export(file_type="stl")
                    )
    scene = json.dumps(
        {"parts": items, "poses": [poses(radians(i / 4)) for i in range(1440)]},
        separators=(",", ":"),
    ).encode()
    # A classic script also loads from a local file without CORS or a server.
    packed = base64.b64encode(gzip.compress(scene, compresslevel=6, mtime=0))
    (output / "scene.js").write_bytes(b'window.reefData="' + packed + b'";\n')

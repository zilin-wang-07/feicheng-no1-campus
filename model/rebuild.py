"""Rebuild the campus inside Blender 4.5 LTS. See README.md for commands."""
import argparse
from pathlib import Path
import runpy
import sys

import bpy


BASE = Path(__file__).resolve().parent
DAY = BASE / 'day'
WINTER = BASE / 'winter'
MATERIALS = (
    'asphalt_02', 'concrete_floor_02', 'concrete_wall_007', 'grass_path_2',
    'rubberized_track', 'rusty_metal_02', 'white_plaster_02',
)
IMAGES = ['kloppenheim_06_puresky.hdr', 'rainlime.png', 'plaques.png'] + [
    f'{key}_{channel}.jpg' for key in MATERIALS for channel in ('Diffuse', 'Rough', 'nor_gl')
]
SIGNS = ['教学楼 · 门额与立面文字', '艺体楼 · 西山墙题字', '楼号 · 蓝色数字东', '楼号 · 蓝色数字西']
CAPTIONS = ['铭牌 · 劳模精神', '铭牌 · 载人航天精神', '铭牌 · 抗美援朝精神']


def import_assets(source, need_signs):
    """Append only packed images and pre-meshed lettering. No source scenes or scripts."""
    required = SIGNS + CAPTIONS if need_signs else []
    with bpy.data.libraries.load(str(source), link=False) as (catalog, append):
        missing = (set(IMAGES) - set(catalog.images)) | (set(required) - set(catalog.meshes))
        if missing:
            raise ValueError(f'Missing embedded assets in {source.name}: {sorted(missing)}')
        append.images = IMAGES.copy()
        append.meshes = required.copy()
    # Blender retains absolute weak references even for unlinked appends.
    # Copy in memory to discard those references without unpacking anything.
    for collection, names in ((bpy.data.images, IMAGES), (bpy.data.meshes, required)):
        for name in names:
            origin = collection[name]
            local = origin.copy()
            collection.remove(origin)
            local.name = name
    for lib in list(bpy.data.libraries):
        bpy.data.libraries.remove(lib)
    for name in IMAGES:
        image = bpy.data.images[name]
        if not image.packed_file:
            raise ValueError(f'Missing packed texture: {name}')
        image.filepath_raw = '//textures/' + name
        for entry in image.packed_files:
            entry.filepath = image.filepath_raw
    # These slots point to materials from the library. Replace them with the
    # procedurally generated ones while keeping each face's slot index intact.
    materials = set()
    for key in required:
        mesh = bpy.data.meshes[key]
        for i, mat in enumerate(mesh.materials):
            if mat:
                materials.add(mat)
                mesh.materials[i] = None
    for mat in materials:
        if not mat.users:
            bpy.data.materials.remove(mat)


def use_label(name, collection, materials, title=None):
    mesh = bpy.data.meshes[name]
    if mesh.users:
        # Repeated pergola labels in the supplied scene are individually editable.
        mesh = mesh.copy()
    if len(materials) != len(mesh.materials):
        raise ValueError(f'Unexpected lettering slots: {name}')
    for i, mat in enumerate(materials):
        mesh.materials[i] = mat
    item = bpy.data.objects.new(title or name, mesh)
    collection.objects.link(item)
    return item


def build_day(font):
    # Modules that operate on Batch, col and the material palette share one
    # builder namespace. The gate, field, flag and streets have their own.
    state = {'custom_font': font, 'use_label': use_label}
    order = ('base mainhall entry stadium flag context annex river garden trees festival cars '
             'bridge pergola football realism surfaces cinema lighting horizon optics finish')
    for module in order.split():
        path = DAY / f'{module}.py'
        scope = {} if module in ('entry', 'stadium', 'flag', 'context') else state
        scope.update(__name__='campus_day', __file__=str(path))
        print(f'Day: {module}', flush=True)
        exec(compile(path.read_text(encoding='utf8'), str(path), 'exec'), scope)
    bpy.context.view_layer.update()
    scene = bpy.context.scene
    scene.render.use_persistent_data = True
    scene.render.image_settings.color_mode = 'RGB'
    scene.render.use_file_extension = True
    scene.cycles.device = 'CPU'


def main():
    if not bpy.app.background:
        raise RuntimeError('Launch this builder in Blender background mode with -b.')
    parser = argparse.ArgumentParser()
    parser.add_argument('--source', type=Path, default=BASE.parent / 'assets' / 'feicheng.blend')
    parser.add_argument('--font', type=Path, help='Optional local Chinese font for new lettering')
    parser.add_argument('--output', type=Path, help='New .blend path. Omit for validation only.')
    options = parser.parse_args(sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else [])
    source = options.source.resolve(strict=True)
    font = str(options.font.resolve(strict=True)) if options.font else None
    output = options.output.resolve() if options.output else None
    if output and (output.exists() or output.suffix.lower() != '.blend'):
        raise ValueError('Choose a new .blend output path. Existing files are never replaced.')
    sys.dont_write_bytecode = True
    bpy.ops.wm.read_factory_settings(use_empty=True)
    import_assets(source, need_signs=not font)
    build_day(font)
    runpy.run_path(str(WINTER / 'winter.py'))
    for mat in list(bpy.data.materials):
        if not mat.users:
            bpy.data.materials.remove(mat)
    runpy.run_path(str(BASE / 'verify.py'))
    scene = bpy.context.scene
    scene.frame_set(1152)
    scene.render.filepath = '//renders/campus_'
    if output:
        output.parent.mkdir(exist_ok=True, parents=True)
        bpy.ops.wm.save_as_mainfile(filepath=str(output), compress=True, relative_remap=False)
        print('Saved:', output, flush=True)


if __name__ == '__main__':
    main()

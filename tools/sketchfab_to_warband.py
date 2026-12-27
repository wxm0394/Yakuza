#!/usr/bin/env python3
"""
Headless Blender -> Mount & Blade: Warband 1.174 (OpenBRF) Batch Pipeline
=========================================================================
Converts downloaded Sketchfab glTF/GLB/FBX/OBJ assets (90s Japanese cars,
elevated highway segments, street props, map icons) into OpenBRF-ready:
  - Warband-aligned triangulated OBJ (+Y forward, +Z up, Z=0 grounded)
  - Optional LOD2 OBJ
  - Minimal Collision Body OBJ (`bo_<name>.obj`: box / convex hull / walkable deck)
  - Cycles-baked Warband textures (Diffuse, Tangent Normal, Inverted-Roughness Specular)
  - Automatic DDS conversion (DXT1 for opaque Diffuse/Normal/Specular, DXT5 for alpha)
  - `openbrf_manifest.json` audit report (checks Warband 65,535 vertex hard cap)

Usage (Blender 3.6+ / 4.x headless):
  blender -b --python sketchfab_to_warband.py -- \
      --input ./downloads/cars \
      --output ./warband_ready \
      --preset vehicle \
      --target-tris 8000 \
      --target-length 4.6 \
      --collision hull \
      --tex-size 1024

  # Single highway deck without baking (fast geometry + walkable collision):
  blender -b --python sketchfab_to_warband.py -- \
      --input ./downloads/bridge_and_highway.glb \
      --output ./warband_ready \
      --preset highway \
      --collision deck \
      --no-bake
"""

from __future__ import annotations

import argparse
import json
import math
import os
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

try:
    import bpy
    import bmesh
    from mathutils import Matrix, Vector
except ImportError as exc:
    raise SystemExit(
        "ERROR: This script must be run inside Blender:\n"
        "  blender -b --python sketchfab_to_warband.py -- --input <path> --output <dir>"
    ) from exc


SUPPORTED_EXTS = {".glb", ".gltf", ".fbx", ".obj"}
WARBAND_MAX_VERTS = 65535

PRESETS: dict[str, dict[str, Any]] = {
    "vehicle": {
        "target_tris": 8000,
        "lod2_ratio": 0.35,
        "tex_size": 1024,
        "collision": "hull",
        "collision_tris": 96,
    },
    "map_icon": {
        "target_tris": 1200,
        "lod2_ratio": 0.0,
        "tex_size": 512,
        "collision": "none",
        "collision_tris": 0,
    },
    "prop": {
        "target_tris": 3000,
        "lod2_ratio": 0.35,
        "tex_size": 512,
        "collision": "box",
        "collision_tris": 12,
    },
    "highway": {
        "target_tris": 15000,
        "lod2_ratio": 0.40,
        "tex_size": 1024,
        "collision": "deck",
        "collision_tris": 800,
    },
}


def parse_args() -> argparse.Namespace:
    argv = sys.argv
    if "--" in argv:
        argv = argv[argv.index("--") + 1 :]
    else:
        argv = []

    p = argparse.ArgumentParser(
        description="Batch convert Sketchfab glTF/FBX/OBJ models for Warband OpenBRF."
    )
    p.add_argument("--input", required=True, help="Input model file or folder (recursive).")
    p.add_argument("--output", required=True, help="Output folder for OBJ, collision, textures.")
    p.add_argument(
        "--preset",
        choices=sorted(PRESETS.keys()),
        default="vehicle",
        help="Default polycount/texture/collision preset.",
    )
    p.add_argument("--target-tris", type=int, default=None, help="Override main mesh target tris.")
    p.add_argument(
        "--lod2-ratio",
        type=float,
        default=None,
        help="LOD2 ratio relative to main mesh (0 to skip LOD2).",
    )
    p.add_argument(
        "--tex-size",
        type=int,
        default=None,
        choices=[256, 512, 1024, 2048],
        help="Power-of-two baked texture resolution.",
    )
    p.add_argument(
        "--collision",
        choices=["box", "hull", "deck", "none"],
        default=None,
        help="Collision body mode: box (12 tris), hull (convex), deck (walkable), none.",
    )
    p.add_argument(
        "--yaw",
        type=float,
        default=0.0,
        help="Extra Z-axis rotation in degrees to align front to +Y (e.g., 90, -90, 180).",
    )
    p.add_argument(
        "--target-length",
        type=float,
        default=None,
        help="Optional physical length along +Y in meters (e.g., 4.6 for 90s sedan).",
    )
    p.add_argument(
        "--no-bake",
        action="store_true",
        help="Skip Cycles texture baking (geometry + collision export only).",
    )
    p.add_argument(
        "--dds-tool",
        choices=["auto", "magick", "convert", "nvcompress", "none"],
        default="auto",
        help="CLI tool for PNG -> DDS conversion (normal maps always DXT1).",
    )
    p.add_argument(
        "--samples",
        type=int,
        default=8,
        help="Cycles bake samples (default: 8, fast on CPU).",
    )
    return p.parse_args(argv)


def clear_scene() -> None:
    bpy.ops.wm.read_factory_settings(use_empty=True)


def sanitize_name(stem: str) -> str:
    clean = "".join(ch if (ch.isalnum() or ch == "_") else "_" for ch in stem.lower())
    while "__" in clean:
        clean = clean.replace("__", "_")
    return clean.strip("_") or "asset"


def import_model(filepath: Path) -> list[bpy.types.Object]:
    ext = filepath.suffix.lower()
    if ext in {".glb", ".gltf"}:
        bpy.ops.import_scene.gltf(filepath=str(filepath))
    elif ext == ".fbx":
        bpy.ops.import_scene.fbx(filepath=str(filepath))
    elif ext == ".obj":
        if hasattr(bpy.ops.wm, "obj_import"):
            bpy.ops.wm.obj_import(filepath=str(filepath))
        else:
            bpy.ops.import_scene.obj(filepath=str(filepath))
    else:
        raise ValueError(f"Unsupported extension: {ext}")

    # Remove non-mesh helper objects after baking their world transforms onto children
    meshes = [obj for obj in bpy.context.scene.objects if obj.type == "MESH"]
    for obj in meshes:
        world_mat = obj.matrix_world.copy()
        obj.parent = None
        obj.matrix_world = world_mat

    for obj in list(bpy.context.scene.objects):
        if obj.type != "MESH":
            bpy.data.objects.remove(obj, do_unlink=True)

    return [obj for obj in bpy.context.scene.objects if obj.type == "MESH"]


def join_meshes(meshes: list[bpy.types.Object], name: str) -> bpy.types.Object:
    if not meshes:
        raise RuntimeError("No mesh objects found in imported file.")

    bpy.ops.object.select_all(action="DESELECT")
    for obj in meshes:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = meshes[0]

    # Convert modifiers / instances to real mesh data before joining
    bpy.ops.object.convert(target="MESH")
    if len(meshes) > 1:
        bpy.ops.object.join()

    merged = bpy.context.view_layer.objects.active
    merged.name = name
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    return merged


def get_mesh_stats(obj: bpy.types.Object) -> tuple[int, int]:
    depsgraph = bpy.context.evaluated_depsgraph_get()
    eval_obj = obj.evaluated_get(depsgraph)
    mesh = eval_obj.to_mesh()
    mesh.calc_loop_triangles()
    tris = len(mesh.loop_triangles)
    verts = len(mesh.vertices)
    eval_obj.to_mesh_clear()
    return tris, verts


def align_to_warband(
    obj: bpy.types.Object,
    yaw_deg: float = 0.0,
    target_length: float | None = None,
) -> None:
    """
    Aligns mesh in Blender space so it matches Warband (+Y forward, +Z up):
      1. Optional Z-rotation (`yaw_deg`)
      2. Optional uniform scale so Y-extent equals `target_length`
      3. Center X/Y at 0 and ground lowest Z vertex at Z=0
      4. Apply all transforms so OBJ export with forward=Y, up=Z writes 1:1 coords
    """
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj

    if abs(yaw_deg) > 1e-4:
        obj.rotation_euler.rotate_axis("Z", math.radians(yaw_deg))
        bpy.ops.object.transform_apply(location=False, rotation=True, scale=False)

    bbox = [obj.matrix_world @ Vector(corner) for corner in obj.bound_box]
    min_v = Vector((min(v.x for v in bbox), min(v.y for v in bbox), min(v.z for v in bbox)))
    max_v = Vector((max(v.x for v in bbox), max(v.y for v in bbox), max(v.z for v in bbox)))
    size = max_v - min_v

    if target_length is not None and size.y > 1e-5:
        scale_factor = target_length / size.y
        obj.scale = (scale_factor, scale_factor, scale_factor)
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        bbox = [obj.matrix_world @ Vector(corner) for corner in obj.bound_box]
        min_v = Vector((min(v.x for v in bbox), min(v.y for v in bbox), min(v.z for v in bbox)))
        max_v = Vector((max(v.x for v in bbox), max(v.y for v in bbox), max(v.z for v in bbox)))

    center_x = 0.5 * (min_v.x + max_v.x)
    center_y = 0.5 * (min_v.y + max_v.y)
    obj.location = Vector((-center_x, -center_y, -min_v.z))
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)


def cleanup_and_decimate(obj: bpy.types.Object, target_tris: int) -> tuple[int, int]:
    """
    Runs bmesh remove_doubles + dissolve_degenerate BEFORE Decimate.
    This prevents split-seam Sketchfab glTF/FBX meshes from stalling Decimate.
    """
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj

    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    bmesh.ops.dissolve_degenerate(bm, dist=1e-5, edges=bm.edges)
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    bm.to_mesh(obj.data)
    bm.free()
    obj.data.update()

    cur_tris, cur_verts = get_mesh_stats(obj)
    if target_tris > 0 and cur_tris > target_tris:
        ratio = max(0.01, min(1.0, target_tris / float(cur_tris)))
        mod = obj.modifiers.new(name="WB_Decimate", type="DECIMATE")
        mod.decimate_type = "COLLAPSE"
        mod.ratio = ratio
        mod.use_collapse_triangulate = True
        bpy.ops.object.modifier_apply(modifier=mod.name)

    # Hard safety check against Warband's 65,535 vertex cap
    cur_tris, cur_verts = get_mesh_stats(obj)
    if cur_verts > WARBAND_MAX_VERTS:
        extra_ratio = max(0.05, (WARBAND_MAX_VERTS * 0.90) / float(cur_verts))
        mod = obj.modifiers.new(name="WB_VertCap", type="DECIMATE")
        mod.decimate_type = "COLLAPSE"
        mod.ratio = extra_ratio
        mod.use_collapse_triangulate = True
        bpy.ops.object.modifier_apply(modifier=mod.name)
        cur_tris, cur_verts = get_mesh_stats(obj)

    return cur_tris, cur_verts


def ensure_bake_uv(obj: bpy.types.Object) -> str:
    """
    Creates a clean non-overlapping UV map (`BakeUV`) for multi-material baking.
    """
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj

    uv_name = "BakeUV"
    if uv_name not in obj.data.uv_layers:
        obj.data.uv_layers.new(name=uv_name)
    obj.data.uv_layers.active = obj.data.uv_layers[uv_name]
    obj.data.uv_layers[uv_name].active_render = True

    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(66.0), island_margin=0.01)
    bpy.ops.object.mode_set(mode="OBJECT")
    return uv_name


def prepare_cycles_cpu(samples: int) -> None:
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = max(1, samples)
    scene.cycles.use_denoising = False
    scene.render.bake.margin = 4
    scene.render.bake.use_clear = True


def attach_bake_target(obj: bpy.types.Object, img: bpy.types.Image) -> list[tuple[bpy.types.NodeTree, bpy.types.Node]]:
    created_nodes: list[tuple[bpy.types.NodeTree, bpy.types.Node]] = []
    if not obj.data.materials:
        mat = bpy.data.materials.new(name="WB_DefaultMat")
        mat.use_nodes = True
        obj.data.materials.append(mat)

    for mat in obj.data.materials:
        if mat is None:
            continue
        mat.use_nodes = True
        nt = mat.node_tree
        tex_node = nt.nodes.new("ShaderNodeTexImage")
        tex_node.image = img
        for n in nt.nodes:
            n.select = False
        tex_node.select = True
        nt.nodes.active = tex_node
        created_nodes.append((nt, tex_node))
    return created_nodes


def remove_bake_targets(nodes: list[tuple[bpy.types.NodeTree, bpy.types.Node]]) -> None:
    for nt, node in nodes:
        if node.name in nt.nodes:
            nt.nodes.remove(node)


def bake_warband_textures(
    high_obj: bpy.types.Object,
    low_obj: bpy.types.Object,
    tex_dir: Path,
    asset_name: str,
    tex_size: int,
    samples: int,
) -> dict[str, Path]:
    """
    Bakes Diffuse, Tangent-Space Normal, and Specular (1 - Roughness)
    from `high_obj` onto `low_obj`.
    """
    prepare_cycles_cpu(samples)
    ensure_bake_uv(low_obj)

    bpy.ops.object.select_all(action="DESELECT")
    high_obj.hide_render = False
    low_obj.hide_render = False
    high_obj.select_set(True)
    low_obj.select_set(True)
    bpy.context.view_layer.objects.active = low_obj

    scene = bpy.context.scene
    scene.render.bake.use_selected_to_active = True
    scene.render.bake.cage_extrusion = 0.05
    scene.render.bake.max_ray_distance = 0.25

    outputs: dict[str, Path] = {}

    # 1) Diffuse (Color only, no scene lighting)
    diff_img = bpy.data.images.new(f"{asset_name}_diff", width=tex_size, height=tex_size, alpha=False)
    diff_nodes = attach_bake_target(low_obj, diff_img)
    scene.render.bake.use_pass_direct = False
    scene.render.bake.use_pass_indirect = False
    scene.render.bake.use_pass_color = True
    bpy.ops.object.bake(type="DIFFUSE")
    diff_path = tex_dir / f"{asset_name}_diff.png"
    diff_img.filepath_raw = str(diff_path)
    diff_img.file_format = "PNG"
    diff_img.save()
    remove_bake_targets(diff_nodes)
    outputs["diffuse"] = diff_path

    # 2) Normal (Tangent space)
    norm_img = bpy.data.images.new(f"{asset_name}_norm", width=tex_size, height=tex_size, alpha=False)
    norm_img.colorspace_settings.name = "Non-Color"
    norm_nodes = attach_bake_target(low_obj, norm_img)
    scene.render.bake.normal_space = "TANGENT"
    bpy.ops.object.bake(type="NORMAL")
    norm_path = tex_dir / f"{asset_name}_norm.png"
    norm_img.filepath_raw = str(norm_path)
    norm_img.file_format = "PNG"
    norm_img.save()
    remove_bake_targets(norm_nodes)
    outputs["normal"] = norm_path

    # 3) Roughness -> Invert to Warband Specular
    rough_img = bpy.data.images.new(f"{asset_name}_spec", width=tex_size, height=tex_size, alpha=False)
    rough_img.colorspace_settings.name = "Non-Color"
    rough_nodes = attach_bake_target(low_obj, rough_img)
    bpy.ops.object.bake(type="ROUGHNESS")
    pixels = list(rough_img.pixels)
    for i in range(0, len(pixels), 4):
        inv = max(0.0, min(1.0, 1.0 - pixels[i]))
        pixels[i] = inv
        pixels[i + 1] = inv
        pixels[i + 2] = inv
        pixels[i + 3] = 1.0
    rough_img.pixels = pixels
    spec_path = tex_dir / f"{asset_name}_spec.png"
    rough_img.filepath_raw = str(spec_path)
    rough_img.file_format = "PNG"
    rough_img.save()
    remove_bake_targets(rough_nodes)
    outputs["specular"] = spec_path

    # Assign single clean Warband material to low_obj so OBJ/MTL references one material
    low_obj.data.materials.clear()
    wb_mat = bpy.data.materials.new(name=f"mat_{asset_name}")
    wb_mat.use_nodes = True
    bsdf = wb_mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        tex = wb_mat.node_tree.nodes.new("ShaderNodeTexImage")
        tex.image = diff_img
        wb_mat.node_tree.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    low_obj.data.materials.append(wb_mat)

    return outputs


def detect_dds_tool(preferred: str) -> str | None:
    if preferred == "none":
        return None
    candidates = [preferred] if preferred != "auto" else ["magick", "convert", "nvcompress"]
    for tool in candidates:
        if shutil.which(tool):
            return tool
    return None


def convert_textures_to_dds(tex_paths: dict[str, Path], tool: str | None) -> dict[str, str]:
    """
    Converts baked PNGs to Warband DDS:
      - Diffuse  -> DXT1 (opaque)
      - Normal   -> DXT1 (avoid DXT5 normal artifacts in Warband 1.174)
      - Specular -> DXT1
    """
    result: dict[str, str] = {}
    for role, png_path in tex_paths.items():
        if tool is None:
            result[role] = str(png_path)
            continue

        dds_path = png_path.with_suffix(".dds")
        if tool in {"magick", "convert"}:
            cmd = [
                tool,
                str(png_path),
                "-define",
                "dds:compression=dxt1",
                "-define",
                "dds:mipmaps=fromlist",
                str(dds_path),
            ]
        else:
            # nvcompress
            cmd = [tool, "-bc1", str(png_path), str(dds_path)]

        proc = subprocess.run(cmd, capture_output=True, text=True)
        if proc.returncode == 0 and dds_path.exists():
            result[role] = str(dds_path)
        else:
            result[role] = str(png_path)
    return result


def build_collision_mesh(
    src_obj: bpy.types.Object,
    mode: str,
    max_tris: int,
    name: str,
) -> bpy.types.Object | None:
    if mode == "none":
        return None

    col_mesh = bpy.data.meshes.new(f"bo_{name}_mesh")
    col_obj = bpy.data.objects.new(f"bo_{name}", col_mesh)
    bpy.context.collection.objects.link(col_obj)

    bm = bmesh.new()
    if mode == "box":
        bbox = [Vector(c) for c in src_obj.bound_box]
        min_v = Vector((min(v.x for v in bbox), min(v.y for v in bbox), min(v.z for v in bbox)))
        max_v = Vector((max(v.x for v in bbox), max(v.y for v in bbox), max(v.z for v in bbox)))
        size = max_v - min_v
        center = 0.5 * (min_v + max_v)
        mat = Matrix.Translation(center) @ Matrix.Diagonal((size.x, size.y, size.z, 1.0))
        bmesh.ops.create_cube(bm, size=1.0, matrix=mat)
        bmesh.ops.triangulate(bm, faces=bm.faces[:])
        bm.to_mesh(col_mesh)
        bm.free()
        return col_obj

    if mode == "hull":
        bm.from_mesh(src_obj.data)
        bmesh.ops.convex_hull(bm, input=bm.verts[:])
        # Keep only hull boundary geometry
        geom_to_keep = set(bm.faces[:])
        for v in list(bm.verts):
            if not any(f in geom_to_keep for f in v.link_faces):
                bm.verts.remove(v)
        bmesh.ops.triangulate(bm, faces=bm.faces[:])
        bm.to_mesh(col_mesh)
        bm.free()
        if max_tris > 0:
            cleanup_and_decimate(col_obj, max_tris)
        return col_obj

    if mode == "deck":
        bm.from_mesh(src_obj.data)
        bm.to_mesh(col_mesh)
        bm.free()
        cleanup_and_decimate(col_obj, max_tris if max_tris > 0 else 800)
        return col_obj

    bm.free()
    return None


def export_warband_obj(obj: bpy.types.Object, filepath: Path, export_uv: bool = True) -> None:
    """
    Exports OBJ with Warband native axes (+Y forward, +Z up) so OpenBRF does NOT
    require extra rotation and avoids double-rotation bugs.
    """
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj

    if hasattr(bpy.ops.wm, "obj_export"):
        # Blender 4.x native C++ OBJ exporter
        bpy.ops.wm.obj_export(
            filepath=str(filepath),
            export_selected_objects=True,
            export_triangulated_mesh=True,
            export_normals=True,
            export_uv=export_uv,
            export_materials=export_uv,
            forward_axis="Y",
            up_axis="Z",
        )
    else:
        # Blender 3.x Python OBJ exporter
        bpy.ops.export_scene.obj(
            filepath=str(filepath),
            use_selection=True,
            use_triangles=True,
            use_normals=True,
            use_uvs=export_uv,
            use_materials=export_uv,
            axis_forward="Y",
            axis_up="Z",
        )


def process_single_file(
    src_file: Path,
    out_root: Path,
    args: argparse.Namespace,
    dds_tool: str | None,
) -> dict[str, Any]:
    clear_scene()
    preset = PRESETS[args.preset]
    target_tris = args.target_tris if args.target_tris is not None else preset["target_tris"]
    lod2_ratio = args.lod2_ratio if args.lod2_ratio is not None else preset["lod2_ratio"]
    tex_size = args.tex_size if args.tex_size is not None else preset["tex_size"]
    col_mode = args.collision if args.collision is not None else preset["collision"]
    col_tris = preset["collision_tris"]

    asset_name = sanitize_name(src_file.stem)
    mesh_dir = out_root / "meshes"
    col_dir = out_root / "collisions"
    tex_dir = out_root / "textures"
    for d in (mesh_dir, col_dir, tex_dir):
        d.mkdir(parents=True, exist_ok=True)

    meshes = import_model(src_file)
    high_obj = join_meshes(meshes, f"{asset_name}_high")
    align_to_warband(high_obj, yaw_deg=args.yaw, target_length=args.target_length)
    orig_tris, orig_verts = get_mesh_stats(high_obj)

    # Duplicate high-res aligned mesh for low-poly Warband main mesh
    low_obj = high_obj.copy()
    low_obj.data = high_obj.data.copy()
    low_obj.name = asset_name
    bpy.context.collection.objects.link(low_obj)

    main_tris, main_verts = cleanup_and_decimate(low_obj, target_tris)

    textures: dict[str, str] = {}
    if not args.no_bake:
        baked_pngs = bake_warband_textures(
            high_obj=high_obj,
            low_obj=low_obj,
            tex_dir=tex_dir,
            asset_name=asset_name,
            tex_size=tex_size,
            samples=args.samples,
        )
        textures = convert_textures_to_dds(baked_pngs, dds_tool)

    # Remove high-res source before exporting
    bpy.data.objects.remove(high_obj, do_unlink=True)

    main_obj_path = mesh_dir / f"{asset_name}.obj"
    export_warband_obj(low_obj, main_obj_path, export_uv=True)

    # Optional LOD2
    lod2_info: dict[str, Any] | None = None
    if lod2_ratio > 0.0:
        lod2_obj = low_obj.copy()
        lod2_obj.data = low_obj.data.copy()
        lod2_obj.name = f"{asset_name}.lod2"
        bpy.context.collection.objects.link(lod2_obj)
        lod2_target = max(100, int(main_tris * lod2_ratio))
        lod2_tris, lod2_verts = cleanup_and_decimate(lod2_obj, lod2_target)
        lod2_path = mesh_dir / f"{asset_name}.lod2.obj"
        export_warband_obj(lod2_obj, lod2_path, export_uv=True)
        bpy.data.objects.remove(lod2_obj, do_unlink=True)
        lod2_info = {"path": str(lod2_path), "tris": lod2_tris, "verts": lod2_verts}

    # Optional minimal Collision Body (`bo_<name>.obj`)
    col_info: dict[str, Any] | None = None
    col_obj = build_collision_mesh(low_obj, col_mode, col_tris, asset_name)
    if col_obj is not None:
        c_tris, c_verts = get_mesh_stats(col_obj)
        col_path = col_dir / f"bo_{asset_name}.obj"
        export_warband_obj(col_obj, col_path, export_uv=False)
        bpy.data.objects.remove(col_obj, do_unlink=True)
        col_info = {"mode": col_mode, "path": str(col_path), "tris": c_tris, "verts": c_verts}

    warnings: list[str] = []
    if main_verts > WARBAND_MAX_VERTS:
        warnings.append(f"Vertex count {main_verts} exceeds Warband cap {WARBAND_MAX_VERTS}")

    return {
        "source": str(src_file),
        "asset_name": asset_name,
        "preset": args.preset,
        "orig_tris": orig_tris,
        "orig_verts": orig_verts,
        "main_obj": str(main_obj_path),
        "main_tris": main_tris,
        "main_verts": main_verts,
        "lod2": lod2_info,
        "collision": col_info,
        "textures": textures,
        "warnings": warnings,
    }


def collect_inputs(input_path: Path) -> list[Path]:
    if input_path.is_file():
        return [input_path]
    files: list[Path] = []
    for root, _, filenames in os.walk(input_path):
        for fn in sorted(filenames):
            p = Path(root) / fn
            if p.suffix.lower() in SUPPORTED_EXTS:
                files.append(p)
    return files


def main() -> None:
    args = parse_args()
    in_path = Path(args.input).resolve()
    out_root = Path(args.output).resolve()
    out_root.mkdir(parents=True, exist_ok=True)

    inputs = collect_inputs(in_path)
    if not inputs:
        raise SystemExit(f"No supported 3D files ({sorted(SUPPORTED_EXTS)}) found in {in_path}")

    dds_tool = detect_dds_tool(args.dds_tool)
    print(f"[WarbandPipeline] Found {len(inputs)} file(s). DDS tool: {dds_tool or 'none (PNG)'}")

    manifest: list[dict[str, Any]] = []
    for idx, fpath in enumerate(inputs, 1):
        print(f"[{idx}/{len(inputs)}] Processing {fpath.name} ...")
        try:
            entry = process_single_file(fpath, out_root, args, dds_tool)
            manifest.append(entry)
            print(
                f"  -> OK: {entry['main_tris']} tris / {entry['main_verts']} verts "
                f"(orig {entry['orig_tris']} tris)"
            )
        except Exception as err:
            print(f"  -> ERROR: {err}")
            manifest.append({"source": str(fpath), "error": str(err)})

    manifest_path = out_root / "openbrf_manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"[WarbandPipeline] Done. Manifest written to {manifest_path}")


if __name__ == "__main__":
    main()
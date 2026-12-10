"""Background entry point for the complete FBX preset batch export."""

import os

import bpy

from . import register
from .operators import _export_fbx_jobs
from .presets import BUILDING_FAMILIES, PRESETS


def _export_category_for_family(family):
    if family.get("id") == "KNIGHTS_MANOR":
        return "MILITARY"
    if family.get("id") == "SCAFFOLD":
        return "CONSTRUCTION_BUILDINGS"
    if family.get("id") == "SCAFFOLD_EMPTY":
        return "CONSTRUCTION"
    category = family.get("category", "OTHER")
    if isinstance(category, (list, tuple, set)):
        return next(iter(category), "OTHER")
    return category


def _nasher_jobs_last(jobs):
    """Keep the expensive castle jobs at the end of a complete batch."""
    return sorted(jobs, key=lambda job: job[0].get("id") == "NASHERS_MANOR")


def _family_faction(family):
    return family.get("faction", "HUMAN")


def _jobs_for_scope(category='ALL', family_id='ALL', tier='ALL', faction='ALL'):
    """Build the export job list for a faction / category / family / tier scope."""
    return [
        (family, tier_label, preset_key, description)
        for family in BUILDING_FAMILIES
        if (faction == 'ALL' or faction == _family_faction(family))
        and (category == 'ALL' or category == _export_category_for_family(family))
        and (family_id == 'ALL' or family['id'] == family_id)
        for tier_label, preset_key, description in family['tiers']
        if preset_key in PRESETS
        and (tier == 'ALL' or tier_label == tier)
    ]


def export_all(output_dir, keep_buildings=False, faction='ALL'):
    """Register the addon if needed and export every valid preset tier.

    ``faction`` limits the batch to a single faction ('HUMAN', 'HAJFIN', ...); the
    default 'ALL' exports every faction.
    """
    if not hasattr(bpy.types.Scene, "fantasy_building_settings"):
        register()

    jobs = _jobs_for_scope(faction=faction)
    count = _export_fbx_jobs(
        bpy.context,
        _nasher_jobs_last(jobs),
        output_dir,
        keep_buildings=keep_buildings,
    )
    print(f"Completed: {count} FBX files exported to {bpy.path.abspath(output_dir)} ({faction} faction scope)")


def export_selected(output_dir, category='ALL', family_id='ALL', tier='ALL',
                    keep_buildings=False, faction='ALL'):
    """Export a faction, category, preset family, or individual preset tier."""
    if not hasattr(bpy.types.Scene, "fantasy_building_settings"):
        register()

    if category == 'DUNGEON':
        return export_props(output_dir, category='DUNGEON')

    jobs = _jobs_for_scope(category=category, family_id=family_id, tier=tier,
                           faction=faction)
    count = _export_fbx_jobs(
        bpy.context,
        jobs,
        output_dir,
        keep_buildings=keep_buildings,
    )
    print(f"Completed: {count} FBX files exported to {bpy.path.abspath(output_dir)}")


def export_props(output_dir, category='DUNGEON'):
    """Build and export each standalone prop in the selected catalogue category."""
    if not hasattr(bpy.types.Scene, "fantasy_building_settings"):
        register()

    from .generator.accessories.prop_registry import list_props
    from .generator.accessories.standalone import create_standalone_prop_mesh

    output_dir = bpy.path.abspath(output_dir).rstrip("/\\")
    if not output_dir:
        raise ValueError("Choose an export directory")
    os.makedirs(output_dir, exist_ok=True)
    specs = list_props(category)
    if not specs:
        raise ValueError(f"No standalone props were found for category '{category}'")

    context = bpy.context
    props = context.scene.fantasy_building_settings
    exported = 0
    for spec in specs:
        export_name = spec.key
        filepath = os.path.join(output_dir, f"{export_name}.fbx")
        mesh = bpy.data.meshes.new(f"{export_name}_Mesh")
        obj = bpy.data.objects.new(export_name, mesh)
        context.collection.objects.link(obj)
        try:
            create_standalone_prop_mesh(obj, props, spec.key)
            obj["is_fantasy_prop"] = True
            obj["prop_key"] = spec.key
            bpy.ops.object.select_all(action='DESELECT')
            obj.select_set(True)
            context.view_layer.objects.active = obj
            bpy.ops.export_scene.fbx(
                filepath=filepath,
                use_selection=True,
                object_types={'MESH'},
                use_mesh_modifiers=True,
                bake_space_transform=True,
                mesh_smooth_type='EDGE',
                apply_unit_scale=True,
            )
            size_mb = os.path.getsize(filepath) / (1024 * 1024)
            print(f"Exported {filepath} ({size_mb:.2f} MB)")
            exported += 1
        finally:
            bpy.data.objects.remove(obj, do_unlink=True)
            if mesh.users == 0:
                bpy.data.meshes.remove(mesh)

    print(
        f"Completed: {exported} {category} prop FBX files exported to {output_dir}"
    )
    return exported

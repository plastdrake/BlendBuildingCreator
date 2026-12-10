"""Modular cave-dungeon pieces using the add-on's shared stone and timber materials."""

import math

from ..materials import (
    MAT_INDEX_DUNGEON_BEAM,
    MAT_INDEX_DUNGEON_FLOOR,
    MAT_INDEX_DUNGEON_WALL,
    MAT_INDEX_IRON,
)
from ..mesh_utils import create_beveled_box, create_cone, create_cylinder, transform_faces
from ..uv_utils import timber_box
from .hajfin_props import _place


def _box(bm, size, location, mat_index, bevel=0.015):
    return create_beveled_box(
        bm, size=size, location=location,
        mat_index=mat_index, bevel_amount=bevel,
    )


def _beam(bm, size, location, long_axis=0, rotation=(0.0, 0.0, 0.0)):
    return timber_box(
        bm, size=size, location=location, rotation=rotation,
        mat_index=MAT_INDEX_DUNGEON_BEAM, bevel_amount=0.018,
        long_axis=long_axis,
    )


def build_dungeon_stair(bm, x, y, z_ground=0.0, ang=0.0,
                        width=1.8, depth=3.6, rise=1.8, steps=10):
    """Use the shared straight-stair builder with dungeon stone and timber materials."""
    from ..interior import build_straight_staircase

    before = len(bm.faces)
    build_straight_staircase(
        bm,
        start_pos=(0.0, -depth * 0.5, 0.0),
        target_z=rise,
        stair_width=width,
        stair_depth=depth,
        num_steps=max(6, int(steps)),
        axis='Y',
        direction_y=1,
        has_rail_left=True,
        has_rail_right=True,
        tread_mat=MAT_INDEX_DUNGEON_FLOOR,
        stringer_mat=MAT_INDEX_DUNGEON_BEAM,
    )
    faces = list(bm.faces)[before:]
    transform_faces(faces, _place(x, y, z_ground, ang))
    return faces


def build_dungeon_pillar(bm, x, y, z_ground=0.0, ang=0.0,
                         height=3.2, radius=0.30):
    """Textured stone column with a restrained base and capital."""
    faces = []
    shaft_h = max(0.8, height - 0.36)
    faces.extend(create_cylinder(
        bm, radius=radius, height=shaft_h, segments=16,
        location=(0.0, 0.0, 0.18 + shaft_h * 0.5),
        mat_index=MAT_INDEX_DUNGEON_WALL,
    ))
    for z, ring_radius, ring_height in (
        (0.09, radius * 1.24, 0.18),
        (height - 0.09, radius * 1.30, 0.18),
    ):
        faces.extend(create_cylinder(
            bm, radius=ring_radius, height=ring_height, segments=16,
            location=(0.0, 0.0, z), mat_index=MAT_INDEX_DUNGEON_WALL,
        ))
    transform_faces(faces, _place(x, y, z_ground, ang))
    return faces


def build_dungeon_wall_panel(bm, x, y, z_ground=0.0, ang=0.0,
                             width=3.0, height=3.0, thickness=0.42):
    """A clean textured wall slab with a simple exposed timber frame."""
    faces = []
    faces.extend(_box(
        bm, (width, thickness, height),
        (0.0, 0.0, height * 0.5), MAT_INDEX_DUNGEON_WALL, 0.018,
    ))

    for side in (-1.0, 1.0):
        faces.extend(_beam(
            bm, (0.14, thickness + 0.06, height),
            (side * (width * 0.5 - 0.07), 0.0, height * 0.5),
            long_axis=2,
        ))
    for z in (0.07, height - 0.07):
        faces.extend(_beam(
            bm, (width, thickness + 0.06, 0.14),
            (0.0, 0.0, z), long_axis=0,
        ))

    transform_faces(faces, _place(x, y, z_ground, ang))
    return faces


def build_dungeon_platform(bm, x, y, z_ground=0.0, ang=0.0,
                           width=2.4, depth=2.4, thickness=0.42):
    """Single textured stone landing slab with a separate, uninterrupted floor face."""
    faces = []
    faces.extend(_box(
        bm, (width, depth, thickness),
        (0.0, 0.0, thickness * 0.5), MAT_INDEX_DUNGEON_WALL, 0.018,
    ))
    faces.extend(_box(
        bm, (width - 0.05, depth - 0.05, 0.06),
        (0.0, 0.0, thickness - 0.02), MAT_INDEX_DUNGEON_FLOOR, 0.012,
    ))

    for side in (-1.0, 1.0):
        faces.extend(_beam(
            bm, (0.14, depth, 0.18),
            (side * (width * 0.5 - 0.07), 0.0, -0.02), long_axis=1,
        ))
        faces.extend(_beam(
            bm, (width, 0.14, 0.18),
            (0.0, side * (depth * 0.5 - 0.07), -0.02), long_axis=0,
        ))
    transform_faces(faces, _place(x, y, z_ground, ang))
    return faces


def build_dungeon_weapon_rack(bm, x, y, z_ground=0.0, ang=0.0,
                              width=1.6, height=2.0):
    """Upright timber rack holding three clearly visible, pointed spears."""
    faces = []
    post_x = width * 0.5 - 0.08
    for side in (-1.0, 1.0):
        faces.extend(_beam(
            bm, (0.14, 0.18, height),
            (side * post_x, 0.04, height * 0.5), long_axis=2,
        ))

    spear_xs = (-width * 0.24, 0.0, width * 0.24)
    for level in (height * 0.20, height * 0.70):
        faces.extend(_beam(
            bm, (width, 0.14, 0.13),
            (0.0, 0.04, level), long_axis=0,
        ))
        for spear_x in spear_xs:
            faces.extend(create_cylinder(
                bm, radius=0.035, height=0.18, segments=8,
                location=(spear_x, -0.08, level),
                rotation=(math.pi * 0.5, 0.0, 0.0),
                mat_index=MAT_INDEX_DUNGEON_BEAM,
            ))

    shaft_bottom = height * 0.12
    shaft_height = height * 0.68
    head_height = height * 0.16
    for spear_x in spear_xs:
        faces.extend(create_cylinder(
            bm, radius=0.035, height=shaft_height, segments=8,
            location=(spear_x, -0.17, shaft_bottom + shaft_height * 0.5),
            mat_index=MAT_INDEX_DUNGEON_BEAM,
        ))
        faces.extend(create_cone(
            bm, radius1=0.085, radius2=0.0, height=head_height, segments=8,
            location=(spear_x, -0.17, shaft_bottom + shaft_height + head_height * 0.5),
            mat_index=MAT_INDEX_IRON,
        ))
        for band_z in (shaft_bottom + 0.10, shaft_bottom + shaft_height - 0.06):
            faces.extend(create_cylinder(
                bm, radius=0.043, height=0.035, segments=8,
                location=(spear_x, -0.17, band_z),
                mat_index=MAT_INDEX_IRON,
            ))

    transform_faces(faces, _place(x, y, z_ground, ang))
    return faces


def _build_stone_arch_frame(bm, opening_width, total_height, thickness,
                            depth, segment_count):
    faces = []
    inner_radius = opening_width * 0.5
    outer_radius = inner_radius + thickness
    spring_z = total_height - outer_radius
    if spring_z <= 0.5:
        raise ValueError("Dungeon arch height must exceed its opening radius and thickness")

    for side in (-1.0, 1.0):
        faces.extend(_box(
            bm, (thickness, depth, spring_z),
            (side * (inner_radius + thickness * 0.5), 0.0, spring_z * 0.5),
            MAT_INDEX_DUNGEON_WALL, 0.018,
        ))

    segments = max(7, int(segment_count))
    angle_step = math.pi / segments
    center_radius = inner_radius + thickness * 0.5
    segment_length = center_radius * angle_step + 0.025
    for index in range(segments):
        angle = (index + 0.5) * angle_step
        faces.extend(create_beveled_box(
            bm,
            size=(segment_length, depth, thickness),
            location=(
                center_radius * math.cos(angle),
                0.0,
                spring_z + center_radius * math.sin(angle),
            ),
            rotation=(0.0, angle + math.pi * 0.5, 0.0),
            mat_index=MAT_INDEX_DUNGEON_WALL,
            bevel_amount=0.012,
        ))
    return faces, spring_z


def build_dungeon_archway(bm, x, y, z_ground=0.0, ang=0.0,
                          opening_width=4.0, height=4.8,
                          thickness=0.50, depth=0.85, segments=16):
    """Grand freestanding stone arch with a broad, unobstructed passage."""
    faces, _ = _build_stone_arch_frame(
        bm, opening_width, height, thickness, depth, segments,
    )
    transform_faces(faces, _place(x, y, z_ground, ang))
    return faces


def build_dungeon_doorway(bm, x, y, z_ground=0.0, ang=0.0,
                          opening_width=2.4, height=3.2,
                          thickness=0.35, depth=0.50, segments=12):
    """Smaller arched stone doorway with timber jambs and a threshold."""
    faces, spring_z = _build_stone_arch_frame(
        bm, opening_width, height, thickness, depth, segments,
    )
    for side in (-1.0, 1.0):
        faces.extend(_beam(
            bm, (0.09, depth + 0.06, spring_z),
            (
                side * (opening_width * 0.5 + thickness * 0.5),
                0.0,
                spring_z * 0.5,
            ),
            long_axis=2,
        ))
    faces.extend(_beam(
        bm, (opening_width, depth + 0.04, 0.10),
        (0.0, 0.0, 0.05), long_axis=0,
    ))
    transform_faces(faces, _place(x, y, z_ground, ang))
    return faces

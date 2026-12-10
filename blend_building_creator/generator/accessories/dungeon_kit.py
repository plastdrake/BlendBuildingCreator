"""Modular cave-dungeon pieces using the add-on's shared stone and timber materials."""

import math

from ..materials import (
    MAT_INDEX_CUT_STONE,
    MAT_INDEX_DUNGEON_BEAM,
    MAT_INDEX_DUNGEON_FLOOR,
    MAT_INDEX_DUNGEON_WALL,
    MAT_INDEX_IRON,
    MAT_INDEX_ROPE,
)
from ..mesh_utils import create_beveled_box, create_cylinder, transform_faces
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
    """Chunky stone stair flight with grain-aligned timber stringers."""
    faces = []
    steps = max(3, int(steps))
    tread_depth = depth / steps
    step_height = rise / steps

    for i in range(steps):
        y_center = -depth * 0.5 + (i + 0.5) * tread_depth
        top = (i + 1) * step_height
        faces.extend(_box(
            bm, (width - 0.24, tread_depth + 0.025, 0.10),
            (0.0, y_center, top - 0.05), MAT_INDEX_DUNGEON_FLOOR, 0.012,
        ))
        faces.extend(_box(
            bm, (width - 0.30, 0.11, max(0.06, top - 0.10)),
            (0.0, y_center - tread_depth * 0.5 + 0.025, (top - 0.10) * 0.5),
            MAT_INDEX_CUT_STONE, 0.008,
        ))

    pitch = math.atan2(rise, depth)
    for side in (-1.0, 1.0):
        faces.extend(_beam(
            bm, (0.20, depth + 0.08, 0.30),
            (side * (width * 0.5 - 0.08), 0.0, rise * 0.5 - 0.06),
            long_axis=1, rotation=(pitch, 0.0, 0.0),
        ))
        for end_y, end_z in ((-depth * 0.5, 0.10), (depth * 0.5, rise)):
            faces.extend(_beam(
                bm, (0.28, 0.28, 0.34),
                (side * (width * 0.5 - 0.08), end_y, end_z + 0.10),
                long_axis=2,
            ))

    transform_faces(faces, _place(x, y, z_ground, ang))
    return faces


def build_dungeon_pillar(bm, x, y, z_ground=0.0, ang=0.0,
                         height=3.2, radius=0.30):
    """Octagonal cut-stone column with broad foot and capital."""
    faces = []
    shaft_h = max(1.0, height - 0.48)
    faces.extend(create_cylinder(
        bm, radius=radius, height=shaft_h, segments=8,
        location=(0.0, 0.0, 0.24 + shaft_h * 0.5),
        mat_index=MAT_INDEX_DUNGEON_WALL,
    ))
    faces.extend(_box(
        bm, (radius * 2.6, radius * 2.6, 0.24),
        (0.0, 0.0, 0.12), MAT_INDEX_CUT_STONE, 0.025,
    ))
    faces.extend(_box(
        bm, (radius * 2.8, radius * 2.8, 0.24),
        (0.0, 0.0, height - 0.12), MAT_INDEX_CUT_STONE, 0.025,
    ))
    for z in (0.32, height - 0.32):
        faces.extend(create_cylinder(
            bm, radius=radius * 1.10, height=0.10, segments=8,
            location=(0.0, 0.0, z), mat_index=MAT_INDEX_IRON,
        ))
    transform_faces(faces, _place(x, y, z_ground, ang))
    return faces


def build_dungeon_wall_panel(bm, x, y, z_ground=0.0, ang=0.0,
                             width=3.0, height=3.0, thickness=0.42):
    """A two-sided, staggered stone wall module with exposed timber framing."""
    faces = []
    faces.extend(_box(
        bm, (width, thickness * 0.72, height),
        (0.0, 0.0, height * 0.5), MAT_INDEX_DUNGEON_WALL, 0.01,
    ))

    rows = max(3, int(round(height / 0.48)))
    row_h = height / rows
    for side in (-1.0, 1.0):
        face_y = side * (thickness * 0.5 + 0.006)
        for row in range(rows):
            block_w = 0.72
            offset = 0.0 if row % 2 == 0 else -block_w * 0.5
            cursor = -width * 0.5 + offset
            while cursor < width * 0.5:
                lo = max(-width * 0.5, cursor + 0.018)
                hi = min(width * 0.5, cursor + block_w - 0.018)
                if hi > lo:
                    faces.extend(_box(
                        bm, (hi - lo, thickness * 0.18, row_h - 0.025),
                        ((lo + hi) * 0.5, face_y,
                         (row + 0.5) * row_h),
                        MAT_INDEX_CUT_STONE, 0.012,
                    ))
                cursor += block_w

    for side in (-1.0, 1.0):
        faces.extend(_beam(
            bm, (0.16, thickness + 0.06, height),
            (side * (width * 0.5 - 0.12), 0.0, height * 0.5),
            long_axis=2,
        ))
    faces.extend(_beam(
        bm, (width + 0.10, thickness + 0.08, 0.20),
        (0.0, 0.0, height - 0.10), long_axis=0,
    ))

    transform_faces(faces, _place(x, y, z_ground, ang))
    return faces


def build_dungeon_platform(bm, x, y, z_ground=0.0, ang=0.0,
                           width=2.4, depth=2.4, thickness=0.42):
    """Raised flagstone landing with a dark timber rim and underside joists."""
    faces = []
    faces.extend(_box(
        bm, (width, depth, thickness * 0.55),
        (0.0, 0.0, thickness * 0.27), MAT_INDEX_DUNGEON_WALL, 0.012,
    ))

    cols = max(2, int(round(width / 0.58)))
    rows = max(2, int(round(depth / 0.58)))
    tile_w = width / cols
    tile_d = depth / rows
    for ix in range(cols):
        for iy in range(rows):
            px = -width * 0.5 + (ix + 0.5) * tile_w
            py = -depth * 0.5 + (iy + 0.5) * tile_d
            faces.extend(_box(
                bm, (tile_w - 0.035, tile_d - 0.035, thickness * 0.45),
                (px, py, thickness * 0.775), MAT_INDEX_DUNGEON_FLOOR, 0.012,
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


def build_dungeon_walkway(bm, x, y, z_ground=0.0, ang=0.0,
                          width=1.8, length=4.0, rail_height=1.0):
    """A modular plank gangway with rope handrails for cave drops and pits."""
    faces = []
    plank_count = max(5, int(round(length / 0.34)))
    plank_d = length / plank_count
    for i in range(plank_count):
        py = -length * 0.5 + (i + 0.5) * plank_d
        faces.extend(_beam(
            bm, (width - 0.16, plank_d - 0.025, 0.10),
            (0.0, py, 0.08), long_axis=0,
        ))

    for side in (-1.0, 1.0):
        sx = side * (width * 0.5 - 0.06)
        faces.extend(_beam(
            bm, (0.16, length, 0.24), (sx, 0.0, -0.02), long_axis=1,
        ))
        for py in (-length * 0.5 + 0.12, length * 0.5 - 0.12):
            faces.extend(_beam(
                bm, (0.14, 0.14, rail_height),
                (sx, py, rail_height * 0.5 + 0.10), long_axis=2,
            ))
        for level in (0.40, 0.70, rail_height):
            faces.extend(create_cylinder(
                bm, radius=0.035, height=length - 0.30, segments=8,
                location=(sx, 0.0, level + 0.10),
                rotation=(math.pi * 0.5, 0.0, 0.0),
                mat_index=MAT_INDEX_ROPE,
            ))

    transform_faces(faces, _place(x, y, z_ground, ang))
    return faces

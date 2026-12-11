"""Modular cave-dungeon pieces using the add-on's shared stone and timber materials."""

import math

import bmesh
from mathutils import Matrix, Vector

from ..materials import (
    MAT_INDEX_BONE,
    MAT_INDEX_BANNER,
    MAT_INDEX_COAL,
    MAT_INDEX_DUNGEON_BEAM,
    MAT_INDEX_DUNGEON_FLOOR,
    MAT_INDEX_DUNGEON_WALL,
    MAT_INDEX_DRIFTWOOD,
    MAT_INDEX_GOLD,
    MAT_INDEX_HAJFIN_TARP,
    MAT_INDEX_IRON,
    MAT_INDEX_FABRIC_RED,
    MAT_INDEX_PUMPKIN,
    MAT_INDEX_ROUGH_STONE,
    MAT_INDEX_ROPE,
    MAT_INDEX_SILVER,
)
from ..mesh_utils import (
    create_beveled_box,
    create_cone,
    create_cylinder,
    create_torus_ring,
    transform_faces,
)
from ..uv_utils import timber_box
from .hajfin_props import _place, _stamp_meshdata, build_whale_rib_arch


def _box(bm, size, location, mat_index, bevel=0.015, rotation=(0.0, 0.0, 0.0)):
    return create_beveled_box(
        bm, size=size, location=location,
        rotation=rotation, mat_index=mat_index, bevel_amount=bevel,
    )


def _beam(bm, size, location, long_axis=0, rotation=(0.0, 0.0, 0.0),
          bevel_amount=0.018):
    return timber_box(
        bm, size=size, location=location, rotation=rotation,
        mat_index=MAT_INDEX_DUNGEON_BEAM, bevel_amount=bevel_amount,
        long_axis=long_axis,
    )


def _beam_between(bm, start, end, width, mat_index=MAT_INDEX_DUNGEON_BEAM):
    p0, p1 = Vector(start), Vector(end)
    axis = p1 - p0
    if axis.length < 1e-6:
        return []
    return timber_box(
        bm, size=(axis.length, width, width),
        location=(p0 + p1) * 0.5,
        rotation=axis.to_track_quat('X', 'Z').to_euler(),
        mat_index=mat_index, bevel_amount=min(0.018, width * 0.12),
        long_axis=0,
    )


def _oriented_iron_beam(bm, start, end, width):
    p0, p1 = Vector(start), Vector(end)
    axis = p1 - p0
    if axis.length < 1e-6:
        return []
    return create_beveled_box(
        bm,
        size=(axis.length, width, width),
        location=(p0 + p1) * 0.5,
        rotation=axis.to_track_quat('X', 'Z').to_euler(),
        mat_index=MAT_INDEX_IRON,
        bevel_amount=0.008,
    )


def build_dungeon_stair(bm, x, y, z_ground=0.0, ang=0.0,
                        width=2.2, depth=3.0, rise=1.5, steps=6):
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
        has_rail_left=False,
        has_rail_right=False,
        tread_mat=MAT_INDEX_DUNGEON_FLOOR,
        stringer_mat=MAT_INDEX_DUNGEON_BEAM,
        tread_thickness=0.11,
    )
    faces = list(bm.faces)[before:]
    transform_faces(faces, _place(x, y, z_ground, ang))
    return faces


def build_dungeon_pillar(bm, x, y, z_ground=0.0, ang=0.0,
                         height=3.2, radius=0.30):
    """Chunky coursed-stone column with rope lashings and broad capstones."""
    faces = []
    footprint = max(0.72, radius * 2.7)
    cap_height = min(0.24, height * 0.12)
    for z in (cap_height * 0.5, height - cap_height * 0.5):
        faces.extend(_box(
            bm, (footprint + 0.16, footprint + 0.16, cap_height),
            (0.0, 0.0, z), MAT_INDEX_DUNGEON_WALL, 0.035,
        ))

    course_count = max(3, int((height - cap_height * 2.0) / 0.40))
    course_height = (height - cap_height * 2.0) / course_count
    stone_depth = footprint * 0.24
    for course in range(course_count):
        z = cap_height + (course + 0.5) * course_height
        inset = 0.018 if course % 2 else 0.0
        for side in (-1.0, 1.0):
            faces.extend(_box(
                bm, (footprint - inset, stone_depth, course_height - 0.025),
                (0.0, side * (footprint - stone_depth) * 0.5, z),
                MAT_INDEX_DUNGEON_WALL, 0.025,
            ))
            faces.extend(_box(
                bm, (stone_depth, footprint - inset, course_height - 0.025),
                (side * (footprint - stone_depth) * 0.5, 0.0, z),
                MAT_INDEX_DUNGEON_WALL, 0.025,
            ))

    for z in (height * 0.42, height * 0.48):
        faces.extend(create_torus_ring(
            bm, location=(0.0, 0.0, z), major_radius=footprint * 0.57,
            minor_radius=0.025, major_segments=20, minor_segments=6,
            mat_index=MAT_INDEX_ROPE,
        ))
    transform_faces(faces, _place(x, y, z_ground, ang))
    return faces


def build_dungeon_wall_panel(bm, x, y, z_ground=0.0, ang=0.0,
                             width=3.0, height=3.0, thickness=0.42):
    """Block-faced stone panel in a stout timber frame."""
    faces = []
    faces.extend(_box(
        bm, (width, thickness, height),
        (0.0, 0.0, height * 0.5), MAT_INDEX_DUNGEON_WALL, 0.018,
    ))

    rows = max(4, int(height / 0.48))
    columns = max(4, int(width / 0.62))
    cell_width = width / columns
    course_height = (height - 0.20) / rows
    front_y = -thickness * 0.5 - 0.028
    for row in range(rows):
        z0 = 0.10 + row * course_height
        z1 = z0 + course_height
        offset = cell_width * 0.5 if row % 2 else 0.0
        for column in range(-1, columns + 1):
            x0 = -width * 0.5 + column * cell_width + offset
            x1 = x0 + cell_width
            x0, x1 = max(-width * 0.5, x0), min(width * 0.5, x1)
            if x1 - x0 < 0.12:
                continue
            faces.extend(_box(
                bm, (x1 - x0 - 0.035, 0.055, course_height - 0.035),
                ((x0 + x1) * 0.5, front_y, (z0 + z1) * 0.5),
                MAT_INDEX_DUNGEON_WALL, 0.025,
            ))

    frame_depth = 0.10
    frame_y = -thickness * 0.5 - frame_depth * 0.5 - 0.006
    post_width = 0.14
    post_height = height - 0.28
    for side in (-1.0, 1.0):
        faces.extend(_beam(
            bm, (post_width, frame_depth, post_height),
            (side * (width * 0.5 - post_width * 0.5), frame_y, height * 0.5),
            long_axis=2, bevel_amount=0.006,
        ))
    rail_width = width - post_width * 2.0
    for z in (0.07, height - 0.08):
        faces.extend(_beam(
            bm, (rail_width, frame_depth, 0.14),
            (0.0, frame_y, z), long_axis=0, bevel_amount=0.006,
        ))

    transform_faces(faces, _place(x, y, z_ground, ang))
    return faces


def _wall_panel_rect(bm, x0, x1, z0, z1, thickness, y=0.0):
    if x1 - x0 < 0.08 or z1 - z0 < 0.08:
        return []
    return _box(
        bm, (x1 - x0, thickness, z1 - z0),
        ((x0 + x1) * 0.5, y, (z0 + z1) * 0.5),
        MAT_INDEX_DRIFTWOOD, 0.012,
    )


def _add_hajfin_wall_frame(bm, width, height, thickness,
                            opening_width=None, bottom_open=False):
    faces = []
    frame_depth = 0.14
    frame_y = -thickness * 0.5 - frame_depth * 0.5 - 0.008
    post_width = 0.22
    x_edge = width * 0.5 - post_width * 0.5
    post_height = height - 0.36
    rail_width = width - post_width * 2.0
    for side in (-1.0, 1.0):
        faces.extend(_beam(
            bm, (post_width, frame_depth, post_height),
            (side * x_edge, frame_y, height * 0.5),
            long_axis=2, bevel_amount=0.006,
        ))
    faces.extend(_beam(
        bm, (rail_width, frame_depth, 0.18),
        (0.0, frame_y, height - 0.10), long_axis=0, bevel_amount=0.006,
    ))

    plate_y = frame_y - frame_depth * 0.5 - 0.018
    for side in (-1.0, 1.0):
        post_x = side * x_edge
        for z in (0.22, height - 0.22):
            faces.extend(_box(
                bm, (post_width + 0.10, 0.035, 0.12),
                (post_x, plate_y, z), MAT_INDEX_IRON, 0.008,
            ))
            for rivet_side in (-1.0, 1.0):
                faces.extend(create_cylinder(
                    bm, radius=0.027, height=0.035, segments=8,
                    location=(post_x + rivet_side * 0.075,
                              plate_y - 0.022, z),
                    rotation=(math.pi * 0.5, 0.0, 0.0),
                    mat_index=MAT_INDEX_SILVER,
                ))

    if not bottom_open and opening_width is None:
        for side in (-1.0, 1.0):
            for wrap in (-0.035, 0.035):
                faces.extend(create_torus_ring(
                    bm,
                    location=(side * x_edge, 0.0, height * 0.53 + wrap),
                    major_radius=post_width * 0.72,
                    minor_radius=0.024,
                    major_segments=16,
                    minor_segments=6,
                    mat_index=MAT_INDEX_ROPE,
                ))

    if bottom_open and opening_width is not None:
        side_span = width * 0.5 - post_width - opening_width * 0.5
        for side in (-1.0, 1.0):
            faces.extend(_beam(
                bm, (side_span, frame_depth, 0.18),
                (side * (opening_width * 0.5 + side_span * 0.5),
                 frame_y, 0.09),
                long_axis=0, bevel_amount=0.006,
            ))
    else:
        faces.extend(_beam(
            bm, (rail_width, frame_depth, 0.18),
            (0.0, frame_y, 0.09), long_axis=0, bevel_amount=0.006,
        ))
    return faces


def build_dungeon_timber_platform(bm, x, y, z_ground=0.0, ang=0.0,
                                  width=3.0, depth=2.4, height=0.72,
                                  plank_count=9):
    """Raised Hajfin timber deck with separated planks and iron-fastened legs."""
    faces = []
    height = max(0.42, height)
    leg_size = 0.22
    deck_thickness = 0.14
    support_height = height - deck_thickness
    leg_x = width * 0.5 - leg_size * 0.5
    leg_y = depth * 0.5 - leg_size * 0.5

    for side_x in (-1.0, 1.0):
        for side_y in (-1.0, 1.0):
            px, py = side_x * leg_x, side_y * leg_y
            faces.extend(_beam(
                bm, (leg_size, leg_size, support_height),
                (px, py, support_height * 0.5), long_axis=2,
            ))
            brace_end_x = side_x * max(0.20, leg_x - 0.42)
            faces.extend(_beam_between(
                bm, (px, py, 0.13),
                (brace_end_x, py, support_height - 0.17), 0.11,
            ))
            plate_y = py + side_y * (leg_size * 0.5 + 0.025)
            faces.extend(_box(
                bm, (leg_size + 0.08, 0.035, 0.14),
                (px, plate_y, support_height - 0.12),
                MAT_INDEX_IRON, 0.008,
            ))
            for rivet_side in (-1.0, 1.0):
                faces.extend(create_cylinder(
                    bm, radius=0.025, height=0.035, segments=8,
                    location=(px + rivet_side * 0.065,
                              plate_y + side_y * 0.04,
                              support_height - 0.12),
                    rotation=(math.pi * 0.5, 0.0, 0.0),
                    mat_index=MAT_INDEX_SILVER,
                ))

    for side_y in (-1.0, 1.0):
        py = side_y * leg_y
        faces.extend(_beam(
            bm, (width, leg_size, 0.18),
            (0.0, py, support_height - 0.08), long_axis=0,
        ))

    plank_count = max(4, int(plank_count))
    gap = min(0.025, depth / (plank_count * 12.0))
    plank_depth = (depth - gap * (plank_count - 1)) / plank_count
    for index in range(plank_count):
        plank_y = -depth * 0.5 + plank_depth * 0.5 + index * (plank_depth + gap)
        faces.extend(timber_box(
            bm, size=(width - 0.08, plank_depth, deck_thickness),
            location=(0.0, plank_y, height - deck_thickness * 0.5),
            mat_index=MAT_INDEX_DUNGEON_BEAM,
            bevel_amount=0.012, long_axis=0,
        ))

    transform_faces(faces, _place(x, y, z_ground, ang))
    return faces


def build_dungeon_timber_stair(bm, x, y, z_ground=0.0, ang=0.0,
                               width=1.8, depth=2.4, rise=1.55, steps=7):
    """Open-riser Hajfin stair with plank treads, braced stringers and handrails."""
    faces = []
    steps = max(4, int(steps))
    tread_depth = depth / steps
    tread_rise = rise / steps
    half_width = width * 0.5

    for side in (-1.0, 1.0):
        x_pos = side * (half_width - 0.09)
        faces.extend(_beam_between(
            bm, (x_pos, -depth * 0.5, 0.12),
            (x_pos, depth * 0.5, rise + 0.06), 0.16,
        ))
        for post_y, post_z in (
            (-depth * 0.5, 0.12),
            (depth * 0.5, rise + 0.06),
        ):
            post_h = 0.72
            faces.extend(_beam(
                bm, (0.13, 0.15, post_h),
                (x_pos, post_y, post_z + post_h * 0.5), long_axis=2,
            ))
            for wrap in (-0.045, 0.0, 0.045):
                faces.extend(create_torus_ring(
                    bm,
                    location=(x_pos, post_y, post_z + 0.43 + wrap),
                    major_radius=0.105, minor_radius=0.018,
                    major_segments=12, minor_segments=6,
                    mat_index=MAT_INDEX_ROPE,
                ))

    for index in range(steps):
        tread_y = -depth * 0.5 + (index + 0.5) * tread_depth
        tread_z = (index + 1) * tread_rise
        faces.extend(timber_box(
            bm, size=(width - 0.20, tread_depth * 0.94, 0.12),
            location=(0.0, tread_y, tread_z),
            mat_index=MAT_INDEX_DUNGEON_BEAM,
            bevel_amount=0.014, long_axis=0,
        ))
        for side in (-1.0, 1.0):
            faces.extend(create_cylinder(
                bm, radius=0.025, height=0.035, segments=8,
                location=(side * (half_width - 0.22),
                          tread_y - tread_depth * 0.43,
                          tread_z + 0.065),
                rotation=(math.pi * 0.5, 0.0, 0.0),
                mat_index=MAT_INDEX_SILVER,
            ))

    rail_start_z = 0.12 + 0.62
    rail_end_z = rise + 0.06 + 0.62
    for side in (-1.0, 1.0):
        faces.extend(_beam_between(
            bm,
            (side * (half_width - 0.09), -depth * 0.5, rail_start_z),
            (side * (half_width - 0.09), depth * 0.5, rail_end_z),
            0.11,
        ))

    transform_faces(faces, _place(x, y, z_ground, ang))
    return faces


def build_dungeon_hajfin_wall_panel(bm, x, y, z_ground=0.0, ang=0.0,
                                   width=4.0, height=3.2, thickness=0.30):
    """Framed driftwood siding panel with rope-lashed Hajfin timber details."""
    faces = []
    faces.extend(_box(
        bm, (width, thickness, height),
        (0.0, 0.0, height * 0.5), MAT_INDEX_DRIFTWOOD, 0.012,
    ))
    plank_count = max(6, int(width / 0.48))
    plank_width = (width - 0.24) / plank_count
    front_y = -thickness * 0.5 - 0.026
    for index in range(plank_count):
        plank_x = -width * 0.5 + 0.12 + plank_width * (index + 0.5)
        faces.extend(timber_box(
            bm, size=(plank_width - 0.018, 0.055, height - 0.30),
            location=(plank_x, front_y, height * 0.5),
            mat_index=MAT_INDEX_DRIFTWOOD, bevel_amount=0.006,
            long_axis=2,
        ))

    faces.extend(_add_hajfin_wall_frame(bm, width, height, thickness))
    transform_faces(faces, _place(x, y, z_ground, ang))
    return faces


def build_dungeon_hajfin_arch_wall(bm, x, y, z_ground=0.0, ang=0.0,
                                   width=4.4, height=3.6, thickness=0.36,
                                   opening_width=2.0, arch_height=3.12):
    """Driftwood wall panel with a smooth, timber-lined Hajfin arch passage."""
    faces = []
    radius = opening_width * 0.5
    frame_thickness = 0.18
    outer_radius = radius + frame_thickness
    seam_overlap = 0.05
    faces.extend(_wall_panel_rect(
        bm, -width * 0.5, -outer_radius + seam_overlap, 0.0, height, thickness,
    ))
    faces.extend(_wall_panel_rect(
        bm, outer_radius - seam_overlap, width * 0.5, 0.0, height, thickness,
    ))
    faces.extend(_wall_panel_rect(
        bm, -radius, radius, arch_height - seam_overlap, height, thickness,
    ))
    arch_faces, _ = _build_smooth_arch_frame(
        bm, opening_width, arch_height, frame_thickness,
        thickness + 0.10, 36, MAT_INDEX_DUNGEON_BEAM,
    )
    faces.extend(arch_faces)
    faces.extend(_add_hajfin_wall_frame(
        bm, width, height, thickness,
        opening_width=opening_width, bottom_open=True,
    ))
    transform_faces(faces, _place(x, y, z_ground, ang))
    return faces


def build_dungeon_hajfin_door_wall(bm, x, y, z_ground=0.0, ang=0.0,
                                   width=4.4, height=3.6, thickness=0.36,
                                   opening_width=1.65, opening_height=2.65):
    """Timber-framed driftwood wall segment with a full-height rectangular doorway."""
    faces = []
    radius = opening_width * 0.5
    post_width = 0.18
    side_span = width * 0.5 - post_width - radius
    faces.extend(_wall_panel_rect(
        bm, -width * 0.5, -radius, 0.0, height, thickness,
    ))
    faces.extend(_wall_panel_rect(
        bm, radius, width * 0.5, 0.0, height, thickness,
    ))
    faces.extend(_wall_panel_rect(
        bm, -radius, radius, opening_height, height, thickness,
    ))
    frame_depth = 0.09
    frame_y = -thickness * 0.5 - frame_depth * 0.5 - 0.008
    for side in (-1.0, 1.0):
        faces.extend(_beam(
            bm, (0.16, frame_depth, opening_height - 0.18),
            (side * (radius + 0.08), frame_y,
             (opening_height + 0.18) * 0.5),
            long_axis=2,
        ))
        faces.extend(_beam(
            bm, (side_span, frame_depth, 0.18),
            (side * (radius + side_span * 0.5), frame_y, 0.09),
            long_axis=0,
        ))
    faces.extend(_beam(
        bm, (opening_width + 0.22, frame_depth, 0.18),
        (0.0, frame_y, opening_height + 0.09), long_axis=0,
    ))
    faces.extend(_add_hajfin_wall_frame(
        bm, width, height, thickness,
        opening_width=opening_width, bottom_open=True,
    ))
    transform_faces(faces, _place(x, y, z_ground, ang))
    return faces


def build_dungeon_hajfin_door(bm, x, y, z_ground=0.0, ang=0.0,
                              width=1.75, height=2.8, thickness=0.16,
                              plank_count=5):
    """Separate plank-built Hajfin door with cross-bracing and forged hardware."""
    faces = []
    width = max(0.9, float(width))
    height = max(1.6, float(height))
    plank_count = max(3, int(plank_count))
    gap = 0.018
    plank_width = (width - gap * (plank_count - 1)) / plank_count

    for index in range(plank_count):
        plank_x = -width * 0.5 + plank_width * 0.5 + index * (plank_width + gap)
        faces.extend(timber_box(
            bm, size=(plank_width, thickness, height - 0.06),
            location=(plank_x, 0.0, (height - 0.06) * 0.5),
            mat_index=MAT_INDEX_DRIFTWOOD,
            bevel_amount=0.012, long_axis=2,
        ))

    for z in (0.16, height - 0.16):
        faces.extend(_beam(
            bm, (width + 0.12, thickness + 0.06, 0.18),
            (0.0, -0.015, z), long_axis=0,
        ))
    for side in (-1.0, 1.0):
        faces.extend(_beam(
            bm, (0.16, thickness + 0.06, height),
            (side * (width * 0.5 - 0.04), -0.015, height * 0.5),
            long_axis=2,
        ))
    faces.extend(_beam_between(
        bm, (-width * 0.38, -thickness * 0.5 - 0.07, 0.28),
        (width * 0.38, -thickness * 0.5 - 0.07, height - 0.28), 0.11,
    ))

    plate_y = -thickness * 0.5 - 0.115
    for z in (0.24, height - 0.24):
        faces.extend(_box(
            bm, (width + 0.06, 0.045, 0.13),
            (0.0, plate_y, z), MAT_INDEX_IRON, 0.01,
        ))
        for side in (-1.0, -0.35, 0.35, 1.0):
            faces.extend(create_cylinder(
                bm, radius=0.028, height=0.04, segments=8,
                location=(side * width * 0.39, plate_y - 0.026, z),
                rotation=(math.pi * 0.5, 0.0, 0.0),
                mat_index=MAT_INDEX_SILVER,
            ))

    handle_x = width * 0.31
    faces.extend(_box(
        bm, (0.10, 0.045, 0.20), (handle_x, plate_y - 0.015, height * 0.48),
        MAT_INDEX_IRON, 0.008,
    ))
    faces.extend(create_torus_ring(
        bm,
        location=(handle_x, plate_y - 0.055, height * 0.44),
        rotation=(math.pi * 0.5, 0.0, 0.0),
        major_radius=0.065, minor_radius=0.014,
        major_segments=12, minor_segments=6,
        mat_index=MAT_INDEX_SILVER,
    ))

    transform_faces(faces, _place(x, y, z_ground, ang))
    return faces


def build_dungeon_hajfin_window_wall(bm, x, y, z_ground=0.0, ang=0.0,
                                     width=4.0, height=3.2, thickness=0.30,
                                     opening_width=1.25, opening_height=0.90,
                                     opening_z=2.0):
    """Hajfin plank wall with a barred lookout opening and deep timber trim."""
    faces = []
    half_open_w = opening_width * 0.5
    bottom_z = opening_z - opening_height * 0.5
    top_z = opening_z + opening_height * 0.5
    faces.extend(_wall_panel_rect(
        bm, -width * 0.5, -half_open_w, 0.0, height, thickness,
    ))
    faces.extend(_wall_panel_rect(
        bm, half_open_w, width * 0.5, 0.0, height, thickness,
    ))
    faces.extend(_wall_panel_rect(
        bm, -half_open_w, half_open_w, 0.0, bottom_z, thickness,
    ))
    faces.extend(_wall_panel_rect(
        bm, -half_open_w, half_open_w, top_z, height, thickness,
    ))

    frame_depth = 0.09
    frame_y = -thickness * 0.5 - frame_depth * 0.5 - 0.008
    frame_width = 0.12
    for side in (-1.0, 1.0):
        faces.extend(_beam(
            bm, (frame_width, frame_depth, opening_height + frame_width * 2.0),
            (side * (half_open_w + frame_width * 0.5), frame_y, opening_z),
            long_axis=2,
        ))
    for z in (bottom_z - frame_width * 0.5, top_z + frame_width * 0.5):
        faces.extend(_beam(
            bm, (opening_width, frame_depth, frame_width),
            (0.0, frame_y, z), long_axis=0,
        ))

    bar_y = frame_y - frame_depth * 0.5 - 0.025
    for bar_x in (-opening_width * 0.25, opening_width * 0.25):
        faces.extend(_oriented_iron_beam(
            bm, (bar_x, bar_y, bottom_z - 0.035),
            (bar_x, bar_y, top_z + 0.035), 0.045,
        ))
    faces.extend(_oriented_iron_beam(
        bm, (-half_open_w - 0.035, bar_y + 0.035, opening_z),
        (half_open_w + 0.035, bar_y + 0.035, opening_z), 0.045,
    ))
    faces.extend(_add_hajfin_wall_frame(bm, width, height, thickness))
    transform_faces(faces, _place(x, y, z_ground, ang))
    return faces


def build_dungeon_platform(bm, x, y, z_ground=0.0, ang=0.0,
                           width=2.4, depth=2.4, thickness=0.42):
    """Single stone landing slab with a floor-material top face."""
    faces = []
    slab_faces = _box(
        bm, (width, depth, thickness),
        (0.0, 0.0, thickness * 0.5), MAT_INDEX_DUNGEON_WALL, 0.018,
    )
    for face in slab_faces:
        if face.normal.z > 0.99 and abs(face.calc_center_median().z - thickness) < 1e-5:
            face.material_index = MAT_INDEX_DUNGEON_FLOOR
    faces.extend(slab_faces)

    for side in (-1.0, 1.0):
        faces.extend(_beam(
            bm, (0.14, depth, 0.18),
            (side * (width * 0.5 - 0.06), 0.0, -0.02), long_axis=1,
        ))
        faces.extend(_beam(
            bm, (width, 0.14, 0.18),
            (0.0, side * (depth * 0.5 - 0.06), -0.02), long_axis=0,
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


def _create_uv_face(bm, vertices, uv_coords, mat_index, smooth=False):
    face = bm.faces.new(vertices)
    face.material_index = mat_index
    face.smooth = smooth
    face.tag = True
    uv_layer = bm.loops.layers.uv.verify()
    for loop, uv in zip(face.loops, uv_coords):
        loop[uv_layer].uv = Vector(uv)
    return face


def _scalloped_fabric_panel(bm, start, end, drop, scallop_depth,
                            mat_index, reverse=False, segments=4):
    start, end = Vector(start), Vector(end)
    top = [
        bm.verts.new(start.lerp(end, step / segments))
        for step in range(segments + 1)
    ]
    bottom = []
    for step in range(segments + 1):
        t = step / segments
        point = start.lerp(end, t)
        point.z -= drop + scallop_depth * math.sin(math.pi * t)
        bottom.append(bm.verts.new(point))

    faces = []
    for step in range(segments):
        u0, u1 = step / segments, (step + 1) / segments
        vertices = (top[step], top[step + 1],
                    bottom[step + 1], bottom[step])
        uv_coords = ((u0, 1.0), (u1, 1.0), (u1, 0.0), (u0, 0.0))
        if reverse:
            vertices = tuple(reversed(vertices))
            uv_coords = tuple(reversed(uv_coords))
        faces.append(_create_uv_face(bm, vertices, uv_coords, mat_index))
    return faces


def _build_smooth_arch_frame(bm, opening_width, total_height, thickness,
                             depth, segment_count, mat_index=MAT_INDEX_DUNGEON_WALL,
                             center_y=0.0):
    faces = []
    inner_radius = opening_width * 0.5
    outer_radius = inner_radius + thickness
    spring_z = total_height - outer_radius
    center_radius = inner_radius + thickness * 0.5
    if spring_z <= 0.5:
        raise ValueError("Dungeon arch height must exceed its opening radius and frame thickness")

    for side in (-1.0, 1.0):
        support_faces = _box(
            bm, (thickness, depth, spring_z),
            (side * (inner_radius + thickness * 0.5), center_y, spring_z * 0.5),
            mat_index, 0.012,
        )
        uv_layer = bm.loops.layers.uv.verify()
        for face in support_faces:
            if abs(face.normal.y) > 0.98:
                for loop in face.loops:
                    loop[uv_layer].uv = Vector((
                        (
                            loop.vert.co.z - spring_z
                            if side > 0.0
                            else math.pi * center_radius + spring_z
                            - loop.vert.co.z
                        ),
                        abs(loop.vert.co.x) - inner_radius,
                    ))
        faces.extend(support_faces)

    segments = max(32, int(segment_count))
    front_y = center_y - depth * 0.5
    back_y = center_y + depth * 0.5

    def _arc_vertices(radius, y):
        return [
            bm.verts.new((
                radius * math.cos(math.pi * index / segments),
                y,
                spring_z + radius * math.sin(math.pi * index / segments),
            ))
            for index in range(segments + 1)
        ]

    inner_front = _arc_vertices(inner_radius, front_y)
    outer_front = _arc_vertices(outer_radius, front_y)
    inner_back = _arc_vertices(inner_radius, back_y)
    outer_back = _arc_vertices(outer_radius, back_y)

    for index in range(segments):
        next_index = index + 1
        arc_start = math.pi * index / segments * center_radius
        arc_end = math.pi * next_index / segments * center_radius

        faces.append(_create_uv_face(
            bm,
            [outer_front[index], outer_front[next_index],
             inner_front[next_index], inner_front[index]],
            [(arc_start, thickness), (arc_end, thickness),
             (arc_end, 0.0), (arc_start, 0.0)],
            mat_index,
        ))
        faces.append(_create_uv_face(
            bm,
            [outer_back[next_index], outer_back[index],
             inner_back[index], inner_back[next_index]],
            [(arc_end, thickness), (arc_start, thickness),
             (arc_start, 0.0), (arc_end, 0.0)],
            mat_index,
        ))
        faces.append(_create_uv_face(
            bm,
            [outer_front[index], outer_back[index],
             outer_back[next_index], outer_front[next_index]],
            [(arc_start, 0.0), (arc_start, depth),
             (arc_end, depth), (arc_end, 0.0)],
            mat_index, smooth=True,
        ))
        faces.append(_create_uv_face(
            bm,
            [inner_front[index], inner_front[next_index],
             inner_back[next_index], inner_back[index]],
            [(arc_start, 0.0), (arc_end, 0.0),
             (arc_end, depth), (arc_start, depth)],
            mat_index, smooth=True,
        ))

    block_count = max(6, int(math.pi * center_radius / max(0.65, thickness * 1.35)))
    for index in range(block_count):
        angle = math.pi * (index + 0.5) / block_count
        block_length = (
            2.0 * center_radius * math.sin(math.pi / (2.0 * block_count))
            - 0.035
        )
        center = (
            center_radius * math.cos(angle),
            center_y,
            spring_z + center_radius * math.sin(angle),
        )
        faces.extend(_box(
            bm, (block_length, depth - 0.035, thickness * 0.92),
            center, mat_index, min(0.035, thickness * 0.08),
            rotation=(0.0, -angle - math.pi * 0.5, 0.0),
        ))

    support_courses = max(2, int(spring_z / 0.70))
    support_course_height = spring_z / support_courses
    for side in (-1.0, 1.0):
        for course in range(support_courses):
            faces.extend(_box(
                bm,
                (thickness * 0.92, depth - 0.035,
                 support_course_height - 0.035),
                (side * center_radius, center_y,
                 (course + 0.5) * support_course_height),
                mat_index, min(0.035, thickness * 0.08),
            ))

    return faces, spring_z


def build_dungeon_archway(bm, x, y, z_ground=0.0, ang=0.0,
                          opening_width=4.0, height=4.8,
                          thickness=0.68, depth=1.0, segments=40):
    """Grand freestanding stone arch with a smooth, broad passage."""
    faces, _ = _build_smooth_arch_frame(
        bm, opening_width, height, thickness, depth, segments,
    )
    transform_faces(faces, _place(x, y, z_ground, ang))
    return faces


def build_dungeon_doorway(bm, x, y, z_ground=0.0, ang=0.0,
                          opening_width=2.4, height=3.2,
                          thickness=0.50, depth=0.65, segments=36):
    """Chunky, smooth-curved stone doorway without wood trim or a threshold."""
    faces, _ = _build_smooth_arch_frame(
        bm, opening_width, height, thickness, depth, segments,
    )
    transform_faces(faces, _place(x, y, z_ground, ang))
    return faces


def _bone_strut(bm, start, end, radius):
    axis = Vector(end) - Vector(start)
    if axis.length < 1e-6:
        return []
    return create_cylinder(
        bm, radius=radius, height=axis.length, segments=12,
        location=(Vector(start) + Vector(end)) * 0.5,
        rotation=axis.to_track_quat('Z', 'Y').to_euler(),
        mat_index=MAT_INDEX_BONE,
    )


def build_dungeon_whale_skull_gate(bm, x, y, z_ground=0.0, ang=0.0,
                                   scale=1.0):
    """Oversized sea-beast skull crowns a smooth whale-rib passage arch."""
    scale = max(0.1, float(scale))
    faces = build_whale_rib_arch(
        bm, 0.0, 0.0, width=3.8 * scale, height=4.2 * scale,
    )
    faces.extend(_stamp_meshdata(
        bm, 'hajfin_skull',
        y=-0.52 * scale, z=5.45 * scale,
        scale=6.0 * scale, anchor='CENTER', default_mat=MAT_INDEX_BONE,
    ))
    transform_faces(faces, _place(x, y, z_ground, ang))
    return faces


def build_dungeon_whale_spine_beam(bm, x, y, z_ground=0.0, ang=0.0,
                                   length=3.0, scale=1.0):
    """Rough segmented whale vertebrae form a chunky reusable lintel or beam."""
    length = max(0.8, float(length))
    scale = max(0.1, float(scale))
    faces = []
    segment_count = max(5, int(round(length / 0.36)))
    segment_length = length / segment_count
    for index in range(segment_count):
        t = (index + 0.5) / segment_count
        x_pos = (t - 0.5) * length
        size = scale * (0.20 + 0.035 * math.sin(index * 2.4))
        z_pos = scale * (0.28 + 0.035 * math.sin(index * 1.7))
        faces.extend(create_cylinder(
            bm, radius=size, height=segment_length + 0.035 * scale,
            segments=12, location=(x_pos, 0.0, z_pos),
            rotation=(0.0, math.pi * 0.5, 0.0),
            mat_index=MAT_INDEX_BONE,
        ))
        for side in (-1.0, 1.0):
            faces.extend(_bone_strut(
                bm,
                (x_pos, side * size * 0.65, z_pos),
                (x_pos, side * (size + 0.22 * scale), z_pos + 0.06 * scale),
                0.075 * scale,
            ))
    transform_faces(faces, _place(x, y, z_ground, ang))
    return faces


def build_dungeon_whale_fin_buttress(bm, x, y, z_ground=0.0, ang=0.0,
                                     width=2.4, height=3.0, scale=1.0):
    """Fan-shaped open whale-fin skeleton for walls, corners and cave supports."""
    scale = max(0.1, float(scale))
    half_width = max(0.8, float(width) * 0.5) * scale
    height = max(1.2, float(height)) * scale
    faces = _box(
        bm, (0.72 * scale, 0.50 * scale, 0.24 * scale),
        (0.0, 0.0, 0.12 * scale), MAT_INDEX_BONE, 0.05 * scale,
    )
    faces.extend(_bone_strut(
        bm, (0.0, 0.0, 0.18 * scale), (0.0, 0.0, height), 0.16 * scale,
    ))
    for side in (-1.0, 1.0):
        faces.extend(_bone_strut(
            bm,
            (side * 0.16 * scale, 0.0, 0.22 * scale),
            (side * half_width, 0.0, height * 0.78),
            0.13 * scale,
        ))
    for fraction, spread in ((0.30, 0.34), (0.50, 0.57), (0.69, 0.79)):
        z_pos = height * fraction
        half_span = half_width * spread
        faces.extend(_bone_strut(
            bm, (-half_span, 0.0, z_pos), (half_span, 0.0, z_pos),
            0.085 * scale,
        ))
    transform_faces(faces, _place(x, y, z_ground, ang))
    return faces


def _build_brazier_bowl(bm, bowl_z, scale):
    segments = 24
    profile = (
        (0.34, bowl_z - 0.15 * scale),
        (0.50, bowl_z + 0.15 * scale),
        (0.50, bowl_z + 0.18 * scale),
        (0.42, bowl_z + 0.18 * scale),
        (0.39, bowl_z + 0.12 * scale),
        (0.25, bowl_z - 0.04 * scale),
    )
    rings = []
    for radius, z in profile:
        rings.append([
            bm.verts.new((
                radius * scale * math.cos(math.tau * index / segments),
                radius * scale * math.sin(math.tau * index / segments),
                z,
            ))
            for index in range(segments)
        ])

    uv_layer = bm.loops.layers.uv.verify()
    faces = []
    for profile_index in range(len(rings) - 1):
        z0 = profile[profile_index][1]
        z1 = profile[profile_index + 1][1]
        for index in range(segments):
            next_index = (index + 1) % segments
            u0 = index / segments
            u1 = (index + 1) / segments
            face = bm.faces.new((
                rings[profile_index][index],
                rings[profile_index][next_index],
                rings[profile_index + 1][next_index],
                rings[profile_index + 1][index],
            ))
            face.material_index = MAT_INDEX_IRON
            face.smooth = True
            face.tag = True
            for loop, uv in zip(
                face.loops,
                ((u0, z0), (u1, z0), (u1, z1), (u0, z1)),
            ):
                loop[uv_layer].uv = Vector(uv)
            faces.append(face)

    for index in range(segments):
        next_index = (index + 1) % segments
        face = bm.faces.new((
            rings[-1][index], rings[0][index],
            rings[0][next_index], rings[-1][next_index],
        ))
        face.material_index = MAT_INDEX_IRON
        face.smooth = True
        face.tag = True
        faces.append(face)

    floor = bm.faces.new(rings[-1])
    floor.material_index = MAT_INDEX_IRON
    floor.tag = True
    for loop in floor.loops:
        co = loop.vert.co
        loop[uv_layer].uv = Vector((co.x * 0.5, co.y * 0.5))
    faces.append(floor)
    return faces


def build_dungeon_brazier(bm, x, y, z_ground=0.0, ang=0.0, scale=1.0):
    """Hajfin-style iron tripod brazier with a hollow bowl and coal fuel only."""
    faces = []
    bowl_z = 0.78 * scale
    for index in range(3):
        angle = index * math.tau / 3.0 + math.pi * 0.5
        outer = (0.56 * scale * math.cos(angle), 0.56 * scale * math.sin(angle), 0.04 * scale)
        inner = (0.39 * scale * math.cos(angle), 0.39 * scale * math.sin(angle), bowl_z - 0.05 * scale)
        faces.extend(_oriented_iron_beam(bm, outer, inner, 0.075 * scale))
        faces.extend(_box(
            bm, (0.20 * scale, 0.20 * scale, 0.06 * scale),
            (outer[0], outer[1], 0.03 * scale), MAT_INDEX_DUNGEON_BEAM, 0.012,
        ))

    faces.extend(_build_brazier_bowl(bm, bowl_z, scale))
    faces.extend(create_cylinder(
        bm, radius=0.23 * scale, height=0.035 * scale,
        segments=12, location=(0.0, 0.0, bowl_z - 0.0225 * scale),
        mat_index=MAT_INDEX_COAL,
    ))
    coal_chunks = (
        (-0.12, -0.07, 0.02, 0.075, 0.055),
        (-0.02, -0.13, 0.025, 0.070, 0.060),
        (0.10, -0.08, 0.02, 0.080, 0.050),
        (-0.10, 0.04, 0.025, 0.065, 0.055),
        (0.02, 0.00, 0.045, 0.080, 0.060),
        (0.13, 0.05, 0.02, 0.060, 0.055),
        (-0.01, 0.12, 0.025, 0.075, 0.050),
    )
    for chunk_x, chunk_y, chunk_z, chunk_xs, chunk_ys in coal_chunks:
        faces.extend(create_beveled_box(
            bm,
            size=(chunk_xs * scale, chunk_ys * scale, 0.045 * scale),
            location=(chunk_x * scale, chunk_y * scale,
                     bowl_z + chunk_z * scale),
            rotation=(0.0, 0.0, (chunk_x - chunk_y) * 2.0),
            mat_index=MAT_INDEX_COAL,
            bevel_amount=0.012 * scale,
        ))
    transform_faces(faces, _place(x, y, z_ground, ang))
    return faces


def build_dungeon_cage(bm, x, y, z_ground=0.0, ang=0.0, radius=0.62, height=2.1):
    """Suspended round iron cage with a timber floor, cross-rings and chain hangers."""
    from .gatehouse import build_chain_run

    faces = []
    inner_radius = radius * 0.90
    bar_count = 12
    faces.extend(create_cylinder(
        bm, radius=radius, height=0.10, segments=12,
        location=(0.0, 0.0, 0.05), mat_index=MAT_INDEX_DUNGEON_BEAM,
    ))
    for ring_z in (0.20, height * 0.52, height - 0.08):
        faces.extend(create_torus_ring(
            bm, location=(0.0, 0.0, ring_z),
            major_radius=inner_radius, minor_radius=0.028,
            major_segments=16, minor_segments=6, mat_index=MAT_INDEX_IRON,
        ))
    for index in range(bar_count):
        angle = index * math.tau / bar_count
        faces.extend(create_cylinder(
            bm, radius=0.023, height=height - 0.24, segments=6,
            location=(
                inner_radius * math.cos(angle),
                inner_radius * math.sin(angle),
                height * 0.5,
            ),
            mat_index=MAT_INDEX_IRON,
        ))

    for index in range(4):
        angle = index * math.tau / 4.0 + math.pi * 0.25
        start = (
            inner_radius * math.cos(angle),
            inner_radius * math.sin(angle),
            height - 0.08,
        )
        before = len(bm.faces)
        build_chain_run(
            bm, start, (0.0, 0.0, height + 0.75),
            major_r=0.034, minor_r=0.008, pitch=0.065,
            mat_index=MAT_INDEX_IRON,
        )
        faces.extend(list(bm.faces)[before:])
    faces.extend(create_torus_ring(
        bm, location=(0.0, 0.0, height + 0.75),
        major_radius=0.10, minor_radius=0.025,
        major_segments=12, minor_segments=6, mat_index=MAT_INDEX_IRON,
    ))
    transform_faces(faces, _place(x, y, z_ground, ang))
    return faces


def build_dungeon_cell_gate(bm, x, y, z_ground=0.0, ang=0.0,
                            width=1.55, height=2.45, depth=0.18):
    """Freestanding barred cell door with spiked crown, hinges and a visible lock."""
    faces = []
    frame_w = 0.14
    for side in (-1.0, 1.0):
        faces.extend(_beam(
            bm, (frame_w, depth, height),
            (side * (width * 0.5 - frame_w * 0.5), 0.0, height * 0.5),
            long_axis=2,
        ))
    for z in (0.07, height - 0.07):
        faces.extend(_beam(
            bm, (width, depth, 0.14), (0.0, 0.0, z), long_axis=0,
        ))

    bar_count = 9
    inner_width = width - frame_w * 2
    for index in range(bar_count):
        bar_x = -inner_width * 0.5 + inner_width * (index + 0.5) / bar_count
        faces.extend(create_cylinder(
            bm, radius=0.027, height=height - 0.26, segments=8,
            location=(bar_x, -0.015, height * 0.5),
            mat_index=MAT_INDEX_IRON,
        ))
        faces.extend(create_cone(
            bm, radius1=0.045, radius2=0.0, height=0.14, segments=6,
            location=(bar_x, -0.015, height - 0.16),
            mat_index=MAT_INDEX_IRON,
        ))

    for z in (0.22, height * 0.50, height - 0.22):
        faces.extend(_box(
            bm, (width - 0.08, 0.055, 0.055), (0.0, -0.025, z),
            MAT_INDEX_IRON, 0.006,
        ))
    for z in (0.36, height - 0.36):
        faces.extend(_box(
            bm, (0.18, depth + 0.04, 0.10),
            (-width * 0.5 + 0.05, 0.0, z), MAT_INDEX_IRON, 0.008,
        ))
    faces.extend(_box(
        bm, (0.18, 0.05, 0.22), (0.0, -depth * 0.5 - 0.03, height * 0.52),
        MAT_INDEX_IRON, 0.008,
    ))
    faces.extend(create_torus_ring(
        bm, location=(0.0, -depth * 0.5 - 0.065, height * 0.48),
        rotation=(math.pi * 0.5, 0.0, 0.0),
        major_radius=0.065, minor_radius=0.012,
        major_segments=12, minor_segments=6, mat_index=MAT_INDEX_GOLD,
    ))
    transform_faces(faces, _place(x, y, z_ground, ang))
    return faces


def build_dungeon_pit_grate(bm, x, y, z_ground=0.0, ang=0.0, size=1.8):
    """Open iron floor grate sized to cover a dungeon pit or drain."""
    faces = []
    frame_width = 0.12
    inner_size = size - frame_width * 2.0
    lower_z = 0.08
    upper_z = 0.15
    for side in (-1.0, 1.0):
        offset = side * (size * 0.5 - frame_width * 0.5)
        faces.extend(_box(
            bm, (size, frame_width, 0.14), (0.0, offset, lower_z),
            MAT_INDEX_IRON, 0.008,
        ))
        faces.extend(_box(
            bm, (frame_width, inner_size + 0.02, 0.14),
            (offset, 0.0, lower_z + 0.015), MAT_INDEX_IRON, 0.008,
        ))

    grid_width = 0.055
    bar_count = max(4, int(inner_size / 0.25))
    for index in range(1, bar_count):
        offset = -inner_size * 0.5 + inner_size * index / bar_count
        faces.extend(_box(
            bm, (inner_size + 0.02, grid_width, 0.08),
            (0.0, offset, lower_z), MAT_INDEX_IRON, 0.004,
        ))
        faces.extend(_box(
            bm, (grid_width, inner_size + 0.02, 0.08),
            (offset, 0.0, upper_z), MAT_INDEX_IRON, 0.004,
        ))
    transform_faces(faces, _place(x, y, z_ground, ang))
    return faces


def build_dungeon_spike_trap(bm, x, y, z_ground=0.0, ang=0.0, size=1.55):
    """Raised removable trap panel with UV-mapped planks and an iron spike field."""
    faces = []
    frame_width = 0.09
    inner_size = size - frame_width * 2.0
    for side in (-1.0, 1.0):
        offset = side * (size * 0.5 - frame_width * 0.5)
        faces.extend(_box(
            bm, (size, frame_width, 0.10), (0.0, offset, 0.16),
            MAT_INDEX_IRON, 0.005,
        ))
        faces.extend(_box(
            bm, (frame_width, inner_size + 0.02, 0.10),
            (offset, 0.0, 0.175),
            MAT_INDEX_IRON, 0.005,
        ))

    plank_count = 5
    plank_gap = 0.02
    plank_width = (inner_size - plank_gap * (plank_count - 1)) / plank_count
    for index in range(plank_count):
        plank_x = (
            -inner_size * 0.5 + plank_width * 0.5
            + index * (plank_width + plank_gap)
        )
        faces.extend(timber_box(
            bm, size=(plank_width, inner_size, 0.12),
            location=(plank_x, 0.0, 0.06),
            mat_index=MAT_INDEX_DUNGEON_BEAM,
            bevel_amount=0.006, long_axis=1,
        ))

    spike_count = 5
    for ix in range(spike_count):
        for iy in range(spike_count):
            sx = -size * 0.34 + size * 0.68 * ix / (spike_count - 1)
            sy = -size * 0.34 + size * 0.68 * iy / (spike_count - 1)
            faces.extend(create_cone(
                bm, radius1=0.065, radius2=0.0, height=0.36, segments=8,
                location=(sx, sy, 0.27), mat_index=MAT_INDEX_IRON,
            ))
    transform_faces(faces, _place(x, y, z_ground, ang))
    return faces


def build_dungeon_chain_coil(bm, x, y, z_ground=0.0, ang=0.0, links=36):
    """Heavy interlinked chain laid in a compact spiral coil."""
    faces = []
    link_count = max(36, int(links))
    points = []
    for index in range(link_count):
        t = index / (link_count - 1)
        angle = math.tau * 1.15 * t
        radius = 0.82 - 0.58 * t
        points.append((
            radius * math.cos(angle),
            radius * math.sin(angle),
            0.085,
        ))
    for index, point in enumerate(points):
        previous = points[max(0, index - 1)]
        following = points[min(link_count - 1, index + 1)]
        tangent = Vector((
            following[0] - previous[0],
            following[1] - previous[1],
            0.0,
        )).normalized()
        side = tangent.cross(Vector((0.0, 0.0, 1.0))).normalized()
        up = tangent.cross(side).normalized()
        if index % 2:
            basis = Matrix((tangent, up, -side)).transposed()
        else:
            basis = Matrix((tangent, side, up)).transposed()
        faces.extend(create_torus_ring(
            bm, location=point, rotation=basis.to_euler('XYZ'),
            major_radius=0.080, minor_radius=0.022,
            major_segments=16, minor_segments=8, mat_index=MAT_INDEX_IRON,
        ))
    transform_faces(faces, _place(x, y, z_ground, ang))
    return faces


def build_dungeon_treasure_chest(bm, x, y, z_ground=0.0, ang=0.0):
    """Open Hajfin driftwood chest with forged bands, a raised lid and visible coin loot."""
    faces = []
    width, depth, wall_h = 1.05, 0.68, 0.47
    faces.extend(_box(
        bm, (width - 0.10, depth - 0.10, 0.08), (0.0, 0.0, 0.04),
        MAT_INDEX_DUNGEON_BEAM, 0.012,
    ))
    for side in (-1.0, 1.0):
        faces.extend(_box(
            bm, (0.10, depth, wall_h),
            (side * (width * 0.5 - 0.05), 0.0, 0.08 + wall_h * 0.5),
            MAT_INDEX_DRIFTWOOD, 0.012,
        ))
        faces.extend(_box(
            bm, (width, 0.09, wall_h),
            (0.0, side * (depth * 0.5 - 0.045), 0.08 + wall_h * 0.5),
            MAT_INDEX_DRIFTWOOD, 0.012,
        ))

    for index, (coin_x, coin_y) in enumerate((
        (-0.29, -0.16), (-0.12, -0.18), (0.08, -0.16), (0.27, -0.12),
        (-0.22, 0.02), (0.02, 0.04), (0.25, 0.08), (-0.06, 0.18),
    )):
        faces.extend(create_cylinder(
            bm, radius=0.085 if index % 3 else 0.11, height=0.035,
            segments=12, location=(coin_x, coin_y, 0.16 + 0.015 * (index % 2)),
            mat_index=MAT_INDEX_GOLD,
        ))

    for band_x in (-0.34, 0.34):
        faces.extend(_box(
            bm, (0.055, 0.035, wall_h + 0.04),
            (band_x, -depth * 0.5 - 0.015, 0.08 + wall_h * 0.5),
            MAT_INDEX_IRON, 0.004,
        ))

    lid_angle = -0.88
    hinge_y, hinge_z = depth * 0.5 - 0.06, 0.48
    lid_y = hinge_y - depth * 0.5 * math.cos(-lid_angle)
    lid_z = hinge_z + depth * 0.5 * math.sin(-lid_angle)
    lid_rotation = (lid_angle, 0.0, 0.0)
    faces.extend(create_beveled_box(
        bm, size=(width + 0.06, depth, 0.13),
        location=(0.0, lid_y, lid_z), rotation=lid_rotation,
        mat_index=MAT_INDEX_DRIFTWOOD, bevel_amount=0.012,
    ))
    for side in (-1.0, 1.0):
        faces.extend(create_beveled_box(
            bm, size=(0.055, depth - 0.04, 0.035),
            location=(side * 0.34, lid_y, lid_z),
            rotation=lid_rotation, mat_index=MAT_INDEX_IRON, bevel_amount=0.004,
        ))
        faces.extend(create_cylinder(
            bm, radius=0.035, height=0.12, segments=8,
            location=(side * 0.31, hinge_y, hinge_z),
            rotation=(0.0, math.pi * 0.5, 0.0), mat_index=MAT_INDEX_IRON,
        ))
    faces.extend(_box(
        bm, (0.18, 0.045, 0.20), (0.0, -depth * 0.5 - 0.015, 0.38),
        MAT_INDEX_IRON, 0.006,
    ))
    faces.extend(create_torus_ring(
        bm, location=(0.0, -depth * 0.5 - 0.05, 0.36),
        rotation=(math.pi * 0.5, 0.0, 0.0),
        major_radius=0.055, minor_radius=0.012,
        major_segments=12, minor_segments=6, mat_index=MAT_INDEX_GOLD,
    ))
    transform_faces(faces, _place(x, y, z_ground, ang))
    return faces


def build_dungeon_hajfin_banner(bm, x, y, z_ground=0.0, ang=0.0):
    """Torn-edged Hajfin shark standard with a textured emblem and timber spar."""
    faces = []
    pole_h = 2.85
    faces.extend(_beam(
        bm, (0.13, 0.13, pole_h), (0.0, 0.0, pole_h * 0.5),
        long_axis=2,
    ))
    faces.extend(_beam(
        bm, (1.45, 0.10, 0.10), (0.62, 0.0, 2.54), long_axis=0,
    ))
    banner_x0, banner_x1 = 0.03, 1.21
    banner_z0, banner_z1 = 1.02, 2.44
    front = [
        bm.verts.new((banner_x0, -0.045, banner_z0)),
        bm.verts.new((banner_x1, -0.045, banner_z0)),
        bm.verts.new((banner_x1, -0.045, banner_z1)),
        bm.verts.new((banner_x0, -0.045, banner_z1)),
    ]
    back = [
        bm.verts.new((banner_x0, 0.015, banner_z0)),
        bm.verts.new((banner_x1, 0.015, banner_z0)),
        bm.verts.new((banner_x1, 0.015, banner_z1)),
        bm.verts.new((banner_x0, 0.015, banner_z1)),
    ]
    faces.append(_create_uv_face(
        bm, front, ((0, 0), (1, 0), (1, 1), (0, 1)), MAT_INDEX_BANNER,
    ))
    faces.append(_create_uv_face(
        bm, list(reversed(back)), ((0, 1), (1, 1), (1, 0), (0, 0)),
        MAT_INDEX_BANNER,
    ))
    for tie_x in (banner_x0 + 0.08, banner_x1 - 0.08):
        faces.extend(create_torus_ring(
            bm, location=(tie_x, 0.0, 2.54),
            rotation=(0.0, math.pi * 0.5, 0.0),
            major_radius=0.075, minor_radius=0.018,
            major_segments=12, minor_segments=6,
            mat_index=MAT_INDEX_ROPE,
        ))
    for side in (-1.0, 1.0):
        faces.extend(create_cone(
            bm, radius1=0.10, radius2=0.0, height=0.28, segments=6,
            location=(side * 0.08 + (1.16 if side > 0 else 0.0), 0.0, 2.54),
            rotation=(0.0, side * math.pi * 0.5, 0.0),
            mat_index=MAT_INDEX_DRIFTWOOD,
        ))
    transform_faces(faces, _place(x, y, z_ground, ang))
    return faces


def build_dungeon_camp_awning(bm, x, y, z_ground=0.0, ang=0.0,
                              width=3.0, length=4.2, height=2.35):
    """Open-sided Hajfin market canopy with a sagging sailcloth roof and guy ropes."""
    faces = []
    half_w, half_l = width * 0.5, length * 0.5
    eave_z = height - 0.38
    ridge_z = height + 0.12
    post_y = (-half_l + 0.16, 0.0, half_l - 0.16)

    for side in (-1.0, 1.0):
        for post_y_pos in post_y:
            px = side * (half_w - 0.12)
            faces.extend(_box(
                bm, (0.38, 0.38, 0.20),
                (px, post_y_pos, 0.10), MAT_INDEX_DUNGEON_FLOOR, 0.035,
            ))
            faces.extend(_beam(
                bm, (0.14, 0.14, eave_z - 0.16),
                (px, post_y_pos, (eave_z - 0.16) * 0.5 + 0.16),
                long_axis=2,
            ))
            faces.extend(_beam(
                bm, (0.18, 0.18, 0.12),
                (px, post_y_pos, eave_z - 0.02), long_axis=2,
            ))
            for wrap in (-0.045, 0.0, 0.045):
                faces.extend(create_torus_ring(
                    bm,
                    location=(px, post_y_pos, eave_z - 0.14 + wrap),
                    major_radius=0.115, minor_radius=0.022,
                    major_segments=12, minor_segments=6,
                    mat_index=MAT_INDEX_ROPE,
                ))

    faces.extend(_beam_between(
        bm, (0.0, -half_l, ridge_z), (0.0, half_l, ridge_z), 0.14,
    ))
    for side in (-1.0, 1.0):
        faces.extend(_beam_between(
            bm, (side * (half_w - 0.12), -half_l, eave_z),
            (side * (half_w - 0.12), half_l, eave_z), 0.12,
        ))

    y_samples = (-half_l, -half_l * 0.34, half_l * 0.34, half_l)
    sag_samples = (0.0, -0.10, -0.10, 0.0)
    for side in (-1.0, 1.0):
        for strip in range(len(y_samples) - 1):
            y0, y1 = y_samples[strip], y_samples[strip + 1]
            sag0, sag1 = sag_samples[strip], sag_samples[strip + 1]
            edge_x = side * (half_w + 0.16)
            ridge = [
                bm.verts.new((0.0, y0, ridge_z + sag0)),
                bm.verts.new((0.0, y1, ridge_z + sag1)),
            ]
            edge = [
                bm.verts.new((edge_x, y0, eave_z + sag0 - 0.08)),
                bm.verts.new((edge_x, y1, eave_z + sag1 - 0.08)),
            ]
            if side < 0:
                vertices = (edge[0], ridge[0], ridge[1], edge[1])
            else:
                vertices = (ridge[0], edge[0], edge[1], ridge[1])
            uv0 = strip / (len(y_samples) - 1)
            uv1 = (strip + 1) / (len(y_samples) - 1)
            faces.append(_create_uv_face(
                bm, vertices, ((0, uv0), (1, uv0), (1, uv1), (0, uv1)),
                MAT_INDEX_HAJFIN_TARP,
            ))

    valance_samples = [
        half_l * step / 3.0
        for step in range(-3, 4)
    ]
    for side in (-1.0, 1.0):
        x = side * (half_w + 0.17)
        for y0, y1 in zip(valance_samples, valance_samples[1:]):
            z0 = eave_z - (0.10 if abs(y0) < half_l else 0.0)
            z1 = eave_z - (0.10 if abs(y1) < half_l else 0.0)
            faces.extend(_scalloped_fabric_panel(
                bm, (x, y0, z0 - 0.08), (x, y1, z1 - 0.08),
                drop=0.22, scallop_depth=0.08,
                mat_index=MAT_INDEX_HAJFIN_TARP, reverse=side > 0.0,
            ))

    end_x_samples = (-half_w - 0.16, -half_w * 0.5, 0.0,
                     half_w * 0.5, half_w + 0.16)

    def canopy_edge_height(x):
        edge_fraction = min(1.0, abs(x) / (half_w + 0.16))
        return eave_z + (ridge_z - eave_z) * (1.0 - edge_fraction)

    for end_y in (-half_l - 0.01, half_l + 0.01):
        for x0, x1 in zip(end_x_samples, end_x_samples[1:]):
            z0 = canopy_edge_height(x0)
            z1 = canopy_edge_height(x1)
            faces.extend(_scalloped_fabric_panel(
                bm, (x0, end_y, z0), (x1, end_y, z1),
                drop=0.24, scallop_depth=0.14,
                mat_index=MAT_INDEX_HAJFIN_TARP, reverse=end_y < 0.0,
            ))

    for side in (-1.0, 1.0):
        for post_y_pos in (post_y[0], post_y[-1]):
            stake_x = side * (half_w + 0.72)
            stake_y = post_y_pos + (0.28 if post_y_pos > 0 else -0.28)
            faces.extend(create_cone(
                bm, radius1=0.10, radius2=0.025, height=0.36, segments=6,
                location=(stake_x, stake_y, 0.18),
                mat_index=MAT_INDEX_DRIFTWOOD,
            ))
            faces.extend(_beam_between(
                bm,
                (side * (half_w - 0.12), post_y_pos, eave_z - 0.10),
                (stake_x, stake_y, 0.32), 0.035, MAT_INDEX_ROPE,
            ))

    transform_faces(faces, _place(x, y, z_ground, ang))
    return faces


def build_dungeon_reef_cluster(bm, x, y, z_ground=0.0, ang=0.0, scale=1.0):
    """Reef rubble dressed with coral branches, barnacles and an open pearl shell."""
    scale = max(0.25, float(scale))
    faces = []
    rock_specs = (
        ((-0.42, 0.08, 0.25), (1.15, 0.72, 0.48), -0.10),
        ((0.35, 0.12, 0.28), (0.86, 0.70, 0.54), 0.12),
        ((-0.05, 0.16, 0.48), (0.64, 0.62, 0.52), -0.18),
    )
    for location, size, rotation in rock_specs:
        faces.extend(create_beveled_box(
            bm, size=tuple(value * scale for value in size),
            location=tuple(value * scale for value in location),
            rotation=(0.0, 0.0, rotation),
            mat_index=MAT_INDEX_ROUGH_STONE, bevel_amount=0.10 * scale,
        ))

    def branch(start, end, radius, material):
        axis = Vector(end) - Vector(start)
        if axis.length < 1e-5:
            return []
        branch_faces = create_cone(
            bm,             radius1=radius * scale, radius2=radius * 0.78 * scale,
            height=axis.length * scale, segments=12,
            location=(Vector(start) + Vector(end)) * 0.5 * scale,
            rotation=axis.to_track_quat('Z', 'Y').to_euler(),
            mat_index=material,
        )
        tip = Vector(end) * scale
        face_count = len(bm.faces)
        sphere = bmesh.ops.create_icosphere(
            bm, subdivisions=2, radius=radius * 0.78 * scale,
        )
        for vertex in sphere["verts"]:
            vertex.co += tip
        uv_layer = bm.loops.layers.uv.verify()
        sphere_faces = list(bm.faces)[face_count:]
        for face in sphere_faces:
            face.material_index = material
            face.tag = True
            for loop in face.loops:
                normal = (loop.vert.co - tip).normalized()
                loop[uv_layer].uv = Vector((
                    0.5 + math.atan2(normal.y, normal.x) / (2.0 * math.pi),
                    0.5 + math.asin(max(-1.0, min(1.0, normal.z))) / math.pi,
                ))
        branch_faces.extend(sphere_faces)
        return branch_faces

    orange_base = (-0.48, -0.02, 0.48)
    orange_mid = (-0.54, -0.03, 0.95)
    orange_tip = (-0.60, -0.02, 1.42)
    faces.extend(branch(orange_base, orange_mid, 0.13, MAT_INDEX_PUMPKIN))
    faces.extend(branch(orange_mid, orange_tip, 0.10, MAT_INDEX_PUMPKIN))
    for start, end in (
        (orange_mid, (-0.88, -0.03, 1.18)),
        (orange_mid, (-0.24, -0.02, 1.23)),
        ((-0.60, -0.02, 1.08), (-0.86, -0.02, 1.34)),
    ):
        faces.extend(branch(start, end, 0.085, MAT_INDEX_PUMPKIN))

    red_base = (0.45, -0.04, 0.48)
    red_mid = (0.47, -0.06, 0.92)
    faces.extend(branch(red_base, red_mid, 0.12, MAT_INDEX_FABRIC_RED))
    for end in (
        (0.16, -0.06, 1.22), (0.30, -0.06, 1.42),
        (0.66, -0.06, 1.20), (0.78, -0.06, 1.42),
    ):
        faces.extend(branch(red_mid, end, 0.08, MAT_INDEX_FABRIC_RED))

    barnacles = (
        (-0.82, -0.28, 0.46), (-0.56, -0.33, 0.58),
        (-0.23, -0.29, 0.48), (0.04, -0.31, 0.66),
        (0.32, -0.30, 0.56), (0.62, -0.26, 0.45),
        (0.82, -0.24, 0.48),
    )
    for barnacle_x, barnacle_y, barnacle_z in barnacles:
        center = (barnacle_x * scale, barnacle_y * scale, barnacle_z * scale)
        faces.extend(create_torus_ring(
            bm, location=(center[0], center[1] - 0.025 * scale, center[2]),
            major_radius=0.072 * scale, minor_radius=0.022 * scale,
            major_segments=12, minor_segments=6,
            rotation=(math.pi * 0.5, 0.0, 0.0),
            mat_index=MAT_INDEX_BONE,
        ))
        faces.extend(create_cylinder(
            bm, radius=0.042 * scale, height=0.035 * scale, segments=10,
            location=(center[0], center[1] - 0.025 * scale, center[2]),
            rotation=(math.pi * 0.5, 0.0, 0.0),
            mat_index=MAT_INDEX_SILVER,
        ))

    shell_x, shell_y = 0.88 * scale, -0.26 * scale
    for half in (-1.0, 1.0):
        shell_vertices = []
        for index in range(7):
            t = index / 6.0
            px = shell_x + (t - 0.5) * 0.52 * scale
            py = shell_y + half * (0.12 + 0.12 * math.sin(t * math.pi)) * scale
            pz = 0.12 * scale + (1.0 - t) * 0.10 * scale
            shell_vertices.append(bm.verts.new((px, py, pz)))
        hinge = bm.verts.new((shell_x, shell_y - half * 0.08 * scale, 0.10 * scale))
        for index in range(6):
            face_vertices = (
                hinge, shell_vertices[index], shell_vertices[index + 1],
            )
            face = bm.faces.new(face_vertices)
            face.material_index = MAT_INDEX_BONE
            face.tag = True
            uv_layer = bm.loops.layers.uv.verify()
            for loop in face.loops:
                loop[uv_layer].uv = Vector((loop.vert.co.x, loop.vert.co.y))
            faces.append(face)
    faces.extend(create_cylinder(
        bm, radius=0.10 * scale, height=0.12 * scale, segments=12,
        location=(shell_x, shell_y, 0.26 * scale),
        mat_index=MAT_INDEX_SILVER,
    ))

    transform_faces(faces, _place(x, y, z_ground, ang))
    return faces


def build_dungeon_wall_lantern(bm, x, y, z_ground=0.0, ang=0.0, scale=1.0):
    """Standalone wall-mounted Hajfin iron lantern, anchored at the floor for previews."""
    from .lighting import build_hanging_lantern
    return build_hanging_lantern(
        bm, x, y, z_top=z_ground + 2.20, arm_ang=ang,
        arm_len=0.48, scale=scale,
    )


def build_dungeon_chain_lantern(bm, x, y, z_ground=0.0, ang=0.0, scale=1.0):
    """Ceiling-chain lantern shown as a complete freestanding prop assembly."""
    from .lighting import build_chain_lantern
    return build_chain_lantern(
        bm, x, y, z_ceiling=z_ground + 3.15,
        chain_len=1.30, scale=scale, ang=ang,
    )


def build_dungeon_chandelier(bm, x, y, z_ground=0.0, ang=0.0, radius=0.70):
    """Grand multi-candle iron chandelier with a long chain for cavern halls."""
    from .interior_furniture import build_chandelier
    return build_chandelier(
        bm, x, y, z_top=z_ground + 3.60, ang=ang,
        radius=radius, chain_drop=1.65,
    )


def build_dungeon_candle_cluster(bm, x, y, z_ground=0.0, ang=0.0):
    """Cluster three reused Hajfin-style iron candlesticks for shelves and tables."""
    from .interior_furniture import build_candlestick

    faces = []
    cos_a, sin_a = math.cos(ang), math.sin(ang)
    for dx, dy in ((-0.24, -0.06), (0.23, -0.02), (0.02, 0.20)):
        faces.extend(build_candlestick(
            bm,
            x + dx * cos_a - dy * sin_a,
            y + dx * sin_a + dy * cos_a,
            z_ground,
            ang,
        ))
    return faces

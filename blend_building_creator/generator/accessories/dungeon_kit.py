"""Modular cave-dungeon pieces using the add-on's shared stone and timber materials."""

import math

from mathutils import Vector

from ..materials import (
    MAT_INDEX_BONE,
    MAT_INDEX_CANVAS,
    MAT_INDEX_DUNGEON_BEAM,
    MAT_INDEX_DUNGEON_FLOOR,
    MAT_INDEX_DUNGEON_WALL,
    MAT_INDEX_DRIFTWOOD,
    MAT_INDEX_GOLD,
    MAT_INDEX_IRON,
    MAT_INDEX_LANTERN,
)
from ..mesh_utils import (
    create_beveled_box,
    create_cone,
    create_cylinder,
    create_torus_ring,
    transform_faces,
)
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


def build_dungeon_brazier(bm, x, y, z_ground=0.0, ang=0.0, scale=1.0):
    """Hajfin-style iron tripod brazier with a flared bowl and glowing coals."""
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

    faces.extend(create_cone(
        bm, radius1=0.34 * scale, radius2=0.50 * scale,
        height=0.30 * scale, segments=12,
        location=(0.0, 0.0, bowl_z), mat_index=MAT_INDEX_IRON,
    ))
    faces.extend(create_torus_ring(
        bm, location=(0.0, 0.0, bowl_z + 0.13 * scale),
        major_radius=0.48 * scale, minor_radius=0.035 * scale,
        major_segments=16, minor_segments=6, mat_index=MAT_INDEX_IRON,
    ))
    faces.extend(create_cylinder(
        bm, radius=0.39 * scale, height=0.055 * scale,
        segments=12, location=(0.0, 0.0, bowl_z + 0.15 * scale),
        mat_index=MAT_INDEX_LANTERN,
    ))
    for index in range(7):
        angle = index * math.tau / 7.0
        radius = (0.08 + 0.16 * (index % 2)) * scale
        faces.extend(create_cone(
            bm, radius1=0.075 * scale, radius2=0.006 * scale,
            height=(0.20 + 0.05 * (index % 3)) * scale,
            segments=6,
            location=(
                radius * math.cos(angle),
                radius * math.sin(angle),
                bowl_z + 0.29 * scale,
            ),
            mat_index=MAT_INDEX_LANTERN,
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
    """Heavy modular iron floor grate sized to cover a dungeon pit or drain."""
    faces = []
    bar = 0.10
    faces.extend(_box(
        bm, (size, size, 0.10), (0.0, 0.0, 0.05),
        MAT_INDEX_DUNGEON_BEAM, 0.012,
    ))
    for side in (-1.0, 1.0):
        offset = side * (size * 0.5 - bar * 0.5)
        faces.extend(_box(
            bm, (size, bar, 0.12), (0.0, offset, 0.10), MAT_INDEX_IRON, 0.008,
        ))
        faces.extend(_box(
            bm, (bar, size, 0.12), (offset, 0.0, 0.10), MAT_INDEX_IRON, 0.008,
        ))
    bar_count = max(4, int(size / 0.24))
    for index in range(1, bar_count):
        offset = -size * 0.5 + size * index / bar_count
        faces.extend(_box(
            bm, (size - bar * 2, 0.035, 0.07),
            (0.0, offset, 0.105), MAT_INDEX_IRON, 0.004,
        ))
        faces.extend(_box(
            bm, (0.035, size - bar * 2, 0.07),
            (offset, 0.0, 0.105), MAT_INDEX_IRON, 0.004,
        ))
    transform_faces(faces, _place(x, y, z_ground, ang))
    return faces


def build_dungeon_spike_trap(bm, x, y, z_ground=0.0, ang=0.0, size=1.55):
    """Raised removable trap panel with a dense, evenly spaced iron spike field."""
    faces = []
    faces.extend(_box(
        bm, (size, size, 0.12), (0.0, 0.0, 0.06),
        MAT_INDEX_DUNGEON_BEAM, 0.014,
    ))
    for side in (-1.0, 1.0):
        offset = side * (size * 0.5 - 0.055)
        faces.extend(_box(
            bm, (size, 0.07, 0.09), (0.0, offset, 0.13),
            MAT_INDEX_IRON, 0.005,
        ))
        faces.extend(_box(
            bm, (0.07, size, 0.09), (offset, 0.0, 0.13),
            MAT_INDEX_IRON, 0.005,
        ))
    spike_count = 5
    for ix in range(spike_count):
        for iy in range(spike_count):
            sx = -size * 0.34 + size * 0.68 * ix / (spike_count - 1)
            sy = -size * 0.34 + size * 0.68 * iy / (spike_count - 1)
            faces.extend(create_cone(
                bm, radius1=0.065, radius2=0.0, height=0.32, segments=6,
                location=(sx, sy, 0.32), mat_index=MAT_INDEX_IRON,
            ))
    transform_faces(faces, _place(x, y, z_ground, ang))
    return faces


def build_dungeon_chain_coil(bm, x, y, z_ground=0.0, ang=0.0, links=22):
    """Loose heavy chain laid in a readable, gently snaking coil."""
    faces = []
    link_count = max(8, int(links))
    points = []
    for index in range(link_count):
        t = index / (link_count - 1)
        points.append((-0.82 + 1.64 * t, 0.19 * math.sin(t * math.tau * 1.4), 0.075))
    for index, point in enumerate(points):
        previous = points[max(0, index - 1)]
        following = points[min(link_count - 1, index + 1)]
        tangent = math.atan2(following[1] - previous[1], following[0] - previous[0])
        plane = tangent + (math.pi * 0.5 if index % 2 else 0.0)
        faces.extend(create_torus_ring(
            bm, location=point, rotation=(math.pi * 0.5, 0.0, plane),
            major_radius=0.062, minor_radius=0.014,
            major_segments=12, minor_segments=6, mat_index=MAT_INDEX_IRON,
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
    """Canvas cave standard with a carved driftwood pole and a bone-fin crest."""
    faces = []
    pole_h = 2.85
    faces.extend(_beam(
        bm, (0.13, 0.13, pole_h), (0.0, 0.0, pole_h * 0.5),
        long_axis=2,
    ))
    faces.extend(_beam(
        bm, (1.45, 0.10, 0.10), (0.62, 0.0, 2.54), long_axis=0,
    ))
    faces.extend(_box(
        bm, (1.18, 0.035, 1.42), (0.60, -0.015, 1.73),
        MAT_INDEX_CANVAS, 0.006,
    ))
    faces.extend(create_beveled_box(
        bm, size=(0.065, 0.035, 0.48),
        location=(0.60, -0.045, 1.75),
        mat_index=MAT_INDEX_BONE, bevel_amount=0.006,
    ))
    for side in (-1.0, 1.0):
        faces.extend(create_beveled_box(
            bm, size=(0.065, 0.035, 0.48),
            location=(0.60 + side * 0.16, -0.045, 1.71),
            rotation=(0.0, side * 0.55, 0.0),
            mat_index=MAT_INDEX_BONE, bevel_amount=0.006,
        ))
        for tooth in range(3):
            tooth_x = 0.60 + side * (0.12 + tooth * 0.09)
            faces.extend(create_cone(
                bm, radius1=0.028, radius2=0.0, height=0.11, segments=5,
                location=(tooth_x, -0.05, 1.51),
                rotation=(math.pi, 0.0, 0.0), mat_index=MAT_INDEX_BONE,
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

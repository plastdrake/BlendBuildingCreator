"""
Dedicated props for the Hajfin Shark-Pirate faction.

Features stylized, fantasy-overexaggerated nautical and tribal pirate props:
- Whale rib archways & rafters
- Menacing shark jaw totems
- Scrimshaw bone trading counter
- Heavy whaling harpoon weapon rack
- Chieftain's driftwood throne
- Grog casks & rum barrels cluster
- Fish drying & net hanging rack
- Stylized dorsal fin rooftop crest
"""

import math
from mathutils import Matrix, Vector

from ..mesh_utils import (
    create_spiral_rope_coil,
    create_box, create_beveled_box, create_cylinder, create_cone,
    create_torus_ring, create_oriented_beam, transform_faces
)
from ..materials import (
    MAT_INDEX_TIMBER, MAT_INDEX_WOOD, MAT_INDEX_IRON,
    MAT_INDEX_ROPE, MAT_INDEX_FISH,
    MAT_INDEX_BONE, MAT_INDEX_DRIFTWOOD, MAT_INDEX_ROUGH_STONE,
    MAT_INDEX_SILVER, MAT_INDEX_FLOOR, MAT_INDEX_LEATHER, MAT_INDEX_FABRIC_WHITE,
    MAT_INDEX_FABRIC_STITCHED, MAT_INDEX_FABRIC_RED, MAT_INDEX_HAY,
    MAT_INDEX_LANTERN
)


def _place(x, y, z_ground=0.0, ang=0.0):
    return Matrix.Translation((x, y, z_ground)) @ Matrix.Rotation(ang, 4, 'Z')


def _stamp_meshdata(bm, key, x=0.0, y=0.0, z=0.0, scale=1.0, yaw=0.0, pitch=0.0, roll=0.0,
                    anchor='BASE', default_mat=MAT_INDEX_BONE):
    """Stamps an artist-crafted baked prop mesh into the bmesh preserving all material slots and UVs."""
    from .artisan_meshdata import PROP_MESHES
    it = PROP_MESHES.get(key)
    if not it:
        return []

    verts = it['verts']
    polys = it['polys']
    poly_mats = it.get('poly_mats')
    xs = [v[0] for v in verts]
    ys = [v[1] for v in verts]
    zs = [v[2] for v in verts]
    cx = (min(xs) + max(xs)) * 0.5
    cy = (min(ys) + max(ys)) * 0.5
    cz = min(zs) if anchor == 'BASE' else (min(zs) + max(zs)) * 0.5

    rot = Matrix.Rotation(yaw, 4, 'Z') @ Matrix.Rotation(pitch, 4, 'Y') @ Matrix.Rotation(roll, 4, 'X')
    s_mat = Matrix.Diagonal((scale, scale, scale, 1.0))
    base = Matrix.Translation((-cx, -cy, -cz))
    M_rot = rot @ s_mat @ base

    if anchor == 'BASE':
        min_post_z = min((M_rot @ Vector(v))[2] for v in verts)
        trans = Matrix.Translation((x, y, z - min_post_z + 0.005))
    else:
        trans = Matrix.Translation((x, y, z))
    M = trans @ M_rot

    uv_layer = bm.loops.layers.uv.verify()
    prop_layer = bm.faces.layers.int.get('bbc_is_prop')
    if prop_layer is None:
        prop_layer = bm.faces.layers.int.new('bbc_is_prop')
    imported_layer = bm.faces.layers.int.get('bbc_imported_asset')
    if imported_layer is None:
        imported_layer = bm.faces.layers.int.new('bbc_imported_asset')
    used = set(vi for poly in polys for vi, _ in poly)
    remap = {i: bm.verts.new(M @ Vector(verts[i])) for i in used}

    new_faces = []
    seen = set()
    for pi, poly in enumerate(polys):
        idx = [vi for vi, _ in poly]
        key_f = tuple(sorted(idx))
        if key_f in seen:
            continue
        seen.add(key_f)
        f = bm.faces.new([remap[i] for i in idx])
        _slot = poly_mats[pi] if poly_mats and pi < len(poly_mats) and poly_mats[pi] >= 0 else default_mat
        f.material_index = _slot
        f.smooth = True
        f.tag = True  # Protect atlas UVs
        f[prop_layer] = 1
        f[imported_layer] = 1
        uv_map = {vi: uv for vi, uv in poly}
        for loop in f.loops:
            for i in idx:
                if remap[i] == loop.vert:
                    loop[uv_layer].uv = uv_map[i]
                    break
        new_faces.append(f)
    return new_faces


# ---------------------------------------------------------------------------
# 1. Whale Rib Archway
# ---------------------------------------------------------------------------

def build_whale_rib_arch(bm, x, y, z_ground=0.0, ang=0.0, width=2.4, height=3.2):
    """
    Curved whale rib archway with tapering ivory ribs and reef-stone plinths.
    """
    faces = []
    half_w = width * 0.5
    
    # 1. Rough reef stone anchor bases at bottom
    for sgn in (-1.0, 1.0):
        faces += create_beveled_box(
            bm, size=(0.48, 0.48, 0.32),
            location=(sgn * half_w, 0.0, 0.16),
            mat_index=MAT_INDEX_ROUGH_STONE, bevel_amount=0.04
        )
    
    # 2. Continuous swept ribs follow a broad ellipse rather than meeting at a point.
    arc_segments = 48
    section_segments = 12
    base_z = 0.32
    center_top = height - 0.18
    vertical_radius = center_top - base_z
    uv_layer = bm.loops.layers.uv.verify()
    rings = []
    for arc_index in range(arc_segments + 1):
        angle = math.pi * arc_index / arc_segments
        center = Vector((
            half_w * math.cos(angle),
            0.0,
            base_z + vertical_radius * math.sin(angle),
        ))
        normal = Vector((
            vertical_radius * math.cos(angle),
            0.0,
            half_w * math.sin(angle),
        )).normalized()
        rib_radius = 0.18 * (0.88 + 0.12 * math.sin(angle))
        ring = []
        for side_index in range(section_segments):
            section_angle = math.tau * side_index / section_segments
            point = (
                center
                + normal * (rib_radius * math.cos(section_angle))
                + Vector((0.0, rib_radius * 0.82 * math.sin(section_angle), 0.0))
            )
            ring.append(bm.verts.new(point))
        rings.append(ring)

    for arc_index in range(arc_segments):
        arc_start = math.pi * arc_index / arc_segments
        arc_end = math.pi * (arc_index + 1) / arc_segments
        u_start = arc_start * (half_w + vertical_radius) * 0.5
        u_end = arc_end * (half_w + vertical_radius) * 0.5
        for side_index in range(section_segments):
            next_side = (side_index + 1) % section_segments
            v_start = math.tau * side_index / section_segments * 0.18
            v_end = math.tau * (side_index + 1) / section_segments * 0.18
            face = bm.faces.new([
                rings[arc_index][side_index],
                rings[arc_index][next_side],
                rings[arc_index + 1][next_side],
                rings[arc_index + 1][side_index],
            ])
            face.material_index = MAT_INDEX_BONE
            face.smooth = True
            face.tag = True
            for loop, uv in zip(
                face.loops,
                ((u_start, v_start), (u_start, v_end),
                 (u_end, v_end), (u_end, v_start)),
            ):
                loop[uv_layer].uv = Vector(uv)
            faces.append(face)

    for endpoint, reverse in ((rings[0], True), (rings[-1], False)):
        cap = bm.faces.new(list(reversed(endpoint)) if reverse else list(endpoint))
        cap.material_index = MAT_INDEX_BONE
        cap.tag = True
        for loop, vertex in zip(cap.loops, cap.verts):
            loop[uv_layer].uv = Vector((vertex.co.x * 0.5, vertex.co.y * 0.5))
        faces.append(cap)
            
    transform_faces(faces, _place(x, y, z_ground, ang))
    return faces


# ---------------------------------------------------------------------------
# 2. Shark Jaw Totem
# ---------------------------------------------------------------------------

def build_shark_jaw_totem(bm, x, y, z_ground=0.0, ang=0.0, height=2.6):
    """
    Driftwood post crowned with an open, tooth-lined shark maw trophy.
    """
    faces = []
    
    # 1. Base stone anchor cairn
    faces += create_beveled_box(
        bm, size=(0.55, 0.55, 0.35),
        location=(0.0, 0.0, 0.175),
        mat_index=MAT_INDEX_ROUGH_STONE, bevel_amount=0.05
    )
    
    jaw_cz = height - 0.30

    # 2. Crooked driftwood pole, kept below the open mouth
    pole_h1 = 1.2
    faces += create_cylinder(
        bm, radius=0.13, height=pole_h1, segments=10,
        location=(0.0, 0.0, pole_h1 * 0.5 + 0.25),
        rotation=(0.04, -0.06, 0.0),
        mat_index=MAT_INDEX_DRIFTWOOD
    )
    pole_h2 = max(0.25, jaw_cz - 0.55 - pole_h1)
    faces += create_cylinder(
        bm, radius=0.11, height=pole_h2, segments=10,
        location=(-0.04, 0.03, 1.2 + pole_h2 * 0.5),
        rotation=(-0.05, 0.08, 0.0),
        mat_index=MAT_INDEX_DRIFTWOOD
    )
    
    # 3. Rope wrap collars around pole
    for rz in (0.6, 1.3, 1.85):
        faces += create_torus_ring(
            bm, location=(-0.02, 0.01, rz),
            major_radius=0.14, minor_radius=0.03,
            mat_index=MAT_INDEX_ROPE
        )
    
    jaw_width = 1.12
    jaw_y = -0.28
    arc_segments = 24
    section_segments = 10
    uv_layer = bm.loops.layers.uv.verify()
    support_top = jaw_cz - 0.27
    support_bottom = min(1.65, support_top - 0.18)
    support_height = support_top - support_bottom
    faces += create_cylinder(
        bm, radius=0.075, height=support_height, segments=8,
        location=(0.0, 0.03, (support_top + support_bottom) * 0.5),
        mat_index=MAT_INDEX_DRIFTWOOD,
    )

    def _build_jaw_arc(height_at_angle, radius):
        centers = []
        for index in range(arc_segments + 1):
            theta = math.pi * index / arc_segments
            centers.append(Vector((
                jaw_width * 0.5 * math.cos(theta),
                jaw_y,
                height_at_angle(theta),
            )))

        rings = []
        for index, center in enumerate(centers):
            if index == 0:
                tangent = (centers[1] - center).normalized()
            elif index == arc_segments:
                tangent = (center - centers[index - 1]).normalized()
            else:
                tangent = (centers[index + 1] - centers[index - 1]).normalized()
            side = tangent.cross(Vector((0.0, -1.0, 0.0))).normalized()
            ring = []
            for section in range(section_segments):
                angle = math.tau * section / section_segments
                ring.append(bm.verts.new(
                    center
                    + Vector((0.0, -1.0, 0.0)) * (radius * math.cos(angle))
                    + side * (radius * math.sin(angle))
                ))
            rings.append(ring)

        arc_faces = []
        for index in range(arc_segments):
            u0 = jaw_width * index / arc_segments
            u1 = jaw_width * (index + 1) / arc_segments
            for section in range(section_segments):
                next_section = (section + 1) % section_segments
                v0 = math.tau * section / section_segments * radius
                v1 = math.tau * (section + 1) / section_segments * radius
                face = bm.faces.new((
                    rings[index][section],
                    rings[index][next_section],
                    rings[index + 1][next_section],
                    rings[index + 1][section],
                ))
                face.material_index = MAT_INDEX_BONE
                face.smooth = True
                face.tag = True
                for loop, uv in zip(
                    face.loops,
                    ((u0, v0), (u0, v1), (u1, v1), (u1, v0)),
                ):
                    loop[uv_layer].uv = Vector(uv)
                arc_faces.append(face)

        for ring in (rings[0], rings[-1]):
            cap = bm.faces.new(ring)
            cap.material_index = MAT_INDEX_BONE
            cap.tag = True
            for loop in cap.loops:
                loop[uv_layer].uv = Vector((loop.vert.co.x, loop.vert.co.z))
            arc_faces.append(cap)
        return arc_faces

    upper_z = lambda theta: jaw_cz + 0.06 + 0.34 * math.sin(theta)
    lower_z = lambda theta: jaw_cz - 0.06 - 0.22 * math.sin(theta)
    faces.extend(_build_jaw_arc(upper_z, 0.055))
    faces.extend(_build_jaw_arc(lower_z, 0.050))

    for index in range(7):
        theta = math.pi * (index + 1) / 8.0
        x_pos = jaw_width * 0.5 * math.cos(theta)
        faces.extend(create_cone(
            bm, radius1=0.05, radius2=0.002, height=0.17, segments=6,
            location=(x_pos, jaw_y, upper_z(theta) - 0.06),
            rotation=(math.pi, 0.0, 0.0),
            mat_index=MAT_INDEX_BONE,
        ))
        faces.extend(create_cone(
            bm, radius1=0.045, radius2=0.002, height=0.16, segments=6,
            location=(x_pos, jaw_y, lower_z(theta) + 0.055),
            mat_index=MAT_INDEX_BONE,
        ))

    transform_faces(faces, _place(x, y, z_ground, ang))
    return faces


# ---------------------------------------------------------------------------
# 3. Scrimshaw Bone Trading Counter
# ---------------------------------------------------------------------------

def build_scrimshaw_bone_counter(bm, x, y, z_ground=0.0, ang=0.0, width=2.2, depth=0.8, height=0.92):
    """
    Pirate bone trader's workbench / shop counter:
    Heavy driftwood frame with stacked whale vertebrae pillars,
    a thick ivory bone slab tabletop, bone trinket boxes, and an embedded cleaver.
    """
    faces = []
    
    # 1. Four heavy driftwood corner legs
    leg_sz = 0.14
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            lx = sx * (width * 0.5 - leg_sz * 0.5)
            ly = sy * (depth * 0.5 - leg_sz * 0.5)
            faces += create_beveled_box(
                bm, size=(leg_sz, leg_sz, height - 0.08),
                location=(lx, ly, (height - 0.08) * 0.5),
                mat_index=MAT_INDEX_DRIFTWOOD, bevel_amount=0.015
            )
            
    # 2. Central support pillars made of stacked bone vertebrae
    for sx in (-0.45, 0.45):
        cx = sx * (width * 0.5)
        for vz in (0.22, 0.44, 0.66):
            faces += create_cylinder(
                bm, radius=0.11, height=0.16, segments=10,
                location=(cx, 0.0, vz),
                mat_index=MAT_INDEX_BONE
            )

    # 3. Bottom driftwood foot rails
    faces += create_beveled_box(
        bm, size=(width - leg_sz, 0.08, 0.08),
        location=(0.0, -depth * 0.5 + leg_sz * 0.5, 0.12),
        mat_index=MAT_INDEX_DRIFTWOOD, bevel_amount=0.01
    )
    faces += create_beveled_box(
        bm, size=(width - leg_sz, 0.08, 0.08),
        location=(0.0, depth * 0.5 - leg_sz * 0.5, 0.12),
        mat_index=MAT_INDEX_DRIFTWOOD, bevel_amount=0.01
    )

    # 4. Heavy bone slab countertop (two thick ivory boards with seam)
    top_t = 0.08
    top_z = height - top_t * 0.5
    for sy in (-1.0, 1.0):
        by = sy * (depth * 0.25)
        faces += create_beveled_box(
            bm, size=(width + 0.12, depth * 0.48, top_t),
            location=(0.0, by, top_z),
            mat_index=MAT_INDEX_BONE, bevel_amount=0.018
        )

    # 5. Goods on the counter:
    # A. Stack of carved scrimshaw whale teeth
    faces += create_cone(
        bm, radius1=0.05, radius2=0.005, height=0.18, segments=8,
        location=(-0.55, 0.10, height + 0.09),
        rotation=(0.1, 0.0, 0.4),
        mat_index=MAT_INDEX_BONE
    )
    faces += create_cone(
        bm, radius1=0.045, radius2=0.005, height=0.16, segments=8,
        location=(-0.45, 0.12, height + 0.08),
        rotation=(-0.1, 0.1, -0.3),
        mat_index=MAT_INDEX_BONE
    )
    # B. Iron coin dish / barter bowl
    faces += create_cylinder(
        bm, radius=0.12, height=0.04, segments=12,
        location=(0.20, 0.08, height + 0.02),
        mat_index=MAT_INDEX_IRON
    )
    # C. Heavy cleaver stuck into the driftwood rail
    faces += create_beveled_box(
        bm, size=(0.16, 0.02, 0.12),
        location=(0.65, 0.05, height + 0.06),
        rotation=(0.0, 0.15, 0.0),
        mat_index=MAT_INDEX_IRON, bevel_amount=0.003
    )
    faces += create_cylinder(
        bm, radius=0.022, height=0.14, segments=8,
        location=(0.65, 0.05, height + 0.18),
        rotation=(0.0, 0.15, 0.0),
        mat_index=MAT_INDEX_DRIFTWOOD
    )
    # D. Prized sea-monster beast skull displayed on the bone counter
    faces += _stamp_meshdata(bm, 'hajfin_skull', x=-0.12, y=0.04, z=height, scale=0.88, yaw=0.35, anchor='BASE')

    transform_faces(faces, _place(x, y, z_ground, ang))
    return faces


# ---------------------------------------------------------------------------
# 4. Whaling Harpoon Rack
# ---------------------------------------------------------------------------

def build_harpoon_rack(bm, x, y, z_ground=0.0, ang=0.0, width=1.6, height=1.75):
    """
    A-frame driftwood rack holding 3 heavy barbed pirate whaling harpoons
    with wicked iron heads and coiled rope lanyards.
    """
    faces = []
    
    # 1. Two A-frame driftwood sides
    for sgn in (-1.0, 1.0):
        sx = sgn * (width * 0.5 - 0.08)
        # Front strut
        faces += create_beveled_box(
            bm, size=(0.10, 0.09, height),
            location=(sx, -0.22, height * 0.5),
            rotation=(0.25, 0.0, 0.0),
            mat_index=MAT_INDEX_DRIFTWOOD, bevel_amount=0.012
        )
        # Back strut
        faces += create_beveled_box(
            bm, size=(0.10, 0.09, height),
            location=(sx, 0.22, height * 0.5),
            rotation=(-0.25, 0.0, 0.0),
            mat_index=MAT_INDEX_DRIFTWOOD, bevel_amount=0.012
        )
        # Cross brace
        faces += create_beveled_box(
            bm, size=(0.08, 0.48, 0.07),
            location=(sx, 0.0, 0.45),
            mat_index=MAT_INDEX_DRIFTWOOD, bevel_amount=0.01
        )
        
    # 2. Horizontal support stretcher rails with pegs
    for hz in (0.75, 1.15, 1.50):
        faces += create_beveled_box(
            bm, size=(width, 0.08, 0.07),
            location=(0.0, -0.06, hz),
            mat_index=MAT_INDEX_DRIFTWOOD, bevel_amount=0.01
        )
        # Peg rests
        for sx in (-0.45, 0.45):
            faces += create_cylinder(
                bm, radius=0.02, height=0.16, segments=8,
                location=(sx, -0.12, hz + 0.02),
                rotation=(math.pi * 0.5, 0.0, 0.0),
                mat_index=MAT_INDEX_DRIFTWOOD
            )

    # 3. Three Barbed Whaling Harpoons on the rack
    for idx, hz in enumerate((0.79, 1.19, 1.54)):
        tilt = (0.05 if idx % 2 else -0.04)
        harp_len = width * 1.25
        # Wood shaft
        faces += create_cylinder(
            bm, radius=0.024, height=harp_len, segments=8,
            location=(0.0, -0.14, hz + 0.03),
            rotation=(0.0, math.pi * 0.5 + tilt, 0.0),
            mat_index=MAT_INDEX_DRIFTWOOD
        )
        # Barbed iron harpoon head at right side
        head_x = harp_len * 0.5 + 0.10
        faces += create_cone(
            bm, radius1=0.045, radius2=0.002, height=0.22, segments=6,
            location=(head_x, -0.14, hz + 0.03),
            rotation=(0.0, -math.pi * 0.5, 0.0),
            mat_index=MAT_INDEX_IRON
        )
        # Cruel barb flanges
        faces += create_beveled_box(
            bm, size=(0.08, 0.012, 0.06),
            location=(head_x - 0.08, -0.14, hz + 0.05),
            rotation=(0.0, -0.5, 0.0),
            mat_index=MAT_INDEX_IRON, bevel_amount=0.002
        )
        # Coiled rope lanyard near head socket
        faces += create_cylinder(
            bm, radius=0.042, height=0.14, segments=8,
            location=(head_x - 0.18, -0.14, hz + 0.03),
            rotation=(0.0, math.pi * 0.5, 0.0),
            mat_index=MAT_INDEX_ROPE
        )

    transform_faces(faces, _place(x, y, z_ground, ang))
    return faces


# ---------------------------------------------------------------------------
# 5. Chieftain's Driftwood Throne
# ---------------------------------------------------------------------------

def build_chieftain_driftwood_throne(bm, x, y, z_ground=0.0, ang=0.0, scale=1.0):
    """
    Grand pirate chieftain throne:
    Anchored on rough reef basalt, wide weathered driftwood seat,
    flaring dorsal-fin backrest crowned with curved whale ribs.
    """
    faces = []
    
    # 1. Rough reef rock dais
    faces += create_beveled_box(
        bm, size=(1.50 * scale, 1.40 * scale, 0.28 * scale),
        location=(0.0, 0.0, 0.14 * scale),
        mat_index=MAT_INDEX_ROUGH_STONE, bevel_amount=0.05 * scale
    )
    
    # 2. Heavy throne base box
    seat_z = (0.28 + 0.42) * scale
    faces += create_beveled_box(
        bm, size=(1.10 * scale, 0.90 * scale, 0.42 * scale),
        location=(0.0, 0.0, 0.28 * scale + 0.21 * scale),
        mat_index=MAT_INDEX_DRIFTWOOD, bevel_amount=0.03 * scale
    )
    
    # 3. Flaring throne backrest (vertical driftwood planks splayed outward like a fin)
    n_back = 5
    for i in range(n_back):
        t = (i - 2) / 2.0  # -1.0 to 1.0
        bx = t * 0.38 * scale
        b_h = (1.50 - abs(t) * 0.35) * scale  # tallest in center like a dorsal fin
        faces += create_beveled_box(
            bm, size=(0.18 * scale, 0.08 * scale, b_h),
            location=(bx, 0.38 * scale, seat_z + b_h * 0.5),
            rotation=(-0.14, t * 0.12, 0.0),
            mat_index=MAT_INDEX_DRIFTWOOD, bevel_amount=0.015 * scale
        )
        
    # 4. Flanking curved whale rib horns at back corners
    for sgn in (-1.0, 1.0):
        faces += create_cylinder(
            bm, radius=0.07 * scale, height=1.3 * scale, segments=8,
            location=(sgn * 0.52 * scale, 0.34 * scale, seat_z + 0.65 * scale),
            rotation=(-0.18, sgn * 0.32, 0.0),
            mat_index=MAT_INDEX_BONE
        )

    # 5. Armrests with bone caps
    for sgn in (-1.0, 1.0):
        ax = sgn * 0.50 * scale
        # Timber arm support
        faces += create_beveled_box(
            bm, size=(0.12 * scale, 0.65 * scale, 0.28 * scale),
            location=(ax, -0.05 * scale, seat_z + 0.14 * scale),
            mat_index=MAT_INDEX_DRIFTWOOD, bevel_amount=0.015 * scale
        )
        # Carved ivory bone armrest cap
        faces += create_beveled_box(
            bm, size=(0.14 * scale, 0.70 * scale, 0.05 * scale),
            location=(ax, -0.05 * scale, seat_z + 0.30 * scale),
            mat_index=MAT_INDEX_BONE, bevel_amount=0.012 * scale
        )

    transform_faces(faces, _place(x, y, z_ground, ang))
    return faces


# ---------------------------------------------------------------------------
# 6. Pirate Grog Barrels Cluster
# ---------------------------------------------------------------------------

def build_pirate_grog_barrels(bm, x, y, z_ground=0.0, ang=0.0, scale=1.0):
    """
    Cluster of 3 grog casks on a weathered timber pallet:
    Two standing casks with iron hoops and one on its side with a brass spigot tap.
    Uses the artist's authentic Barrel.fbx mesh.
    """
    faces = []
    
    # 1. Weathered pallet platform
    faces += create_beveled_box(
        bm, size=(1.30 * scale, 1.10 * scale, 0.10 * scale),
        location=(0.0, 0.0, 0.05 * scale),
        mat_index=MAT_INDEX_DRIFTWOOD, bevel_amount=0.015 * scale
    )

    from .artisan_meshdata import PROP_MESHES
    if 'hajfin_barrel' in PROP_MESHES:
        faces += _stamp_meshdata(bm, 'hajfin_barrel', -0.25 * scale, -0.15 * scale, 0.10 * scale,
                                 scale=0.58 * scale, yaw=0.4, default_mat=MAT_INDEX_DRIFTWOOD)
        faces += _stamp_meshdata(bm, 'hajfin_barrel', 0.32 * scale, -0.18 * scale, 0.10 * scale,
                                 scale=0.50 * scale, yaw=1.3, default_mat=MAT_INDEX_DRIFTWOOD)
        faces += _stamp_meshdata(bm, 'hajfin_barrel', 0.02 * scale, 0.24 * scale, 0.10 * scale,
                                 scale=0.48 * scale, yaw=0.2, pitch=math.pi * 0.5, anchor='BASE', default_mat=MAT_INDEX_DRIFTWOOD)
        # Wedge chocks underneath
        for sgn in (-1.0, 1.0):
            faces += create_beveled_box(
                bm, size=(0.10 * scale, 0.16 * scale, 0.08 * scale),
                location=(sgn * 0.18 * scale, 0.24 * scale, 0.14 * scale),
                mat_index=MAT_INDEX_DRIFTWOOD, bevel_amount=0.008 * scale
            )
        # Iron tap spigot in barrel face
        b3_h = 1.28 * 0.48 * scale
        b3_cz = 0.10 * scale + (1.38 * 0.48 * scale) * 0.5
        tap_x = 0.02 * scale + math.cos(0.2) * (b3_h * 0.5 + 0.04 * scale)
        tap_y = 0.24 * scale + math.sin(0.2) * (b3_h * 0.5 + 0.04 * scale)
        faces += create_cylinder(
            bm, radius=0.018 * scale, height=0.10 * scale, segments=8,
            location=(tap_x, tap_y, b3_cz),
            rotation=(0.0, math.pi * 0.5, 0.2),
            mat_index=MAT_INDEX_IRON
        )
        faces += create_cylinder(
            bm, radius=0.014 * scale, height=0.08 * scale, segments=8,
            location=(tap_x + 0.02 * scale, tap_y, b3_cz - 0.04 * scale),
            mat_index=MAT_INDEX_IRON
        )
        transform_faces(faces, _place(x, y, z_ground, ang))
        return faces

    # Fallback procedural barrels if artist mesh unavailable
    # 2. Barrel 1 (Large upright grog cask)
    b1_r = 0.34 * scale
    b1_h = 0.78 * scale
    faces += create_cylinder(
        bm, radius=b1_r, height=b1_h, segments=12,
        location=(-0.25 * scale, -0.15 * scale, 0.10 * scale + b1_h * 0.5),
        mat_index=MAT_INDEX_DRIFTWOOD
    )
    for hz in (0.22 * scale, 0.45 * scale, 0.75 * scale):
        faces += create_torus_ring(
            bm, location=(-0.25 * scale, -0.15 * scale, 0.10 * scale + hz),
            major_radius=b1_r + 0.01 * scale, minor_radius=0.016 * scale,
            mat_index=MAT_INDEX_IRON
        )
        
    # 3. Barrel 2 (Medium upright rum cask)
    b2_r = 0.28 * scale
    b2_h = 0.65 * scale
    faces += create_cylinder(
        bm, radius=b2_r, height=b2_h, segments=12,
        location=(0.32 * scale, -0.18 * scale, 0.10 * scale + b2_h * 0.5),
        mat_index=MAT_INDEX_DRIFTWOOD
    )
    for hz in (0.18 * scale, 0.40 * scale, 0.60 * scale):
        faces += create_torus_ring(
            bm, location=(0.32 * scale, -0.18 * scale, 0.10 * scale + hz),
            major_radius=b2_r + 0.01 * scale, minor_radius=0.015 * scale,
            mat_index=MAT_INDEX_IRON
        )

    # 4. Barrel 3 (Tilted on side with tap spigot)
    b3_r = 0.25 * scale
    b3_h = 0.62 * scale
    b3_cz = 0.10 * scale + b3_r + 0.04 * scale
    faces += create_cylinder(
        bm, radius=b3_r, height=b3_h, segments=12,
        location=(0.02 * scale, 0.24 * scale, b3_cz),
        rotation=(0.0, math.pi * 0.5, 0.2),
        mat_index=MAT_INDEX_DRIFTWOOD
    )
    # Wedge chocks underneath
    for sgn in (-1.0, 1.0):
        faces += create_beveled_box(
            bm, size=(0.10 * scale, 0.16 * scale, 0.08 * scale),
            location=(sgn * 0.18 * scale, 0.24 * scale, 0.14 * scale),
            mat_index=MAT_INDEX_DRIFTWOOD, bevel_amount=0.008 * scale
        )
    # Iron tap spigot in barrel face
    tap_x = 0.02 * scale + math.cos(0.2) * (b3_h * 0.5 + 0.05 * scale)
    tap_y = 0.24 * scale + math.sin(0.2) * (b3_h * 0.5 + 0.05 * scale)
    faces += create_cylinder(
        bm, radius=0.018 * scale, height=0.10 * scale, segments=8,
        location=(tap_x, tap_y, b3_cz),
        rotation=(0.0, math.pi * 0.5, 0.2),
        mat_index=MAT_INDEX_IRON
    )
    faces += create_cylinder(
        bm, radius=0.014 * scale, height=0.08 * scale, segments=8,
        location=(tap_x + 0.02 * scale, tap_y, b3_cz - 0.04 * scale),
        mat_index=MAT_INDEX_IRON
    )

    transform_faces(faces, _place(x, y, z_ground, ang))
    return faces


# ---------------------------------------------------------------------------
# 7. Fish Drying & Net Rack
# ---------------------------------------------------------------------------

def build_fish_hanging_rack(bm, x, y, z_ground=0.0, ang=0.0, width=1.8, height=1.65):
    """
    Two weathered driftwood poles with a crossbar, draped with hemp netting
    and strings of hung dried fish.
    """
    faces = []
    
    # 1. Two upright poles
    half_w = width * 0.5
    for sgn in (-1.0, 1.0):
        px = sgn * half_w
        faces += create_cylinder(
            bm, radius=0.08, height=height, segments=8,
            location=(px, 0.0, height * 0.5),
            mat_index=MAT_INDEX_DRIFTWOOD
        )
        # Base rock anchor
        faces += create_beveled_box(
            bm, size=(0.32, 0.32, 0.20),
            location=(px, 0.0, 0.10),
            mat_index=MAT_INDEX_ROUGH_STONE, bevel_amount=0.03
        )
        
    # 2. Horizontal crossbeam
    faces += create_beveled_box(
        bm, size=(width + 0.25, 0.10, 0.09),
        location=(0.0, 0.0, height - 0.08),
        mat_index=MAT_INDEX_DRIFTWOOD, bevel_amount=0.012
    )
    
    # 3. Rope lashings at joints
    for sgn in (-1.0, 1.0):
        faces += create_torus_ring(
            bm, location=(sgn * half_w, 0.0, height - 0.08),
            major_radius=0.10, minor_radius=0.025,
            mat_index=MAT_INDEX_ROPE
        )

    # 4. Hung fish strings (artist fish mesh when available, pale fallback).
    fish_xs = [-0.55, -0.20, 0.20, 0.55]
    try:
        from .artisan_props import (_stamp_baked_local, _fish_scale,
                                    _fish_yaw, _hang_mat)
    except Exception:
        _stamp_baked_local = None
        _fish_scale = None
        _fish_yaw = None
        _hang_mat = None
    for i, fx in enumerate(fish_xs):
        fl = 0.40 * (_fish_scale(i) if _fish_scale is not None else 1.5)
        rope_len = 0.16 + 0.85 * fl
        faces += create_cylinder(
            bm, radius=0.010, height=rope_len, segments=6,
            location=(fx, 0.0, height - 0.08 - rope_len * 0.5),
            mat_index=MAT_INDEX_ROPE
        )
        stamped = False
        if _stamp_baked_local is not None:
            try:
                stamped = _stamp_baked_local(
                    bm, faces, 'fish.fbx', fx, 0.0,
                    height - 0.08 - rope_len + fl * 0.25,
                    _fish_yaw(i), fl, MAT_INDEX_FISH,
                    long_axis='X', pre_mat=_hang_mat(), thick=1.5,
                    anchor='CENTER')
            except Exception:
                stamped = False
        if not stamped:
            # Pale stylized dried fish fallback: body plus tail fin.
            faces += create_cylinder(
                bm, radius=0.060, height=0.32, segments=8,
                location=(fx, 0.0, height - 0.08 - rope_len - 0.16),
                mat_index=MAT_INDEX_BONE, smooth=True
            )
            faces += create_cone(
                bm, radius1=0.075, radius2=0.010, height=0.13, segments=4,
                location=(fx, 0.0, height - 0.08 - rope_len - 0.38),
                mat_index=MAT_INDEX_BONE
            )

    transform_faces(faces, _place(x, y, z_ground, ang))
    return faces


# ---------------------------------------------------------------------------
# 8. Dorsal Fin Crest (Rooftop / Prow ornament)
# ---------------------------------------------------------------------------

def build_dorsal_fin_crest(bm, x, y, z_ground=0.0, ang=0.0, scale=1.0):
    """
    Overexaggerated shark dorsal fin crest:
    Swept-back curved fin ornament with notched serrations, iron bolt plates,
    and carved scrimshaw ivory tooth trim.
    """
    faces = []
    
    # Fin base mounting plate
    faces += create_beveled_box(
        bm, size=(0.35 * scale, 0.90 * scale, 0.12 * scale),
        location=(0.0, 0.0, 0.06 * scale),
        mat_index=MAT_INDEX_DRIFTWOOD, bevel_amount=0.015 * scale
    )
    
    # Swept-back fin profile (segmented curved boxes)
    fin_h = 1.30 * scale
    n_segs = 5
    for i in range(n_segs):
        t0 = i / float(n_segs)
        t1 = (i + 1) / float(n_segs)
        sy0 = (t0**1.3) * 0.45 * scale
        sy1 = (t1**1.3) * 0.45 * scale
        sz0 = 0.12 * scale + t0 * fin_h
        sz1 = 0.12 * scale + t1 * fin_h
        
        thick = (0.16 * (1.0 - t0 * 0.75)) * scale
        len_y = (0.75 * (1.0 - t0 * 0.65)) * scale
        faces += create_beveled_box(
            bm, size=(thick, len_y, (fin_h / n_segs) + 0.04 * scale),
            location=(0.0, (sy0 + sy1) * 0.5 - 0.05 * scale, (sz0 + sz1) * 0.5),
            mat_index=MAT_INDEX_DRIFTWOOD, bevel_amount=0.012 * scale
        )
        
    # Bone tooth spikes along the trailing edge
    for i in range(3):
        tz = (0.45 + i * 0.32) * scale
        faces += create_cone(
            bm, radius1=0.035 * scale, radius2=0.005 * scale, height=0.14 * scale, segments=6,
            location=(0.0, 0.28 * scale + i * 0.08 * scale, tz),
            rotation=(0.4, 0.0, 0.0),
            mat_index=MAT_INDEX_BONE
        )
        
    # Iron rivet band around base
    faces += create_beveled_box(
        bm, size=(0.22 * scale, 0.85 * scale, 0.06 * scale),
        location=(0.0, 0.0, 0.14 * scale),
        mat_index=MAT_INDEX_IRON, bevel_amount=0.005 * scale
    )

    transform_faces(faces, _place(x, y, z_ground, ang))
    return faces


def build_hajfin_bed(bm, x, y, z_ground=0.0, ang=0.0,
                     length=1.95, width=0.88):
    """Low, rough pirate cot: driftwood frame, straw tick, blanket and pillow.

    Deliberately narrower and lower than the civilised bed so it hugs a wall and
    leaves the fighting floor open.
    """
    # Prefer the artist's Bed.fbx.  Its length runs along native Y, so rotate it
    # 90 degrees to match this prop's length-along-X convention.
    from .artisan_meshdata import PROP_MESHES
    _bed = PROP_MESHES.get('hajfin_bed')
    if _bed:
        _ys = [v[1] for v in _bed['verts']]
        _native_len = max(1e-4, max(_ys) - min(_ys))
        _scale = max(1.60, float(length)) / _native_len
        _faces = _stamp_meshdata(
            bm, 'hajfin_bed', x, y, z_ground,
            scale=_scale, yaw=ang - math.pi * 0.5,
            anchor='BASE', default_mat=MAT_INDEX_DRIFTWOOD)
        if _faces:
            return _faces

    # Procedural straw-bed fallback used only if the baked artist mesh is absent.
    L = max(1.55, float(length))
    W = max(0.72, float(width))
    z0 = 0.0  # local build; z_ground is applied by the final transform
    leg_h = 0.30
    rail_z = z0 + leg_h + 0.05
    mattress_z = z0 + leg_h + 0.20
    faces = []

    # Chunky sawn legs with rope lashings, side rails, end rails and cross slats.
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            lx = sx * (L * 0.5 - 0.10)
            ly = sy * (W * 0.5 - 0.07)
            faces += create_beveled_box(
                bm, size=(0.095, 0.095, leg_h),
                location=(lx, ly, z0 + leg_h * 0.5),
                mat_index=MAT_INDEX_DRIFTWOOD, bevel_amount=0.010,
                bevel_segments=2)
            faces += create_torus_ring(
                bm, location=(lx, ly, z0 + 0.16),
                major_radius=0.068, minor_radius=0.013,
                major_segments=10, minor_segments=5,
                mat_index=MAT_INDEX_ROPE)
    for sy in (-1.0, 1.0):
        faces += create_beveled_box(
            bm, size=(L, 0.09, 0.11),
            location=(0.0, sy * (W * 0.5 - 0.04), rail_z),
            mat_index=MAT_INDEX_TIMBER, bevel_amount=0.007,
            bevel_segments=2)
    for sx in (-1.0, 1.0):
        faces += create_beveled_box(
            bm, size=(0.09, W, 0.11),
            location=(sx * (L * 0.5 - 0.04), 0.0, rail_z),
            mat_index=MAT_INDEX_TIMBER, bevel_amount=0.007,
            bevel_segments=2)
    for i in range(5):
        sx = -L * 0.5 + 0.24 + i * ((L - 0.48) / 4.0)
        faces += create_box(
            bm, (0.10, W - 0.10, 0.045),
            (sx, 0.0, z0 + leg_h + 0.02),
            mat_index=MAT_INDEX_TIMBER)

    # Lumpy straw tick.  The golden straw sides and tufts stay visible under the
    # rough blanket so this reads as a pirate's straw bed, not a civilised cot.
    faces += create_beveled_box(
        bm, size=(L - 0.12, W - 0.12, 0.07),
        location=(0.0, 0.0, mattress_z - 0.045),
        mat_index=MAT_INDEX_FABRIC_STITCHED, bevel_amount=0.014,
        bevel_segments=2)
    faces += create_beveled_box(
        bm, size=(L - 0.14, W - 0.14, 0.15),
        location=(0.0, 0.0, mattress_z + 0.015),
        mat_index=MAT_INDEX_HAY, bevel_amount=0.030,
        bevel_segments=3)
    for sy in (-1.0, 1.0):
        faces += create_cylinder(
            bm, radius=0.058, height=L - 0.20, segments=10,
            location=(0.0, sy * (W * 0.5 - 0.055), mattress_z + 0.04),
            rotation=(0.0, math.pi * 0.5, 0.0),
            mat_index=MAT_INDEX_HAY)
    # Rope ties holding the straw tick to the frame.
    for bx in (-L * 0.24, L * 0.24):
        for sy in (-1.0, 1.0):
            faces += create_box(
                bm, (0.032, 0.022, 0.13),
                (bx, sy * (W * 0.5 - 0.055), mattress_z + 0.02),
                mat_index=MAT_INDEX_ROPE)
    for i in range(6):
        sx = -L * 0.5 + 0.22 + i * ((L - 0.44) / 5.0)
        for sy in (-1.0, 1.0):
            faces += create_cone(
                bm, radius1=0.026, radius2=0.004, height=0.11, segments=5,
                location=(sx, sy * (W * 0.5 - 0.015),
                          mattress_z + 0.05),
                rotation=(sy * 1.1, 0.0, 0.25),
                mat_index=MAT_INDEX_HAY)

    # Rumpled red blanket in overlapping folds, with a stitched salvage patch.
    faces += create_beveled_box(
        bm, size=(L * 0.56, W - 0.10, 0.055),
        location=(L * 0.12, 0.0, mattress_z + 0.105),
        rotation=(0.0, 0.0, 0.018),
        mat_index=MAT_INDEX_FABRIC_RED, bevel_amount=0.010,
        bevel_segments=2)
    faces += create_beveled_box(
        bm, size=(L * 0.24, W - 0.06, 0.060),
        location=(-L * 0.18, 0.0, mattress_z + 0.122),
        rotation=(0.0, 0.0, -0.055),
        mat_index=MAT_INDEX_FABRIC_RED, bevel_amount=0.010,
        bevel_segments=2)
    faces += create_beveled_box(
        bm, size=(0.24, 0.30, 0.012),
        location=(L * 0.16, W * 0.16, mattress_z + 0.140),
        mat_index=MAT_INDEX_FABRIC_STITCHED, bevel_amount=0.004)

    # Straw-stuffed pillow with a pulled linen case.
    faces += create_beveled_box(
        bm, size=(0.38, W * 0.62, 0.13),
        location=(-L * 0.5 + 0.27, 0.0, mattress_z + 0.12),
        rotation=(0.0, 0.0, 0.07),
        mat_index=MAT_INDEX_FABRIC_WHITE, bevel_amount=0.025,
        bevel_segments=3)
    faces += create_beveled_box(
        bm, size=(0.10, W * 0.40, 0.04),
        location=(-L * 0.5 + 0.47, -W * 0.16,
                  mattress_z + 0.18),
        rotation=(0.0, 0.0, 0.30),
        mat_index=MAT_INDEX_FABRIC_STITCHED, bevel_amount=0.006)

    # Slatted, lash-up headboard and low foot rail.
    for sy in (-1.0, 1.0):
        faces += create_beveled_box(
            bm, size=(0.10, 0.10, 0.86),
            location=(-L * 0.5 + 0.07, sy * (W * 0.5 - 0.08),
                      z0 + 0.42),
            mat_index=MAT_INDEX_DRIFTWOOD, bevel_amount=0.010)
    for hz in (0.40, 0.62, 0.83):
        faces += create_beveled_box(
            bm, size=(0.065, W, 0.13),
            location=(-L * 0.5 + 0.035, 0.0, z0 + hz),
            mat_index=MAT_INDEX_DRIFTWOOD, bevel_amount=0.008,
            bevel_segments=2)
    faces += create_beveled_box(
        bm, size=(0.07, W, 0.16),
        location=(L * 0.5 - 0.035, 0.0, z0 + 0.40),
        mat_index=MAT_INDEX_DRIFTWOOD, bevel_amount=0.008)
    for sy in (-1.0, 1.0):
        faces += create_cylinder(
            bm, radius=0.014, height=0.60, segments=6,
            location=(-L * 0.5 + 0.055, sy * (W * 0.28), z0 + 0.62),
            rotation=(0.0, math.pi * 0.24, 0.0),
            mat_index=MAT_INDEX_ROPE)

    transform_faces(faces, _place(x, y, z_ground, ang))
    return faces


# ---------------------------------------------------------------------------
# 9. Individual Hajfin Cask / Barrel
# ---------------------------------------------------------------------------

def build_single_hajfin_barrel(bm, x, y, z_ground=0.0, ang=0.0, scale=0.55):
    """
    Handcrafted authentic Hajfin timber & iron grog barrel from artist's Barrel.fbx.
    """
    faces = _stamp_meshdata(bm, 'hajfin_barrel', 0.0, 0.0, 0.0, scale=scale, default_mat=MAT_INDEX_DRIFTWOOD)
    if not faces:
        # Fallback procedural
        h = 0.72 * (scale / 0.55)
        r = 0.32 * (scale / 0.55)
        faces += create_cylinder(bm, radius=r, height=h, segments=12, location=(0.0, 0.0, h * 0.5), mat_index=MAT_INDEX_DRIFTWOOD)
    transform_faces(faces, _place(x, y, z_ground, ang))
    return faces


# ---------------------------------------------------------------------------
# 10. Sea-Monster Beast Skull Prop
# ---------------------------------------------------------------------------

def build_hajfin_beast_skull_prop(bm, x, y, z_ground=0.0, ang=0.0, scale=1.0):
    """
    Menacing carved Hajfin shark / sea monster skull with jagged jaws from artist's Skull.fbx.
    """
    faces = _stamp_meshdata(bm, 'hajfin_skull', 0.0, 0.0, 0.0, scale=scale, anchor='BASE', default_mat=MAT_INDEX_BONE)
    transform_faces(faces, _place(x, y, z_ground, ang))
    return faces


# ---------------------------------------------------------------------------
# 11. Beast Skull Totem Post
# ---------------------------------------------------------------------------

def build_skull_totem_post(bm, x, y, z_ground=0.0, ang=0.0, height=2.8, scale=1.0):
    """
    Tribal carved timber post impaled with a massive sea-monster beast skull.
    """
    faces = []
    post_r = 0.16 * scale
    faces += create_cylinder(bm, radius=post_r, height=height, segments=8,
                             location=(0.0, 0.0, height * 0.5), mat_index=MAT_INDEX_TIMBER)
    # Rope coils
    for rz in (0.6 * scale, 1.2 * scale, height * 0.65):
        faces += create_cylinder(bm, radius=post_r + 0.035 * scale, height=0.15 * scale, segments=10,
                                 location=(0.0, 0.0, rz), mat_index=MAT_INDEX_ROPE)
    # Cross arms
    faces += create_box(bm, (0.75 * scale, 0.12 * scale, 0.14 * scale),
                        (0.0, 0.0, height * 0.65), mat_index=MAT_INDEX_TIMBER)
    # Skull impaled at top (scaled up for imposing beast proportions)
    sk_z = height - 0.15 * scale
    faces += _stamp_meshdata(bm, 'hajfin_skull', 0.0, 0.0, sk_z, scale=2.1 * scale, anchor='CENTER', default_mat=MAT_INDEX_BONE)
    # Spike tip protruding out top
    faces += create_cone(bm, radius1=0.10 * scale, radius2=0.02 * scale, height=0.65 * scale, segments=8,
                         location=(0.0, 0.0, sk_z + 0.72 * scale), mat_index=MAT_INDEX_TIMBER)

    transform_faces(faces, _place(x, y, z_ground, ang))
    return faces


# ---------------------------------------------------------------------------
# 12. Heavy Timber Cargo Crate
# ---------------------------------------------------------------------------

def build_single_hajfin_crate(bm, x, y, z_ground=0.0, ang=0.0, scale=0.75):
    """
    Weathered heavy timber cargo crate with iron/timber framing from artist's Crate.fbx.
    """
    faces = _stamp_meshdata(bm, 'hajfin_crate', 0.0, 0.0, 0.0, scale=scale, anchor='BASE', default_mat=MAT_INDEX_DRIFTWOOD)
    if not faces:
        sz = 1.20 * scale
        faces = create_box(bm, (sz, sz, sz), (0.0, 0.0, sz * 0.5), mat_index=MAT_INDEX_TIMBER)
    transform_faces(faces, _place(x, y, z_ground, ang))
    return faces


# ---------------------------------------------------------------------------
# 13. Admiralty Ship Anchor (Booty Bay Nautical Feature)
# ---------------------------------------------------------------------------

def _build_rope_tube(bm, points, radius=0.03, sides=8, mat_index=None,
                     u_tiles=1.0, v_per_metre=3.0):
    """Continuous, smooth rope tube through a list of 3D points.

    A single welded tube (instead of a chain of little beam boxes) reads as one
    solid hawser, and getting the UVs right matters: U wraps around the tube
    cross-section while V runs along its length, which is what makes the hemp
    twist sit at the correct scale instead of smearing.
    """
    if mat_index is None:
        mat_index = MAT_INDEX_ROPE
    pts = [Vector(p) for p in points]
    if len(pts) < 2:
        return
    # Soft-curve the spine (two Chaikin passes).  Raw procedural paths have hard
    # elbows where a straight run meets a helix, and a rope tube bends far too
    # sharply at those corners.  End points are preserved.
    for _it in range(2):
        if len(pts) < 3:
            break
        smooth = [pts[0]]
        for i in range(len(pts) - 1):
            a, b = pts[i], pts[i + 1]
            smooth.append(a * 0.75 + b * 0.25)
            smooth.append(a * 0.25 + b * 0.75)
        smooth.append(pts[-1])
        pts = smooth
    uv_layer = bm.loops.layers.uv.verify()
    up_ref = Vector((0.0, 0.0, 1.0))
    rings = []
    travelled = 0.0

    for idx, p in enumerate(pts):
        if idx == 0:
            tangent = (pts[1] - pts[0])
        elif idx == len(pts) - 1:
            tangent = (pts[-1] - pts[-2])
        else:
            tangent = (pts[idx + 1] - pts[idx - 1])
        if tangent.length < 1e-6:
            tangent = Vector((0.0, 0.0, 1.0))
        tangent.normalize()

        ref = up_ref if abs(tangent.dot(up_ref)) < 0.95 else Vector((1.0, 0.0, 0.0))
        n1 = tangent.cross(ref).normalized()
        n2 = tangent.cross(n1).normalized()

        if idx > 0:
            travelled += (p - pts[idx - 1]).length

        ring = []
        for k in range(sides):
            ang = 2.0 * math.pi * k / sides
            off = n1 * (math.cos(ang) * radius) + n2 * (math.sin(ang) * radius)
            ring.append(bm.verts.new(p + off))
        rings.append(ring)

    seg_len = 1.0 / max(len(pts) - 1, 1)
    for i in range(len(rings) - 1):
        v0 = (i * seg_len) * (v_per_metre * (pts[-1] - pts[0]).length)
        v1 = ((i + 1) * seg_len) * (v_per_metre * (pts[-1] - pts[0]).length)
        for k in range(sides):
            kn = (k + 1) % sides
            f = bm.faces.new([rings[i][k], rings[i][kn],
                              rings[i + 1][kn], rings[i + 1][k]])
            f.material_index = mat_index
            f.tag = True
            f.smooth = True
            u0 = (k / float(sides)) * u_tiles
            u1 = ((k + 1) / float(sides)) * u_tiles
            f.loops[0][uv_layer].uv = Vector((u0, v0))
            f.loops[1][uv_layer].uv = Vector((u1, v0))
            f.loops[2][uv_layer].uv = Vector((u1, v1))
            f.loops[3][uv_layer].uv = Vector((u0, v1))

    # End caps: give them UVs from inside the rope so they read as cut rope
    # instead of black discs (which looked like 4 stray rope ends on the anchor).
    v_end = max(0.02, v_per_metre * 0.02)
    for ring, flip in ((rings[0], True), (rings[-1], False)):
        try:
            f = bm.faces.new(list(reversed(ring)) if flip else list(ring))
            f.material_index = mat_index
            f.tag = True
            for k, loop in enumerate(f.loops):
                loop[uv_layer].uv = Vector((0.35 + 0.30 * (k / float(len(f.loops))), v_end))
        except ValueError:
            pass


def build_ship_anchor(bm, x=0.0, y=0.0, z_ground=0.0, yaw=0.0, pitch=0.0, roll=0.0, scale=1.0):
    """
    Beautiful handcrafted Admiralty ship anchor:
    - Central tapered rectangular iron shank with forged eyelet at top
    - Shackle ring passing through the eyelet in the YZ plane
    - Tapered cross-stock with end spheres and mounting collars
    - Solid crown transitioning smoothly into curved forged arms
    - Broad, pointed triangular flukes seamlessly welded to arm ends
    - Authentic nautical hawser rope knotted through the top ring, spiraling
      gracefully down the shank, and pooling in a rope coil at the base.
    """
    rot = Matrix.Rotation(yaw, 4, 'Z') @ Matrix.Rotation(pitch, 4, 'Y') @ Matrix.Rotation(roll, 4, 'X')
    trans = Matrix.Translation((x, y, z_ground))
    M = trans @ rot @ Matrix.Diagonal((scale, scale, scale, 1.0))
    uv_layer = bm.loops.layers.uv.verify()

    def _uv(faces, texel=0.75):
        """Planar-projected UVs so the forged iron texture tiles correctly on the
        anchor instead of collapsing to a single texel (which read as flat grey)."""
        for f in faces:
            f.normal_update()
            n = f.normal
            ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
            for loop in f.loops:
                c = loop.vert.co
                if az >= ax and az >= ay:
                    u, v = c.x * texel, c.y * texel
                elif ax >= ay:
                    u, v = c.y * texel, c.z * texel
                else:
                    u, v = c.x * texel, c.z * texel
                loop[uv_layer].uv = Vector((u, v))

    def _box(sx, sy, sz, lx, ly, lz, mat):
        v_min = (lx - sx * 0.5, ly - sy * 0.5, lz - sz * 0.5)
        v_max = (lx + sx * 0.5, ly + sy * 0.5, lz + sz * 0.5)
        c = [
            Vector((v_min[0], v_min[1], v_min[2])),
            Vector((v_max[0], v_min[1], v_min[2])),
            Vector((v_max[0], v_max[1], v_min[2])),
            Vector((v_min[0], v_max[1], v_min[2])),
            Vector((v_min[0], v_min[1], v_max[2])),
            Vector((v_max[0], v_min[1], v_max[2])),
            Vector((v_max[0], v_max[1], v_max[2])),
            Vector((v_min[0], v_max[1], v_max[2])),
        ]
        tc = [M @ pt for pt in c]
        verts = [bm.verts.new(pt) for pt in tc]
        faces = [
            bm.faces.new([verts[0], verts[1], verts[2], verts[3]]),
            bm.faces.new([verts[7], verts[6], verts[5], verts[4]]),
            bm.faces.new([verts[0], verts[4], verts[5], verts[1]]),
            bm.faces.new([verts[1], verts[5], verts[6], verts[2]]),
            bm.faces.new([verts[2], verts[6], verts[7], verts[3]]),
            bm.faces.new([verts[3], verts[7], verts[4], verts[0]]),
        ]
        for f in faces:
            f.material_index = mat
            f.tag = True
        _uv(faces)
        return faces

    shank_h = 2.05
    shank_w = 0.18
    shank_d = 0.18

    # 1. Central Iron Shank
    _box(shank_w, shank_d, shank_h, 0.0, 0.0, shank_h * 0.5, MAT_INDEX_IRON)

    # 2. Lower Crown
    crown_h = 0.35
    crown_w = shank_w * 1.5
    crown_d = shank_d * 1.3
    _box(crown_w, crown_d, crown_h, 0.0, 0.0, crown_h * 0.5, MAT_INDEX_IRON)
    create_cylinder(bm, radius=crown_d * 0.65, height=crown_w, segments=8,
                    location=M @ Vector((0.0, 0.0, 0.05)),
                    rotation=(0.0, math.pi * 0.5, 0.0), mat_index=MAT_INDEX_IRON)

    # 3. Curved Arms & Flukes (continuous seamless bridged geometry)
    arm_span = 0.86
    arm_height = 0.92
    num_arm_segs = 8
    arm_r = 0.078

    for sgn_a in (-1.0, 1.0):
        pts = []
        for i in range(num_arm_segs + 1):
            t = i / num_arm_segs
            ang = t * (math.pi * 0.44)
            ax = sgn_a * math.sin(ang) * (arm_span * 1.05)
            az = 0.12 + (1.0 - math.cos(ang)) * arm_height
            pts.append(Vector((ax, 0.0, az)))

        rings = []
        for idx, pt in enumerate(pts):
            if idx == 0:
                tangent = (pts[1] - pts[0]).normalized()
            elif idx == len(pts) - 1:
                tangent = (pts[-1] - pts[-2]).normalized()
            else:
                tangent = (pts[idx + 1] - pts[idx - 1]).normalized()

            normal = Vector((0.0, 1.0, 0.0))
            binormal = tangent.cross(normal).normalized()

            r_scale = 1.0 - 0.20 * (idx / num_arm_segs)
            r_curr = arm_r * r_scale

            ring_verts = []
            for k in range(4):
                ang_r = k * (math.pi * 0.5) + math.pi * 0.25
                cos_a = math.cos(ang_r) * r_curr
                sin_a = math.sin(ang_r) * r_curr
                offset = normal * cos_a + binormal * sin_a
                ring_verts.append(bm.verts.new(M @ (pt + offset)))
            rings.append(ring_verts)

        for i in range(len(rings) - 1):
            r0 = rings[i]
            r1 = rings[i + 1]
            for k in range(4):
                kn = (k + 1) % 4
                f = bm.faces.new([r0[k], r1[k], r1[kn], r0[kn]])
                f.material_index = MAT_INDEX_IRON
                f.tag = True
                _uv([f])

        tip_pt = pts[-1]
        tip_tangent = (pts[-1] - pts[-2]).normalized()
        fluke_len = 0.52
        fluke_w = 0.38

        # Fluke blade: a flared quad ring tapering cleanly to a single tip.
        # (The old version fanned 8 triangles from the arm ring into one long
        # point, which gave the mangled stretched edge flow seen in the viewport.)
        r_last = rings[-1]
        fl_tip_p = tip_pt + tip_tangent * fluke_len
        across = Vector((0.0, 1.0, 0.0))
        perp = tip_tangent.cross(across)
        if perp.length < 1e-5:
            perp = Vector((1.0, 0.0, 0.0))
        perp.normalize()
        mid_c = tip_pt + tip_tangent * (fluke_len * 0.40)
        mid_w = fluke_w * 0.52
        mid_th = max(0.020, arm_r * 0.52)
        ring_mid = []
        for k in range(4):
            ang_r = k * (math.pi * 0.5) + math.pi * 0.25
            off = across * (math.cos(ang_r) * mid_w) + perp * (math.sin(ang_r) * mid_th)
            ring_mid.append(bm.verts.new(M @ (mid_c + off)))

        v_tip = bm.verts.new(M @ fl_tip_p)
        for i in range(4):
            j = (i + 1) % 4
            try:
                f = bm.faces.new([r_last[i], r_last[j], ring_mid[j], ring_mid[i]])
                f.material_index = MAT_INDEX_IRON
                f.tag = True
                _uv([f])
            except ValueError:
                pass
            try:
                f = bm.faces.new([ring_mid[i], ring_mid[j], v_tip])
                f.material_index = MAT_INDEX_IRON
                f.tag = True
                _uv([f])
            except ValueError:
                pass

    # 4. Cross-Stock
    stock_z = shank_h - 0.36
    stock_len = 1.62
    stock_w = 0.13
    stock_d = 0.13
    p_st_a = M @ Vector((0.0, -stock_len * 0.5, stock_z))
    p_st_b = M @ Vector((0.0, stock_len * 0.5, stock_z))
    create_oriented_beam(bm, p_st_a, p_st_b, width=stock_w * scale, depth=stock_d * scale, mat_index=MAT_INDEX_IRON)

    for sgn_s in (-1.0, 1.0):
        ball_pos = M @ Vector((0.0, sgn_s * (stock_len * 0.5 + 0.07), stock_z))
        create_cylinder(bm, radius=0.10 * scale, height=0.14 * scale, segments=8,
                        location=ball_pos, rotation=(math.pi * 0.5, 0.0, 0.0), mat_index=MAT_INDEX_IRON)
        _box(shank_w * 1.35, shank_d * 1.35, 0.14, 0.0, 0.0, stock_z, MAT_INDEX_IRON)

    # 5. Top Eyelet & Shackle Ring
    eye_z = shank_h + 0.08
    _box(shank_w * 1.3, shank_d * 1.2, 0.22, 0.0, 0.0, eye_z - 0.08, MAT_INDEX_IRON)
    create_torus_ring(bm, location=(0.0, 0.0, eye_z + 0.14), rotation=(math.pi * 0.5, 0.0, 0.0),
                      major_radius=0.20 * scale, minor_radius=0.040 * scale,
                      major_segments=16, minor_segments=8, mat_index=MAT_INDEX_IRON,
                      transform_matrix=M)

    # 6. Natural Nautical Hawser Rope spiraling down the shank
    rope_rad = 0.032 * scale
    # Sit the wrap just clear of the shank's square corners (corner radius
    # shank_w*0.707) so the rope hugs the timber without cutting into it.
    rope_r = (shank_w * 0.707 + rope_rad * 0.85)
    spiral_top = stock_z - 0.20
    z_bot = 0.12
    turns = 4.2
    steps = 96
    pts = []

    # 1. Tuck the start inside the shackle ring, then lash straight down the side
    #    of the shank.  Offset to +x so it passes BESIDE the cross-stock instead of
    #    clipping straight through it.
    lash_x = shank_w * 0.55 + rope_rad * 0.75
    lash_y = -(shank_w * 0.55 + rope_rad * 0.75)
    ring_z = eye_z + 0.14
    # Gentle arc from inside the ring down to where the spiral starts, bowing out
    # slightly so it reads as rope hanging rather than a rigid pole.
    for k in range(0, 9):
        t = k / 8.0
        bow = math.sin(t * math.pi) * (0.05 * scale)
        pts.append(M @ Vector((lash_x + bow, lash_y - bow, ring_z + (spiral_top - ring_z) * t)))

    # 2. Spiral down the shank
    ang0 = math.pi * 0.25
    for i in range(steps + 1):
        t = i / float(steps)
        rz = spiral_top * (1.0 - t) + z_bot * t
        ang = ang0 + t * (math.pi * 2.0 * turns)
        pts.append(M @ Vector((math.cos(ang) * rope_r, math.sin(ang) * rope_r, rz)))

    # 3. Tail off the foot of the shank onto the deck
    coil_c = M @ Vector((0.30 * scale, 0.32 * scale, 0.0))
    coil_z = z_ground + rope_rad
    last = pts[-1]
    ctrl = Vector(((last.x + coil_c.x) * 0.5, (last.y + coil_c.y) * 0.5,
                   z_ground + rope_rad * 2.2))
    for k in range(1, 9):
        t = k / 8.0
        a = last.lerp(ctrl, t)
        b = ctrl.lerp(Vector((coil_c.x, coil_c.y, coil_z)), t)
        pts.append(a.lerp(b, t))

    # 4. Flat coil on the deck, wound inward, with the final end dipping under the
    #    first turn so no loose rope end is left showing.
    coil_turns = 2.4
    coil_steps = 76
    r_out = 0.30 * scale
    r_in = 0.075 * scale
    ca0 = math.atan2(coil_c.y, coil_c.x)
    for i in range(coil_steps + 1):
        t = i / float(coil_steps)
        r = r_out + (r_in - r_out) * t
        ang = ca0 + t * (math.pi * 2.0 * coil_turns)
        # Ramp the coil up as it winds in so successive turns stack instead of
        # intersecting each other at the same height.
        rise = (1.0 - (r - r_in) / max(1e-4, (r_out - r_in))) * rope_rad * 0.55
        pts.append(Vector((coil_c.x + math.cos(ang) * r,
                           coil_c.y + math.sin(ang) * r,
                           coil_z + rise)))
    # Final end tucks down inside the coil's centre and stops (no crossing tail).
    for k in range(1, 6):
        t = k / 5.0
        rr = r_in * (1.0 - 0.55 * t)
        ang = ca0 + (coil_turns + 0.25 * t) * (math.pi * 2.0)
        pts.append(Vector((coil_c.x + math.cos(ang) * rr,
                           coil_c.y + math.sin(ang) * rr,
                           coil_z + rope_rad * 0.55 - rope_rad * 1.2 * t)))

    # One welded tube for the whole hawser: identical fibre scale everywhere and
    # only two ends, both hidden (ring + under the coil).
    _build_rope_tube(bm, pts, radius=rope_rad, sides=8,
                     mat_index=MAT_INDEX_ROPE, u_tiles=1.0, v_per_metre=9.0)
    return True


# ---------------------------------------------------------------------------
# 14. Salvaged Ship Mast with Crow's Nest & Rigging
# ---------------------------------------------------------------------------

def build_ship_mast_with_crows_nest(bm, x=0.0, y=0.0, z_base=0.0, height=9.5,
                                     mast_radius=0.28, rot_z=0.0,
                                     with_ratlines=True, with_yardarm=True,
                                     with_lantern=True, scale=1.0,
                                     nest_scale=1.0):
    """
    Salvaged pirate ship mainmast with circular/octagonal crow's nest lookout basket,
    yardarm cross-spar with furled sail canvas bundle, standing rigging shrouds & ratlines,
    iron reinforcement collars, and hanging nautical lantern.
    """
    h = height * scale
    r_bot = mast_radius * scale
    r_top = mast_radius * 0.68 * scale
    M_base = Matrix.Translation((x, y, z_base)) @ Matrix.Rotation(rot_z, 4, 'Z')

    # 1. Main Tapered Timber Mast
    create_cone(bm, radius1=r_bot, radius2=r_top, height=h, segments=10,
                location=M_base @ Vector((0.0, 0.0, h * 0.5)), mat_index=MAT_INDEX_TIMBER)

    # Iron reinforcement bands at intervals
    for r_frac in (0.22, 0.45, 0.68, 0.88):
        bz = h * r_frac
        curr_r = r_bot + (r_top - r_bot) * r_frac
        create_cylinder(bm, radius=curr_r + 0.03 * scale, height=0.14 * scale, segments=10,
                        location=M_base @ Vector((0.0, 0.0, bz)), mat_index=MAT_INDEX_IRON)

    # 2. Topmast Trestletrees & Crow's Nest Platform
    nest_z = h * 0.76
    nest_r = 1.15 * scale * nest_scale
    nest_h = 1.05 * scale * nest_scale

    # Under-floor heavy cross timbers (trestletrees)
    t_len = nest_r * 2.15
    create_box(bm, (t_len, 0.22 * scale, 0.20 * scale),
               M_base @ Vector((0.0, 0.0, nest_z - 0.10 * scale)), mat_index=MAT_INDEX_TIMBER)
    create_box(bm, (0.22 * scale, t_len, 0.20 * scale),
               M_base @ Vector((0.0, 0.0, nest_z - 0.10 * scale)), mat_index=MAT_INDEX_TIMBER)

    # 4 Diagonal knee struts (hounds) supporting platform floor from mast
    strut_bot_z = nest_z - 1.30 * scale
    for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        p_strut_bot = M_base @ Vector((sx * 0.12 * scale, sy * 0.12 * scale, strut_bot_z))
        # Land the strut head inside the trestle beams / floor slab so the brace is
        # visibly carrying the platform instead of stopping just short of it.
        p_strut_top = M_base @ Vector((sx * (nest_r * 0.72), sy * (nest_r * 0.72), nest_z + 0.03 * scale))
        create_oriented_beam(bm, p_strut_bot, p_strut_top, width=0.16 * scale, depth=0.16 * scale, mat_index=MAT_INDEX_TIMBER)

    # Crow's Nest Floor Slab (thick octagonal timber floor)
    create_cylinder(bm, radius=nest_r, height=0.14 * scale, segments=12,
                    location=M_base @ Vector((0.0, 0.0, nest_z + 0.07 * scale)), mat_index=MAT_INDEX_FLOOR)

    # Crow's Nest Basket Balustrade: 12 vertical timber staves
    num_staves = 12
    stave_h = nest_h
    for i in range(num_staves):
        ang = (2.0 * math.pi * i) / num_staves
        cx = math.cos(ang) * (nest_r - 0.08 * scale)
        cy = math.sin(ang) * (nest_r - 0.08 * scale)
        p_stave = M_base @ Vector((cx, cy, nest_z + 0.07 * scale + stave_h * 0.5))
        create_box(bm, (0.16 * scale, 0.08 * scale, stave_h), p_stave, mat_index=MAT_INDEX_TIMBER)

    # Basket Heavy Top Rail Rim (torus)
    create_torus_ring(bm, location=(0.0, 0.0, nest_z + 0.07 * scale + stave_h),
                      major_radius=nest_r - 0.08 * scale, minor_radius=0.065 * scale,
                      major_segments=16, minor_segments=8, mat_index=MAT_INDEX_TIMBER,
                      transform_matrix=M_base)

    # Iron rim bands around outer basket
    create_torus_ring(bm, location=(0.0, 0.0, nest_z + 0.25 * scale),
                      major_radius=nest_r - 0.04 * scale, minor_radius=0.035 * scale,
                      major_segments=16, minor_segments=6, mat_index=MAT_INDEX_IRON,
                      transform_matrix=M_base)
    create_torus_ring(bm, location=(0.0, 0.0, nest_z + stave_h * 0.75),
                      major_radius=nest_r - 0.04 * scale, minor_radius=0.035 * scale,
                      major_segments=16, minor_segments=6, mat_index=MAT_INDEX_IRON,
                      transform_matrix=M_base)

    # 3. Horizontal Yardarm Cross-Spar with Furled Sail Canvas Bundle
    if with_yardarm:
        yard_z = nest_z - 0.40 * scale
        yard_span = 5.2 * scale
        p_yard_l = M_base @ Vector((-yard_span * 0.5, 0.0, yard_z))
        p_yard_r = M_base @ Vector((yard_span * 0.5, 0.0, yard_z))
        create_oriented_beam(bm, p_yard_l, p_yard_r, width=0.20 * scale, depth=0.20 * scale, mat_index=MAT_INDEX_TIMBER)

        # Furled sail bundle of white canvas, slung directly under the yardarm so
        # the lashings grab both the spar and the bundle.
        sail_len = yard_span * 0.84
        sail_r = 0.20 * scale
        sail_z = yard_z - 0.26 * scale
        # Built through M_base so the roll's axis follows the yardarm's yaw, and
        # shaded smooth so the canvas reads as a rounded bundle.
        create_cylinder(bm, radius=sail_r, height=sail_len, segments=18,
                        location=(0.0, 0.0, sail_z),
                        rotation=(0.0, math.pi * 0.5, 0.0),
                        mat_index=MAT_INDEX_FABRIC_WHITE,
                        transform_matrix=M_base, smooth=True)

        # Rope gaskets lashed around BOTH the yardarm and the furled canvas
        gasket_z = (yard_z + sail_z) * 0.5
        gasket_r = math.hypot(0.10 * scale, (yard_z - gasket_z)) + 0.12 * scale
        for sx in (-0.40, -0.24, -0.08, 0.08, 0.24, 0.40):
            create_torus_ring(bm, location=(sx * yard_span, 0.0, gasket_z),
                              rotation=(0.0, math.pi * 0.5, 0.0),
                              major_radius=gasket_r, minor_radius=0.026 * scale,
                              major_segments=14, minor_segments=6,
                              mat_index=MAT_INDEX_ROPE, transform_matrix=M_base)

        # Lift line halyards from yardarm tips to masthead
        mast_truck_p = M_base @ Vector((0.0, 0.0, h - 0.15 * scale))
        _build_rope_tube(bm, [p_yard_l, mast_truck_p], radius=0.022 * scale, sides=6,
                         mat_index=MAT_INDEX_ROPE, u_tiles=1.0, v_per_metre=16.0)
        _build_rope_tube(bm, [p_yard_r, mast_truck_p], radius=0.022 * scale, sides=6,
                         mat_index=MAT_INDEX_ROPE, u_tiles=1.0, v_per_metre=16.0)

        # 4. Hanging Nautical Lantern swinging from yardarm end
        if with_lantern:
            p_lant_hook = M_base @ Vector((yard_span * 0.44, 0.0, yard_z - 0.10 * scale))
            p_lant_drop = M_base @ Vector((yard_span * 0.44, 0.0, yard_z - 0.65 * scale))
            _build_rope_tube(bm, [p_lant_hook, p_lant_drop], radius=0.017 * scale, sides=6,
                             mat_index=MAT_INDEX_ROPE, u_tiles=1.0, v_per_metre=16.0)
            create_box(bm, (0.24 * scale, 0.24 * scale, 0.34 * scale),
                       M_base @ Vector((yard_span * 0.44, 0.0, yard_z - 0.82 * scale)), mat_index=MAT_INDEX_IRON)
            create_box(bm, (0.16 * scale, 0.16 * scale, 0.22 * scale),
                       M_base @ Vector((yard_span * 0.44, 0.0, yard_z - 0.82 * scale)), mat_index=MAT_INDEX_LANTERN)

    # 5. Shrouds and Ratlines (Climbing Rope Ladder)
    if with_ratlines:
        spread_x = 1.35 * scale
        spread_y = 0.55 * scale
        shroud_top_l = M_base @ Vector((-spread_x * 0.4, 0.0, nest_z))
        shroud_top_r = M_base @ Vector((spread_x * 0.4, 0.0, nest_z))
        shroud_bot_l = M_base @ Vector((-spread_x, -spread_y, 0.0))
        shroud_bot_r = M_base @ Vector((spread_x, -spread_y, 0.0))

        _build_rope_tube(bm, [shroud_bot_l, shroud_top_l], radius=0.030 * scale, sides=6,
                         mat_index=MAT_INDEX_ROPE, u_tiles=1.0, v_per_metre=13.0)
        _build_rope_tube(bm, [shroud_bot_r, shroud_top_r], radius=0.030 * scale, sides=6,
                         mat_index=MAT_INDEX_ROPE, u_tiles=1.0, v_per_metre=13.0)

        num_rungs = max(4, int(nest_z / (0.38 * scale)))
        for i in range(1, num_rungs):
            t = i / num_rungs
            p_rung_l = shroud_bot_l.lerp(shroud_top_l, t)
            p_rung_r = shroud_bot_r.lerp(shroud_top_r, t)
            _build_rope_tube(bm, [p_rung_l, p_rung_r], radius=0.019 * scale, sides=6,
                             mat_index=MAT_INDEX_ROPE, u_tiles=1.0, v_per_metre=15.0)

    # 6. Masthead Truck & Finial
    create_cylinder(bm, radius=r_top * 1.3, height=0.18 * scale, segments=10,
                    location=M_base @ Vector((0.0, 0.0, h + 0.09 * scale)), mat_index=MAT_INDEX_TIMBER)
    create_cone(bm, radius1=r_top * 0.9, radius2=0.02 * scale, height=0.45 * scale, segments=8,
                location=M_base @ Vector((0.0, 0.0, h + 0.40 * scale)), mat_index=MAT_INDEX_BONE)

    return True


# ---------------------------------------------------------------------------
# 15. Suspended Catenary Rope Bridge (Booty Bay Walkway)
# ---------------------------------------------------------------------------

def build_suspended_rope_bridge(bm, p0, p1, width=1.35, sag=0.45,
                                plank_spacing=0.28, plank_width=0.22,
                                plank_th=0.08, with_pylons=True,
                                post_height=1.35, mat_planks=MAT_INDEX_TIMBER,
                                mat_rope=MAT_INDEX_ROPE, mat_pylons=MAT_INDEX_TIMBER):
    """
    World of Warcraft / Booty Bay style authentic suspended catenary rope bridge:
    - Sagging catenary curve between endpoints p0 and p1
    - Heavy under-deck dual suspension cables
    - Handcrafted weathered timber walkway planks with organic angle and width jitter
    - Upper rope handrails suspended above deck
    - Vertical rope hanger drops connecting handrails to deck cables
    - Stout bridgehead anchor timber pylons with wrapped rope lashings
    """
    v0 = Vector(p0)
    v1 = Vector(p1)
    span_v = v1 - v0
    L = span_v.length
    if L < 0.6:
        return False

    fwd_h = Vector((span_v.x, span_v.y, 0.0))
    if fwd_h.length < 1e-4:
        right = Vector((1.0, 0.0, 0.0))
    else:
        fwd_norm = fwd_h.normalized()
        right = Vector((-fwd_norm.y, fwd_norm.x, 0.0))

    def _cat_pt(t):
        p_lin = v0.lerp(v1, t)
        sag_z = -4.0 * sag * t * (1.0 - t)
        return p_lin + Vector((0.0, 0.0, sag_z))

    # 1. Main Under-Deck Suspension Ropes (Left and Right)
    cable_r_off = width * 0.44
    cable_z_off = -plank_th * 0.5 - 0.04
    num_cable_segs = max(12, int(L / 0.45))

    for sgn_side in (-1.0, 1.0):
        path = []
        for i in range(num_cable_segs + 1):
            t = i / num_cable_segs
            path.append(_cat_pt(t) + right * (sgn_side * cable_r_off) + Vector((0.0, 0.0, cable_z_off)))
        _build_rope_tube(bm, path, radius=0.038, sides=6, mat_index=mat_rope,
                         u_tiles=1.0, v_per_metre=12.0)

    # 2. Weathered Timber Walkway Planks
    uv_layer_planks = bm.loops.layers.uv.verify()
    num_planks = max(4, int(L / plank_spacing))
    for i in range(num_planks + 1):
        t = i / num_planks
        p_c = _cat_pt(t)

        d_sag_dt = -4.0 * sag * (1.0 - 2.0 * t)
        tan_v = (span_v + Vector((0.0, 0.0, d_sag_dt))).normalized()

        jitter_yaw = ((i * 137.5) % 8.0 - 4.0) * (math.pi / 180.0)
        p_width = width * (0.92 + 0.16 * ((i * 73.1) % 1.0))
        p_len = plank_width * (0.85 + 0.30 * ((i * 41.3) % 1.0))

        cos_j = math.cos(jitter_yaw)
        sin_j = math.sin(jitter_yaw)
        p_right = (right * cos_j + tan_v * sin_j).normalized()
        p_tan = (tan_v * cos_j - right * sin_j).normalized()
        p_up = p_right.cross(p_tan).normalized()

        M_plank = Matrix((
            [p_right.x, p_tan.x, p_up.x, p_c.x],
            [p_right.y, p_tan.y, p_up.y, p_c.y],
            [p_right.z, p_tan.z, p_up.z, p_c.z],
            [0.0,       0.0,     0.0,    1.0  ]
        ))
        plank_faces = create_box(bm, (p_width, p_len, plank_th), (0.0, 0.0, 0.0), mat_index=mat_planks)
        # Map each board to exactly ONE plank band of the deck atlas, and slide it
        # along the atlas per board so no two planks are carbon copies.
        # One plank row of the deck atlas per board.  The row's dark seam bands are
        # excluded (they showed as black blobs across the boards) and the grain is
        # mapped ALONG the board's width - these are cross-planks, so that is the
        # direction the timber grain actually runs.
        # Dark structural timber, and a generous slice of the beam atlas per board:
        # grain runs along the board's width (these are cross-planks) so the grain
        # gets 55% of the atlas width and the board's length takes 30% of its height.
        # Each board slides to a different spot so no two are copies.
        u_len = 0.55
        # Match the texture density along the board's long axis to the width
        # density.  These are wide cross-planks, so the old 0.30 V span made
        # the grain run metres long; this repeats it at the same physical
        # scale as the width.
        v_len = u_len * (p_width / max(p_len, 0.05))
        u_thick = u_len * (plank_th / max(p_len, 0.05))
        u_off = ((i * 0.211) % 0.42)
        v_off = ((i * 0.137) % 0.65)
        for f in plank_faces:
            fn = f.normal
            for loop in f.loops:
                lc = loop.vert.co
                if abs(fn.z) > 0.5:
                    u = u_off + (lc.y / p_len + 0.5) * u_len
                    v = v_off + (lc.x / p_width + 0.5) * v_len
                elif abs(fn.y) >= abs(fn.x):
                    u = u_off + (lc.z / plank_th + 0.5) * u_thick
                    v = v_off + (lc.x / p_width + 0.5) * v_len
                else:
                    u = u_off + (lc.y / p_len + 0.5) * u_len
                    v = v_off + (lc.z / plank_th + 0.5) * u_thick
                loop[uv_layer_planks].uv = Vector((u, v))
        transform_faces(plank_faces, M_plank)

    # 3. Suspended Rope Handrails (running post_height above deck)
    rail_r_off = width * 0.50
    rail_z_off = post_height

    for sgn_side in (-1.0, 1.0):
        path = []
        for i in range(num_cable_segs + 1):
            t = i / num_cable_segs
            path.append(_cat_pt(t) + right * (sgn_side * rail_r_off) + Vector((0.0, 0.0, rail_z_off)))
        _build_rope_tube(bm, path, radius=0.033, sides=6, mat_index=mat_rope,
                         u_tiles=1.0, v_per_metre=12.0)

    # 4. Vertical Rope Hanger Drops
    num_hangers = max(3, int(L / 0.65))
    for i in range(1, num_hangers):
        t = i / num_hangers
        p_base = _cat_pt(t)
        for sgn_side in (-1.0, 1.0):
            p_top = p_base + right * (sgn_side * rail_r_off) + Vector((0.0, 0.0, rail_z_off))
            p_bot = p_base + right * (sgn_side * cable_r_off) + Vector((0.0, 0.0, cable_z_off))
            _build_rope_tube(bm, [p_bot, p_top], radius=0.022, sides=6, mat_index=mat_rope,
                             u_tiles=1.0, v_per_metre=14.0)

    # 5. Stout Bridgehead Anchor Pylons (flanking the walkway entrance, open clearance!)
    if with_pylons:
        pylon_r = 0.16
        for ep in (v0, v1):
            for sgn_side in (-1.0, 1.0):
                # Stand the pylons ON the deck instead of driving them through it
                p_pylon_bot = ep + right * (sgn_side * (width * 0.54)) - Vector((0.0, 0.0, 0.05))
                p_pylon_top = ep + right * (sgn_side * (width * 0.54)) + Vector((0.0, 0.0, post_height + 0.15))
                create_oriented_beam(bm, p_pylon_bot, p_pylon_top, width=pylon_r * 2, depth=pylon_r * 2, mat_index=mat_pylons)
                # Rope lashing coil around top of post
                create_torus_ring(bm, location=ep + right * (sgn_side * (width * 0.54)) + Vector((0.0, 0.0, post_height)),
                                  major_radius=pylon_r + 0.03, minor_radius=0.028, mat_index=mat_rope)
                # Beveled timber post cap
                create_cone(bm, radius1=pylon_r * 1.15, radius2=0.04, height=0.22, segments=8,
                            location=ep + right * (sgn_side * (width * 0.54)) + Vector((0.0, 0.0, post_height + 0.22)),
                            mat_index=mat_pylons)

    return True


def build_sloped_rope_bridge(bm, span, width=1.55, rise=3.2,
                             post_height=1.35):
    """Suspended rope bridge ramp climbing from a low anchorage to a higher one.

    The span keeps the normal catenary sag relative to the sloping chord, so it
    still droops between the two levels rather than becoming a straight stair.
    No landing platform is added: the high end is meant to meet a ledge,
    terrace or other elevated anchor point.
    """
    span = max(5.0, float(span))
    rise = max(1.2, float(rise))
    p0 = Vector((0.0, -span * 0.5, 0.0))
    p1 = Vector((0.0, span * 0.5, rise))
    sag = max(0.35, span * 0.06)
    build_suspended_rope_bridge(
        bm, p0, p1, width=width, sag=sag,
        with_pylons=True, post_height=post_height,
    )
    return True


# ---------------------------------------------------------------------------
# 15. Standalone Feature Builders (Rope Bridge / Ship Anchor / Crow's Nest)
#
# Each of these is a self-contained, placeable piece so it can be dropped into
# the world on its own instead of only existing as part of the pirate tavern.
# They follow the prop-registry convention: build_*(bm, x, y, z_ground, ang, ...).
# ---------------------------------------------------------------------------

def build_rope_bridge_feature(bm, x=0.0, y=0.0, z_ground=0.0, ang=0.0,
                              span=8.0, width=1.35, sag=0.45,
                              post_height=1.35, with_pylons=True):
    """Free-standing suspended rope bridge spanning ``span`` metres from (x, y)."""
    p0 = Vector((x, y, z_ground))
    p1 = Vector((x + math.cos(ang) * span, y + math.sin(ang) * span, z_ground))
    return build_suspended_rope_bridge(
        bm, p0, p1, width=width, sag=sag,
        with_pylons=with_pylons, post_height=post_height,
    )


def build_ship_anchor_feature(bm, x=0.0, y=0.0, z_ground=0.0, ang=0.0,
                              pitch=-0.20, scale=1.0):
    """Single salvaged ship anchor standing on the ground, coiled hawser at its foot."""
    return build_ship_anchor(bm, x=x, y=y, z_ground=z_ground,
                             yaw=ang, pitch=pitch, scale=scale)


def build_crows_nest_feature(bm, x=0.0, y=0.0, z_ground=0.0, ang=0.0,
                             height=9.5, mast_radius=0.26,
                             with_lantern=True, with_ratlines=True,
                             with_yardarm=True):
    """Salvaged mainmast with crow's nest basket, yardarm, furled sail and ratlines."""
    return build_ship_mast_with_crows_nest(
        bm, x=x, y=y, z_base=z_ground, height=height, mast_radius=mast_radius,
        rot_z=ang, with_ratlines=with_ratlines, with_yardarm=with_yardarm,
        with_lantern=with_lantern,
    )

"""
Stylized Handpainted Procedural Shaders for Blender — Game-Asset / Bake-Friendly.
v7 — Perfect Seams, Vertical Wall Boards & Organic Painterly Wood.

Key fixes:
  1. Floorboards:
     - Fixed thick white/beige lines: Mortar color set to deep dark crevice (0.06, 0.04, 0.02).
     - Razor-thin 2mm dark seams with subtle 1mm warm amber edge catchlight.
     - Hand-carved organic edge wobble (wavy seams, no laser-straight lines).
     - Rich warm honey/caramel wood stain with per-plank variation.
     - Grain flows exclusively along the planks longitudinally (no cross-stripes).
  2. Interior Wall Boards:
     - Rotated UV mapping 90 deg so boards run VERTICALLY from floor to ceiling.
     - Wide rustic boards (~38cm wide) with hand-hewn wobble and thin dark seams.
     - Cozy plaster generated when interior color is light plaster (Tier 3).
  3. Door:
     - 3 wide vertical wooden planks with thin dark seams (no white borders).
  4. Logs & Timbers:
     - Pure organic warped noise grain. No repeating sawteeth barcode stripes.
     - Soft cylindrical shading and warm amber chinking contact shadows.
"""

import os
import math
import bpy

def _get_texture_path(filename):
    """Resolve full path to packaged handpainted textures."""
    cur_file = os.path.abspath(__file__)
    pkg_dir = os.path.dirname(os.path.dirname(cur_file))
    p = os.path.join(pkg_dir, "textures", filename)
    if os.path.exists(p):
        return p
    base, ext = os.path.splitext(filename)
    alt_ext = ".png" if ext.lower() == ".jpg" else (".jpg" if ext.lower() == ".png" else None)
    if alt_ext:
        p_alt = os.path.join(pkg_dir, "textures", base + alt_ext)
        if os.path.exists(p_alt):
            return p_alt
    return None

def _load_image_texture(tree, filename, coord, loc_x=-800, loc_y=120, scale=(1.0, 1.0, 1.0), rotation=(0.0, 0.0, 0.0)):
    """Loads a packaged handpainted texture image and connects it via UV + Mapping node."""
    tex_path = _get_texture_path(filename)
    if not tex_path:
        return None
    img = bpy.data.images.get(filename)
    if img is None:
        try:
            img = bpy.data.images.load(tex_path)
        except Exception:
            return None
            
    mapping = tree.nodes.new("ShaderNodeMapping")
    mapping.location = (loc_x, loc_y)
    mapping.inputs["Scale"].default_value = scale
    if any(r != 0.0 for r in rotation):
        mapping.inputs["Rotation"].default_value = rotation
    tree.links.new(coord.outputs["UV"], mapping.inputs["Vector"])

    tex_node = tree.nodes.new("ShaderNodeTexImage")
    tex_node.location = (loc_x + 220, loc_y)
    tex_node.image = img
    tex_node.interpolation = 'Linear'
    tree.links.new(mapping.outputs["Vector"], tex_node.inputs["Vector"])
    return tex_node

# ---------------------------------------------------------------------------
# Material slot index constants for UE-compatible material reuse.
# ---------------------------------------------------------------------------
MAT_INDEX_STONE        = 0
MAT_INDEX_PLASTER      = 1
MAT_INDEX_PLASTER_EXT  = 1
MAT_INDEX_PLASTER_INT  = 1
MAT_INDEX_TIMBER       = 2
MAT_INDEX_TIMBER_FRAME = 2
MAT_INDEX_DOOR         = 2
MAT_INDEX_STAIRS       = 2
MAT_INDEX_RAILING      = 2
MAT_INDEX_WINDOW_FRAME = 2
MAT_INDEX_SHUTTER      = 2
MAT_INDEX_FLOOR        = 3
MAT_INDEX_SHINGLES     = 4
MAT_INDEX_GLASS        = 5
MAT_INDEX_IRON         = 6
MAT_INDEX_WOOD         = 7
MAT_INDEX_CUT_STONE    = 8
MAT_INDEX_LOG          = 9
MAT_INDEX_LOG_END      = 10
MAT_INDEX_PLASTER_BRICK = 11
MAT_INDEX_CLOCK_FACE    = 12
MAT_INDEX_BANNER        = 13
MAT_INDEX_TARGET        = 14
MAT_INDEX_HAY           = 15
MAT_INDEX_DIRT          = 16
MAT_INDEX_SIGN          = 17
MAT_INDEX_ROPE          = 18
MAT_INDEX_LANTERN       = 19
MAT_INDEX_TARP          = 20
MAT_INDEX_CLAY          = 21
MAT_INDEX_FABRIC_WHITE  = 22
MAT_INDEX_FABRIC_RED    = 23
MAT_INDEX_FABRIC_STITCHED = 24
MAT_INDEX_LEATHER       = 25
MAT_INDEX_BOOK_PAPER    = 26
MAT_INDEX_WAX           = 27
MAT_INDEX_LEATHER_2     = 28
MAT_INDEX_LEATHER_3     = 29
MAT_INDEX_RUG_1         = 30
MAT_INDEX_RUG_2         = 31
MAT_INDEX_RUG_3         = 32
MAT_INDEX_PLANT         = 33
MAT_INDEX_PUMPKIN       = 34
MAT_INDEX_BREAD         = 35
MAT_INDEX_UPHOLSTERY    = 36
MAT_INDEX_CLOTH_LINEN   = 37
MAT_INDEX_BOTTLE_GLASS  = 38
MAT_INDEX_PUMPKIN_STEM  = 39
MAT_INDEX_OPEN_BOOK     = 40
MAT_INDEX_WATER         = 41
MAT_INDEX_CLIFFS        = 42
MAT_INDEX_DUNGEON_WALL  = 43
MAT_INDEX_DUNGEON_FLOOR = 44
MAT_INDEX_DUNGEON_BEAM  = 45
MAT_INDEX_CANVAS        = 46
MAT_INDEX_FISH          = 47
MAT_INDEX_MEAT          = 48
MAT_INDEX_BREAD_FBX     = 49
MAT_INDEX_GOLD          = 50
MAT_INDEX_SILVER        = 51
MAT_INDEX_TERRACOTTA    = 52
MAT_INDEX_DRIFTWOOD     = 53
MAT_INDEX_ROUGH_STONE   = 54
MAT_INDEX_BONE          = 55
MAT_INDEX_PAINTED_PLANKS = 56
MAT_INDEX_PAINTED_PLANKS_BLUE = 57
MAT_INDEX_SALVAGED_PLANKS = 58
MAT_INDEX_COPPER = 59
MAT_INDEX_COAL = 60
MAT_INDEX_HAJFIN_TARP = 61


# ---------------------------------------------------------------------------
# Shared helpers
# ---------------------------------------------------------------------------

def _set_bsdf_input(bsdf, name, value):
    s = bsdf.inputs.get(name)
    if s is not None:
        s.default_value = value


def _mix_color(tree, blend_type='MULTIPLY', factor=1.0, loc=(0, 0)):
    """Robust helper for ShaderNodeMix with RGBA data_type in Blender 3.4 / 4.x / 5.x."""
    m = tree.nodes.new("ShaderNodeMix")
    m.data_type = 'RGBA'
    m.blend_type = blend_type
    m.location = loc
    fac_socket = next(i for i in m.inputs if i.identifier == 'Factor_Float')
    a_socket = next(i for i in m.inputs if i.identifier == 'A_Color')
    b_socket = next(i for i in m.inputs if i.identifier == 'B_Color')
    res_socket = next(o for o in m.outputs if o.identifier == 'Result_Color')
    if isinstance(factor, (int, float)):
        fac_socket.default_value = float(factor)
    return m, fac_socket, a_socket, b_socket, res_socket


def _apply_ao(tree, bsdf, color_socket, strength=0.52, distance=0.18):
    """Warm-amber AO crevice shadow embedded in Base Color -> bakes correctly."""
    if not hasattr(color_socket, "node"):
        _set_bsdf_input(bsdf, "Base Color", color_socket)
        return
    bx = color_socket.node.location.x + 80
    by = color_socket.node.location.y - 340

    ao = tree.nodes.new("ShaderNodeAmbientOcclusion")
    ao.location = (bx, by)
    ao.inputs["Distance"].default_value = distance
    try:
        ao.inputs["Samples"].default_value = 8
    except Exception:
        pass

    ramp = tree.nodes.new("ShaderNodeValToRGB")
    ramp.location = (bx + 220, by)
    ramp.color_ramp.interpolation = 'LINEAR'
    s = 1.0 - strength
    ramp.color_ramp.elements[0].color = (s, s * 0.84, s * 0.74, 1.0)
    ramp.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)
    tree.links.new(ao.outputs["AO"], ramp.inputs["Fac"])

    mul, _, a_sock, b_sock, res_sock = _mix_color(tree, blend_type='MULTIPLY', factor=1.0, loc=(bx + 440, by))
    tree.links.new(color_socket, a_sock)
    tree.links.new(ramp.outputs["Color"], b_sock)
    tree.links.new(res_sock, bsdf.inputs["Base Color"])


def _setup_pbr(tree, bsdf, out, roughness=1.0, metallic=0.0):
    _set_bsdf_input(bsdf, "Roughness", 1.0)
    _set_bsdf_input(bsdf, "Metallic", metallic)
    _set_bsdf_input(bsdf, "IOR", 1.0)
    for n in ("Specular IOR Level", "Specular"):
        _set_bsdf_input(bsdf, n, 0.0)
    tree.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])



def _tileable_noise(tree, coord, scale=4.0, detail=2.0, roughness=0.55, loc=(0, 0)):
    """Noise sampled on a UV torus so the pattern wraps perfectly at u/v = 0/1.

    Baking a normal 2D/3D noise into a texture leaves a hard seam where the tile
    repeats, which is very obvious on flat deck and wall surfaces.  Mapping the
    UV pair onto a 4D torus (cos/sin of both axes) makes the noise periodic in
    both directions, so the baked texture tiles seamlessly.
    """
    R = 1.0 / (2.0 * math.pi)
    sep = tree.nodes.new("ShaderNodeSeparateXYZ")
    sep.location = (loc[0], loc[1])
    tree.links.new(coord.outputs["UV"], sep.inputs["Vector"])

    def _mul(x, y, x_off):
        n = tree.nodes.new("ShaderNodeMath")
        n.operation = 'MULTIPLY'
        n.location = (x_off, loc[1] - 60 * y)
        if y == 0:
            tree.links.new(sep.outputs["X"], n.inputs[0])
        else:
            tree.links.new(sep.outputs["Y"], n.inputs[0])
        n.inputs[1].default_value = 2.0 * math.pi
        return n

    u_ang = _mul(None, 0, loc[0] + 160)
    v_ang = _mul(None, 1, loc[0] + 160)

    def _trig(node_in, op, x_off, y_off):
        n = tree.nodes.new("ShaderNodeMath")
        n.operation = op
        n.location = (x_off, y_off)
        tree.links.new(node_in.outputs[0], n.inputs[0])
        return n

    u_sin = _trig(u_ang, 'SINE', loc[0] + 320, loc[1] - 40)
    u_cos = _trig(u_ang, 'COSINE', loc[0] + 320, loc[1] + 60)
    v_sin = _trig(v_ang, 'SINE', loc[0] + 320, loc[1] - 220)
    v_cos = _trig(v_ang, 'COSINE', loc[0] + 320, loc[1] - 120)

    def _radius(node_io, x_off, y_off):
        n = tree.nodes.new("ShaderNodeMath")
        n.operation = 'MULTIPLY'
        n.location = (x_off, y_off)
        tree.links.new(node_io.outputs[0], n.inputs[0])
        n.inputs[1].default_value = R
        return n

    x_c = _radius(u_cos, loc[0] + 480, loc[1] + 60)
    y_c = _radius(u_sin, loc[0] + 480, loc[1] - 40)
    z_c = _radius(v_cos, loc[0] + 480, loc[1] - 120)
    w_c = _radius(v_sin, loc[0] + 480, loc[1] - 220)

    comb = tree.nodes.new("ShaderNodeCombineXYZ")
    comb.location = (loc[0] + 640, loc[1] + 20)
    tree.links.new(x_c.outputs[0], comb.inputs["X"])
    tree.links.new(y_c.outputs[0], comb.inputs["Y"])
    tree.links.new(z_c.outputs[0], comb.inputs["Z"])

    noise = tree.nodes.new("ShaderNodeTexNoise")
    noise.location = (loc[0] + 800, loc[1])
    noise.noise_dimensions = '4D'
    noise.inputs["Scale"].default_value = scale
    noise.inputs["Detail"].default_value = detail
    try:
        noise.inputs["Roughness"].default_value = roughness
    except Exception:
        pass
    tree.links.new(comb.outputs["Vector"], noise.inputs["Vector"])
    tree.links.new(w_c.outputs[0], noise.inputs["W"])
    return noise


def _warm_painterly_pass(tree, coord, color_socket, loc_x=460, loc_y=-260,
                         strength=0.16, scale=1.25):
    """Add broad, warm brush-like color variation without photoreal speckling.
    Uses torus-wrapped noise so it still tiles seamlessly once baked."""
    wash = _tileable_noise(tree, coord, scale=scale, detail=2.0, roughness=0.62,
                          loc=(loc_x, loc_y))

    wash_ramp = tree.nodes.new("ShaderNodeValToRGB")
    wash_ramp.location = (loc_x + 200, loc_y)
    wash_ramp.color_ramp.interpolation = 'EASE'
    wash_ramp.color_ramp.elements[0].color = (0.72, 0.58, 0.46, 1.0)
    wash_ramp.color_ramp.elements[1].color = (1.16, 1.05, 0.86, 1.0)
    tree.links.new(wash.outputs["Fac"], wash_ramp.inputs["Fac"])

    finish = tree.nodes.new("ShaderNodeMix")
    finish.data_type = 'RGBA'
    finish.blend_type = 'MULTIPLY'
    finish.location = (loc_x + 420, loc_y + 40)
    finish.inputs["Factor"].default_value = strength
    tree.links.new(color_socket, finish.inputs["A"])
    tree.links.new(wash_ramp.outputs["Color"], finish.inputs["B"])
    return finish.outputs["Result"]


def _anti_repetition_wash(tree, coord, color_socket, loc_x=460, loc_y=-260,
                          strength=0.10, scale=0.25):
    """Broad subtle painterly wash across large spans to break up tiling repetition.
    Torus-wrapped noise keeps the baked texture seamless."""
    wash = _tileable_noise(tree, coord, scale=scale, detail=1.5, roughness=0.50,
                          loc=(loc_x, loc_y))

    wash_ramp = tree.nodes.new("ShaderNodeValToRGB")
    wash_ramp.location = (loc_x + 200, loc_y)
    wash_ramp.color_ramp.interpolation = 'EASE'
    wash_ramp.color_ramp.elements[0].color = (0.86, 0.82, 0.78, 1.0)
    wash_ramp.color_ramp.elements[1].color = (1.08, 1.06, 1.02, 1.0)
    tree.links.new(wash.outputs["Fac"], wash_ramp.inputs["Fac"])

    finish = tree.nodes.new("ShaderNodeMix")
    finish.data_type = 'RGBA'
    finish.blend_type = 'MULTIPLY'
    finish.location = (loc_x + 420, loc_y + 40)
    finish.inputs["Factor"].default_value = strength
    tree.links.new(color_socket, finish.inputs["A"])
    tree.links.new(wash_ramp.outputs["Color"], finish.inputs["B"])
    return finish.outputs["Result"]


def _new_mat(name):
    m = bpy.data.materials.get(name)
    if m is None:
        m = bpy.data.materials.new(name=name)
    m.use_nodes = True
    t = m.node_tree
    t.nodes.clear()
    return m, t


def _out_bsdf(tree, loc_x=1200):
    out = tree.nodes.new("ShaderNodeOutputMaterial")
    out.location = (loc_x + 200, 0)
    bsdf = tree.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.location = (loc_x, 0)
    return out, bsdf


def _coord(tree, loc_x=-1400):
    c = tree.nodes.new("ShaderNodeTexCoord")
    c.location = (loc_x, 0)
    return c


# ---------------------------------------------------------------------------
# Organic Wood Grain (UV-based, warped, longitudinally stretched)
# ---------------------------------------------------------------------------

def _wood_grain_nodes(tree, coord, loc_x=-950,
                      scale_u=1.2, scale_v=0.06, warp_amount=0.25,
                      color_dark=(0.14, 0.08, 0.04, 1.0),
                      color_mid=(0.38, 0.22, 0.12, 1.0),
                      color_light=(0.60, 0.38, 0.20, 1.0)):
    """
    Organic handpainted wood grain:
    Uses length-aligned UV coordinates (V along length, U across width/circumference).
    Uses warped longitudinally-stretched procedural noise so wood grain meanders
    and curves organically without ANY straight ruler lines or barcode stripes.
    """
    # 1. Coordinate Warp for organic hand-carved flow (eliminates straight lines)
    warp_noise = tree.nodes.new("ShaderNodeTexNoise")
    warp_noise.location = (loc_x, 140)
    warp_noise.inputs["Scale"].default_value = 1.5
    warp_noise.inputs["Detail"].default_value = 2.0
    try:
        warp_noise.inputs["Roughness"].default_value = 0.50
    except Exception:
        pass
    tree.links.new(coord.outputs["UV"], warp_noise.inputs["Vector"])

    warp_mix = tree.nodes.new("ShaderNodeMix")
    warp_mix.data_type = 'VECTOR'
    warp_mix.location = (loc_x + 200, 100)
    warp_mix.inputs["Factor"].default_value = warp_amount
    tree.links.new(coord.outputs["UV"], warp_mix.inputs["A"])
    tree.links.new(warp_noise.outputs["Color"], warp_mix.inputs["B"])

    # 2. Longitudinal grain mapping (stretched along V / length)
    grain_map = tree.nodes.new("ShaderNodeMapping")
    grain_map.location = (loc_x + 380, 100)
    grain_map.inputs["Scale"].default_value = (scale_u, scale_v, 1.0)
    tree.links.new(warp_mix.outputs["Result"], grain_map.inputs["Vector"])

    # 3. Organic grain noise: creates flowing wood fibers and loops
    grain_noise = tree.nodes.new("ShaderNodeTexNoise")
    grain_noise.location = (loc_x + 580, 100)
    grain_noise.inputs["Scale"].default_value = 2.5
    grain_noise.inputs["Detail"].default_value = 2.5
    try:
        grain_noise.inputs["Roughness"].default_value = 0.55
    except Exception:
        pass
    tree.links.new(grain_map.outputs["Vector"], grain_noise.inputs["Vector"])

    # 4. Secondary soft fiber noise (stretched along grain, warm painterly accents)
    fiber_noise = tree.nodes.new("ShaderNodeTexNoise")
    fiber_noise.location = (loc_x + 580, -120)
    fiber_noise.inputs["Scale"].default_value = 5.0
    fiber_noise.inputs["Detail"].default_value = 1.5
    try:
        fiber_noise.inputs["Roughness"].default_value = 0.40
    except Exception:
        pass
    tree.links.new(grain_map.outputs["Vector"], fiber_noise.inputs["Vector"])

    # Blend primary noise + fiber noise
    blend = tree.nodes.new("ShaderNodeMix")
    blend.data_type = 'FLOAT'
    blend.location = (loc_x + 780, 40)
    blend.inputs["Factor"].default_value = 0.35
    tree.links.new(grain_noise.outputs["Fac"], blend.inputs[2])
    tree.links.new(fiber_noise.outputs["Fac"], blend.inputs[3])

    # 5. Handpainted warm color ramp
    ramp = tree.nodes.new("ShaderNodeValToRGB")
    ramp.location = (loc_x + 980, 40)
    ramp.color_ramp.interpolation = 'LINEAR'
    ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[0].color = color_dark
    el_m = ramp.color_ramp.elements.new(0.46)
    el_m.color = color_mid
    ramp.color_ramp.elements[1].position = 1.0
    ramp.color_ramp.elements[1].color = color_light
    tree.links.new(blend.outputs["Result"], ramp.inputs["Fac"])

    return ramp.outputs["Color"]


# ---------------------------------------------------------------------------
# 0. Stone — Mud Stone (T1), Squared Fieldstone (T2), Ashlar Masonry (T3)
# ---------------------------------------------------------------------------

def create_stylized_stone(name="M_Building_Stone", color=None, tier='TIER_3'):
    """
    Hand-painted stone and masonry shaders across the 3 progression tiers:
    - Tier 1: Mud Stone & Rounded Boulder-like Fieldstone with thick dark corner AO.
    - Tier 2: Squared Fieldstone with blocky rounded ashlar stones and thick clay-like mortar joints.
    - Tier 3: Clean-cut Ashlar Stone blocks with tight, precise joints in rich sandy-tan / pale gold.
    """
    mat, tree = _new_mat(name)
    out, bsdf = _out_bsdf(tree, loc_x=1200)
    c = _coord(tree, loc_x=-1000)

    if tier == 'TIER_1':
        default_clr = (0.58, 0.48, 0.40, 1.0)
        c_use = color or default_clr
        tex_node = _load_image_texture(tree, "mud_fieldstone_diffuse.png", c, loc_x=-720, loc_y=100, scale=(0.34, 0.34, 1.0))
        if tex_node is None:
            tex_node = _load_image_texture(tree, "stone_wall_diffuse.jpg", c, loc_x=-720, loc_y=100, scale=(0.91, 1.19, 1.0))
        if tex_node is not None:
            tint = tree.nodes.new("ShaderNodeMix")
            tint.data_type = 'RGBA'
            tint.blend_type = 'MULTIPLY'
            tint.location = (-350, 100)
            tint.inputs["Factor"].default_value = 0.20
        if tex_node is not None:
            tint = tree.nodes.new("ShaderNodeMix")
            tint.data_type = 'RGBA'
            tint.blend_type = 'MULTIPLY'
            tint.location = (-350, 100)
            tint.inputs["Factor"].default_value = 0.20
            tree.links.new(tex_node.outputs["Color"], tint.inputs["A"])
            tint.inputs["B"].default_value = c_use
            painted = _warm_painterly_pass(tree, c, tint.outputs["Result"], loc_x=-100, loc_y=-210, strength=0.08, scale=1.2)
            macro = _anti_repetition_wash(tree, c, painted, loc_x=160, loc_y=-210, strength=0.12, scale=0.30)
            _apply_ao(tree, bsdf, macro, strength=0.72, distance=0.22)
            _setup_pbr(tree, bsdf, out, roughness=0.92, metallic=0.0)

            bump = tree.nodes.new("ShaderNodeBump")
            bump.location = (600, -210)
            bump.inputs["Strength"].default_value = 0.28
            bump.inputs["Distance"].default_value = 0.04
            tree.links.new(tex_node.outputs["Color"], bump.inputs["Height"])
            tree.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
            return mat

        # Procedural Mud Stone Fallback
        voronoi = tree.nodes.new("ShaderNodeTexVoronoi")
        voronoi.location = (-720, 100)
        voronoi.feature = 'DISTANCE_TO_EDGE'
        voronoi.inputs["Scale"].default_value = 1.4
        tree.links.new(c.outputs["UV"], voronoi.inputs["Vector"])

        ramp = tree.nodes.new("ShaderNodeValToRGB")
        ramp.location = (-460, 100)
        ramp.color_ramp.interpolation = 'LINEAR'
        ramp.color_ramp.elements[0].position = 0.0
        ramp.color_ramp.elements[0].color = (0.28, 0.18, 0.12, 1.0)  # dark mud mortar
        el_c = ramp.color_ramp.elements.new(0.20)
        el_c.color = (0.64, 0.46, 0.32, 1.0)  # warm clay tan
        ramp.color_ramp.elements[1].position = 0.55
        ramp.color_ramp.elements[1].color = (0.52, 0.48, 0.56, 1.0)  # soft purplish grey stone
        tree.links.new(voronoi.outputs["Distance"], ramp.inputs["Fac"])

        painted = _warm_painterly_pass(tree, c, ramp.outputs["Color"], loc_x=-120, loc_y=-210, strength=0.10, scale=1.2)
        macro = _anti_repetition_wash(tree, c, painted, loc_x=140, loc_y=-210, strength=0.12, scale=0.30)
        _apply_ao(tree, bsdf, macro, strength=0.72, distance=0.22)
        _setup_pbr(tree, bsdf, out, roughness=0.92)
        return mat

    elif tier == 'TIER_2':
        default_clr = (0.50, 0.52, 0.54, 1.0)
        c_use = color or default_clr
        tex_node = _load_image_texture(tree, "squared_fieldstone_diffuse.png", c, loc_x=-720, loc_y=100, scale=(0.57, 0.60, 1.0))
        if tex_node is None:
            tex_node = _load_image_texture(tree, "stone_wall_diffuse.jpg", c, loc_x=-720, loc_y=100, scale=(0.91, 1.19, 1.0))
        if tex_node is not None:
            tint = tree.nodes.new("ShaderNodeMix")
            tint.data_type = 'RGBA'
            tint.blend_type = 'MULTIPLY'
            tint.location = (-350, 100)
            tint.inputs["Factor"].default_value = 0.22
            tree.links.new(tex_node.outputs["Color"], tint.inputs["A"])
            tint.inputs["B"].default_value = c_use
            painted = _warm_painterly_pass(tree, c, tint.outputs["Result"], loc_x=-100, loc_y=-210, strength=0.08, scale=1.3)
            macro = _anti_repetition_wash(tree, c, painted, loc_x=160, loc_y=-210, strength=0.10, scale=0.35)
            _apply_ao(tree, bsdf, macro, strength=0.60, distance=0.18)
            _setup_pbr(tree, bsdf, out, roughness=0.82, metallic=0.0)

            bump = tree.nodes.new("ShaderNodeBump")
            bump.location = (600, -210)
            bump.inputs["Strength"].default_value = 0.22
            bump.inputs["Distance"].default_value = 0.03
            tree.links.new(tex_node.outputs["Color"], bump.inputs["Height"])
            tree.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
            return mat

        # Procedural Squared Fieldstone Fallback (bricks normalized to the
        # 0.22 x 0.14 m ashlar canonical size: explicit Width/Row at Scale 1.2)
        brick = tree.nodes.new("ShaderNodeTexBrick")
        brick.location = (-720, 100)
        brick.inputs["Scale"].default_value = 1.2
        brick.inputs["Brick Width"].default_value = 0.26
        brick.inputs["Row Height"].default_value = 0.17
        brick.inputs["Mortar Size"].default_value = 0.025
        brick.inputs["Color1"].default_value = (0.42, 0.46, 0.50, 1.0)  # cool slate
        brick.inputs["Color2"].default_value = (0.56, 0.53, 0.48, 1.0)  # warm grey
        brick.inputs["Mortar"].default_value = (0.24, 0.22, 0.20, 1.0)  # dark mortar
        tree.links.new(c.outputs["UV"], brick.inputs[0])

        painted = _warm_painterly_pass(tree, c, brick.outputs["Color"], loc_x=-120, loc_y=-210, strength=0.10, scale=1.3)
        macro = _anti_repetition_wash(tree, c, painted, loc_x=140, loc_y=-210, strength=0.10, scale=0.35)
        _apply_ao(tree, bsdf, macro, strength=0.60, distance=0.18)
        _setup_pbr(tree, bsdf, out, roughness=0.82)
        return mat

    else:  # TIER_3
        default_clr = (0.76, 0.68, 0.54, 1.0)
        c_use = color or default_clr
        tex_node = _load_image_texture(tree, "ashlar_stone_diffuse.png", c, loc_x=-720, loc_y=100, scale=(0.20, 0.20, 1.0))
        if tex_node is None:
            tex_node = _load_image_texture(tree, "cut_stone_diffuse.jpg", c, loc_x=-720, loc_y=100, scale=(0.20, 0.20, 1.0))
        if tex_node is not None:
            tint = tree.nodes.new("ShaderNodeMix")
            tint.data_type = 'RGBA'
            tint.blend_type = 'MULTIPLY'
            tint.location = (-350, 100)
            tint.inputs["Factor"].default_value = 0.18
            tree.links.new(tex_node.outputs["Color"], tint.inputs["A"])
            tint.inputs["B"].default_value = c_use
            painted = _warm_painterly_pass(tree, c, tint.outputs["Result"], loc_x=-100, loc_y=-210, strength=0.06, scale=1.3)
            macro = _anti_repetition_wash(tree, c, painted, loc_x=160, loc_y=-210, strength=0.08, scale=0.40)
            _apply_ao(tree, bsdf, macro, strength=0.48, distance=0.14)
            _setup_pbr(tree, bsdf, out, roughness=0.68, metallic=0.0)

            bump = tree.nodes.new("ShaderNodeBump")
            bump.location = (600, -210)
            bump.inputs["Strength"].default_value = 0.24
            bump.inputs["Distance"].default_value = 0.03
            tree.links.new(tex_node.outputs["Color"], bump.inputs["Height"])
            tree.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
            return mat

        # Procedural Ashlar Stone Fallback (explicit Width/Row so fallback
        # bricks match the 0.22 x 0.14 m image bricks instead of the node
        # defaults, which render twice as large)
        brick = tree.nodes.new("ShaderNodeTexBrick")
        brick.location = (-720, 100)
        brick.inputs["Scale"].default_value = 1.0
        brick.inputs["Brick Width"].default_value = 0.22
        brick.inputs["Row Height"].default_value = 0.14
        brick.inputs["Mortar Size"].default_value = 0.008
        brick.inputs["Color1"].default_value = (c_use[0] * 0.95, c_use[1] * 0.95, c_use[2] * 0.92, 1.0)
        brick.inputs["Color2"].default_value = (min(1.0, c_use[0] * 1.08), min(1.0, c_use[1] * 1.06), min(1.0, c_use[2] * 1.02), 1.0)
        brick.inputs["Mortar"].default_value = (0.35, 0.32, 0.28, 1.0)
        tree.links.new(c.outputs["UV"], brick.inputs[0])

        painted = _warm_painterly_pass(tree, c, brick.outputs["Color"], loc_x=-120, loc_y=-210, strength=0.08, scale=1.3)
        macro = _anti_repetition_wash(tree, c, painted, loc_x=140, loc_y=-210, strength=0.08, scale=0.40)
        _apply_ao(tree, bsdf, macro, strength=0.48, distance=0.14)
        _setup_pbr(tree, bsdf, out, roughness=0.65)
        return mat


def create_stylized_cliffs(name="M_Building_Cliffs"):
    """
    Stylized bedrock cliff and mountain massif material for castle terraced foundations:
    Layered horizontal rock strata, rugged weathered crag tones (slate, granite, and warm earthen fissures).
    """
    mat, tree = _new_mat(name)
    out, bsdf = _out_bsdf(tree, loc_x=1200)
    c = _coord(tree, loc_x=-1000)

    # 1. Stratified mapping: stretched horizontally (X, Y) relative to Z
    mapping = tree.nodes.new("ShaderNodeMapping")
    mapping.location = (-800, 100)
    mapping.inputs["Scale"].default_value = (0.35, 0.35, 1.8)
    tree.links.new(c.outputs["UV"], mapping.inputs["Vector"])

    # 2. Primary rock strata noise
    noise1 = tree.nodes.new("ShaderNodeTexNoise")
    noise1.location = (-600, 100)
    noise1.inputs["Scale"].default_value = 1.6
    noise1.inputs["Detail"].default_value = 2.5
    try:
        noise1.inputs["Roughness"].default_value = 0.65
    except Exception:
        pass
    tree.links.new(mapping.outputs["Vector"], noise1.inputs["Vector"])

    # 3. Secondary fine rock crag noise
    noise2 = tree.nodes.new("ShaderNodeTexNoise")
    noise2.location = (-600, -120)
    noise2.inputs["Scale"].default_value = 4.2
    noise2.inputs["Detail"].default_value = 1.8
    try:
        noise2.inputs["Roughness"].default_value = 0.50
    except Exception:
        pass
    tree.links.new(c.outputs["UV"], noise2.inputs["Vector"])

    # Blend primary + secondary
    mix_fac = tree.nodes.new("ShaderNodeMix")
    mix_fac.data_type = 'FLOAT'
    mix_fac.location = (-400, 40)
    mix_fac.inputs["Factor"].default_value = 0.30
    tree.links.new(noise1.outputs["Fac"], mix_fac.inputs[2])
    tree.links.new(noise2.outputs["Fac"], mix_fac.inputs[3])

    # 4. Color ramp: dark slate fissures, weathered granite, warm earth
    ramp = tree.nodes.new("ShaderNodeValToRGB")
    ramp.location = (-200, 40)
    ramp.color_ramp.interpolation = 'LINEAR'
    ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[0].color = (0.13, 0.13, 0.15, 1.0)
    el1 = ramp.color_ramp.elements.new(0.35)
    el1.color = (0.20, 0.20, 0.22, 1.0)
    el2 = ramp.color_ramp.elements.new(0.68)
    el2.color = (0.28, 0.28, 0.29, 1.0)
    ramp.color_ramp.elements[1].position = 1.0
    ramp.color_ramp.elements[1].color = (0.36, 0.37, 0.38, 1.0)
    tree.links.new(mix_fac.outputs["Result"], ramp.inputs["Fac"])

    painted = _warm_painterly_pass(tree, c, ramp.outputs["Color"], loc_x=20, loc_y=-210, strength=0.08, scale=1.0)
    macro = _anti_repetition_wash(tree, c, painted, loc_x=240, loc_y=-210, strength=0.15, scale=0.20)
    _apply_ao(tree, bsdf, macro, strength=0.65, distance=0.35)
    _setup_pbr(tree, bsdf, out, roughness=0.88, metallic=0.0)

    # Bump map for crag relief
    bump = tree.nodes.new("ShaderNodeBump")
    bump.location = (600, -210)
    bump.inputs["Strength"].default_value = 0.35
    bump.inputs["Distance"].default_value = 0.05
    tree.links.new(mix_fac.outputs["Result"], bump.inputs["Height"])
    tree.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    return mat


def create_dungeon_material(name, filenames, tint, scale, roughness=0.9, bump=0.5):
    """Dark undercroft surface. Uses the first packaged texture found in ``filenames``
    (drop a dedicated file such as dungeon_wall_diffuse.jpg into textures/ to override
    the fallback), multiplied by ``tint`` and given a little bump relief."""
    mat, tree = _new_mat(name)
    out, bsdf = _out_bsdf(tree, loc_x=1000)
    c = _coord(tree, loc_x=-900)
    tex = None
    for fn in filenames:
        tex = _load_image_texture(tree, fn, c, loc_x=-660, loc_y=100, scale=scale)
        if tex is not None:
            break
    if tex is None:
        _set_bsdf_input(bsdf, "Base Color", tint)
        _set_bsdf_input(bsdf, "Roughness", 1.0)
        _set_bsdf_input(bsdf, "IOR", 1.0)
        tree.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
        return mat
    mix = tree.nodes.new("ShaderNodeMix")
    mix.data_type = 'RGBA'
    mix.blend_type = 'MULTIPLY'
    mix.location = (-200, 100)
    mix.inputs["Factor"].default_value = 0.85
    tree.links.new(tex.outputs["Color"], mix.inputs["A"])
    mix.inputs["B"].default_value = tint
    _apply_ao(tree, bsdf, mix.outputs["Result"], strength=0.6, distance=0.2)
    _setup_pbr(tree, bsdf, out, roughness=roughness)
    b = tree.nodes.new("ShaderNodeBump")
    b.location = (600, -210)
    b.inputs["Strength"].default_value = bump
    b.inputs["Distance"].default_value = 0.03
    tree.links.new(tex.outputs["Color"], b.inputs["Height"])
    tree.links.new(b.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def create_stylized_cut_stone(name="M_Building_Cut_Stone", color=None, tier='TIER_3'):
    """
    Cozy smooth architectural cut stone, door steps, thresholds, and window sills across the 3 tiers.
    """
    mat, tree = _new_mat(name)
    out, bsdf = _out_bsdf(tree, loc_x=1000)
    c = _coord(tree, loc_x=-900)

    # Cut stone always uses the smooth cut_stone_diffuse.jpg (never the brick
    # textures) so arches, sills and steps read as smooth dressed stone.
    # Smooth grain runs at 1.0/m on every tier so sills/steps match walls.
    if tier == 'TIER_1':
        c_use = color or (0.64, 0.54, 0.44, 1.0)
        tex_node = _load_image_texture(tree, "cut_stone_diffuse.jpg", c, loc_x=-660, loc_y=100, scale=(1.0, 1.0, 1.0))
        if tex_node is None:
            tex_node = _load_image_texture(tree, "mud_fieldstone_diffuse.png", c, loc_x=-660, loc_y=100, scale=(0.34, 0.34, 1.0))
        rough = 0.90
    elif tier == 'TIER_2':
        c_use = color or (0.68, 0.66, 0.62, 1.0)
        tex_node = _load_image_texture(tree, "cut_stone_diffuse.jpg", c, loc_x=-660, loc_y=100, scale=(1.0, 1.0, 1.0))
        if tex_node is None:
            tex_node = _load_image_texture(tree, "squared_fieldstone_diffuse.png", c, loc_x=-660, loc_y=100, scale=(0.57, 0.60, 1.0))
        rough = 0.80
    else:
        c_use = color or (0.78, 0.72, 0.60, 1.0)
        tex_node = _load_image_texture(tree, "cut_stone_diffuse.jpg", c, loc_x=-660, loc_y=100, scale=(1.0, 1.0, 1.0))
        if tex_node is None:
            tex_node = _load_image_texture(tree, "ashlar_stone_diffuse.png", c, loc_x=-660, loc_y=100, scale=(0.45, 0.45, 1.0))
        rough = 0.65

    if tex_node is not None:
        tint = tree.nodes.new("ShaderNodeMix")
        tint.data_type = 'RGBA'
        tint.blend_type = 'MULTIPLY'
        tint.location = (-200, 100)
        tint.inputs["Factor"].default_value = 0.20
        tree.links.new(tex_node.outputs["Color"], tint.inputs["A"])
        tint.inputs["B"].default_value = c_use
        painted = _warm_painterly_pass(tree, c, tint.outputs["Result"], loc_x=60, loc_y=-210, strength=0.08, scale=1.3)
        _apply_ao(tree, bsdf, painted, strength=0.50, distance=0.15)
        _setup_pbr(tree, bsdf, out, roughness=rough)
        return mat

    _set_bsdf_input(bsdf, "Base Color", c_use)
    _set_bsdf_input(bsdf, "Roughness", 1.0)
    _set_bsdf_input(bsdf, "IOR", 1.0)
    tree.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


# ---------------------------------------------------------------------------
# 1. Plaster EXT — Warm stucco with localized exposed clay brick accents
# ---------------------------------------------------------------------------

def create_stylized_plaster(name="M_Building_Plaster", color=None, is_interior=False, tier='TIER_3'):
    """
    Plaster and wall infill across the 3 tiers:
    - Tier 1: Wattle and Daub — Lumpy pillow-soft plaster panels with exposed wooden wicker sticks
              and branches poking through, warm clay tans, muddy oranges, and thick dark corner AO.
    - Tier 2: Fachwerk Stucco Panels — Warm creamy off-white or butter-yellow stucco panels framed
              by structural timber beams.
    - Tier 3: Smooth Ivory Stucco — Flawlessly smooth creamy white / brilliant clean ivory stucco
              on overhangs with subtle, elegant shading.
    """
    if name == "M_Building_Plaster" and tier == 'TIER_1':
        name = "M_Building_WattleDaub"
    mat, tree = _new_mat(name)
    out, bsdf = _out_bsdf(tree, loc_x=1400)
    c = _coord(tree, loc_x=-1100)

    if tier == 'TIER_1':
        default_clr = (0.84, 0.68, 0.48, 1.0)
        c_use = color or default_clr
        tex_node = _load_image_texture(tree, "wattle_daub_diffuse.png", c, loc_x=-760, loc_y=100, scale=(0.50, 0.50, 1.0))
        if tex_node is None:
            tex_node = _load_image_texture(tree, "plaster_wall_diffuse.jpg", c, loc_x=-760, loc_y=100, scale=(0.45, 0.45, 1.0))
        rough = 0.94
        ao_str = 0.40 if is_interior else 0.68
        ao_dist = 0.20
    elif tier == 'TIER_2':
        default_clr = (0.95, 0.90, 0.78, 1.0)
        c_use = color or default_clr
        tex_node = _load_image_texture(tree, "plaster_wall_diffuse.jpg", c, loc_x=-760, loc_y=100, scale=(0.45, 0.45, 1.0))
        rough = 0.84
        ao_str = 0.35 if is_interior else 0.50
        ao_dist = 0.16
    else:  # TIER_3
        default_clr = (0.96, 0.95, 0.92, 1.0)
        c_use = color or default_clr
        tex_node = _load_image_texture(tree, "plaster_wall_diffuse.jpg", c, loc_x=-760, loc_y=100, scale=(0.45, 0.45, 1.0))
        rough = 0.68
        ao_str = 0.30 if is_interior else 0.38
        ao_dist = 0.14

    if tex_node is not None:
        tint = tree.nodes.new("ShaderNodeMix")
        tint.data_type = 'RGBA'
        tint.blend_type = 'MULTIPLY'
        tint.location = (-350, 100)
        tint.inputs["Factor"].default_value = 0.18
        tree.links.new(tex_node.outputs["Color"], tint.inputs["A"])
        tint.inputs["B"].default_value = c_use
        painted = _warm_painterly_pass(tree, c, tint.outputs["Result"], loc_x=-100, loc_y=-210,
                                       strength=0.08 if is_interior else 0.14, scale=1.35)
        macro_str = 0.14 if tier == 'TIER_1' else 0.08
        macro_scale = 0.22 if tier == 'TIER_1' else 0.30
        macro = _anti_repetition_wash(tree, c, painted, loc_x=160, loc_y=-210, strength=macro_str, scale=macro_scale)
        _apply_ao(tree, bsdf, macro, strength=ao_str, distance=ao_dist)
        _setup_pbr(tree, bsdf, out, roughness=rough)

        if tier == 'TIER_1':
            bump = tree.nodes.new("ShaderNodeBump")
            bump.location = (600, -210)
            bump.inputs["Strength"].default_value = 0.25
            bump.inputs["Distance"].default_value = 0.03
            tree.links.new(tex_node.outputs["Color"], bump.inputs["Height"])
            tree.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

        return mat

    # Procedural Fallback
    mult = 1.05 if is_interior else 1.0
    c_shadow = (c_use[0] * 0.66, c_use[1] * 0.58, c_use[2] * 0.50, 1.0)
    c_base   = (min(1.0, c_use[0] * mult), min(1.0, c_use[1] * mult), min(1.0, c_use[2] * mult), 1.0)
    c_bright = (min(1.0, c_use[0] * 1.10), min(1.0, c_use[1] * 1.06), min(1.0, c_use[2] * 1.02), 1.0)

    brush_noise = tree.nodes.new("ShaderNodeTexNoise")
    brush_noise.location = (-900, 100)
    brush_noise.inputs["Scale"].default_value = 4.0
    brush_noise.inputs["Detail"].default_value = 2.0
    try:
        brush_noise.inputs["Roughness"].default_value = 0.55
    except Exception:
        pass
    tree.links.new(c.outputs["UV"], brush_noise.inputs["Vector"])

    plaster_ramp = tree.nodes.new("ShaderNodeValToRGB")
    plaster_ramp.location = (-660, 100)
    plaster_ramp.color_ramp.interpolation = 'LINEAR'
    plaster_ramp.color_ramp.elements[0].position = 0.0
    plaster_ramp.color_ramp.elements[0].color = c_shadow
    el_m = plaster_ramp.color_ramp.elements.new(0.45)
    el_m.color = c_base
    plaster_ramp.color_ramp.elements[1].position = 1.0
    plaster_ramp.color_ramp.elements[1].color = c_bright
    tree.links.new(brush_noise.outputs["Fac"], plaster_ramp.inputs["Fac"])

    painted = _warm_painterly_pass(tree, c, plaster_ramp.outputs["Color"], loc_x=-100, loc_y=-210,
                                   strength=0.10 if is_interior else 0.16, scale=1.35)
    macro = _anti_repetition_wash(tree, c, painted, loc_x=160, loc_y=-210, strength=0.08, scale=0.30)
    _apply_ao(tree, bsdf, macro, strength=ao_str, distance=ao_dist)
    _setup_pbr(tree, bsdf, out, roughness=rough)
    return mat


# ---------------------------------------------------------------------------
# 1b. Plaster with Exposed Terracotta Bricks (Matching Stucco + Organic Chipped Rim)
# ---------------------------------------------------------------------------

def create_stylized_plaster_brick(name="M_Building_Plaster_Brick", color=(0.93, 0.88, 0.82, 1.0), frequency=0.25):
    """
    Stylized Stucco with Exposed Handpainted Terracotta Clay Bricks:
    Matches M_Building_Plaster perfectly in color, texture, and tone, but features
    organic jagged chipped-away stucco revealing warm handpainted terracotta bricks underneath,
    complete with dark crevice shadow along the broken edge and subtle chalky plaster rim.
    frequency: Controls how much brick is exposed across stucco walls (0.0 to 1.0).
    """
    mat, tree = _new_mat(name)
    out, bsdf = _out_bsdf(tree, loc_x=2200)
    c = _coord(tree, loc_x=-1700)

    # 1. Base Plaster Layer (identical density to M_Building_Plaster)
    tex_node = _load_image_texture(tree, "plaster_wall_diffuse.jpg", c, loc_x=-1400, loc_y=300, scale=(0.45, 0.45, 1.0))
    if tex_node is not None:
        tint = tree.nodes.new("ShaderNodeMix")
        tint.data_type = 'RGBA'
        tint.blend_type = 'MULTIPLY'
        tint.location = (-1100, 300)
        tint.inputs["Factor"].default_value = 0.25
        tree.links.new(tex_node.outputs["Color"], tint.inputs["A"])
        tint.inputs["B"].default_value = color
        base_plaster_color = tint.outputs["Result"]
    else:
        brush_noise = tree.nodes.new("ShaderNodeTexNoise")
        brush_noise.location = (-1400, 300)
        brush_noise.inputs["Scale"].default_value = 1.8
        brush_noise.inputs["Detail"].default_value = 2.0
        try:
            brush_noise.inputs["Roughness"].default_value = 0.55
        except Exception:
            pass
        tree.links.new(c.outputs["UV"], brush_noise.inputs["Vector"])

        c_shadow = (color[0] * 0.66, color[1] * 0.58, color[2] * 0.50, 1.0)
        c_base   = (color[0], color[1], color[2], 1.0)
        c_bright = (min(1.0, color[0] * 1.10), min(1.0, color[1] * 1.06), min(1.0, color[2] * 1.02), 1.0)

        plaster_ramp = tree.nodes.new("ShaderNodeValToRGB")
        plaster_ramp.location = (-1100, 300)
        plaster_ramp.color_ramp.interpolation = 'LINEAR'
        plaster_ramp.color_ramp.elements[0].position = 0.0
        plaster_ramp.color_ramp.elements[0].color = c_shadow
        el_m = plaster_ramp.color_ramp.elements.new(0.45)
        el_m.color = c_base
        plaster_ramp.color_ramp.elements[1].position = 1.0
        plaster_ramp.color_ramp.elements[1].color = c_bright
        tree.links.new(brush_noise.outputs["Fac"], plaster_ramp.inputs["Fac"])
        base_plaster_color = plaster_ramp.outputs["Color"]

    # 2. Exposed Handpainted Terracotta Clay Bricks (normalized to the
    # 0.22 x 0.14 m canonical brick: the 4.5 x 8 tile maps to 0.99 x 1.12 m)
    brick_tex = _load_image_texture(tree, "terracotta_brick_diffuse.jpg", c, loc_x=-1100, loc_y=-200, scale=(1.01, 0.89, 1.0))
    brick = None
    if brick_tex is not None:
        final_brick_color = brick_tex.outputs["Color"]
    else:
        brick_map = tree.nodes.new("ShaderNodeMapping")
        brick_map.location = (-1400, -200)
        brick_map.inputs["Scale"].default_value = (1.0, 1.0, 1.0)
        tree.links.new(c.outputs["UV"], brick_map.inputs["Vector"])

        brick = tree.nodes.new("ShaderNodeTexBrick")
        brick.location = (-1100, -200)
        try:
            brick.offset = 0.50
        except Exception:
            pass
        for k, v in [
            ("Color1", (0.64, 0.26, 0.14, 1.0)),      # Rich burnt terracotta red
            ("Color2", (0.50, 0.19, 0.10, 1.0)),      # Dark aged clay umber
            ("Mortar", (0.54, 0.50, 0.44, 1.0)),      # Weathered dark-grey mortar
            ("Scale", 1.0),
            ("Mortar Size", 0.018),
            ("Mortar Smooth", 0.20),
            ("Bias", 0.10),
            ("Brick Width", 0.22),
            ("Row Height", 0.14),
        ]:
            if k in brick.inputs:
                brick.inputs[k].default_value = v
        tree.links.new(brick_map.outputs["Vector"], brick.inputs[0])

        brick_noise = tree.nodes.new("ShaderNodeTexNoise")
        brick_noise.location = (-1100, -500)
        brick_noise.inputs["Scale"].default_value = 10.0
        brick_noise.inputs["Detail"].default_value = 3.0
        tree.links.new(c.outputs["UV"], brick_noise.inputs["Vector"])

        brick_mod = tree.nodes.new("ShaderNodeMix")
        brick_mod.data_type = 'RGBA'
        brick_mod.blend_type = 'OVERLAY'
        brick_mod.location = (-850, -250)
        brick_mod.inputs["Factor"].default_value = 0.35
        tree.links.new(brick.outputs["Color"], brick_mod.inputs["A"])
        tree.links.new(brick_noise.outputs["Color"], brick_mod.inputs["B"])
        final_brick_color = brick_mod.outputs["Result"]

    # 3. Organic Chipped-Plaster Breakout Mask (Concentrated corner/isolated cluster in 3D Object Space)
    # Low-frequency macro noise creates sparse broad zones (concentrated on 1-2 corners or wall flanks across the entire building).
    # Object-space (not UV) so the mask does not repeat per wall and stays clustered like the reference.
    cluster_noise = tree.nodes.new("ShaderNodeTexNoise")
    cluster_noise.location = (-1400, -800)
    cluster_noise.inputs["Scale"].default_value = 0.24
    cluster_noise.inputs["Detail"].default_value = 1.5
    try:
        cluster_noise.inputs["Roughness"].default_value = 0.35
    except Exception:
        pass
    tree.links.new(c.outputs["Object"], cluster_noise.inputs["Vector"])

    # High-frequency jagged crack noise for authentic organic chipped plaster boundary edges
    crack_noise = tree.nodes.new("ShaderNodeTexNoise")
    crack_noise.location = (-1100, -800)
    crack_noise.inputs["Scale"].default_value = 3.2
    crack_noise.inputs["Detail"].default_value = 3.5
    try:
        crack_noise.inputs["Roughness"].default_value = 0.65
    except Exception:
        pass
    tree.links.new(c.outputs["Object"], crack_noise.inputs["Vector"])

    # Threshold on macro cluster driven by frequency: lower frequency = only 1-2 corners, higher = more clusters
    freq_clamped = max(0.01, min(0.95, frequency))
    t_gate = max(0.42, min(0.75, 0.70 - freq_clamped * 0.30))

    cluster_gate = tree.nodes.new("ShaderNodeValToRGB")
    cluster_gate.location = (-850, -650)
    cluster_gate.color_ramp.interpolation = 'LINEAR'
    cluster_gate.color_ramp.elements[0].position = max(0.0, t_gate - 0.06)
    cluster_gate.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
    cluster_gate.color_ramp.elements[1].position = min(1.0, t_gate + 0.06)
    cluster_gate.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)
    tree.links.new(cluster_noise.outputs["Fac"], cluster_gate.inputs["Fac"])

    # Multiply gated cluster by crack noise so breakout is strictly concentrated within the active zones
    mask_combine = tree.nodes.new("ShaderNodeMath")
    mask_combine.operation = 'MULTIPLY'
    mask_combine.location = (-600, -800)
    tree.links.new(cluster_gate.outputs["Color"], mask_combine.inputs[0])
    tree.links.new(crack_noise.outputs["Fac"], mask_combine.inputs[1])

    # Sharp plaster break edge (tight band keeps breakout patches compact, not lacy/even)
    mask_ramp = tree.nodes.new("ShaderNodeValToRGB")
    mask_ramp.location = (-350, -800)
    mask_ramp.color_ramp.interpolation = 'LINEAR'
    mask_ramp.color_ramp.elements[0].position = 0.38
    mask_ramp.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
    mask_ramp.color_ramp.elements[1].position = 0.50
    mask_ramp.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)
    tree.links.new(mask_combine.outputs["Value"], mask_ramp.inputs["Fac"])

    # 4. Chipped Rim Shading (Dark Crevice Shadow + Chalky Plaster Highlight Rim)
    rim_ramp = tree.nodes.new("ShaderNodeValToRGB")
    rim_ramp.location = (-350, -500)
    rim_ramp.color_ramp.interpolation = 'LINEAR'
    rim_ramp.color_ramp.elements[0].position = 0.0
    rim_ramp.color_ramp.elements[0].color = (1.0, 1.0, 1.0, 1.0)
    el_hl = rim_ramp.color_ramp.elements.new(0.35)
    el_hl.color = (1.12, 1.10, 1.05, 1.0) # Outer chalky edge
    el_sh = rim_ramp.color_ramp.elements.new(0.41)
    el_sh.color = (0.28, 0.20, 0.15, 1.0) # Inner dark shadow
    rim_ramp.color_ramp.elements[1].position = 0.50
    rim_ramp.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)
    tree.links.new(mask_combine.outputs["Value"], rim_ramp.inputs["Fac"])

    plaster_rim_mix = tree.nodes.new("ShaderNodeMix")
    plaster_rim_mix.data_type = 'RGBA'
    plaster_rim_mix.blend_type = 'MULTIPLY'
    plaster_rim_mix.location = (-300, 200)
    plaster_rim_mix.inputs["Factor"].default_value = 0.85
    tree.links.new(base_plaster_color, plaster_rim_mix.inputs["A"])
    tree.links.new(rim_ramp.outputs["Color"], plaster_rim_mix.inputs["B"])

    # 5. Blend Plaster with Exposed Brick
    mix_final = tree.nodes.new("ShaderNodeMix")
    mix_final.data_type = 'RGBA'
    mix_final.blend_type = 'MIX'
    mix_final.location = (100, 50)
    tree.links.new(mask_ramp.outputs["Color"], mix_final.inputs["Factor"])
    tree.links.new(plaster_rim_mix.outputs["Result"], mix_final.inputs["A"])
    tree.links.new(final_brick_color, mix_final.inputs["B"])

    # 6. Physical Depth via Bump Mapping
    bump = tree.nodes.new("ShaderNodeBump")
    bump.location = (900, -350)
    bump.inputs["Strength"].default_value = 0.32
    bump.inputs["Distance"].default_value = 0.04

    bump_inv = tree.nodes.new("ShaderNodeMath")
    bump_inv.operation = 'SUBTRACT'
    bump_inv.location = (200, -350)
    bump_inv.inputs[0].default_value = 1.0
    tree.links.new(mask_ramp.outputs["Color"], bump_inv.inputs[1])

    if brick is not None:
        mortar_inside = tree.nodes.new("ShaderNodeMath")
        mortar_inside.operation = 'MULTIPLY'
        mortar_inside.location = (400, -500)
        tree.links.new(brick.outputs["Fac"], mortar_inside.inputs[0])
        tree.links.new(mask_ramp.outputs["Color"], mortar_inside.inputs[1])

        mortar_scaled = tree.nodes.new("ShaderNodeMath")
        mortar_scaled.operation = 'MULTIPLY'
        mortar_scaled.location = (550, -500)
        mortar_scaled.inputs[1].default_value = 0.18
        tree.links.new(mortar_inside.outputs["Value"], mortar_scaled.inputs[0])

        bump_add = tree.nodes.new("ShaderNodeMath")
        bump_add.operation = 'ADD'
        bump_add.location = (700, -350)
        tree.links.new(bump_inv.outputs["Value"], bump_add.inputs[0])
        tree.links.new(mortar_scaled.outputs["Value"], bump_add.inputs[1])
        tree.links.new(bump_add.outputs["Value"], bump.inputs["Height"])
    else:
        tree.links.new(bump_inv.outputs["Value"], bump.inputs["Height"])
    tree.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    # 7. Final Painterly Softening, AO & PBR Setup
    painted = _warm_painterly_pass(tree, c, mix_final.outputs["Result"], loc_x=450, loc_y=50,
                                   strength=0.16, scale=1.35)
    _apply_ao(tree, bsdf, painted, strength=0.52, distance=0.18)
    _setup_pbr(tree, bsdf, out, roughness=0.94)
    return mat


# ---------------------------------------------------------------------------
# 2. Interior Wall Planks — Wide vertical boards (90 deg rotated UV)
# ---------------------------------------------------------------------------

def create_stylized_interior_planks(name="M_Building_Interior_Planks",
                                     color=(0.70, 0.58, 0.44, 1.0)):
    """
    Rustic interior wooden boards:
    Wide vertical planks (~38cm wide) running cleanly from floor to ceiling.
    Uses 90-degree rotated UV mapping so rows run vertically.
    Features hand-hewn edge wobble, razor-thin dark seams, per-board stain variation,
    and vertical grain. NO narrow corduroy lines, NO white seams!
    """
    mat, tree = _new_mat(name)
    out, bsdf = _out_bsdf(tree, loc_x=1400)
    c = _coord(tree, loc_x=-1500)

    tex_node = _load_image_texture(tree, "wood_planks_diffuse.jpg", c, loc_x=-800, loc_y=120, scale=(1.0, 0.45, 1.0), rotation=(0.0, 0.0, 0.0))
    if tex_node is not None:
        tint = tree.nodes.new("ShaderNodeMix")
        tint.data_type = 'RGBA'
        tint.blend_type = 'MULTIPLY'
        tint.location = (-250, 120)
        tint.inputs["Factor"].default_value = 0.35
        tree.links.new(tex_node.outputs["Color"], tint.inputs["A"])
        tint.inputs["B"].default_value = color
        painted = _warm_painterly_pass(tree, c, tint.outputs["Result"], loc_x=20, loc_y=-260, strength=0.10, scale=1.4)
        _apply_ao(tree, bsdf, painted, strength=0.45, distance=0.15)
        _setup_pbr(tree, bsdf, out, roughness=0.82)
        return mat

    # 1. Rotate UV 90 degrees around Z so Brick columns run VERTICALLY (fallback)
    rot_map = tree.nodes.new("ShaderNodeMapping")
    rot_map.location = (-1300, 100)
    rot_map.inputs["Rotation"].default_value = (0.0, 0.0, 1.5707963)
    tree.links.new(c.outputs["UV"], rot_map.inputs["Vector"])

    # 2. Hand-hewn edge wobble (eliminates ruler-straight lines)
    wobble = tree.nodes.new("ShaderNodeTexNoise")
    wobble.location = (-1100, 100)
    wobble.inputs["Scale"].default_value = 2.5
    wobble.inputs["Detail"].default_value = 2.0
    try:
        wobble.inputs["Roughness"].default_value = 0.50
    except Exception:
        pass
    tree.links.new(rot_map.outputs["Vector"], wobble.inputs["Vector"])

    w_sub = tree.nodes.new("ShaderNodeVectorMath")
    w_sub.location = (-920, 100)
    w_sub.operation = 'SUBTRACT'
    w_sub.inputs[1].default_value = (0.5, 0.5, 0.0)
    tree.links.new(wobble.outputs["Color"], w_sub.inputs[0])

    w_scale = tree.nodes.new("ShaderNodeVectorMath")
    w_scale.location = (-740, 100)
    w_scale.operation = 'SCALE'
    w_scale.inputs["Scale"].default_value = 0.020  # ~2cm organic wobble
    tree.links.new(w_sub.outputs["Vector"], w_scale.inputs[0])

    w_add = tree.nodes.new("ShaderNodeVectorMath")
    w_add.location = (-560, 100)
    w_add.operation = 'ADD'
    tree.links.new(rot_map.outputs["Vector"], w_add.inputs[0])
    tree.links.new(w_scale.outputs["Vector"], w_add.inputs[1])

    # 3. Vertical planks: Brick with large width so boards run full wall height
    brick = tree.nodes.new("ShaderNodeTexBrick")
    brick.location = (-360, 100)
    try:
        brick.offset = 0.0
    except Exception:
        pass
    for k, v in [
        ("Scale", 1.0),
        ("Brick Width", 50.0),
        ("Row Height", 0.38),
        ("Mortar Size", 0.0018),
        ("Mortar Smooth", 0.0012),
        ("Color1", (0.35, 0.35, 0.35, 1.0)),
        ("Color2", (0.75, 0.75, 0.75, 1.0)),
        ("Mortar", (0.02, 0.015, 0.01, 1.0)),
        ("Bias", 0.0),
    ]:
        if k in brick.inputs:
            brick.inputs[k].default_value = v
    tree.links.new(w_add.outputs["Vector"], brick.inputs[0])

    # 4. Per-board wood stain variation
    c_dark  = (color[0] * 0.72, color[1] * 0.64, color[2] * 0.56, 1.0)
    c_base  = (color[0], color[1], color[2], 1.0)
    c_light = (min(1.0, color[0] * 1.36), min(1.0, color[1] * 1.26), min(1.0, color[2] * 1.14), 1.0)

    stain_ramp = tree.nodes.new("ShaderNodeValToRGB")
    stain_ramp.location = (-140, 180)
    stain_ramp.color_ramp.interpolation = 'LINEAR'
    stain_ramp.color_ramp.elements[0].position = 0.0
    stain_ramp.color_ramp.elements[0].color = c_dark
    el_s = stain_ramp.color_ramp.elements.new(0.50)
    el_s.color = c_base
    stain_ramp.color_ramp.elements[1].position = 1.0
    stain_ramp.color_ramp.elements[1].color = c_light
    tree.links.new(brick.outputs["Color"], stain_ramp.inputs["Fac"])

    # 5. Thin dark crevice seam (Fac = 0.0 on board -> A, Fac = 1.0 in seam -> B)
    # A = warm board color, B = deep dark crevice!
    c_seam = (0.04, 0.025, 0.015, 1.0)
    seam_mix = tree.nodes.new("ShaderNodeMix")
    seam_mix.data_type = 'RGBA'
    seam_mix.blend_type = 'MIX'
    seam_mix.location = (100, 100)
    seam_mix.inputs["B"].default_value = c_seam
    tree.links.new(stain_ramp.outputs["Color"], seam_mix.inputs["A"])
    tree.links.new(brick.outputs["Fac"], seam_mix.inputs["Factor"])

    # 6. Vertical wood grain along wall height (X in rotated UV)
    grain_map = tree.nodes.new("ShaderNodeMapping")
    grain_map.location = (-360, -280)
    grain_map.inputs["Scale"].default_value = (0.04, 1.5, 1.0)
    tree.links.new(w_add.outputs["Vector"], grain_map.inputs["Vector"])

    grain_noise = tree.nodes.new("ShaderNodeTexNoise")
    grain_noise.location = (-140, -280)
    grain_noise.inputs["Scale"].default_value = 2.5
    grain_noise.inputs["Detail"].default_value = 2.0
    try:
        grain_noise.inputs["Roughness"].default_value = 0.50
    except Exception:
        pass
    tree.links.new(grain_map.outputs["Vector"], grain_noise.inputs["Vector"])

    grain_ramp = tree.nodes.new("ShaderNodeValToRGB")
    grain_ramp.location = (100, -280)
    grain_ramp.color_ramp.interpolation = 'LINEAR'
    grain_ramp.color_ramp.elements[0].color = (0.86, 0.82, 0.78, 1.0)
    grain_ramp.color_ramp.elements[1].color = (1.10, 1.08, 1.04, 1.0)
    tree.links.new(grain_noise.outputs["Fac"], grain_ramp.inputs["Fac"])

    grain_mix = tree.nodes.new("ShaderNodeMix")
    grain_mix.data_type = 'RGBA'
    grain_mix.blend_type = 'MULTIPLY'
    grain_mix.location = (340, 0)
    grain_mix.inputs["Factor"].default_value = 0.20
    tree.links.new(seam_mix.outputs["Result"], grain_mix.inputs["A"])
    tree.links.new(grain_ramp.outputs["Color"], grain_mix.inputs["B"])

    painted = _warm_painterly_pass(tree, c, grain_mix.outputs["Result"], loc_x=570, loc_y=-250, strength=0.13, scale=1.6)
    _apply_ao(tree, bsdf, painted, strength=0.45, distance=0.15)
    _setup_pbr(tree, bsdf, out, roughness=0.82)
    return mat


# ---------------------------------------------------------------------------
# 3. Timber Frame — Length-aligned wood grain on beams, posts, rafters
# ---------------------------------------------------------------------------

def create_stylized_timber(name="M_Building_Timber", color=None, tier='TIER_3'):
    """
    Handpainted timber framing across the 3 tiers:
    - Tier 1: Chunky, improvised, rugged beams with warped grain and mud crevice pooling.
    - Tier 2: Bold Fachwerk timber framing in deep rich chocolate brown or espresso with wood-grain brush strokes.
    - Tier 3: Oiled half-timbering with clean lines, subtle beveled edges, and rich specular highlights.
    """
    mat, tree = _new_mat(name)
    out, bsdf = _out_bsdf(tree, loc_x=1400)
    c = _coord(tree, loc_x=-1100)

    if tier == 'TIER_1':
        default_clr = (0.34, 0.20, 0.12, 1.0)
        c_use = color or default_clr
        tex_node = _load_image_texture(tree, "timber_beam_diffuse.jpg", c, loc_x=-800, loc_y=120, scale=(1.0, 0.45, 1.0))
        rough = 0.85
        spec = 0.20
        ao_str = 0.45
    elif tier == 'TIER_2':
        default_clr = (0.20, 0.12, 0.08, 1.0)
        c_use = color or default_clr
        tex_node = _load_image_texture(tree, "dark_timber_beam_diffuse.jpg", c, loc_x=-800, loc_y=120, scale=(1.0, 0.40, 1.0))
        if tex_node is None:
            tex_node = _load_image_texture(tree, "fachwerk_timber_diffuse.png", c, loc_x=-800, loc_y=120, scale=(1.0, 0.40, 1.0))
        if tex_node is None:
            tex_node = _load_image_texture(tree, "timber_beam_diffuse.jpg", c, loc_x=-800, loc_y=120, scale=(1.0, 0.40, 1.0))
        rough = 0.72
        spec = 0.38
        ao_str = 0.35
    else:  # TIER_3
        default_clr = (0.14, 0.10, 0.08, 1.0)
        c_use = color or default_clr
        tex_node = _load_image_texture(tree, "timber_beam_diffuse.jpg", c, loc_x=-800, loc_y=120, scale=(1.0, 0.35, 1.0))
        rough = 0.45
        spec = 0.60
        ao_str = 0.25

    if tex_node is not None:
        tint = tree.nodes.new("ShaderNodeMix")
        tint.data_type = 'RGBA'
        tint.blend_type = 'MULTIPLY'
        tint.location = (-250, 120)
        tint.inputs["Factor"].default_value = 0.20
        tree.links.new(tex_node.outputs["Color"], tint.inputs["A"])
        tint.inputs["B"].default_value = c_use
        painted = _warm_painterly_pass(tree, c, tint.outputs["Result"], loc_x=20, loc_y=-260, strength=0.08, scale=1.35)
        _apply_ao(tree, bsdf, painted, strength=ao_str, distance=0.14)
        _setup_pbr(tree, bsdf, out, roughness=1.0)
        return mat

    c_dark  = (c_use[0] * 0.20, c_use[1] * 0.14, c_use[2] * 0.09, 1.0)
    c_mid   = (c_use[0], c_use[1], c_use[2], 1.0)
    c_light = (min(1.0, c_use[0] * 1.72), min(1.0, c_use[1] * 1.50), min(1.0, c_use[2] * 1.30), 1.0)

    grain = _wood_grain_nodes(tree, c, loc_x=-850,
                              scale_u=1.4, scale_v=0.06, warp_amount=0.25,
                              color_dark=c_dark, color_mid=c_mid, color_light=c_light)

    anti = tree.nodes.new("ShaderNodeTexNoise")
    anti.location = (-100, -320)
    anti.inputs["Scale"].default_value = 0.30
    anti.inputs["Detail"].default_value = 2.0
    tree.links.new(c.outputs["UV"], anti.inputs["Vector"])

    anti_mix = tree.nodes.new("ShaderNodeMix")
    anti_mix.data_type = 'RGBA'
    anti_mix.blend_type = 'OVERLAY'
    anti_mix.location = (140, 0)
    anti_mix.inputs["Factor"].default_value = 0.12
    tree.links.new(grain, anti_mix.inputs["A"])
    tree.links.new(anti.outputs["Color"], anti_mix.inputs["B"])

    painted = _warm_painterly_pass(tree, c, anti_mix.outputs["Result"], loc_x=380, loc_y=-260, strength=0.16, scale=1.35)
    _apply_ao(tree, bsdf, painted, strength=ao_str, distance=0.14)
    _setup_pbr(tree, bsdf, out, roughness=rough)
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = spec
    elif "Specular" in bsdf.inputs:
        bsdf.inputs["Specular"].default_value = spec
    return mat


# ---------------------------------------------------------------------------
# 4. Floorboards — Staggered wide planks with thin dark seams
# ---------------------------------------------------------------------------

def create_stylized_floorboards(name="M_Building_Floor",
                                 color=None, tier='TIER_3'):
    """
    Authentic stylized tavern floorboards across the 3 tiers.
    """
    mat, tree = _new_mat(name)
    out, bsdf = _out_bsdf(tree, loc_x=1600)
    c = _coord(tree, loc_x=-1500)
    c_use = color or ((0.42, 0.28, 0.18, 1.0) if tier == 'TIER_3' else ((0.50, 0.35, 0.20, 1.0) if tier == 'TIER_2' else (0.48, 0.32, 0.18, 1.0)))

    tex_node = _load_image_texture(tree, "wood_planks_diffuse.jpg", c, loc_x=-800, loc_y=120, scale=(0.70, 0.70, 1.0), rotation=(0.0, 0.0, 0.0))
    if tex_node is not None:
        tint = tree.nodes.new("ShaderNodeMix")
        tint.data_type = 'RGBA'
        tint.blend_type = 'MULTIPLY'
        tint.location = (-250, 120)
        tint.inputs["Factor"].default_value = 0.10
        tree.links.new(tex_node.outputs["Color"], tint.inputs["A"])
        tint.inputs["B"].default_value = c_use
        painted = _warm_painterly_pass(tree, c, tint.outputs["Result"], loc_x=20, loc_y=-260, strength=0.10, scale=1.4)
        _apply_ao(tree, bsdf, painted, strength=0.52, distance=0.18)
        _setup_pbr(tree, bsdf, out, roughness=0.60 if tier == 'TIER_3' else 0.74)
        return mat

    _set_bsdf_input(bsdf, "Base Color", c_use)
    _set_bsdf_input(bsdf, "Roughness", 1.0)
    _set_bsdf_input(bsdf, "IOR", 1.0)
    tree.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def create_stylized_facade_planks(name="M_Building_Wood", color=None, tier='TIER_3'):
    """
    Stylized exterior facade planks, weatherboards, and dormer walls across the 3 tiers.
    """
    mat, tree = _new_mat(name)
    out, bsdf = _out_bsdf(tree, loc_x=1400)
    c = _coord(tree, loc_x=-1100)

    if tier == 'TIER_1':
        c_use = color or (0.42, 0.28, 0.16, 1.0)
        tex_name = "facade_wood_planks_diffuse.jpg"
        rough = 0.86
    elif tier == 'TIER_2':
        c_use = color or (0.75, 0.58, 0.38, 1.0)
        tex_name = "facade_wood_planks_diffuse.jpg"
        rough = 0.74
    else:  # TIER_3
        c_use = color or (0.24, 0.16, 0.12, 1.0)
        tex_name = "oiled_timber_diffuse.png"
        rough = 0.45

    tex_node = _load_image_texture(tree, tex_name, c, loc_x=-800, loc_y=120, scale=(0.60, 0.60, 1.0), rotation=(0.0, 0.0, 1.5707963))
    if tex_node is None:
        tex_node = _load_image_texture(tree, "facade_wood_planks_diffuse.jpg", c, loc_x=-800, loc_y=120, scale=(0.60, 0.60, 1.0), rotation=(0.0, 0.0, 1.5707963))
    if tex_node is not None:
        tint = tree.nodes.new("ShaderNodeMix")
        tint.data_type = 'RGBA'
        tint.blend_type = 'MULTIPLY'
        tint.location = (-250, 120)
        tint.inputs["Factor"].default_value = 0.15
        tree.links.new(tex_node.outputs["Color"], tint.inputs["A"])
        tint.inputs["B"].default_value = c_use
        painted = _warm_painterly_pass(tree, c, tint.outputs["Result"], loc_x=20, loc_y=-260, strength=0.08, scale=1.35)
        _apply_ao(tree, bsdf, painted, strength=0.48, distance=0.14)
        _setup_pbr(tree, bsdf, out, roughness=rough)
        return mat

    return create_stylized_timber(name, color=c_use, tier=tier)

    # 2. Hand-carved organic edge wobble (procedural fallback)
    wobble = tree.nodes.new("ShaderNodeTexNoise")
    wobble.location = (-1300, 120)
    wobble.inputs["Scale"].default_value = 2.5
    wobble.inputs["Detail"].default_value = 2.0
    try:
        wobble.inputs["Roughness"].default_value = 0.50
    except Exception:
        pass
    tree.links.new(c.outputs["UV"], wobble.inputs["Vector"])

    # Center noise: (Color - 0.5) * 0.022 added to UV
    w_sub = tree.nodes.new("ShaderNodeVectorMath")
    w_sub.location = (-1100, 120)
    w_sub.operation = 'SUBTRACT'
    w_sub.inputs[1].default_value = (0.5, 0.5, 0.0)
    tree.links.new(wobble.outputs["Color"], w_sub.inputs[0])

    w_scale = tree.nodes.new("ShaderNodeVectorMath")
    w_scale.location = (-920, 120)
    w_scale.operation = 'SCALE'
    w_scale.inputs["Scale"].default_value = 0.022  # ~2.2cm organic wobble
    tree.links.new(w_sub.outputs["Vector"], w_scale.inputs[0])

    w_add = tree.nodes.new("ShaderNodeVectorMath")
    w_add.location = (-740, 120)
    w_add.operation = 'ADD'
    tree.links.new(c.outputs["UV"], w_add.inputs[0])
    tree.links.new(w_scale.outputs["Vector"], w_add.inputs[1])

    # 2. Staggered running-bond planks along X
    brick = tree.nodes.new("ShaderNodeTexBrick")
    brick.location = (-540, 120)
    try:
        brick.offset = 0.50
    except Exception:
        pass
    for k, v in [
        ("Scale", 1.0),
        ("Brick Width", 2.2),
        ("Row Height", 0.36),
        ("Mortar Size", 0.0016),
        ("Mortar Smooth", 0.0012),
        ("Color1", (0.35, 0.35, 0.35, 1.0)),
        ("Color2", (0.75, 0.75, 0.75, 1.0)),
        ("Mortar", (0.02, 0.015, 0.01, 1.0)),
        ("Bias", 0.0),
    ]:
        if k in brick.inputs:
            brick.inputs[k].default_value = v
    tree.links.new(w_add.outputs["Vector"], brick.inputs[0])

    # 3. Per-plank wood stain variation using Brick Color
    c_dark_stain  = (color[0] * 0.80, color[1] * 0.75, color[2] * 0.70, 1.0)
    c_base_stain  = (color[0], color[1], color[2], 1.0)
    c_light_stain = (min(1.0, color[0] * 1.25), min(1.0, color[1] * 1.20), min(1.0, color[2] * 1.12), 1.0)

    stain_ramp = tree.nodes.new("ShaderNodeValToRGB")
    stain_ramp.location = (-280, 220)
    stain_ramp.color_ramp.interpolation = 'LINEAR'
    stain_ramp.color_ramp.elements[0].position = 0.0
    stain_ramp.color_ramp.elements[0].color = c_dark_stain
    el_st = stain_ramp.color_ramp.elements.new(0.50)
    el_st.color = c_base_stain
    stain_ramp.color_ramp.elements[1].position = 1.0
    stain_ramp.color_ramp.elements[1].color = c_light_stain
    tree.links.new(brick.outputs["Color"], stain_ramp.inputs["Fac"])

    # 4. Pure dark crevice seam (Fac = 0.0 on plank -> A, Fac = 1.0 in seam -> B)
    # A = warm plank color, B = deep dark crevice!
    c_crevice = (0.04, 0.025, 0.015, 1.0)
    seam_mix = tree.nodes.new("ShaderNodeMix")
    seam_mix.data_type = 'RGBA'
    seam_mix.blend_type = 'MIX'
    seam_mix.location = (-20, 120)
    seam_mix.inputs["B"].default_value = c_crevice
    tree.links.new(stain_ramp.outputs["Color"], seam_mix.inputs["A"])
    tree.links.new(brick.outputs["Fac"], seam_mix.inputs["Factor"])

    # 5. Longitudinal wood grain flowing ALONG the planks (X direction!)
    # Scale X is small (0.04) so fibers stretch along plank length!
    grain_map = tree.nodes.new("ShaderNodeMapping")
    grain_map.location = (-540, -320)
    grain_map.inputs["Scale"].default_value = (0.04, 1.6, 1.0)
    tree.links.new(w_add.outputs["Vector"], grain_map.inputs["Vector"])

    grain_noise = tree.nodes.new("ShaderNodeTexNoise")
    grain_noise.location = (-300, -320)
    grain_noise.inputs["Scale"].default_value = 2.5
    grain_noise.inputs["Detail"].default_value = 2.0
    try:
        grain_noise.inputs["Roughness"].default_value = 0.50
    except Exception:
        pass
    tree.links.new(grain_map.outputs["Vector"], grain_noise.inputs["Vector"])

    grain_ramp = tree.nodes.new("ShaderNodeValToRGB")
    grain_ramp.location = (-60, -320)
    grain_ramp.color_ramp.interpolation = 'LINEAR'
    grain_ramp.color_ramp.elements[0].color = (0.86, 0.82, 0.78, 1.0)
    grain_ramp.color_ramp.elements[1].color = (1.10, 1.06, 1.02, 1.0)
    tree.links.new(grain_noise.outputs["Fac"], grain_ramp.inputs["Fac"])

    grain_mix = tree.nodes.new("ShaderNodeMix")
    grain_mix.data_type = 'RGBA'
    grain_mix.blend_type = 'MULTIPLY'
    grain_mix.location = (240, 0)
    grain_mix.inputs["Factor"].default_value = 0.22
    tree.links.new(seam_mix.outputs["Result"], grain_mix.inputs["A"])
    tree.links.new(grain_ramp.outputs["Color"], grain_mix.inputs["B"])

    _apply_ao(tree, bsdf, grain_mix.outputs["Result"], strength=0.48, distance=0.15)
    _setup_pbr(tree, bsdf, out, roughness=0.76)
    return mat


# ---------------------------------------------------------------------------
# 5. Shingles — Matte clay roof tiles with contact occlusion
# ---------------------------------------------------------------------------

def create_stylized_shingles(name="M_Building_Shingles",
                            color=None,
                            tier='TIER_2',
                            roof_mat=None):
    """
    Tier-aware roof roofing material:
    - THATCH: Oversized chunky Thatch Bundles (golden amber, roughness 0.96)
    - WOOD_SHINGLES: Big uneven weathered wooden shakes / shingles (rustic cedar/oak, roughness 0.88)
    - TERRACOTTA: Terracotta mission clay tiles (rich reds/burnt oranges, roughness 0.50)
    - SLATE: Heavy slate stone tiles (slate blues, cyan rim highlights, roughness 0.36)
    """
    if roof_mat is None:
        if tier == 'TIER_1':
            roof_mat = 'THATCH'
        elif tier == 'TIER_2':
            roof_mat = 'TERRACOTTA'
        else:
            roof_mat = 'SLATE'

    if name == "M_Building_Shingles":
        if roof_mat == 'THATCH':
            name = "M_Building_Thatch"
        else:
            t_sfx = 'T1' if tier in ('TIER_1', 1, '1') else ('T2' if tier in ('TIER_2', 2, '2') else 'T3')
            name = f"M_Building_Shingles_{t_sfx}"

    mat, tree = _new_mat(name)
    out, bsdf = _out_bsdf(tree, loc_x=1200)
    c = _coord(tree, loc_x=-900)

    if roof_mat == 'WOOD_SHINGLES':
        default_clr = (0.75, 0.60, 0.45, 1.0)
        c_use = color or default_clr
        tex_node = _load_image_texture(tree, "wood_shingles_diffuse.png", c, loc_x=-660, loc_y=80, scale=(0.70, 0.70, 1.0))
        if tex_node is None:
            tex_node = _load_image_texture(tree, "roof_tiles_diffuse.jpg", c, loc_x=-660, loc_y=80, scale=(0.70, 0.70, 1.0))
        if tex_node is not None:
            tint = tree.nodes.new("ShaderNodeMix")
            tint.data_type = 'RGBA'
            tint.blend_type = 'MULTIPLY'
            tint.location = (-200, 80)
            tint.inputs["Factor"].default_value = 0.20
            tree.links.new(tex_node.outputs["Color"], tint.inputs["A"])
            tint.inputs["B"].default_value = c_use
            painted = _warm_painterly_pass(tree, c, tint.outputs["Result"], loc_x=60, loc_y=-280, strength=0.08, scale=1.3)
            macro = _anti_repetition_wash(tree, c, painted, loc_x=260, loc_y=-280, strength=0.08, scale=0.35)
            _apply_ao(tree, bsdf, macro, strength=0.55, distance=0.20)
            _setup_pbr(tree, bsdf, out, roughness=0.88)

            bump = tree.nodes.new("ShaderNodeBump")
            bump.location = (600, -280)
            bump.inputs["Strength"].default_value = 0.28
            bump.inputs["Distance"].default_value = 0.04
            tree.links.new(tex_node.outputs["Color"], bump.inputs["Height"])
            tree.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
            return mat

        # Procedural Wood Shakes Fallback
        brick = tree.nodes.new("ShaderNodeTexBrick")
        brick.location = (-660, 80)
        brick.inputs["Scale"].default_value = 1.6
        brick.inputs["Row Height"].default_value = 0.40
        brick.inputs["Mortar Size"].default_value = 0.015
        tree.links.new(c.outputs["UV"], brick.inputs[0])

        painted = _warm_painterly_pass(tree, c, brick.outputs["Color"], loc_x=60, loc_y=-280, strength=0.10, scale=1.3)
        macro = _anti_repetition_wash(tree, c, painted, loc_x=260, loc_y=-280, strength=0.08, scale=0.35)
        _apply_ao(tree, bsdf, macro, strength=0.55, distance=0.20)
        _setup_pbr(tree, bsdf, out, roughness=0.88)
        return mat

    elif roof_mat == 'THATCH' or (tier == 'TIER_1' and roof_mat not in ('TERRACOTTA', 'SLATE')):
        default_clr = (0.86, 0.65, 0.22, 1.0)
        c_use = color or default_clr
        tex_node = _load_image_texture(tree, "thatch_bundles_diffuse.png", c, loc_x=-660, loc_y=80, scale=(0.95, 0.95, 1.0))
        if tex_node is None:
            tex_node = _load_image_texture(tree, "roof_tiles_diffuse.jpg", c, loc_x=-660, loc_y=80, scale=(0.95, 0.95, 1.0))
        if tex_node is not None:
            tint = tree.nodes.new("ShaderNodeMix")
            tint.data_type = 'RGBA'
            tint.blend_type = 'MULTIPLY'
            tint.location = (-200, 80)
            tint.inputs["Factor"].default_value = 0.20
            tree.links.new(tex_node.outputs["Color"], tint.inputs["A"])
            tint.inputs["B"].default_value = c_use
            painted = _warm_painterly_pass(tree, c, tint.outputs["Result"], loc_x=60, loc_y=-280, strength=0.08, scale=1.5)
            macro = _anti_repetition_wash(tree, c, painted, loc_x=260, loc_y=-280, strength=0.08, scale=0.35)
            _apply_ao(tree, bsdf, macro, strength=0.45, distance=0.20)
            _setup_pbr(tree, bsdf, out, roughness=0.96)

            # Volumetric physical relief via subtle normal bump from the straw fiber profile
            bump = tree.nodes.new("ShaderNodeBump")
            bump.location = (600, -280)
            bump.inputs["Strength"].default_value = 0.22
            bump.inputs["Distance"].default_value = 0.03
            tree.links.new(tex_node.outputs["Color"], bump.inputs["Height"])
            tree.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
            return mat

        # Procedural Thatch Fallback
        wave = tree.nodes.new("ShaderNodeTexWave")
        wave.location = (-660, 80)
        wave.inputs["Scale"].default_value = 14.0
        wave.inputs["Distortion"].default_value = 3.5
        tree.links.new(c.outputs["UV"], wave.inputs["Vector"])

        ramp = tree.nodes.new("ShaderNodeValToRGB")
        ramp.location = (-420, 80)
        ramp.color_ramp.interpolation = 'LINEAR'
        ramp.color_ramp.elements[0].position = 0.0
        ramp.color_ramp.elements[0].color = (0.24, 0.12, 0.05, 1.0)  # dark brown crevice
        el_th = ramp.color_ramp.elements.new(0.40)
        el_th.color = (0.78, 0.58, 0.20, 1.0)  # warm amber
        ramp.color_ramp.elements[1].position = 1.0
        ramp.color_ramp.elements[1].color = (0.92, 0.76, 0.32, 1.0)  # golden straw
        tree.links.new(wave.outputs["Fac"], ramp.inputs["Fac"])

        painted = _warm_painterly_pass(tree, c, ramp.outputs["Color"], loc_x=60, loc_y=-280, strength=0.10, scale=1.5)
        macro = _anti_repetition_wash(tree, c, painted, loc_x=260, loc_y=-280, strength=0.10, scale=0.35)
        _apply_ao(tree, bsdf, macro, strength=0.75, distance=0.25)
        _setup_pbr(tree, bsdf, out, roughness=0.96)
        return mat

    elif roof_mat == 'TERRACOTTA' or tier == 'TIER_2':
        default_clr = (0.78, 0.30, 0.14, 1.0)
        c_use = color or default_clr
        tex_node = _load_image_texture(tree, "terracotta_tiles_diffuse.png", c, loc_x=-660, loc_y=80, scale=(1.0, 1.0, 1.0))
        if tex_node is None:
            tex_node = _load_image_texture(tree, "roof_tiles_diffuse.jpg", c, loc_x=-660, loc_y=80, scale=(1.0, 1.0, 1.0))
        if tex_node is not None:
            tint = tree.nodes.new("ShaderNodeMix")
            tint.data_type = 'RGBA'
            tint.blend_type = 'MULTIPLY'
            tint.location = (-200, 80)
            tint.inputs["Factor"].default_value = 0.18
            tree.links.new(tex_node.outputs["Color"], tint.inputs["A"])
            tint.inputs["B"].default_value = c_use
            painted = _warm_painterly_pass(tree, c, tint.outputs["Result"], loc_x=60, loc_y=-280, strength=0.08, scale=1.5)
            macro = _anti_repetition_wash(tree, c, painted, loc_x=260, loc_y=-280, strength=0.08, scale=0.40)
            _apply_ao(tree, bsdf, macro, strength=0.55, distance=0.18)
            _setup_pbr(tree, bsdf, out, roughness=0.52)
            return mat

        # Procedural Terracotta Fallback
        weather = tree.nodes.new("ShaderNodeTexNoise")
        weather.location = (-660, 80)
        weather.inputs["Scale"].default_value = 1.0
        weather.inputs["Detail"].default_value = 2.0
        tree.links.new(c.outputs["UV"], weather.inputs["Vector"])

        c_damp  = (c_use[0] * 0.62, c_use[1] * 0.66, c_use[2] * 0.74, 1.0)
        c_mid   = (c_use[0], c_use[1], c_use[2], 1.0)
        c_faded = (min(1.0, c_use[0] * 1.35), min(1.0, c_use[1] * 1.25), min(1.0, c_use[2] * 1.15), 1.0)

        w_ramp = tree.nodes.new("ShaderNodeValToRGB")
        w_ramp.location = (-420, 80)
        w_ramp.color_ramp.interpolation = 'LINEAR'
        w_ramp.color_ramp.elements[0].position = 0.0
        w_ramp.color_ramp.elements[0].color = c_damp
        el_w = w_ramp.color_ramp.elements.new(0.50)
        el_w.color = c_mid
        w_ramp.color_ramp.elements[1].position = 1.0
        w_ramp.color_ramp.elements[1].color = c_faded
        tree.links.new(weather.outputs["Fac"], w_ramp.inputs["Fac"])

        painted = _warm_painterly_pass(tree, c, w_ramp.outputs["Color"], loc_x=60, loc_y=-280, strength=0.10, scale=1.5)
        macro = _anti_repetition_wash(tree, c, painted, loc_x=260, loc_y=-280, strength=0.08, scale=0.40)
        _apply_ao(tree, bsdf, macro, strength=0.55, distance=0.18)
        _setup_pbr(tree, bsdf, out, roughness=0.52)
        return mat

    else:  # TIER_3 Slate
        default_clr = (0.24, 0.32, 0.44, 1.0)
        c_use = color or default_clr
        tex_node = _load_image_texture(tree, "slate_tiles_diffuse.png", c, loc_x=-660, loc_y=80, scale=(1.0, 1.0, 1.0))
        if tex_node is None:
            tex_node = _load_image_texture(tree, "roof_tiles_diffuse.jpg", c, loc_x=-660, loc_y=80, scale=(1.0, 1.0, 1.0))
        if tex_node is not None:
            tint = tree.nodes.new("ShaderNodeMix")
            tint.data_type = 'RGBA'
            tint.blend_type = 'MULTIPLY'
            tint.location = (-200, 80)
            tint.inputs["Factor"].default_value = 0.18
            tree.links.new(tex_node.outputs["Color"], tint.inputs["A"])
            tint.inputs["B"].default_value = c_use
            painted = _warm_painterly_pass(tree, c, tint.outputs["Result"], loc_x=60, loc_y=-280, strength=0.06, scale=1.5)
            macro = _anti_repetition_wash(tree, c, painted, loc_x=260, loc_y=-280, strength=0.08, scale=0.45)
            _apply_ao(tree, bsdf, macro, strength=0.50, distance=0.16)
            _setup_pbr(tree, bsdf, out, roughness=0.38)
            return mat

        # Procedural Slate Fallback
        brick = tree.nodes.new("ShaderNodeTexBrick")
        brick.location = (-660, 80)
        brick.inputs["Scale"].default_value = 3.0
        brick.inputs["Mortar Size"].default_value = 0.015
        brick.inputs["Color1"].default_value = (0.22, 0.28, 0.38, 1.0)
        brick.inputs["Color2"].default_value = (0.16, 0.20, 0.28, 1.0)
        brick.inputs["Mortar"].default_value = (0.08, 0.09, 0.12, 1.0)
        tree.links.new(c.outputs["UV"], brick.inputs[0])

        painted = _warm_painterly_pass(tree, c, brick.outputs["Color"], loc_x=60, loc_y=-280, strength=0.08, scale=1.5)
        macro = _anti_repetition_wash(tree, c, painted, loc_x=260, loc_y=-280, strength=0.08, scale=0.45)
        _apply_ao(tree, bsdf, macro, strength=0.50, distance=0.16)
        _setup_pbr(tree, bsdf, out, roughness=0.38)
        return mat


# ---------------------------------------------------------------------------
# 6. Glass — Warm emissive interior glow
# ---------------------------------------------------------------------------

def create_stylized_glass(name="M_Building_Glass", glow_strength=0.0,
                          emissive_glow=(1.0, 0.85, 0.50, 1.0)):
    """Stylized frosted leaded window glass with optional cozy interior candle glow."""
    mat, tree = _new_mat(name)
    out, bsdf = _out_bsdf(tree, loc_x=800)

    _set_bsdf_input(bsdf, "Base Color", (0.18, 0.28, 0.38, 1.0))
    _set_bsdf_input(bsdf, "Roughness", 0.18)
    _set_bsdf_input(bsdf, "Metallic", 0.05)
    for n in ("Specular IOR Level", "Specular"):
        _set_bsdf_input(bsdf, n, 0.50)

    if glow_strength > 0.01:
        glow_col = (emissive_glow[0], emissive_glow[1], emissive_glow[2], 1.0)
        _set_bsdf_input(bsdf, "Emission Color", glow_col)
        _set_bsdf_input(bsdf, "Emission Strength", glow_strength * 2.5)

    tree.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def create_lantern_emissive(name="LanternEmissive", color=(1.0, 0.80, 0.46, 1.0),
                            glow_strength=6.0):
    """Purely emissive lantern panes.

    The hand-forged lanterns carry no interior geometry, so the whole cage reads
    as a warm glowing lamp. Kept as its own slot so it can be swapped for a
    dedicated emissive master material in-engine.
    """
    mat, tree = _new_mat(name)
    out, bsdf = _out_bsdf(tree, loc_x=800)

    _set_bsdf_input(bsdf, "Base Color", (0.05, 0.045, 0.04, 1.0))
    _set_bsdf_input(bsdf, "Roughness", 0.30)
    _set_bsdf_input(bsdf, "Metallic", 0.0)
    _set_bsdf_input(bsdf, "Emission Color", color)
    _set_bsdf_input(bsdf, "Emission Strength", glow_strength)

    tree.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


# ---------------------------------------------------------------------------
# 7. Door — 3 wide vertical planks with thin dark seams
# ---------------------------------------------------------------------------

def create_stylized_door(name="M_Building_Door", color=None, tier='TIER_2'):
    """
    3 wide vertical wooden planks with hand-carved wobble, thin dark seams,
    and flowing vertical wood grain. Tier-aware:
    - TIER_1: Rustic timber door
    - TIER_2: Fachwerk dark chocolate timber door
    - TIER_3: Oiled polished timber door
    """
    mat, tree = _new_mat(name)
    out, bsdf = _out_bsdf(tree, loc_x=1400)
    c = _coord(tree, loc_x=-1400)

    if tier == 'TIER_1':
        default_clr = (0.34, 0.20, 0.10, 1.0)
        c_use = color or default_clr
        tex_file = "timber_beam_diffuse.jpg"
    elif tier == 'TIER_2':
        default_clr = (0.24, 0.14, 0.08, 1.0)
        c_use = color or default_clr
        tex_file = "dark_timber_beam_diffuse.jpg"
    else:
        default_clr = (0.16, 0.11, 0.08, 1.0)
        c_use = color or default_clr
        tex_file = "oiled_timber_diffuse.png"

    tex_node = _load_image_texture(tree, tex_file, c, loc_x=-800, loc_y=120, scale=(1.0, 0.45, 1.0), rotation=(0.0, 0.0, 0.0))
    if tex_node is None:
        tex_node = _load_image_texture(tree, "timber_beam_diffuse.jpg", c, loc_x=-800, loc_y=120, scale=(1.0, 0.45, 1.0), rotation=(0.0, 0.0, 0.0))
    if tex_node is not None:
        tint = tree.nodes.new("ShaderNodeMix")
        tint.data_type = 'RGBA'
        tint.blend_type = 'MULTIPLY'
        tint.location = (-250, 120)
        tint.inputs["Factor"].default_value = 0.18
        tree.links.new(tex_node.outputs["Color"], tint.inputs["A"])
        tint.inputs["B"].default_value = c_use
        painted = _warm_painterly_pass(tree, c, tint.outputs["Result"], loc_x=20, loc_y=-260, strength=0.08, scale=1.35)
        _apply_ao(tree, bsdf, painted, strength=0.52, distance=0.14)
        _setup_pbr(tree, bsdf, out, roughness=0.58 if tier == 'TIER_3' else 0.76)
        return mat

    # 1. Rotate UV 90 degrees around Z so Brick columns run VERTICALLY on the door
    rot_map = tree.nodes.new("ShaderNodeMapping")
    rot_map.location = (-1180, 100)
    rot_map.inputs["Rotation"].default_value = (0.0, 0.0, 1.5707963)
    tree.links.new(c.outputs["UV"], rot_map.inputs["Vector"])

    wobble = tree.nodes.new("ShaderNodeTexNoise")
    wobble.location = (-980, 100)
    wobble.inputs["Scale"].default_value = 2.0
    wobble.inputs["Detail"].default_value = 1.0
    tree.links.new(rot_map.outputs["Vector"], wobble.inputs["Vector"])

    wobble_mix = tree.nodes.new("ShaderNodeMix")
    wobble_mix.data_type = 'VECTOR'
    wobble_mix.location = (-760, 100)
    wobble_mix.inputs["Factor"].default_value = 0.02
    tree.links.new(rot_map.outputs["Vector"], wobble_mix.inputs["A"])
    tree.links.new(wobble.outputs["Color"], wobble_mix.inputs["B"])

    brick = tree.nodes.new("ShaderNodeTexBrick")
    brick.location = (-540, 100)
    try:
        brick.offset = 0.0
    except Exception:
        pass
    for k, v in [
        ("Scale", 1.0),
        ("Brick Width", 50.0),
        ("Row Height", 0.33),
        ("Mortar Size", 0.0025),
        ("Mortar Smooth", 0.0015),
        ("Color1", (0.45, 0.45, 0.45, 1.0)),
        ("Color2", (0.75, 0.75, 0.75, 1.0)),
        ("Mortar", (0.02, 0.015, 0.01, 1.0)),
        ("Bias", 0.0),
    ]:
        if k in brick.inputs:
            brick.inputs[k].default_value = v
    tree.links.new(wobble_mix.outputs["Result"], brick.inputs[0])

    # Per-plank wood tone
    c_dark  = (color[0] * 0.85, color[1] * 0.82, color[2] * 0.78, 1.0)
    c_base  = (color[0], color[1], color[2], 1.0)
    c_light = (min(1.0, color[0] * 1.18), min(1.0, color[1] * 1.14), min(1.0, color[2] * 1.08), 1.0)

    stain_ramp = tree.nodes.new("ShaderNodeValToRGB")
    stain_ramp.location = (-300, 180)
    stain_ramp.color_ramp.interpolation = 'LINEAR'
    stain_ramp.color_ramp.elements[0].position = 0.0
    stain_ramp.color_ramp.elements[0].color = c_dark
    el_s = stain_ramp.color_ramp.elements.new(0.50)
    el_s.color = c_base
    stain_ramp.color_ramp.elements[1].position = 1.0
    stain_ramp.color_ramp.elements[1].color = c_light
    tree.links.new(brick.outputs["Color"], stain_ramp.inputs["Fac"])

    # Dark crevice seam (Fac = 0.0 on board -> A, Fac = 1.0 in seam -> B)
    c_seam = (0.04, 0.025, 0.015, 1.0)
    seam_mix = tree.nodes.new("ShaderNodeMix")
    seam_mix.data_type = 'RGBA'
    seam_mix.blend_type = 'MIX'
    seam_mix.location = (-60, 100)
    seam_mix.inputs["B"].default_value = c_seam
    tree.links.new(stain_ramp.outputs["Color"], seam_mix.inputs["A"])
    tree.links.new(brick.outputs["Fac"], seam_mix.inputs["Factor"])

    # Flowing vertical wood grain along door height (X in rotated UV)
    grain_map = tree.nodes.new("ShaderNodeMapping")
    grain_map.location = (-540, -280)
    grain_map.inputs["Scale"].default_value = (0.04, 1.6, 1.0)
    tree.links.new(wobble_mix.outputs["Result"], grain_map.inputs["Vector"])

    grain_noise = tree.nodes.new("ShaderNodeTexNoise")
    grain_noise.location = (-300, -280)
    grain_noise.inputs["Scale"].default_value = 2.5
    grain_noise.inputs["Detail"].default_value = 2.0
    try:
        grain_noise.inputs["Roughness"].default_value = 0.50
    except Exception:
        pass
    tree.links.new(grain_map.outputs["Vector"], grain_noise.inputs["Vector"])

    grain_ramp = tree.nodes.new("ShaderNodeValToRGB")
    grain_ramp.location = (-60, -280)
    grain_ramp.color_ramp.interpolation = 'LINEAR'
    grain_ramp.color_ramp.elements[0].color = (0.82, 0.78, 0.74, 1.0)
    grain_ramp.color_ramp.elements[1].color = (1.12, 1.08, 1.04, 1.0)
    tree.links.new(grain_noise.outputs["Fac"], grain_ramp.inputs["Fac"])

    grain_ovl = tree.nodes.new("ShaderNodeMix")
    grain_ovl.data_type = 'RGBA'
    grain_ovl.blend_type = 'MULTIPLY'
    grain_ovl.location = (180, 0)
    grain_ovl.inputs["Factor"].default_value = 0.25
    tree.links.new(seam_mix.outputs["Result"], grain_ovl.inputs["A"])
    tree.links.new(grain_ramp.outputs["Color"], grain_ovl.inputs["B"])

    _apply_ao(tree, bsdf, grain_ovl.outputs["Result"], strength=0.52, distance=0.12)
    _setup_pbr(tree, bsdf, out, roughness=0.80)
    return mat


# ---------------------------------------------------------------------------
# 8. Iron — Forged stylized wrought iron
# ---------------------------------------------------------------------------

def create_stylized_iron(name="M_Building_Iron"):
    """Hand-forged dark iron with bevel edge specular highlight and subtle hammer marks."""
    mat, tree = _new_mat(name)
    out, bsdf = _out_bsdf(tree, loc_x=1000)
    c = _coord(tree, loc_x=-800)

    tex_node = _load_image_texture(tree, "iron_metal_diffuse.jpg", c, loc_x=-560, loc_y=60, scale=(2.2, 2.2, 2.2))
    if tex_node is not None:
        _apply_ao(tree, bsdf, tex_node.outputs["Color"], strength=0.45, distance=0.10)
        _setup_pbr(tree, bsdf, out, roughness=0.48, metallic=0.88)
        return mat

    noise = tree.nodes.new("ShaderNodeTexNoise")
    noise.location = (-560, 60)
    noise.inputs["Scale"].default_value = 16.0
    noise.inputs["Detail"].default_value = 3.0
    tree.links.new(c.outputs["UV"], noise.inputs["Vector"])

    ramp = tree.nodes.new("ShaderNodeValToRGB")
    ramp.location = (-320, 60)
    ramp.color_ramp.interpolation = 'LINEAR'
    ramp.color_ramp.elements[0].color = (0.08, 0.08, 0.09, 1.0)
    ramp.color_ramp.elements[1].color = (0.24, 0.24, 0.26, 1.0)
    tree.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])

    _apply_ao(tree, bsdf, ramp.outputs["Color"], strength=0.45, distance=0.10)
    _setup_pbr(tree, bsdf, out, roughness=0.65, metallic=0.75)
    return mat


def create_stylized_gold(name="M_Building_Gold", color=(0.93, 0.73, 0.26, 1.0)):
    """Polished gold: warm metallic PBR for rings, bracelets and coin."""
    mat, tree = _new_mat(name)
    out, bsdf = _out_bsdf(tree, loc_x=1000)
    _set_bsdf_input(bsdf, "Base Color", color)
    _setup_pbr(tree, bsdf, out, roughness=0.26, metallic=1.0)
    return mat


def create_stylized_silver(name="M_Building_Silver", color=(0.88, 0.89, 0.92, 1.0)):
    """Polished silver: cool metallic PBR for fine jewellery."""
    mat, tree = _new_mat(name)
    out, bsdf = _out_bsdf(tree, loc_x=1000)
    _set_bsdf_input(bsdf, "Base Color", color)
    _setup_pbr(tree, bsdf, out, roughness=0.22, metallic=1.0)
    return mat


def create_stylized_coal(name="M_Coal"):
    """Matte charcoal material for brazier fuel, with no baked flame or glow."""
    mat, tree = _new_mat(name)
    out, bsdf = _out_bsdf(tree, loc_x=1000)
    color = (0.055, 0.047, 0.039, 1.0)
    _set_bsdf_input(bsdf, "Base Color", color)
    _setup_pbr(tree, bsdf, out, roughness=0.92)
    _set_bsdf_input(bsdf, "Roughness", 0.92)
    mat.diffuse_color = color
    mat.roughness = 0.92
    return mat


def create_stylized_clock_face(name="M_Building_Clock_Face", color=(0.95, 0.95, 0.92, 1.0),
                               glow=0.0):
    """Clean painted-white enamel clock dial.

    A plain, untextured white face so the clock reads clearly against the dark
    iron rim, with an optional soft warm glow used as an emission strength.
    """
    mat, tree = _new_mat(name)
    out, bsdf = _out_bsdf(tree, loc_x=1000)
    _set_bsdf_input(bsdf, "Base Color", color)
    if glow > 0.001:
        try:
            _set_bsdf_input(bsdf, "Emission Color", (1.0, 0.97, 0.88, 1.0))
            _set_bsdf_input(bsdf, "Emission Strength", glow)
        except Exception:
            pass
    _setup_pbr(tree, bsdf, out, roughness=0.42, metallic=0.0)
    return mat


def create_stylized_target(name="M_Building_Target", color=(0.78, 0.72, 0.58, 1.0)):
    """Painted archery target face: concentric scoring rings with a gold bullseye.

    Consumes the radial UVs written by the target/pell builders (uv centre at
    0.5, 0.5) to paint the rings procedurally, so the props no longer borrow the
    wall/iron/wood materials for their painted face.
    """
    mat, tree = _new_mat(name)
    out, bsdf = _out_bsdf(tree, loc_x=1000)
    c = _coord(tree, loc_x=-900)

    center = tree.nodes.new("ShaderNodeVectorMath")
    center.location = (-700, 60)
    center.operation = 'SUBTRACT'
    center.inputs[1].default_value = (0.5, 0.5, 0.0)
    tree.links.new(c.outputs["UV"], center.inputs[0])

    dist = tree.nodes.new("ShaderNodeVectorMath")
    dist.location = (-500, 60)
    dist.operation = 'LENGTH'
    tree.links.new(center.outputs["Vector"], dist.inputs[0])

    # Radial UVs span 0.5 from centre to rim; remap so the rim lands at 1.0.
    scale = tree.nodes.new("ShaderNodeMath")
    scale.location = (-320, 60)
    scale.operation = 'MULTIPLY'
    scale.inputs[1].default_value = 2.0
    tree.links.new(dist.outputs["Value"], scale.inputs[0])

    ramp = tree.nodes.new("ShaderNodeValToRGB")
    ramp.location = (-140, 60)
    ramp.color_ramp.interpolation = 'CONSTANT'
    e = ramp.color_ramp.elements
    e[0].position = 0.00
    e[0].color = (0.95, 0.78, 0.16, 1.0)                   # gold bullseye
    e[1].position = 0.16
    e[1].color = (0.80, 0.18, 0.14, 1.0)                   # red ring
    r3 = e.new(0.34); r3.color = (0.92, 0.89, 0.82, 1.0)   # white ring
    r4 = e.new(0.52); r4.color = (0.16, 0.15, 0.15, 1.0)   # black ring
    r5 = e.new(0.70); r5.color = (0.92, 0.89, 0.82, 1.0)   # white ring
    r6 = e.new(0.86); r6.color = color                     # straw rim
    tree.links.new(scale.outputs["Value"], ramp.inputs["Fac"])

    _apply_ao(tree, bsdf, ramp.outputs["Color"], strength=0.32, distance=0.10)
    _setup_pbr(tree, bsdf, out, roughness=0.85, metallic=0.0)
    return mat


def create_stylized_hay(name="M_Building_Thatch", color=(0.86, 0.65, 0.22, 1.0)):
    """Handpainted golden straw / thatch material for hay bales, hay piles, and manger straw.

    Uses the packaged ``thatch_bundles_diffuse.png`` handpainted texture (golden
    straw thatch bundles, matching the thatch roof shader) tinted toward warm golden
    straw, with a soft painterly wash, contact AO, and normal bump so it has rich
    organic straw relief.
    """
    mat, tree = _new_mat(name)
    out, bsdf = _out_bsdf(tree, loc_x=1200)
    c = _coord(tree, loc_x=-900)

    tex_node = _load_image_texture(tree, "thatch_bundles_diffuse.png", c, loc_x=-660, loc_y=120,
                                   scale=(1.2, 1.2, 1.0))
    if tex_node is None:
        tex_node = _load_image_texture(tree, "hay_diffuse.png", c, loc_x=-660, loc_y=120,
                                       scale=(1.4, 1.4, 1.0))
    if tex_node is not None:
        tint = tree.nodes.new("ShaderNodeMix")
        tint.data_type = 'RGBA'
        tint.blend_type = 'MULTIPLY'
        tint.location = (-200, 120)
        tint.inputs["Factor"].default_value = 0.18
        tree.links.new(tex_node.outputs["Color"], tint.inputs["A"])
        tint.inputs["B"].default_value = color
        painted = _warm_painterly_pass(tree, c, tint.outputs["Result"], loc_x=60, loc_y=-240,
                                       strength=0.10, scale=1.6)
        macro = _anti_repetition_wash(tree, c, painted, loc_x=260, loc_y=-240, strength=0.08, scale=0.40)
        _apply_ao(tree, bsdf, macro, strength=0.45, distance=0.18)
        _setup_pbr(tree, bsdf, out, roughness=0.96)

        bump = tree.nodes.new("ShaderNodeBump")
        bump.location = (600, -240)
        bump.inputs["Strength"].default_value = 0.22
        bump.inputs["Distance"].default_value = 0.03
        tree.links.new(tex_node.outputs["Color"], bump.inputs["Height"])
        tree.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
        return mat

    _set_bsdf_input(bsdf, "Base Color", color)
    _setup_pbr(tree, bsdf, out, roughness=0.96)
    return mat


def create_stylized_dirt(name="M_Building_Dirt", color=(0.33, 0.23, 0.15, 1.0)):
    """Tilable handpainted soil/potting-dirt for planter and flower-box fill."""
    mat, tree = _new_mat(name)
    out, bsdf = _out_bsdf(tree, loc_x=1200)
    c = _coord(tree, loc_x=-900)

    tex_node = _load_image_texture(tree, "dirt_diffuse.jpg", c, loc_x=-660, loc_y=120,
                                   scale=(0.55, 0.55, 1.0))
    if tex_node is not None:
        tint = tree.nodes.new("ShaderNodeMix")
        tint.data_type = 'RGBA'
        tint.blend_type = 'MULTIPLY'
        tint.location = (-200, 120)
        tint.inputs["Factor"].default_value = 0.30
        tree.links.new(tex_node.outputs["Color"], tint.inputs["A"])
        tint.inputs["B"].default_value = color
        painted = _warm_painterly_pass(tree, c, tint.outputs["Result"], loc_x=60, loc_y=-240,
                                       strength=0.10, scale=2.2)
        _apply_ao(tree, bsdf, painted, strength=0.50, distance=0.10)
        _setup_pbr(tree, bsdf, out, roughness=0.98)
        return mat

    _set_bsdf_input(bsdf, "Base Color", color)
    _setup_pbr(tree, bsdf, out, roughness=0.98)
    return mat


def create_stylized_sign(name="MI_Sign", icon_filename="tavern_sign.png"):
    """Hanging trade sign face: a handpainted icon decal for a light plank board.

    The supplied icons are dark line-art on a fully transparent background, so
    the icon's own alpha channel is the cut-out mask and the board shows through
    everywhere else.
    """
    if name in ("MI_Sign", "M_Sign", "M_Building_Sign"):
        _sign_name_map = {
            'bakery_sign.png': 'MI_Sign_Bakery',
            'tailor_sign.png': 'MI_Sign_Tailor',
            'toolsmith_sign.png': 'MI_Sign_Toolsmith',
            'jeweler_sign.png': 'MI_Sign_Jeweler',
            'brewery_sign.png': 'MI_Sign_Brewery',
            'fisher_sign.png': 'MI_Sign_Fisher',
            'furniture_maker_sign.png': 'MI_Sign_FurnitureMaker',
            'butcher_sign.png': 'MI_Sign_Butcher',
            'tavern_sign.png': 'MI_Sign_Tavern',
            'inn_sign.png': 'MI_Sign_Inn',
            'mill_sign.png': 'MI_Sign_Mill',
            'armorsmith_sign.png': 'MI_Sign_Armorsmith',
            'weaponsmith_sign.png': 'MI_Sign_Weaponsmith',
            'weaver_sign.png': 'MI_Sign_Weaver',
            'tannery_sign.png': 'MI_Sign_Tannery',
            'general_store_sign.png': 'MI_Sign_GeneralStore',
            'market_sign.png': 'MI_Sign_Market',
            'hunter_sign.png': 'MI_Sign_Hunter',
        }
        _clean_key = icon_filename.replace('_sign.png', '').replace('.png', '')
        _default_name = "MI_Sign_" + ''.join(part.capitalize() for part in _clean_key.split('_'))
        name = _sign_name_map.get(icon_filename, _default_name)

    mat, tree = _new_mat(name)
    out, bsdf = _out_bsdf(tree, loc_x=1000)
    c = _coord(tree, loc_x=-1000)

    tex_node = _load_image_texture(tree, icon_filename, c, loc_x=-700, loc_y=120)
    if tex_node is not None:
        _set_bsdf_input(bsdf, "Base Color", (0.07, 0.055, 0.045, 1.0))
        if "Alpha" in bsdf.inputs and "Alpha" in tex_node.outputs:
            tree.links.new(tex_node.outputs["Alpha"], bsdf.inputs["Alpha"])
        _setup_pbr(tree, bsdf, out, roughness=0.60, metallic=0.0)
        for attr, val in (("blend_method", 'CLIP'), ("shadow_method", 'CLIP'),
                          ("surface_render_method", 'DITHERED')):
            try:
                setattr(mat, attr, val)
            except Exception:
                pass
        try:
            mat.clip_threshold = 0.35
        except Exception:
            pass
        return mat

    _set_bsdf_input(bsdf, "Base Color", (0.06, 0.05, 0.04, 1.0))
    _setup_pbr(tree, bsdf, out, roughness=0.60)
    return mat


def create_stylized_rope(name="M_Building_Rope", color=(0.62, 0.48, 0.28, 1.0)):
    """Coiled hemp rope (rope_diffuse.jpg) for windlasses, buckets and ties."""
    mat, tree = _new_mat(name)
    out, bsdf = _out_bsdf(tree, loc_x=1200)
    c = _coord(tree, loc_x=-900)

    tex_node = _load_image_texture(tree, "rope_diffuse.png", c, loc_x=-660, loc_y=120,
                                   scale=(1.0, 1.0, 1.0))
    if tex_node is not None:
        tint = tree.nodes.new("ShaderNodeMix")
        tint.data_type = 'RGBA'
        tint.blend_type = 'MULTIPLY'
        tint.location = (-200, 120)
        tint.inputs["Factor"].default_value = 0.22
        tree.links.new(tex_node.outputs["Color"], tint.inputs["A"])
        tint.inputs["B"].default_value = color
        painted = _warm_painterly_pass(tree, c, tint.outputs["Result"], loc_x=60, loc_y=-240,
                                       strength=0.10, scale=2.6)
        _apply_ao(tree, bsdf, painted, strength=0.42, distance=0.10)
        _setup_pbr(tree, bsdf, out, roughness=0.98)
        return mat

    _set_bsdf_input(bsdf, "Base Color", color)
    _setup_pbr(tree, bsdf, out, roughness=0.98)
    return mat


def create_stylized_banner(name="M_Building_Banner", color=(0.55, 0.12, 0.12, 1.0)):
    """Heraldic painted-cloth standard with dragon crest shield texture."""
    mat, tree = _new_mat(name)
    out, bsdf = _out_bsdf(tree, loc_x=1000)
    c = _coord(tree, loc_x=-1000)

    tex_node = _load_image_texture(tree, "banner_dragon_diffuse.png", c, loc_x=-700, loc_y=120)
    if tex_node is not None:
        def_red = (0.55, 0.12, 0.12)
        cur_rgb = (color[0], color[1], color[2])
        diff = sum(abs(a - b) for a, b in zip(cur_rgb, def_red))
        if diff > 0.08:
            tint = tree.nodes.new("ShaderNodeMix")
            tint.data_type = 'RGBA'
            tint.blend_type = 'COLOR'
            tint.inputs["Factor"].default_value = 0.55
            tint.location = (-350, 120)
            tree.links.new(tex_node.outputs["Color"], tint.inputs["A"])
            tint.inputs["B"].default_value = color
            out_col = tint.outputs["Result"]
        else:
            out_col = tex_node.outputs["Color"]
        _apply_ao(tree, bsdf, out_col, strength=0.35, distance=0.15)
        _setup_pbr(tree, bsdf, out, roughness=0.75, metallic=0.0)
        # Connect texture alpha to BSDF alpha for transparent cutout shape
        if "Alpha" in bsdf.inputs and "Alpha" in tex_node.outputs:
            tree.links.new(tex_node.outputs["Alpha"], bsdf.inputs["Alpha"])
        try:
            mat.blend_method = 'CLIP'
            mat.shadow_method = 'CLIP'
        except Exception:
            pass
        return mat

    _set_bsdf_input(bsdf, "Base Color", color)
    _setup_pbr(tree, bsdf, out, roughness=0.82, metallic=0.0)
    return mat


def create_stylized_hajfin_banner(name="M_Building_Banner", color=(0.15, 0.45, 0.55, 1.0)):
    """Weathered tribal shark heraldic standard with hand-painted predatory shark emblem."""
    mat, tree = _new_mat(name)
    out, bsdf = _out_bsdf(tree, loc_x=1000)
    c = _coord(tree, loc_x=-1000)

    tex_node = _load_image_texture(tree, "hajfin_banner_shark_diffuse.png", c, loc_x=-700, loc_y=120)
    if tex_node is not None:
        out_col = tex_node.outputs["Color"]
        _apply_ao(tree, bsdf, out_col, strength=0.25, distance=0.15)
        if "Alpha" in bsdf.inputs and "Alpha" in tex_node.outputs:
            tree.links.new(tex_node.outputs["Alpha"], bsdf.inputs["Alpha"])
        _setup_pbr(tree, bsdf, out, roughness=0.78, metallic=0.0)
        for attr, val in (("blend_method", 'CLIP'), ("shadow_method", 'CLIP'),
                          ("surface_render_method", 'DITHERED')):
            try:
                setattr(mat, attr, val)
            except Exception:
                pass
        try:
            mat.clip_threshold = 0.20
        except Exception:
            pass
        return mat

    _set_bsdf_input(bsdf, "Base Color", color)
    _setup_pbr(tree, bsdf, out, roughness=0.82, metallic=0.0)
    return mat


# ---------------------------------------------------------------------------
# 10. Log Ends — Concentric tree rings with warm core & swirl
# ---------------------------------------------------------------------------
def create_stylized_log_ends(name="M_Building_Log_End", color=(0.50, 0.34, 0.18, 1.0)):
    """
    Authentic stylized log cross-section:
    Uses radial UV coordinates centered at (0.5, 0.5).
    Concentric spherical ring waves with organic swirl distortion,
    dark amber pith core, rich heartwood, and golden sapwood rim.
    """
    mat, tree = _new_mat(name)
    out, bsdf = _out_bsdf(tree, loc_x=1400)
    c = _coord(tree, loc_x=-1200)

    tex_node = _load_image_texture(tree, "log_end_diffuse.jpg", c, loc_x=-800, loc_y=120, scale=(1.0, 1.0, 1.0))
    if tex_node is not None:
        tint = tree.nodes.new("ShaderNodeMix")
        tint.data_type = 'RGBA'
        tint.blend_type = 'MULTIPLY'
        tint.location = (-250, 120)
        tint.inputs["Factor"].default_value = 0.20
        tree.links.new(tex_node.outputs["Color"], tint.inputs["A"])
        tint.inputs["B"].default_value = color
        painted = _warm_painterly_pass(tree, c, tint.outputs["Result"], loc_x=20, loc_y=-260, strength=0.08, scale=1.4)
        _apply_ao(tree, bsdf, painted, strength=0.48, distance=0.12)
        _setup_pbr(tree, bsdf, out, roughness=0.80)
        return mat

    center_sub = tree.nodes.new("ShaderNodeVectorMath")
    center_sub.location = (-980, 80)
    center_sub.operation = 'SUBTRACT'
    center_sub.inputs[1].default_value = (0.5, 0.5, 0.0)
    tree.links.new(c.outputs["UV"], center_sub.inputs[0])

    swirl_noise = tree.nodes.new("ShaderNodeTexNoise")
    swirl_noise.location = (-980, -180)
    swirl_noise.inputs["Scale"].default_value = 2.2
    swirl_noise.inputs["Detail"].default_value = 2.0
    tree.links.new(center_sub.outputs["Vector"], swirl_noise.inputs["Vector"])

    swirl_mix = tree.nodes.new("ShaderNodeMix")
    swirl_mix.data_type = 'VECTOR'
    swirl_mix.location = (-740, 0)
    swirl_mix.inputs["Factor"].default_value = 0.12
    tree.links.new(center_sub.outputs["Vector"], swirl_mix.inputs["A"])
    tree.links.new(swirl_noise.outputs["Color"], swirl_mix.inputs["B"])

    rings = tree.nodes.new("ShaderNodeTexWave")
    rings.location = (-500, 100)
    rings.wave_type = 'RINGS'
    rings.rings_direction = 'SPHERICAL'
    rings.wave_profile = 'SIN'
    rings.inputs["Scale"].default_value = 4.8
    rings.inputs["Distortion"].default_value = 4.0
    rings.inputs["Detail"].default_value = 3.0
    tree.links.new(swirl_mix.outputs["Result"], rings.inputs["Vector"])

    rad_dist = tree.nodes.new("ShaderNodeVectorMath")
    rad_dist.location = (-500, -140)
    rad_dist.operation = 'LENGTH'
    tree.links.new(center_sub.outputs["Vector"], rad_dist.inputs[0])

    c_pith    = (color[0] * 0.22, color[1] * 0.14, color[2] * 0.08, 1.0)
    c_heart   = (color[0], color[1], color[2], 1.0)
    c_sapwood = (min(1.0, color[0] * 1.45), min(1.0, color[1] * 1.34), min(1.0, color[2] * 1.18), 1.0)
    c_bark    = (color[0] * 0.18, color[1] * 0.11, color[2] * 0.06, 1.0)

    rad_ramp = tree.nodes.new("ShaderNodeValToRGB")
    rad_ramp.location = (-260, -140)
    rad_ramp.color_ramp.interpolation = 'LINEAR'
    rad_ramp.color_ramp.elements[0].position = 0.0
    rad_ramp.color_ramp.elements[0].color = c_pith
    el1 = rad_ramp.color_ramp.elements.new(0.20)
    el1.color = c_heart
    el2 = rad_ramp.color_ramp.elements.new(0.40)
    el2.color = c_sapwood
    rad_ramp.color_ramp.elements[1].position = 0.48
    rad_ramp.color_ramp.elements[1].color = c_bark
    tree.links.new(rad_dist.outputs["Value"], rad_ramp.inputs["Fac"])

    ring_ramp = tree.nodes.new("ShaderNodeValToRGB")
    ring_ramp.location = (-260, 100)
    ring_ramp.color_ramp.interpolation = 'LINEAR'
    ring_ramp.color_ramp.elements[0].color = (0.35, 0.35, 0.35, 1.0)
    ring_ramp.color_ramp.elements[1].color = (1.00, 1.00, 1.00, 1.0)
    tree.links.new(rings.outputs["Fac"], ring_ramp.inputs["Fac"])

    combine = tree.nodes.new("ShaderNodeMix")
    combine.data_type = 'RGBA'
    combine.blend_type = 'OVERLAY'
    combine.location = (0, 0)
    combine.inputs["Factor"].default_value = 0.60
    tree.links.new(rad_ramp.outputs["Color"], combine.inputs["A"])
    tree.links.new(ring_ramp.outputs["Color"], combine.inputs["B"])

    _apply_ao(tree, bsdf, combine.outputs["Result"], strength=0.50, distance=0.12)
    _setup_pbr(tree, bsdf, out, roughness=0.86)
    return mat


# ---------------------------------------------------------------------------
# 11. Log Walls — Cylindrical lengthwise grain on horizontal logs
# ---------------------------------------------------------------------------

def create_stylized_log(name="M_Building_Log", color=(0.34, 0.22, 0.12, 1.0)):
    """
    Horizontal log material:
    Physical 3D rounded cylinders need natural organic bark/wood flow,
    NOT straight repeating sawteeth lines drawn across them!
    Uses handpainted rustic log bark texture with longitudinal grain.
    """
    mat, tree = _new_mat(name)
    out, bsdf = _out_bsdf(tree, loc_x=1400)
    c = _coord(tree, loc_x=-1100)

    tex_node = _load_image_texture(tree, "log_bark_diffuse.jpg", c, loc_x=-800, loc_y=120, scale=(1.0, 0.40, 1.0))
    if tex_node is not None:
        tint = tree.nodes.new("ShaderNodeMix")
        tint.data_type = 'RGBA'
        tint.blend_type = 'MULTIPLY'
        tint.location = (-250, 120)
        tint.inputs["Factor"].default_value = 0.12
        tree.links.new(tex_node.outputs["Color"], tint.inputs["A"])
        tint.inputs["B"].default_value = color
        painted = _warm_painterly_pass(tree, c, tint.outputs["Result"], loc_x=20, loc_y=-260, strength=0.06, scale=1.4)
        _apply_ao(tree, bsdf, painted, strength=0.45, distance=0.12)
        _setup_pbr(tree, bsdf, out, roughness=0.76)
        return mat

    c_dark  = (color[0] * 0.25, color[1] * 0.18, color[2] * 0.12, 1.0)
    c_mid   = (color[0], color[1], color[2], 1.0)
    c_light = (min(1.0, color[0] * 1.45), min(1.0, color[1] * 1.34), min(1.0, color[2] * 1.20), 1.0)

    grain = _wood_grain_nodes(tree, c, loc_x=-850,
                              scale_u=0.35, scale_v=0.04, warp_amount=0.35,
                              color_dark=c_dark, color_mid=c_mid, color_light=c_light)

    anti = tree.nodes.new("ShaderNodeTexNoise")
    anti.location = (-100, -320)
    anti.inputs["Scale"].default_value = 0.30
    anti.inputs["Detail"].default_value = 2.0
    tree.links.new(c.outputs["UV"], anti.inputs["Vector"])

    anti_mix = tree.nodes.new("ShaderNodeMix")
    anti_mix.data_type = 'RGBA'
    anti_mix.blend_type = 'OVERLAY'
    anti_mix.location = (140, 0)
    anti_mix.inputs["Factor"].default_value = 0.12
    tree.links.new(grain, anti_mix.inputs["A"])
    tree.links.new(anti.outputs["Color"], anti_mix.inputs["B"])

    _apply_ao(tree, bsdf, anti_mix.outputs["Result"], strength=0.55, distance=0.15)
    _setup_pbr(tree, bsdf, out, roughness=0.82)
    return mat


# ---------------------------------------------------------------------------
# 12. Stairs — Clean wood for stair treads & stringers
# ---------------------------------------------------------------------------

def create_stylized_stairs(name="M_Building_Stairs", color=(0.32, 0.20, 0.11, 1.0)):
    """Clean stylized timber for staircase treads, stringers and risers."""
    mat, tree = _new_mat(name)
    out, bsdf = _out_bsdf(tree, loc_x=1400)
    c = _coord(tree, loc_x=-1100)

    tex_node = _load_image_texture(tree, "timber_beam_diffuse.jpg", c, loc_x=-800, loc_y=120, scale=(1.0, 1.0, 1.0))
    if tex_node is not None:
        tint = tree.nodes.new("ShaderNodeMix")
        tint.data_type = 'RGBA'
        tint.blend_type = 'MULTIPLY'
        tint.location = (-250, 120)
        tint.inputs["Factor"].default_value = 0.35
        tree.links.new(tex_node.outputs["Color"], tint.inputs["A"])
        tint.inputs["B"].default_value = color
        painted = _warm_painterly_pass(tree, c, tint.outputs["Result"], loc_x=20, loc_y=-260, strength=0.08, scale=1.2)
        _apply_ao(tree, bsdf, painted, strength=0.45, distance=0.12)
        _setup_pbr(tree, bsdf, out, roughness=0.76)
        return mat

    return create_stylized_timber(name, color=color)


def create_stylized_tarp(name="M_Building_Tarp", color=(0.84, 0.76, 0.65, 1.0)):
    """
    Hand-painted rustic canvas tarpaulin / coarse textile fabric material.
    Uses seamless handpainted coarse textile weave texture with warm organic shading.
    """
    mat, tree = _new_mat(name)
    out, bsdf = _out_bsdf(tree, loc_x=1400)
    c = _coord(tree, loc_x=-1100)

    tex_node = _load_image_texture(tree, "tarp_fabric_diffuse.png", c, loc_x=-800, loc_y=120, scale=(1.2, 1.2, 1.2))
    if tex_node is not None:
        tint = tree.nodes.new("ShaderNodeMix")
        tint.data_type = 'RGBA'
        tint.blend_type = 'MULTIPLY'
        tint.location = (-250, 120)
        tint.inputs["Factor"].default_value = 0.20
        tree.links.new(tex_node.outputs["Color"], tint.inputs["A"])
        tint.inputs["B"].default_value = color
        painted = _warm_painterly_pass(tree, c, tint.outputs["Result"], loc_x=20, loc_y=-260, strength=0.06, scale=1.6)
        _apply_ao(tree, bsdf, painted, strength=0.48, distance=0.15)
        _setup_pbr(tree, bsdf, out, roughness=0.92)
        return mat

    # Missing texture: plain tinted BSDF (never pass a tuple into _apply_ao).
    _set_bsdf_input(bsdf, "Base Color", color)
    _setup_pbr(tree, bsdf, out, roughness=0.92)
    return mat


def create_stylized_hajfin_tarp(name="M_Building_Hajfin_Tarp", color=None):
    """Weathered Hajfin sailcloth with sea-dark dye, salt fade, and coarse canvas weave."""
    mat, tree = _new_mat(name)
    out, bsdf = _out_bsdf(tree, loc_x=1400)
    c = _coord(tree, loc_x=-1200)

    # Use canvas.png for authentic coarse textile weave if present, otherwise procedural weave
    tex_node = _load_image_texture(tree, "canvas.png", c, loc_x=-900, loc_y=120, scale=(1.4, 1.4, 1.4))

    stain = tree.nodes.new("ShaderNodeTexNoise")
    stain.location = (-900, -160)
    stain.inputs["Scale"].default_value = 2.4
    stain.inputs["Detail"].default_value = 3.5
    stain.inputs["Roughness"].default_value = 0.78
    tree.links.new(c.outputs["Generated"], stain.inputs["Vector"])

    # Sea-weathered sailcloth gradient: dark salt-stained olive-slate to sun-bleached canvas
    ramp = tree.nodes.new("ShaderNodeValToRGB")
    ramp.location = (-620, 80)
    ramp.color_ramp.interpolation = 'EASE'
    default_c0 = (0.045, 0.085, 0.090, 1.0)
    default_c1 = (0.28, 0.32, 0.29, 1.0)
    if color is not None:
        c0 = (color[0] * 0.35, color[1] * 0.35, color[2] * 0.35, 1.0)
        c1 = (min(1.0, color[0] * 1.1), min(1.0, color[1] * 1.1), min(1.0, color[2] * 1.1), 1.0)
    else:
        c0, c1 = default_c0, default_c1
    ramp.color_ramp.elements[0].color = c0
    ramp.color_ramp.elements[1].color = c1
    tree.links.new(stain.outputs["Fac"], ramp.inputs["Fac"])

    if tex_node is not None:
        mix = tree.nodes.new("ShaderNodeMix")
        mix.data_type = 'RGBA'
        mix.blend_type = 'MULTIPLY'
        mix.location = (-260, 80)
        mix.inputs["Factor"].default_value = 0.65
        tree.links.new(ramp.outputs["Color"], mix.inputs["A"])
        tree.links.new(tex_node.outputs["Color"], mix.inputs["B"])
        base_color_out = mix.outputs["Result"]
        height_src = tex_node.outputs["Color"]
    else:
        weave = tree.nodes.new("ShaderNodeTexNoise")
        weave.location = (-900, 120)
        weave.inputs["Scale"].default_value = 22.0
        weave.inputs["Detail"].default_value = 2.0
        weave.inputs["Roughness"].default_value = 0.72
        tree.links.new(c.outputs["UV"], weave.inputs["Vector"])

        mix = tree.nodes.new("ShaderNodeMix")
        mix.data_type = 'RGBA'
        mix.blend_type = 'MULTIPLY'
        mix.location = (-260, 80)
        mix.inputs["Factor"].default_value = 0.35
        tree.links.new(ramp.outputs["Color"], mix.inputs["A"])
        tree.links.new(weave.outputs["Fac"], mix.inputs["B"])
        base_color_out = mix.outputs["Result"]
        height_src = weave.outputs["Fac"]

    # Pirate rust-red patched repair dye breakup
    rust = tree.nodes.new("ShaderNodeValToRGB")
    rust.location = (-620, -180)
    rust.color_ramp.elements[0].color = (0.04, 0.07, 0.07, 1.0)
    rust.color_ramp.elements[1].color = (0.28, 0.11, 0.06, 1.0)
    tree.links.new(stain.outputs["Fac"], rust.inputs["Fac"])

    patch_mix = tree.nodes.new("ShaderNodeMix")
    patch_mix.data_type = 'RGBA'
    patch_mix.blend_type = 'MIX'
    patch_mix.location = (20, 80)
    patch_mix.inputs["Factor"].default_value = 0.22
    tree.links.new(base_color_out, patch_mix.inputs["A"])
    tree.links.new(rust.outputs["Color"], patch_mix.inputs["B"])

    painted = _warm_painterly_pass(tree, c, patch_mix.outputs["Result"], loc_x=280, loc_y=80, strength=0.06, scale=1.4)
    _apply_ao(tree, bsdf, painted, strength=0.45, distance=0.20)

    bump = tree.nodes.new("ShaderNodeBump")
    bump.location = (680, -180)
    bump.inputs["Strength"].default_value = 0.18
    bump.inputs["Distance"].default_value = 0.04
    tree.links.new(height_src, bump.inputs["Height"])
    tree.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    _setup_pbr(tree, bsdf, out, roughness=0.94, metallic=0.0)
    return mat


def create_stylized_clay(name="M_Building_Clay", color=(0.82, 0.52, 0.36, 1.0)):
    """
    Hand-painted warm terracotta / earthenware pottery material.
    Uses clay_diffuse.png with warm painterly shading and soft ceramic roughness.
    """
    mat, tree = _new_mat(name)
    out, bsdf = _out_bsdf(tree, loc_x=1400)
    c = _coord(tree, loc_x=-1100)

    tex_node = _load_image_texture(tree, "clay_diffuse.png", c, loc_x=-800, loc_y=120, scale=(1.0, 1.0, 1.0))
    if tex_node is not None:
        tint = tree.nodes.new("ShaderNodeMix")
        tint.data_type = 'RGBA'
        tint.blend_type = 'MULTIPLY'
        tint.location = (-250, 120)
        tint.inputs["Factor"].default_value = 0.12
        tree.links.new(tex_node.outputs["Color"], tint.inputs["A"])
        tint.inputs["B"].default_value = color
        painted = _warm_painterly_pass(tree, c, tint.outputs["Result"], loc_x=20, loc_y=-260, strength=0.06, scale=1.4)
        _apply_ao(tree, bsdf, painted, strength=0.50, distance=0.15)
        _setup_pbr(tree, bsdf, out, roughness=0.68)
        return mat

    # Missing texture: plain tinted BSDF (never pass a tuple into _apply_ao).
    _set_bsdf_input(bsdf, "Base Color", color)
    _setup_pbr(tree, bsdf, out, roughness=0.68)
    return mat


def create_stylized_fabric(name, texture_filename, color=(1.0, 1.0, 1.0, 1.0), roughness=0.92):
    """Woven cloth from a packaged fabric texture with a painterly finish.

    Generic helper so each fabric colour/pattern is one call (DRY): the
    weave texture carries the detail, ``color`` only tints it.
    """
    mat, tree = _new_mat(name)
    out, bsdf = _out_bsdf(tree, loc_x=1400)
    c = _coord(tree, loc_x=-1100)

    tex_node = _load_image_texture(tree, texture_filename, c, loc_x=-800, loc_y=120,
                                   scale=(1.2, 1.2, 1.2))
    if tex_node is not None:
        tint = tree.nodes.new("ShaderNodeMix")
        tint.data_type = 'RGBA'
        tint.blend_type = 'MULTIPLY'
        tint.location = (-250, 120)
        tint.inputs["Factor"].default_value = 0.25
        tree.links.new(tex_node.outputs["Color"], tint.inputs["A"])
        tint.inputs["B"].default_value = color
        painted = _warm_painterly_pass(tree, c, tint.outputs["Result"], loc_x=20, loc_y=-260,
                                       strength=0.06, scale=1.6)
        _apply_ao(tree, bsdf, painted, strength=0.45, distance=0.14)
        _setup_pbr(tree, bsdf, out, roughness=roughness)
        return mat

    # Missing texture: plain tinted BSDF (never pass a tuple into _apply_ao).
    _set_bsdf_input(bsdf, "Base Color", color)
    _setup_pbr(tree, bsdf, out, roughness=roughness)
    return mat


# Backward compatibility aliases
create_stylized_log_walls = create_stylized_log
create_stylized_plank_siding = create_stylized_interior_planks
create_stylized_floor = create_stylized_floorboards


def create_stylized_leather(name="M_Building_Leather", color=(0.45, 0.26, 0.15, 1.0),
                            texture="leather_1.jpg"):
    """Tooled book-binding leather with a painterly finish (two variants)."""
    return create_stylized_fabric(name, texture, color=color, roughness=0.72)


def create_stylized_book_paper(name="M_Building_Book_Paper",
                               color=(0.92, 0.86, 0.72, 1.0)):
    """Page-block paper (book_side_paper.png): horizontal page lines."""
    return create_stylized_fabric(name, "book_side_paper.png", color=color, roughness=0.95)


def create_stylized_open_book(name="M_Building_Open_Book",
                              texture="open_book_page.jpg"):
    """Illuminated open grimoire page spread with Latin text, drop caps, and astronomical seals.

    Dedicated builder (not the shared fabric helper): the page overlay faces
    carry exact 0-1 spread UVs, so the Mapping node stays at identity scale.
    The shared fabric helper's 1.2x tiling would push the crop past the
    parchment into the table/feather/inkwell photo margins.
    """
    mat, tree = _new_mat(name)
    out, bsdf = _out_bsdf(tree, loc_x=1400)
    c = _coord(tree, loc_x=-1100)
    color = (0.94, 0.90, 0.82, 1.0)

    tex_node = _load_image_texture(tree, texture, c, loc_x=-800, loc_y=120,
                                   scale=(1.0, 1.0, 1.0))
    if tex_node is not None:
        tex_node.extension = 'CLIP'
        tint = tree.nodes.new("ShaderNodeMix")
        tint.data_type = 'RGBA'
        tint.blend_type = 'MULTIPLY'
        tint.location = (-250, 120)
        tint.inputs["Factor"].default_value = 0.25
        tree.links.new(tex_node.outputs["Color"], tint.inputs["A"])
        tint.inputs["B"].default_value = color
        painted = _warm_painterly_pass(tree, c, tint.outputs["Result"], loc_x=20, loc_y=-260,
                                       strength=0.06, scale=1.6)
        _apply_ao(tree, bsdf, painted, strength=0.45, distance=0.14)
        _setup_pbr(tree, bsdf, out, roughness=0.92)
        return mat

    # Missing texture: plain tinted BSDF (never pass a tuple into _apply_ao).
    _set_bsdf_input(bsdf, "Base Color", color)
    _setup_pbr(tree, bsdf, out, roughness=0.92)
    return mat


def create_stylized_wax(name="M_Building_Wax", color=(0.94, 0.88, 0.76, 1.0)):
    """Candle wax (wax.jpg) with a soft low-roughness finish."""
    return create_stylized_fabric(name, "wax.jpg", color=color, roughness=0.55)


def create_stylized_rug(name="M_Building_Rug", texture_name="rug_crimson_ornate.png"):
    """Stylized woven carpet with transparent alpha fringe/tassels cutout."""
    mat, tree = _new_mat(name)
    out, bsdf = _out_bsdf(tree, loc_x=1000)
    c = _coord(tree, loc_x=-1000)

    tex_node = _load_image_texture(tree, texture_name, c, loc_x=-700, loc_y=120)
    if tex_node is not None:
        tex_node.extension = 'CLIP'
        tree.links.new(tex_node.outputs["Color"], bsdf.inputs["Base Color"])
        if "Alpha" in bsdf.inputs and "Alpha" in tex_node.outputs:
            tree.links.new(tex_node.outputs["Alpha"], bsdf.inputs["Alpha"])
        _setup_pbr(tree, bsdf, out, roughness=0.88, metallic=0.0)
        try:
            mat.blend_method = 'CLIP'
            mat.shadow_method = 'CLIP'
        except Exception:
            pass
        return mat

    _set_bsdf_input(bsdf, "Base Color", (0.55, 0.12, 0.15, 1.0))
    _setup_pbr(tree, bsdf, out, roughness=0.88, metallic=0.0)
    return mat


def create_stylized_plant(name="M_Building_Plant"):
    """Simple flat foliage green (no busy leaf print) for potted plants."""
    mat, tree = _new_mat(name)
    out, bsdf = _out_bsdf(tree, loc_x=1400)
    _set_bsdf_input(bsdf, "Base Color", (0.16, 0.42, 0.13, 1.0))
    _setup_pbr(tree, bsdf, out, roughness=0.62)
    return mat


def create_stylized_pumpkin(name="M_Building_Pumpkin"):
    """Flat stylized pumpkin skin (handpainted orange, no texture for now)."""
    mat, tree = _new_mat(name)
    out, bsdf = _out_bsdf(tree, loc_x=1400)
    _set_bsdf_input(bsdf, "Base Color", (0.98, 0.34, 0.03, 1.0))
    _setup_pbr(tree, bsdf, out, roughness=0.55)
    return mat


def create_stylized_pumpkin_stem(name="M_Building_Pumpkin_Stem"):
    """Flat stylized stalk green for the pumpkin stem."""
    mat, tree = _new_mat(name)
    out, bsdf = _out_bsdf(tree, loc_x=1400)
    _set_bsdf_input(bsdf, "Base Color", (0.20, 0.42, 0.13, 1.0))
    _setup_pbr(tree, bsdf, out, roughness=0.72)
    return mat


def create_stylized_bread(name="M_Building_Bread"):
    """Crusty baked artisan bread crust using bread_crust_diffuse.jpg."""
    return create_stylized_fabric(name, "bread_crust_diffuse.jpg", color=(1.0, 0.95, 0.90, 1.0), roughness=0.88)


def create_stylized_canvas(name="M_Building_Canvas"):
    """Plain woven canvas sacking (canvas.png) for grain sacks and covers."""
    return create_stylized_fabric(name, "canvas.png", color=(1.0, 0.98, 0.94, 1.0), roughness=0.90)


def create_stylized_fish(name="M_Building_Fish"):
    """Handpainted fish (fish.png): exact 0-1 atlas UVs, no tiling crop."""
    mat, tree = _new_mat(name)
    out, bsdf = _out_bsdf(tree, loc_x=1000)
    c = _coord(tree, loc_x=-1000)
    tex_node = _load_image_texture(tree, "fish.png", c, loc_x=-700, loc_y=120,
                                   scale=(1.0, 1.0, 1.0))
    if tex_node is not None:
        tree.links.new(tex_node.outputs["Color"], bsdf.inputs["Base Color"])
        _setup_pbr(tree, bsdf, out, roughness=0.45, metallic=0.0)
        return mat
    _set_bsdf_input(bsdf, "Base Color", (0.35, 0.50, 0.55, 1.0))
    _setup_pbr(tree, bsdf, out, roughness=0.45, metallic=0.0)
    return mat


def create_stylized_terracotta_brick(name="M_Building_Terracotta_Brick"):
    """Terracotta brick masonry (terracotta_brick_diffuse.jpg), tiled to suit
    the smith's forge body and flue."""
    mat, tree = _new_mat(name)
    out, bsdf = _out_bsdf(tree, loc_x=1000)
    c = _coord(tree, loc_x=-1000)
    tex_node = _load_image_texture(tree, "terracotta_brick_diffuse.jpg", c,
                                   loc_x=-700, loc_y=120, scale=(1.1, 1.1, 1.1))
    if tex_node is not None:
        _apply_ao(tree, bsdf, tex_node.outputs["Color"], strength=0.34, distance=0.12)
        _setup_pbr(tree, bsdf, out, roughness=0.88, metallic=0.0)
        return mat
    _set_bsdf_input(bsdf, "Base Color", (0.72, 0.34, 0.20, 1.0))
    _setup_pbr(tree, bsdf, out, roughness=0.88)
    return mat


def create_stylized_meat(name="M_Building_Meat"):
    """Handpainted butcher cuts (meat.jpg): exact 0-1 atlas UVs, no tiling."""
    mat, tree = _new_mat(name)
    out, bsdf = _out_bsdf(tree, loc_x=1000)
    c = _coord(tree, loc_x=-1000)
    tex_node = _load_image_texture(tree, "meat.jpg", c, loc_x=-700, loc_y=120,
                                   scale=(1.0, 1.0, 1.0))
    if tex_node is not None:
        tree.links.new(tex_node.outputs["Color"], bsdf.inputs["Base Color"])
        _setup_pbr(tree, bsdf, out, roughness=0.55, metallic=0.0)
        return mat
    _set_bsdf_input(bsdf, "Base Color", (0.55, 0.16, 0.14, 1.0))
    _setup_pbr(tree, bsdf, out, roughness=0.55, metallic=0.0)
    return mat


def create_stylized_bread_fbx(name="M_Building_Bread_FBX"):
    """Artist bread prop texture (bread.png): exact 0-1 UVs, no tiling."""
    mat, tree = _new_mat(name)
    out, bsdf = _out_bsdf(tree, loc_x=1000)
    c = _coord(tree, loc_x=-1000)
    tex_node = _load_image_texture(tree, "bread.png", c, loc_x=-700, loc_y=120,
                                   scale=(1.0, 1.0, 1.0))
    if tex_node is not None:
        tree.links.new(tex_node.outputs["Color"], bsdf.inputs["Base Color"])
        _setup_pbr(tree, bsdf, out, roughness=0.85, metallic=0.0)
        return mat
    _set_bsdf_input(bsdf, "Base Color", (0.78, 0.52, 0.28, 1.0))
    _setup_pbr(tree, bsdf, out, roughness=0.85, metallic=0.0)
    return mat


def create_stylized_upholstery(name="M_Building_Upholstery"):
    """Rich medieval damask brocade velvet upholstery for sofas and armchairs."""
    return create_stylized_fabric(name, "upholstery_damask_diffuse.jpg", color=(1.0, 1.0, 1.0, 1.0), roughness=0.75)


def create_stylized_linen(name="M_Building_Cloth_Linen"):
    """Woven checkered rustic linen cloth for kitchen towels and folded cloth."""
    return create_stylized_fabric(name, "kitchen_cloth_diffuse.jpg", color=(1.0, 1.0, 1.0, 1.0), roughness=0.92)


def create_stylized_bottle_glass(name="M_Building_Bottle_Glass", color=(0.12, 0.28, 0.16, 1.0)):
    """Deep green or amber tinted glass for wine bottles, flasks and potions."""
    mat, tree = _new_mat(name)
    out, bsdf = _out_bsdf(tree, loc_x=1000)
    _set_bsdf_input(bsdf, "Base Color", color)
    _setup_pbr(tree, bsdf, out, roughness=0.14, metallic=0.0)
    if "Transmission Weight" in bsdf.inputs:
        bsdf.inputs["Transmission Weight"].default_value = 0.82
    elif "Transmission" in bsdf.inputs:
        bsdf.inputs["Transmission"].default_value = 0.82
    if "IOR" in bsdf.inputs:
        bsdf.inputs["IOR"].default_value = 1.0
    return mat


def create_stylized_water(name="M_Water", color=(0.16, 0.38, 0.50, 1.0)):
    """Clear blue courtyard water for fountain pools and well surfaces."""
    mat, tree = _new_mat(name)
    out, bsdf = _out_bsdf(tree, loc_x=1000)
    _set_bsdf_input(bsdf, "Base Color", color)
    _setup_pbr(tree, bsdf, out, roughness=0.08, metallic=0.0)
    if "Transmission Weight" in bsdf.inputs:
        bsdf.inputs["Transmission Weight"].default_value = 0.75
    elif "Transmission" in bsdf.inputs:
        bsdf.inputs["Transmission"].default_value = 0.75
    if "IOR" in bsdf.inputs:
        bsdf.inputs["IOR"].default_value = 1.0
    return mat


def create_stylized_driftwood(name="M_Building_Driftwood", color=None):
    """Hajfin driftwood plank siding (baked texture - see tools/bake_hajfin_textures.py)."""
    return _baked_surface(name, "hajfin_driftwood", 0.82,
                          fallback_color=color or (0.58, 0.36, 0.20, 1.0),
                          normal_strength=0.9)


def _procedural_driftwood(name="M_Building_Driftwood", color=None):
    """Weathered, rich stylized pirate wood planks with warm amber/honey tones for Hajfin wall siding.
    Uses a crisp, single-sample diffuse map with painterly pass and subtle ambient occlusion."""
    mat, tree = _new_mat(name)
    out, bsdf = _out_bsdf(tree, loc_x=1200)
    c = _coord(tree, loc_x=-1200)
    tex_node = _load_image_texture(tree, "pirate_timber_diffuse.jpg", c, loc_x=-850, loc_y=200, scale=(1.0, 1.0, 1.0))
    if tex_node is not None:
        base_col = tex_node.outputs["Color"]

        if color is not None:
            tint = tree.nodes.new("ShaderNodeMix")
            tint.data_type = 'RGBA'
            tint.blend_type = 'MULTIPLY'
            tint.location = (-160, 100)
            tint.inputs["Factor"].default_value = 0.15
            tree.links.new(base_col, tint.inputs["A"])
            tint.inputs["B"].default_value = color
            color_out = tint.outputs["Result"]
        else:
            color_out = base_col

        painted = _warm_painterly_pass(tree, c, color_out, loc_x=80, loc_y=-210, strength=0.06, scale=1.1)
        macro = _anti_repetition_wash(tree, c, painted, loc_x=320, loc_y=-210, strength=0.08, scale=0.32)
        _apply_ao(tree, bsdf, macro, strength=0.50, distance=0.20)
        _setup_pbr(tree, bsdf, out, roughness=0.82, metallic=0.0)

        bump = tree.nodes.new("ShaderNodeBump")
        bump.location = (680, -210)
        bump.inputs["Strength"].default_value = 0.18
        bump.inputs["Distance"].default_value = 0.03
        tree.links.new(base_col, bump.inputs["Height"])
        tree.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
        return mat

    _set_bsdf_input(bsdf, "Base Color", color or (0.58, 0.36, 0.20, 1.0))
    _setup_pbr(tree, bsdf, out, roughness=0.82)
    return mat


def create_stylized_painted_planks(name="M_Building_Painted_Planks", color=(0.62, 0.18, 0.13, 1.0),
                                   paint_coverage=0.72):
    """Half worn-off painted planks (baked texture, dull red or sea blue)."""
    key = "hajfin_painted_blue" if color[2] > color[0] else "hajfin_painted_red"
    return _baked_surface(name, key, 0.78, fallback_color=color, normal_strength=0.9)


def _procedural_painted_planks(name="M_Building_Painted_Planks", color=(0.62, 0.18, 0.13, 1.0),
                               paint_coverage=0.74):
    """Weathered, chipped painted wood planks (dull crimson pirate red or sea blue)
    with a procedural peeling mask revealing the raw aged driftwood planks underneath.

    The base grain uses the very same ``pirate_timber_diffuse.jpg`` atlas as
    :func:`create_stylized_driftwood` so the exposed wood under the flaked paint
    matches the surrounding Hajfin plank siding exactly.
    ``paint_coverage`` drives how much paint survives (0 = bare wood, 1 = solid paint).
    """
    mat, tree = _new_mat(name)
    out, bsdf = _out_bsdf(tree, loc_x=1400)
    c = _coord(tree, loc_x=-1400)

    # 1. Base aged driftwood diffuse texture (same atlas as the Hajfin plank siding)
    tex_node = _load_image_texture(tree, "pirate_timber_diffuse.jpg", c, loc_x=-1050, loc_y=250, scale=(1.0, 1.0, 1.0))
    if tex_node is None:
        tex_node = _load_image_texture(tree, "facade_wood_planks_diffuse.jpg", c, loc_x=-1050, loc_y=250, scale=(1.0, 1.0, 1.0))

    if tex_node is not None:
        driftwood_col = tex_node.outputs["Color"]
    else:
        driftwood_col = None

    # 2. Peeling / chipped paint mask via (tileable) noise + high-contrast color ramp
    noise = _tileable_noise(tree, c, scale=4.5, detail=4.0, roughness=0.65, loc=(-1200, -60))

    # 2b. Fine secondary grain so the chipped edges fray instead of reading as clean blobs
    fine_noise = _tileable_noise(tree, c, scale=22.0, detail=3.0, roughness=0.50, loc=(-1200, -360))

    mix_noise = tree.nodes.new("ShaderNodeMix")
    mix_noise.data_type = 'FLOAT'
    mix_noise.blend_type = 'MIX'
    mix_noise.location = (-640, -240)
    mix_noise.inputs["Factor"].default_value = 0.35
    tree.links.new(noise.outputs["Fac"], mix_noise.inputs[2])
    tree.links.new(fine_noise.outputs["Fac"], mix_noise.inputs[3])

    ramp = tree.nodes.new("ShaderNodeValToRGB")
    ramp.location = (-450, -100)
    ramp.color_ramp.interpolation = 'LINEAR'
    # Weathered chipping: paint survives on the ridges, bare wood shows in the worn hollows
    lo = max(0.02, min(0.95, 0.62 - paint_coverage * 0.42))
    hi = min(0.98, lo + 0.13)
    ramp.color_ramp.elements[0].position = lo
    ramp.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
    ramp.color_ramp.elements[1].position = hi
    ramp.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)
    tree.links.new(mix_noise.outputs[0], ramp.inputs["Fac"])
    paint_mask = ramp.outputs["Color"]

    # 3. Tinted paint color.  Multiplying the warm wood texture straight by a blue
    #    paint colour just yields muddy brown, so the grain is first desaturated to
    #    a luminance mask and only then tinted - giving a genuine painted board
    #    whose colour still carries the wood grain underneath.
    desat = tree.nodes.new("ShaderNodeHueSaturation")
    desat.location = (-880, 420)
    desat.inputs["Saturation"].default_value = 0.0
    if driftwood_col is not None:
        tree.links.new(driftwood_col, desat.inputs["Color"])

    _, _, a_paint, b_paint, paint_out = _mix_color(tree, blend_type='MULTIPLY', factor=0.94, loc=(-250, 200))
    if driftwood_col is not None:
        tree.links.new(desat.outputs["Color"], a_paint)
    else:
        a_paint.default_value = (0.62, 0.60, 0.56, 1.0)
    b_paint.default_value = color or (0.62, 0.18, 0.13, 1.0)

    # 4. Final blend: where paint_mask == 1, show paint; where paint_mask == 0, show the
    #    weathered bare boards underneath.  The bare wood is pulled towards grey so the
    #    flaked patches read as sun-bleached timber instead of bright orange camo.
    bare = tree.nodes.new("ShaderNodeHueSaturation")
    bare.location = (-620, -60)
    bare.inputs["Saturation"].default_value = 0.55
    bare.inputs["Value"].default_value = 0.92
    if driftwood_col is not None:
        tree.links.new(driftwood_col, bare.inputs["Color"])

    _, fac_final, a_final, b_final, final_col = _mix_color(tree, blend_type='MIX', loc=(200, 100))
    tree.links.new(paint_mask, fac_final)
    if driftwood_col is not None:
        tree.links.new(bare.outputs["Color"], a_final)
    else:
        a_final.default_value = (0.42, 0.32, 0.22, 1.0)
    tree.links.new(paint_out, b_final)

    painted_out = _warm_painterly_pass(tree, c, final_col, loc_x=450, loc_y=100, strength=0.06, scale=1.1)
    _apply_ao(tree, bsdf, painted_out, strength=0.50, distance=0.20)
    _setup_pbr(tree, bsdf, out, roughness=0.78, metallic=0.0)

    # 5. Normal / Bump: chipped paint edge relief
    bump = tree.nodes.new("ShaderNodeBump")
    bump.location = (850, -100)
    bump.inputs["Strength"].default_value = 0.25
    bump.inputs["Distance"].default_value = 0.025
    tree.links.new(paint_mask, bump.inputs["Height"])
    tree.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    return mat


def create_stylized_salvaged_planks(name="M_Building_Wood", color=(0.62, 0.52, 0.38, 1.0)):
    """Salt-bleached salvaged plank timber (baked texture)."""
    return _baked_surface(name, "hajfin_salvaged", 0.84,
                          fallback_color=color, normal_strength=0.9)


def _procedural_salvaged_planks(name="M_Building_Wood", color=(0.62, 0.52, 0.38, 1.0)):
    """Salt-bleached salvaged plank timber for Hajfin patchwork wall panels.

    Uses the brighter ``facade_wood_planks_diffuse.jpg`` atlas, desaturated and
    toned down, so the salvaged boards read as a clearly different, paler and
    greyer timber species from the warm honey driftwood siding - giving the
    "built from whatever they found" patchwork look.
    """
    mat, tree = _new_mat(name)
    out, bsdf = _out_bsdf(tree, loc_x=1200)
    c = _coord(tree, loc_x=-1200)
    tex_node = _load_image_texture(tree, "facade_wood_planks_diffuse.jpg", c, loc_x=-850, loc_y=200, scale=(1.0, 1.0, 1.0))
    if tex_node is None:
        tex_node = _load_image_texture(tree, "pirate_timber_diffuse.jpg", c, loc_x=-850, loc_y=200, scale=(1.0, 1.0, 1.0))

    if tex_node is not None:
        base_col = tex_node.outputs["Color"]
        # Wash the colour out so the warm orange atlas reads as pale weathered timber
        desat = tree.nodes.new("ShaderNodeHueSaturation")
        desat.location = (-620, 320)
        desat.inputs["Saturation"].default_value = 0.45
        tree.links.new(base_col, desat.inputs["Color"])

        tint = tree.nodes.new("ShaderNodeMix")
        tint.data_type = 'RGBA'
        tint.blend_type = 'MULTIPLY'
        tint.location = (-350, 200)
        tint.inputs["Factor"].default_value = 0.88
        tree.links.new(desat.outputs["Color"], tint.inputs["A"])
        tint.inputs["B"].default_value = color or (0.62, 0.52, 0.38, 1.0)
        color_out = tint.outputs["Result"]

        painted = _warm_painterly_pass(tree, c, color_out, loc_x=-80, loc_y=-210, strength=0.05, scale=1.0)
        macro = _anti_repetition_wash(tree, c, painted, loc_x=160, loc_y=-210, strength=0.07, scale=0.30)
        _apply_ao(tree, bsdf, macro, strength=0.52, distance=0.20)
        _setup_pbr(tree, bsdf, out, roughness=0.84, metallic=0.0)

        bump = tree.nodes.new("ShaderNodeBump")
        bump.location = (680, -210)
        bump.inputs["Strength"].default_value = 0.22
        bump.inputs["Distance"].default_value = 0.035
        tree.links.new(base_col, bump.inputs["Height"])
        tree.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
        return mat

    _set_bsdf_input(bsdf, "Base Color", color or (0.62, 0.52, 0.38, 1.0))
    _setup_pbr(tree, bsdf, out, roughness=0.84)
    return mat



# ---------------------------------------------------------------------------
# Export-friendly baked surface material
#
# Every Hajfin surface material is rendered once into a plain image texture by
# tools/bake_hajfin_textures.py and rebuilt here as a single Image Texture ->
# Base Color (plus a baked normal map).  Nothing else is left in the graph, so
# the material survives an FBX / glTF export into Unreal / Unity untouched
# instead of losing its stylised noise, tint and flaking-paint passes.
# ---------------------------------------------------------------------------

def _load_baked_image(filename, non_color=False):
    tex_path = _get_texture_path(filename)
    if not tex_path:
        return None
    img = bpy.data.images.get(filename)
    if img is None:
        try:
            img = bpy.data.images.load(tex_path)
        except Exception:
            return None
    if non_color:
        try:
            img.colorspace_settings.name = 'Non-Color'
        except Exception:
            pass
    return img


def _baked_surface(name, key, roughness, fallback_color=(0.6, 0.6, 0.6, 1.0),
                   normal_strength=1.0):
    """Material built only from baked image textures (engine-export clean)."""
    mat, tree = _new_mat(name)
    out, bsdf = _out_bsdf(tree, loc_x=620)
    tex = None
    img = _load_baked_image(key + "_diffuse.png")
    if img is None:
        # Backwards compatible: bake missing, fall back to the source texture
        img = _load_baked_image(key.replace("hajfin_", "") + "_diffuse.png")
    if img is not None:
        tex = tree.nodes.new("ShaderNodeTexImage")
        tex.location = (-420, 220)
        tex.image = img
        tree.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    if tex is None:
        _set_bsdf_input(bsdf, "Base Color", fallback_color)

    nimg = _load_baked_image(key + "_normal.png", non_color=True)
    if nimg is not None and tex is not None:
        ntex = tree.nodes.new("ShaderNodeTexImage")
        ntex.location = (-420, -280)
        ntex.image = nimg
        nmap = tree.nodes.new("ShaderNodeNormalMap")
        nmap.location = (-120, -280)
        nmap.inputs["Strength"].default_value = max(0.0, min(2.0, normal_strength))
        tree.links.new(ntex.outputs["Color"], nmap.inputs["Color"])
        tree.links.new(nmap.outputs["Normal"], bsdf.inputs["Normal"])

    _setup_pbr(tree, bsdf, out, roughness=roughness, metallic=0.0)
    return mat


def create_stylized_hajfin_timber(name="M_Building_Timber", color=None):
    """Hajfin structural timber beams (baked texture)."""
    return _baked_surface(name, "hajfin_timber", 0.80,
                          fallback_color=color or (0.15, 0.09, 0.05, 1.0),
                          normal_strength=0.8)


def _procedural_hajfin_timber(name="M_Building_Timber", color=None):
    """Heavy structural driftwood timber beam material for Hajfin posts, beams, rafters, and stilts.
    Uses the dark timber beam texture with deep rich dark espresso/chocolate tones,
    flowing vertical wood grain, subtle chisel marks, and edge wear matching authentic fachwerk framing."""
    mat, tree = _new_mat(name)
    out, bsdf = _out_bsdf(tree, loc_x=1200)
    c = _coord(tree, loc_x=-1000)
    tex_node = _load_image_texture(tree, "dark_timber_beam_diffuse.jpg", c, loc_x=-720, loc_y=100, scale=(1.0, 0.40, 1.0))
    if tex_node is None:
        tex_node = _load_image_texture(tree, "fachwerk_timber_diffuse.png", c, loc_x=-720, loc_y=100, scale=(1.0, 0.40, 1.0))
    if tex_node is None:
        tex_node = _load_image_texture(tree, "timber_beam_diffuse.jpg", c, loc_x=-720, loc_y=100, scale=(1.0, 0.40, 1.0))
    if tex_node is not None:
        if color is not None and color != (0.15, 0.09, 0.05, 1.0):
            tint = tree.nodes.new("ShaderNodeMix")
            tint.data_type = 'RGBA'
            tint.blend_type = 'MULTIPLY'
            tint.location = (-350, 100)
            tint.inputs["Factor"].default_value = 0.25
            tree.links.new(tex_node.outputs["Color"], tint.inputs["A"])
            tint.inputs["B"].default_value = color
            color_out = tint.outputs["Result"]
        else:
            color_out = tex_node.outputs["Color"]

        painted = _warm_painterly_pass(tree, c, color_out, loc_x=-100, loc_y=-210, strength=0.03, scale=0.85)
        macro = _anti_repetition_wash(tree, c, painted, loc_x=160, loc_y=-210, strength=0.04, scale=0.28)
        _apply_ao(tree, bsdf, macro, strength=0.60, distance=0.25)
        _setup_pbr(tree, bsdf, out, roughness=0.80, metallic=0.0)

        bump = tree.nodes.new("ShaderNodeBump")
        bump.location = (600, -210)
        bump.inputs["Strength"].default_value = 0.25
        bump.inputs["Distance"].default_value = 0.03
        tree.links.new(tex_node.outputs["Color"], bump.inputs["Height"])
        tree.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
        return mat

    _set_bsdf_input(bsdf, "Base Color", color or (0.15, 0.09, 0.05, 1.0))
    _setup_pbr(tree, bsdf, out, roughness=0.82)
    return mat


def create_stylized_hajfin_deck(name="M_Building_Floor", color=None):
    """Weathered grey Hajfin deck planks (baked texture)."""
    return _baked_surface(name, "hajfin_deck", 0.82,
                          fallback_color=color or (0.28, 0.28, 0.29, 1.0),
                          normal_strength=1.0)


def _procedural_hajfin_deck(name="M_Building_Floor", color=None):
    """Weathered, salt-washed greyish-brown timber deck planks unique to the Hajfin faction.
    Features authentic stylized handpainted grain, dark plank crevices, and iron fasteners."""
    mat, tree = _new_mat(name)
    out, bsdf = _out_bsdf(tree, loc_x=1200)
    c = _coord(tree, loc_x=-1000)
    tex_node = _load_image_texture(tree, "hajfin_floor_planks_diffuse.jpg", c, loc_x=-720, loc_y=100, scale=(0.22, 0.22, 1.0))
    if tex_node is not None:
        default_clr = (0.28, 0.28, 0.29, 1.0)
        c_use = color or default_clr
        tint = tree.nodes.new("ShaderNodeMix")
        tint.data_type = 'RGBA'
        tint.blend_type = 'MULTIPLY'
        tint.location = (-350, 100)
        tint.inputs["Factor"].default_value = 0.20
        tree.links.new(tex_node.outputs["Color"], tint.inputs["A"])
        tint.inputs["B"].default_value = c_use
        color_out = tint.outputs["Result"]

        painted = _warm_painterly_pass(tree, c, color_out, loc_x=-100, loc_y=-210, strength=0.04, scale=1.0)
        macro = _anti_repetition_wash(tree, c, painted, loc_x=160, loc_y=-210, strength=0.06, scale=0.30)
        _apply_ao(tree, bsdf, macro, strength=0.60, distance=0.22)
        _setup_pbr(tree, bsdf, out, roughness=0.82, metallic=0.0)

        bump = tree.nodes.new("ShaderNodeBump")
        bump.location = (600, -210)
        bump.inputs["Strength"].default_value = 0.28
        bump.inputs["Distance"].default_value = 0.04
        tree.links.new(tex_node.outputs["Color"], bump.inputs["Height"])
        tree.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
        return mat

    _set_bsdf_input(bsdf, "Base Color", color or (0.28, 0.28, 0.29, 1.0))
    _setup_pbr(tree, bsdf, out, roughness=0.82)
    return mat


def create_stylized_rough_reef_stone(name="M_Building_Rough_Stone", color=None):
    """Craggy coastal reef stone (baked texture)."""
    return _baked_surface(name, "hajfin_reef_stone", 0.92,
                          fallback_color=color or (0.28, 0.30, 0.32, 1.0),
                          normal_strength=1.1)


def _procedural_rough_reef_stone(name="M_Building_Rough_Stone", color=None):
    """Rough craggy coastal reef stone with barnacles and salt weathering for Hajfin foundations."""
    mat, tree = _new_mat(name)
    out, bsdf = _out_bsdf(tree, loc_x=1200)
    c = _coord(tree, loc_x=-1000)
    tex_node = _load_image_texture(tree, "rough_stone_diffuse.jpg", c, loc_x=-720, loc_y=100, scale=(0.60, 0.60, 1.0))
    if tex_node is not None:
        if color is not None:
            tint = tree.nodes.new("ShaderNodeMix")
            tint.data_type = 'RGBA'
            tint.blend_type = 'MULTIPLY'
            tint.location = (-350, 100)
            tint.inputs["Factor"].default_value = 0.22
            tree.links.new(tex_node.outputs["Color"], tint.inputs["A"])
            tint.inputs["B"].default_value = color
            color_out = tint.outputs["Result"]
        else:
            color_out = tex_node.outputs["Color"]
        painted = _warm_painterly_pass(tree, c, color_out, loc_x=-100, loc_y=-210, strength=0.08, scale=1.2)
        macro = _anti_repetition_wash(tree, c, painted, loc_x=160, loc_y=-210, strength=0.10, scale=0.30)
        _apply_ao(tree, bsdf, macro, strength=0.68, distance=0.20)
        _setup_pbr(tree, bsdf, out, roughness=0.92, metallic=0.0)

        bump = tree.nodes.new("ShaderNodeBump")
        bump.location = (600, -210)
        bump.inputs["Strength"].default_value = 0.26
        bump.inputs["Distance"].default_value = 0.04
        tree.links.new(tex_node.outputs["Color"], bump.inputs["Height"])
        tree.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
        return mat

    _set_bsdf_input(bsdf, "Base Color", color or (0.36, 0.38, 0.40, 1.0))
    _setup_pbr(tree, bsdf, out, roughness=0.92)
    return mat


def create_stylized_bone(name="M_Building_Bone", color=None):
    """Sun-bleached carved bone (baked texture)."""
    return _baked_surface(name, "hajfin_bone", 0.68,
                          fallback_color=(0.84, 0.82, 0.75, 1.0),
                          normal_strength=0.7)


def _procedural_bone(name="M_Building_Bone", color=None):
    """Sun-bleached ivory bone with organic marrow grain and scrimshaw engravings for Hajfin ribs and totems."""
    mat, tree = _new_mat(name)
    out, bsdf = _out_bsdf(tree, loc_x=1200)
    c = _coord(tree, loc_x=-1000)
    tex_node = _load_image_texture(tree, "bone_diffuse.jpg", c, loc_x=-720, loc_y=100, scale=(0.80, 0.80, 1.0))
    if tex_node is not None:
        if color is not None:
            tint = tree.nodes.new("ShaderNodeMix")
            tint.data_type = 'RGBA'
            tint.blend_type = 'MULTIPLY'
            tint.location = (-350, 100)
            tint.inputs["Factor"].default_value = 0.18
            tree.links.new(tex_node.outputs["Color"], tint.inputs["A"])
            tint.inputs["B"].default_value = color
            color_out = tint.outputs["Result"]
        else:
            color_out = tex_node.outputs["Color"]
        painted = _warm_painterly_pass(tree, c, color_out, loc_x=-100, loc_y=-210, strength=0.06, scale=1.0)
        _apply_ao(tree, bsdf, painted, strength=0.48, distance=0.15)
        _setup_pbr(tree, bsdf, out, roughness=0.68, metallic=0.0)

        bump = tree.nodes.new("ShaderNodeBump")
        bump.location = (600, -210)
        bump.inputs["Strength"].default_value = 0.18
        bump.inputs["Distance"].default_value = 0.02
        tree.links.new(tex_node.outputs["Color"], bump.inputs["Height"])
        tree.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
        return mat

    _set_bsdf_input(bsdf, "Base Color", color or (0.84, 0.82, 0.75, 1.0))
    _setup_pbr(tree, bsdf, out, roughness=0.68)
    return mat


def create_stylized_bone_shingles(name="M_Building_Bone_Shingles", color=None):
    """Bone / shark scale roof shingles (baked texture, ivory or coral)."""
    c = color or (0.86, 0.82, 0.74, 1.0)
    key = "hajfin_shingles_coral" if c[0] > c[1] * 1.35 else "hajfin_shingles_ivory"
    return _baked_surface(name, key, 0.72, fallback_color=c, normal_strength=1.0)


def _procedural_bone_shingles(name="M_Building_Bone_Shingles", color=None):
    """Hand-painted stylized bone-scale / shark-scale roof shingles with moss accents in seams."""
    mat, tree = _new_mat(name)
    out, bsdf = _out_bsdf(tree, loc_x=1200)
    c = _coord(tree, loc_x=-1000)
    tex_node = _load_image_texture(tree, "bone_scales_roof_diffuse.jpg", c, loc_x=-720, loc_y=100, scale=(0.42, 0.42, 1.0))
    if tex_node is not None:
        if color is not None:
            tint = tree.nodes.new("ShaderNodeMix")
            tint.data_type = 'RGBA'
            tint.blend_type = 'MULTIPLY'
            tint.location = (-350, 100)
            tint.inputs["Factor"].default_value = 0.20
            tree.links.new(tex_node.outputs["Color"], tint.inputs["A"])
            tint.inputs["B"].default_value = color
            color_out = tint.outputs["Result"]
        else:
            color_out = tex_node.outputs["Color"]
        painted = _warm_painterly_pass(tree, c, color_out, loc_x=-100, loc_y=-210, strength=0.06, scale=1.0)
        _apply_ao(tree, bsdf, painted, strength=0.55, distance=0.20)
        _setup_pbr(tree, bsdf, out, roughness=0.62, metallic=0.0)

        bump = tree.nodes.new("ShaderNodeBump")
        bump.location = (600, -210)
        bump.inputs["Strength"].default_value = 0.28
        bump.inputs["Distance"].default_value = 0.03
        tree.links.new(tex_node.outputs["Color"], bump.inputs["Height"])
        tree.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
        return mat

    _set_bsdf_input(bsdf, "Base Color", color or (0.85, 0.82, 0.74, 1.0))
    _setup_pbr(tree, bsdf, out, roughness=0.65)
    return mat


# ---------------------------------------------------------------------------
# Material slot setup
# ---------------------------------------------------------------------------

def setup_building_material_slots(obj, props):
    """
    Populates all canonical material slots on obj.
    Slot indices match MAT_INDEX_* constants.
    Material names are generic and consistent across all tiers (no _T1, _T2, etc.)
    for seamless, reusable master materials in Unreal Engine.
    Custom material overrides on props take priority.
    """
    tier = getattr(props, 'tier', getattr(props, 'material_tier', 'TIER_2'))
    is_hajfin = (getattr(props, 'faction', 'HUMAN') == 'HAJFIN' or 
                 getattr(props, 'building_style', '') in ('HAJFIN_COASTAL', 'HAJFIN') or 
                 getattr(props, 'hajfin_style', None) is not None or
                 getattr(props, 'preset_name', '').startswith('HAJFIN_'))

    # Canonical material names across all tiers (no _T1, _T2, _T3 suffix)
    # for seamless, automatic master/instance material assignment in Unreal Engine.
    _sfx = ""

    # Resolve manual or tier-based material choices
    eff_roof_mat = getattr(props, 'roof_material_override', 'AUTO')
    if eff_roof_mat == 'AUTO':
        if tier == 'TIER_1':
            eff_roof_mat = getattr(props, 'tier1_roof_style', 'AUTO')
            if eff_roof_mat == 'AUTO':
                arch = getattr(props, 'archetype', 'NONE')
                if arch in ('WOODCUTTER', 'LODGE', 'CABIN', 'HUNTER', 'MINE', 'MILL', 'BARRACKS', 'TOOLSMITH', 'FURNITURE_MAKER', 'STABLE'):
                    eff_roof_mat = 'WOOD_SHINGLES'
                else:
                    eff_roof_mat = 'THATCH'
        elif tier == 'TIER_2':
            eff_roof_mat = 'TERRACOTTA'
        else:
            eff_roof_mat = 'SLATE'

    eff_wall_mat = getattr(props, 'wall_material_override', 'AUTO')
    if eff_wall_mat == 'AUTO':
        if tier == 'TIER_1':
            t1_wall = getattr(props, 'tier1_wall_style', 'AUTO')
            if t1_wall == 'WATTLE_DAUB':
                eff_wall_mat = 'WATTLE_DAUB'
            elif t1_wall == 'LOGS':
                eff_wall_mat = 'LOGS'
            else:
                arch = getattr(props, 'archetype', 'NONE')
                seed = getattr(props, 'seed', 42)
                if arch in ('COTTAGE', 'HOVEL', 'FARM', 'BAKERY', 'TAVERN', 'ALCHEMIST') or (seed % 2 == 1):
                    eff_wall_mat = 'WATTLE_DAUB'
                else:
                    eff_wall_mat = 'LOGS'

    # Materials consistency: Outbuildings share the canonical M_Building_ materials
    # so materials with identical textures are never duplicated into M_Outbuilding_ variants.
    mat_prefix = "M_Building_"

    # 0. Stone (stone_wall_diffuse.jpg / mud_fieldstone / squared_fieldstone / ashlar_stone / rough reef stone)
    stone_tier = 'TIER_2' if is_hajfin else tier
    if not is_hajfin and tier == 'TIER_2' and (getattr(props, 'has_castle_citadel', False) or 
                             getattr(props, 'has_curtain_wall', False) or 
                             getattr(props, 'castle_tier', '') in ('TIER_2', 'TIER_3') or
                             getattr(props, 'archetype', '') == 'CASTLE' or
                             getattr(props, 'building_archetype', '') == 'CASTLE' or
                             getattr(props, 'preset_name', '') in ('LORD_NASHERS_MANOR', 'CASTLE')):
        stone_tier = 'TIER_3'
    mat_stone = getattr(props, 'custom_stone', None) or create_stylized_stone(f"{mat_prefix}Stone", color=getattr(props, 'color_stone', (0.6, 0.6, 0.6, 1.0)), tier=stone_tier)

    # 1. Plaster (wattle_daub / stucco_plaster / smooth_ivory_stucco)
    clr_wall = getattr(props, 'color_wall_ext', (0.85, 0.82, 0.76, 1.0))
    freq = getattr(props, 'exposed_brick_frequency', 0.25)
    from .style import is_tier1_wattle_daub
    if eff_wall_mat == 'WATTLE_DAUB' or (tier == 'TIER_1' and is_tier1_wattle_daub(props)):
        mat_plaster = (getattr(props, 'custom_wall_ext', None) or 
                       create_stylized_plaster(f"{mat_prefix}WattleDaub", color=clr_wall, is_interior=False, tier='TIER_1'))
    elif eff_wall_mat == 'STUCCO':
        mat_plaster = (getattr(props, 'custom_wall_ext', None) or 
                       create_stylized_plaster(f"{mat_prefix}Plaster", color=clr_wall, is_interior=False, tier='TIER_2'))
    elif eff_wall_mat == 'STONE':
        # Stone buildings STILL have separate authentic plaster for timber-framing infill & interior walls
        mat_plaster = (getattr(props, 'custom_wall_ext', None) or 
                       create_stylized_plaster(f"{mat_prefix}Plaster", color=clr_wall, is_interior=False, tier=tier))
    else:
        if tier != 'TIER_1' and getattr(props, 'has_exposed_brick', False):
            mat_plaster = (getattr(props, 'custom_wall_ext', None) or 
                           create_stylized_plaster_brick(f"{mat_prefix}Plaster", color=clr_wall, frequency=freq))
        else:
            mat_plaster = (getattr(props, 'custom_wall_ext', None) or 
                           getattr(props, 'custom_wall_int', None) or 
                           create_stylized_plaster(f"{mat_prefix}Plaster", color=clr_wall, is_interior=False, tier=tier))

    # 2. Timber (fachwerk_timber / oiled_timber / timber_beam / driftwood)
    default_tf_clr = (0.15, 0.09, 0.05, 1.0) if is_hajfin else (0.24, 0.14, 0.08, 1.0)
    clr_tf = getattr(props, 'color_timber_frame', None) or default_tf_clr
    custom_tf = (getattr(props, 'custom_timber_frame', None) or 
                 getattr(props, 'custom_door', None) or 
                 getattr(props, 'custom_stairs', None) or 
                 getattr(props, 'custom_railing', None) or 
                 getattr(props, 'custom_window_frame', None) or 
                 getattr(props, 'custom_shutter', None))
    if is_hajfin:
        mat_timber = custom_tf or create_stylized_hajfin_timber(f"{mat_prefix}Timber", color=clr_tf)
    else:
        mat_timber = custom_tf or create_stylized_timber(f"{mat_prefix}Timber", color=clr_tf, tier=tier)

    # 3. Floor (floorboards variations / dark timber deck / weathered greyish Hajfin deck)
    if is_hajfin:
        clr_floor = getattr(props, 'color_floor', None) or (0.28, 0.28, 0.29, 1.0)
        mat_floor = getattr(props, 'custom_floor', None) or create_stylized_hajfin_deck(f"{mat_prefix}Floor", color=clr_floor)
    else:
        clr_floor = getattr(props, 'color_floor', None) or (0.34, 0.20, 0.11, 1.0)
        mat_floor = getattr(props, 'custom_floor', None) or create_stylized_floorboards(f"{mat_prefix}Floor", color=clr_floor, tier=tier)

    # 4. Shingles (thatch / wood shingles / terracotta / slate / bone shingles)
    if is_hajfin:
        mat_shingles = getattr(props, 'custom_shingles', None) or create_stylized_bone_shingles(
            f"{mat_prefix}Bone_Shingles",
            color=getattr(props, 'color_shingles', None)
        )
    elif eff_roof_mat == 'THATCH':
        shingle_mat_name = f"{mat_prefix}Thatch"
        mat_shingles = getattr(props, 'custom_shingles', None) or create_stylized_shingles(
            shingle_mat_name,
            color=getattr(props, 'color_shingles', None),
            tier=tier,
            roof_mat=eff_roof_mat
        )
    else:
        tier_sfx = 'T1' if tier in ('TIER_1', 1, '1') else ('T2' if tier in ('TIER_2', 2, '2') else 'T3')
        shingle_mat_name = f"{mat_prefix}Shingles_{tier_sfx}"
        mat_shingles = getattr(props, 'custom_shingles', None) or create_stylized_shingles(
            shingle_mat_name,
            color=getattr(props, 'color_shingles', None),
            tier=tier,
            roof_mat=eff_roof_mat
        )

    # 5. Glass (procedural emissive glass)
    mat_glass = getattr(props, 'custom_glass', None) or create_stylized_glass(
        f"{mat_prefix}Glass",
        glow_strength=getattr(props, 'window_glow_strength', 0.0),
        emissive_glow=getattr(props, 'color_window_glow', (1.0, 0.85, 0.50, 1.0))
    )

    # 6. Iron (iron_metal_diffuse.jpg)
    mat_iron = getattr(props, 'custom_iron', None) or create_stylized_iron(f"{mat_prefix}Iron")

    # 7. Wood (facade planks, dormer cheeks, weatherboards / driftwood)
    clr_wood = getattr(props, 'color_timber', None) or (0.86, 0.74, 0.58, 1.0)
    if is_hajfin:
        mat_wood = getattr(props, 'custom_timber', None) or create_stylized_driftwood(f"{mat_prefix}Wood", color=clr_wood)
    else:
        mat_wood = getattr(props, 'custom_timber', None) or create_stylized_facade_planks(f"{mat_prefix}Wood", color=clr_wood, tier=tier)

    # 8. Cut Stone (steps, sills, door arches, thresholds)
    clr_cs = getattr(props, 'color_cut_stone', None) or (0.78, 0.74, 0.68, 1.0)
    if is_hajfin:
        mat_cut_stone = getattr(props, 'custom_cut_stone', None) or create_stylized_cut_stone(f"{mat_prefix}Cut_Stone", color=clr_cs, tier='TIER_2')
    else:
        mat_cut_stone = getattr(props, 'custom_cut_stone', None) or create_stylized_cut_stone(f"{mat_prefix}Cut_Stone", color=clr_cs, tier=tier)

    # 9. Log (stylized_log_bark_diffuse.png / log_bark_diffuse.jpg) - Tier 1 rounded logs
    clr_log = (clr_tf[0] * 0.92, clr_tf[1] * 0.88, clr_tf[2] * 0.82, 1.0)
    mat_log = getattr(props, 'custom_log', None) or create_stylized_log(f"{mat_prefix}Log", color=clr_log)

    # 10. Log End (stylized_log_end_diffuse.png / log_end_diffuse.jpg) - Tier 1 log ends
    clr_le = getattr(props, 'color_log_end', None) or (0.50, 0.34, 0.18, 1.0)
    mat_log_end = getattr(props, 'custom_log_end', None) or create_stylized_log_ends(f"{mat_prefix}Log_End", color=clr_le)

    # 11. Plaster with Exposed Brick (plaster_wall_diffuse.jpg + handpainted terracotta bricks)
    mat_plaster_brick = (getattr(props, 'custom_wall_brick', None) or 
                         create_stylized_plaster_brick("M_Building_Plaster_Brick", color=clr_wall, frequency=freq))

    # 12. Clock Face (plain painted-white enamel dial)
    mat_clock_face = getattr(props, 'custom_clock_face', None) or create_stylized_clock_face(
        "M_Building_Clock_Face",
        glow=min(1.2, getattr(props, 'window_glow_strength', 0.0) * 0.25),
    )

    # 13. Banner (heraldic painted-cloth standard or tribal shark emblem)
    if is_hajfin:
        mat_banner = getattr(props, 'custom_banner', None) or create_stylized_hajfin_banner(
            f"{mat_prefix}Banner" if mat_prefix else "M_Building_Banner",
            color=getattr(props, 'color_banner', (0.15, 0.45, 0.55, 1.0)),
        )
    else:
        mat_banner = getattr(props, 'custom_banner', None) or create_stylized_banner(
            "M_Building_Banner",
            color=getattr(props, 'color_banner', (0.55, 0.12, 0.12, 1.0)),
        )

    # 14. Archery Target / Pell (painted concentric scoring rings)
    mat_target = getattr(props, 'custom_target', None) or create_stylized_target("M_Building_Target")

    # 15. Hay / Thatch Straw (thatch_bundles_diffuse.png) - hay bales, piles, and manger straw
    mat_hay = getattr(props, 'custom_hay', None) or create_stylized_hay("M_Building_Thatch")

    # 16. Dirt / Soil (dirt_diffuse.jpg) - planter and flower-box fill
    mat_dirt = getattr(props, 'custom_dirt', None) or create_stylized_dirt("M_Building_Dirt")

    # 17. Trade Sign (handpainted icon decal cut out of a light plank board)
    _prop_icon = getattr(props, 'sign_icon', 'AUTO')
    if _prop_icon and _prop_icon != 'AUTO':
        _sign_icon = _prop_icon
    else:
        _arch = getattr(props, 'building_archetype', 'AUTO')
        _arch_to_sign = {
            'BAKERY': 'bakery_sign.png',
            'TAILOR': 'tailor_sign.png',
            'TOOLSMITH': 'toolsmith_sign.png',
            'BLACKSMITH': 'toolsmith_sign.png',
            'JEWELER': 'jeweler_sign.png',
            'BREWERY': 'brewery_sign.png',
            'FISHERMAN': 'fisher_sign.png',
            'FURNITURE_MAKER': 'furniture_maker_sign.png',
            'BUTCHER': 'butcher_sign.png',
            'HUNTER': 'hunter_sign.png',
            'INN': 'inn_sign.png',
            'TAVERN': 'tavern_sign.png',
            'LUMBERMILL': 'mill_sign.png',
            'MILL': 'mill_sign.png',
        }
        _sign_icon = _arch_to_sign.get(_arch, 'tavern_sign.png')

    _sign_name_map = {
        'bakery_sign.png': 'MI_Sign_Bakery',
        'tailor_sign.png': 'MI_Sign_Tailor',
        'toolsmith_sign.png': 'MI_Sign_Toolsmith',
        'jeweler_sign.png': 'MI_Sign_Jeweler',
        'brewery_sign.png': 'MI_Sign_Brewery',
        'fisher_sign.png': 'MI_Sign_Fisher',
        'furniture_maker_sign.png': 'MI_Sign_FurnitureMaker',
        'butcher_sign.png': 'MI_Sign_Butcher',
        'tavern_sign.png': 'MI_Sign_Tavern',
        'inn_sign.png': 'MI_Sign_Inn',
        'mill_sign.png': 'MI_Sign_Mill',
        'armorsmith_sign.png': 'MI_Sign_Armorsmith',
        'weaponsmith_sign.png': 'MI_Sign_Weaponsmith',
        'weaver_sign.png': 'MI_Sign_Weaver',
        'tannery_sign.png': 'MI_Sign_Tannery',
        'general_store_sign.png': 'MI_Sign_GeneralStore',
        'market_sign.png': 'MI_Sign_Market',
        'hunter_sign.png': 'MI_Sign_Hunter',
    }
    _clean_key = _sign_icon.replace('_sign.png', '').replace('.png', '')
    _default_sign_name = "MI_Sign_" + ''.join(part.capitalize() for part in _clean_key.split('_'))
    sign_mat_name = _sign_name_map.get(_sign_icon, _default_sign_name)
    mat_sign = getattr(props, 'custom_sign', None) or create_stylized_sign(
        sign_mat_name, icon_filename=_sign_icon)

    # 18. Rope (rope_diffuse.jpg) - well windlass, bucket and tie cords
    mat_rope = getattr(props, 'custom_rope', None) or create_stylized_rope("M_Building_Rope")

    # 19. Lantern Emissive - glowing panes of the hand-forged lanterns
    mat_lantern = (getattr(props, 'custom_lantern', None) or
                   create_lantern_emissive(
                       "LanternEmissive",
                       glow_strength=max(3.0, getattr(props, 'window_glow_strength', 0.0) * 1.8)))

    # 20. Tarp / Coarse Textile Fabric (tarp_fabric_diffuse.png or Hajfin sailcloth)
    if is_hajfin:
        mat_tarp = getattr(props, 'custom_tarp', None) or create_stylized_hajfin_tarp(
            f"{mat_prefix}Hajfin_Tarp", color=getattr(props, 'color_shingles', getattr(props, 'color_roof', None))
        )
    else:
        mat_tarp = getattr(props, 'custom_tarp', None) or create_stylized_tarp("M_Building_Tarp")

    mat_hajfin_tarp = create_stylized_hajfin_tarp(
        "M_Building_Hajfin_Dungeon_Tarp",
        color=(0.20, 0.44, 0.80, 1.0),
    )

    # 21. Clay / Terracotta (clay_diffuse.png) - earthenware jars, pots and urns
    mat_clay = getattr(props, 'custom_clay', None) or create_stylized_clay("M_Building_Clay")

    # 22-24. Woven fabrics - bedding, folded cloth, soft goods
    mat_fabric_white = (getattr(props, 'custom_fabric_white', None)
                        or create_stylized_fabric("M_Building_Fabric_White", "white_fabric.jpg"))
    mat_fabric_red = (getattr(props, 'custom_fabric_red', None)
                      or create_stylized_fabric("M_Building_Fabric_Red", "red_fabric.jpg"))
    mat_fabric_stitched = (getattr(props, 'custom_fabric_stitched', None)
                           or create_stylized_fabric("M_Building_Fabric_Stitched",
                                                     "white_fabric_stitched.jpg"))

    # 25-27. Bookbinding + candles - bookshelf books and chandelier candles
    mat_leather = (getattr(props, 'custom_leather', None)
                   or create_stylized_leather("M_Building_Leather", texture="leather_1.jpg"))
    mat_book_paper = (getattr(props, 'custom_book_paper', None)
                      or create_stylized_book_paper("M_Building_Book_Paper"))
    mat_wax = (getattr(props, 'custom_wax', None)
               or create_stylized_wax("M_Building_Wax"))
    mat_leather_2 = (getattr(props, 'custom_leather_2', None)
                     or create_stylized_leather("M_Building_Leather_2",
                                                color=(0.32, 0.30, 0.34, 1.0),
                                                texture="leather_2.png"))
    mat_leather_3 = (getattr(props, 'custom_leather_3', None)
                     or create_stylized_leather("M_Building_Leather_3",
                                                color=(0.50, 0.32, 0.20, 1.0),
                                                texture="leather_3.jpg"))

    # 30-32. Woven carpets / rugs with alpha cutout tassels
    mat_rug_1 = getattr(props, 'custom_rug_1', None) or create_stylized_rug("M_Building_Rug_1", "rug_crimson_ornate.png")
    mat_rug_2 = getattr(props, 'custom_rug_2', None) or create_stylized_rug("M_Building_Rug_2", "rug_sapphire_royal.png")
    mat_rug_3 = getattr(props, 'custom_rug_3', None) or create_stylized_rug("M_Building_Rug_3", "rug_forest_woven.png")

    # 33-39. Foliage, foods, fine upholstery, linen, bottle glass, pumpkin stem
    mat_plant = create_stylized_plant("M_Building_Plant")
    mat_pumpkin = create_stylized_pumpkin("M_Building_Pumpkin")
    mat_bread = create_stylized_bread("M_Building_Bread")
    mat_upholstery = create_stylized_upholstery("M_Building_Upholstery")
    mat_cloth_linen = create_stylized_linen("M_Building_Cloth_Linen")
    mat_bottle_glass = create_stylized_bottle_glass("M_Building_Bottle_Glass")
    mat_pumpkin_stem = create_stylized_pumpkin_stem("M_Building_Pumpkin_Stem")
    mat_open_book = (getattr(props, 'custom_open_book', None)
                     or create_stylized_open_book("M_Building_Open_Book"))
    mat_water = getattr(props, 'custom_water', None) or create_stylized_water("M_Water")
    mat_cliffs = create_stylized_cliffs("M_Building_Cliffs")
    # One material per look: the dungeon reuses the canonical Stone / Cut Stone
    # / Timber materials instead of creating extra "M_Building_Dungeon_*" names.
    mat_dg_wall = mat_stone
    mat_dg_floor = mat_cut_stone
    mat_dg_beam = mat_timber
    mat_canvas = (getattr(props, 'custom_canvas', None)
                  or create_stylized_canvas("M_Building_Canvas"))
    mat_fish = (getattr(props, 'custom_fish', None)
                or create_stylized_fish("M_Building_Fish"))
    mat_meat = (getattr(props, 'custom_meat', None)
                or create_stylized_meat("M_Building_Meat"))
    mat_bread_fbx = (getattr(props, 'custom_bread_fbx', None)
                     or create_stylized_bread_fbx("M_Building_Bread_FBX"))
    mat_gold = (getattr(props, 'custom_gold', None)
                or create_stylized_gold("M_Building_Gold"))
    mat_silver = (getattr(props, 'custom_silver', None)
                  or create_stylized_silver("M_Building_Silver"))
    mat_terracotta = (getattr(props, 'custom_terracotta', None)
                      or create_stylized_terracotta_brick("M_Building_Terracotta_Brick"))

    # 53-55. Hajfin faction specific materials (Driftwood, Rough Reef Stone, Ancient Bone)
    mat_driftwood = (getattr(props, 'custom_driftwood', None)
                     or create_stylized_driftwood(f"{mat_prefix}Driftwood", color=getattr(props, 'color_timber', None)))
    mat_rough_stone = (getattr(props, 'custom_rough_stone', None)
                       or create_stylized_rough_reef_stone(f"{mat_prefix}Rough_Stone", color=getattr(props, 'color_stone', None)))
    mat_bone = (getattr(props, 'custom_bone', None)
                or create_stylized_bone(f"{mat_prefix}Bone"))
    mat_painted_planks = (getattr(props, 'custom_painted_planks', None)
                          or create_stylized_painted_planks(f"{mat_prefix}Painted_Planks"))
    mat_painted_planks_blue = (getattr(props, 'custom_painted_planks_blue', None)
                               or create_stylized_painted_planks(f"{mat_prefix}Painted_Planks_Blue",
                                                                  color=(0.30, 0.38, 0.50, 1.0),
                                                                  paint_coverage=0.72))
    mat_salvaged_planks = (getattr(props, 'custom_salvaged_planks', None)
                           or create_stylized_salvaged_planks(f"{mat_prefix}Salvaged_Planks"))
    mat_coal = create_stylized_coal()

    if is_hajfin:
        if not getattr(props, 'custom_timber_frame', None):
            mat_timber = create_stylized_hajfin_timber(f"{mat_prefix}Hajfin_Timber", color=getattr(props, 'color_timber_frame', None))
        if not getattr(props, 'custom_timber', None):
            mat_wood = mat_timber
        # Salt-bleached lime plaster used as the infill between the half-timber
        # framing of the Hajfin fachwerk panels (pale, chalky, matches the
        # bone-white window and doorway casings).
        mat_plaster = (getattr(props, 'custom_wall_ext', None) or
                       create_stylized_plaster(f"{mat_prefix}Plaster",
                                              color=(0.80, 0.78, 0.71, 1.0),
                                              is_interior=False, tier='TIER_2'))
        if not getattr(props, 'custom_log', None):
            mat_log = mat_timber
        if not getattr(props, 'custom_log_end', None):
            mat_log_end = mat_timber
        if not getattr(props, 'custom_shingles', None):
            mat_shingles = create_stylized_bone_shingles(f"{mat_prefix}Bone_Shingles", color=getattr(props, 'color_roof', None))
        if not getattr(props, 'custom_floor', None):
            mat_floor = create_stylized_hajfin_deck(f"{mat_prefix}Hajfin_Deck", color=getattr(props, 'color_floor', None))

    # Assemble canonical slots in strict order
    required_mats = [
        mat_stone,          # 0  MAT_INDEX_STONE
        mat_plaster,        # 1  MAT_INDEX_PLASTER
        mat_timber,         # 2  MAT_INDEX_TIMBER
        mat_floor,          # 3  MAT_INDEX_FLOOR
        mat_shingles,       # 4  MAT_INDEX_SHINGLES
        mat_glass,          # 5  MAT_INDEX_GLASS
        mat_iron,           # 6  MAT_INDEX_IRON
        mat_wood,           # 7  MAT_INDEX_WOOD
        mat_cut_stone,      # 8  MAT_INDEX_CUT_STONE
        mat_log,            # 9  MAT_INDEX_LOG
        mat_log_end,        # 10 MAT_INDEX_LOG_END
        mat_plaster_brick,  # 11 MAT_INDEX_PLASTER_BRICK
        mat_clock_face,     # 12 MAT_INDEX_CLOCK_FACE
        mat_banner,         # 13 MAT_INDEX_BANNER
        mat_target,         # 14 MAT_INDEX_TARGET
        mat_hay,            # 15 MAT_INDEX_HAY
        mat_dirt,           # 16 MAT_INDEX_DIRT
        mat_sign,           # 17 MAT_INDEX_SIGN
        mat_rope,           # 18 MAT_INDEX_ROPE
        mat_lantern,        # 19 MAT_INDEX_LANTERN
        mat_tarp,           # 20 MAT_INDEX_TARP
        mat_clay,           # 21 MAT_INDEX_CLAY
        mat_fabric_white,   # 22 MAT_INDEX_FABRIC_WHITE
        mat_fabric_red,     # 23 MAT_INDEX_FABRIC_RED
        mat_fabric_stitched,  # 24 MAT_INDEX_FABRIC_STITCHED
        mat_leather,        # 25 MAT_INDEX_LEATHER
        mat_book_paper,     # 26 MAT_INDEX_BOOK_PAPER
        mat_wax,            # 27 MAT_INDEX_WAX
        mat_leather_2,      # 28 MAT_INDEX_LEATHER_2
        mat_leather_3,      # 29 MAT_INDEX_LEATHER_3
        mat_rug_1,          # 30 MAT_INDEX_RUG_1
        mat_rug_2,          # 31 MAT_INDEX_RUG_2
        mat_rug_3,          # 32 MAT_INDEX_RUG_3
        mat_plant,          # 33 MAT_INDEX_PLANT
        mat_pumpkin,        # 34 MAT_INDEX_PUMPKIN
        mat_bread,          # 35 MAT_INDEX_BREAD
        mat_upholstery,     # 36 MAT_INDEX_UPHOLSTERY
        mat_cloth_linen,    # 37 MAT_INDEX_CLOTH_LINEN
        mat_bottle_glass,   # 38 MAT_INDEX_BOTTLE_GLASS
        mat_pumpkin_stem,   # 39 MAT_INDEX_PUMPKIN_STEM
        mat_open_book,      # 40 MAT_INDEX_OPEN_BOOK
        mat_water,          # 41 MAT_INDEX_WATER
        mat_cliffs,         # 42 MAT_INDEX_CLIFFS
        mat_dg_wall,        # 43 MAT_INDEX_DUNGEON_WALL
        mat_dg_floor,       # 44 MAT_INDEX_DUNGEON_FLOOR
        mat_dg_beam,        # 45 MAT_INDEX_DUNGEON_BEAM
        mat_canvas,         # 46 MAT_INDEX_CANVAS
        mat_fish,           # 47 MAT_INDEX_FISH
        mat_meat,           # 48 MAT_INDEX_MEAT
        mat_bread_fbx,      # 49 MAT_INDEX_BREAD_FBX
        mat_gold,           # 50 MAT_INDEX_GOLD
        mat_silver,         # 51 MAT_INDEX_SILVER
        mat_terracotta,     # 52 MAT_INDEX_TERRACOTTA
        mat_driftwood,      # 53 MAT_INDEX_DRIFTWOOD
        mat_rough_stone,    # 54 MAT_INDEX_ROUGH_STONE
        mat_bone,           # 55 MAT_INDEX_BONE
        mat_painted_planks, # 56 MAT_INDEX_PAINTED_PLANKS
        mat_painted_planks_blue, # 57 MAT_INDEX_PAINTED_PLANKS_BLUE
        mat_salvaged_planks, # 58 MAT_INDEX_SALVAGED_PLANKS
        mat_iron,            # 59 MAT_INDEX_COPPER placeholder; Hajfin replaces it
        mat_coal,            # 60 MAT_INDEX_COAL
        mat_hajfin_tarp,     # 61 MAT_INDEX_HAJFIN_TARP
    ]
    obj.data.materials.clear()
    for m in required_mats:
        obj.data.materials.append(m)


# Canonical slot names in strict MAT_INDEX_* order. Outbuilding merges use
# this to translate a temp build's pruned slot table back to canonical
# indices (by material name) before appending into the host mesh.
# Tier-varying materials carry a _T1/_T2/_T3 suffix (see setup above);
# canonical_slot_index() strips it so suffixed builds still map correctly.
CANONICAL_SLOT_NAMES = (
    "M_Building_Stone",         # 0
    "M_Building_Plaster",       # 1
    "M_Building_Timber",        # 2
    "M_Building_Floor",         # 3
    "M_Building_Shingles",      # 4
    "M_Building_Glass",         # 5
    "M_Building_Iron",          # 6
    "M_Building_Wood",          # 7
    "M_Building_Cut_Stone",     # 8
    "M_Building_Log",           # 9
    "M_Building_Log_End",       # 10
    "M_Building_Plaster_Brick",  # 11
    "M_Building_Clock_Face",    # 12
    "M_Building_Banner",        # 13
    "M_Building_Target",        # 14
    "M_Building_Thatch",        # 15 (Hay / Golden Straw Thatch)
    "M_Building_Dirt",          # 16
    "M_Building_Sign",          # 17
    "M_Building_Rope",          # 18
    "LanternEmissive",          # 19
    "M_Building_Tarp",          # 20
    "M_Building_Clay",          # 21
    "M_Building_Fabric_White",  # 22
    "M_Building_Fabric_Red",    # 23
    "M_Building_Fabric_Stitched",  # 24
    "M_Building_Leather",       # 25
    "M_Building_Book_Paper",    # 26
    "M_Building_Wax",           # 27
    "M_Building_Leather_2",     # 28
    "M_Building_Leather_3",     # 29
    "M_Building_Rug_1",         # 30
    "M_Building_Rug_2",         # 31
    "M_Building_Rug_3",         # 32
    "M_Building_Plant",         # 33
    "M_Building_Pumpkin",       # 34
    "M_Building_Bread",         # 35
    "M_Building_Upholstery",    # 36
    "M_Building_Cloth_Linen",   # 37
    "M_Building_Bottle_Glass",  # 38
    "M_Building_Pumpkin_Stem",  # 39
    "M_Building_Open_Book",     # 40
    "M_Water",                  # 41
    "M_Building_Cliffs",        # 42
    "M_Building_Stone",         # 43 (dungeon wall reuses canonical stone)
    "M_Building_Cut_Stone",     # 44 (dungeon floor reuses canonical cut stone)
    "M_Building_Timber",        # 45 (dungeon beam reuses canonical timber)
    "M_Building_Canvas",        # 46
    "M_Building_Fish",          # 47
    "M_Building_Meat",          # 48
    "M_Building_Bread_FBX",     # 49
    "M_Building_Gold",          # 50
    "M_Building_Silver",        # 51
    "M_Building_Terracotta_Brick",  # 52
    "M_Building_Driftwood",     # 53
    "M_Building_Rough_Stone",   # 54
    "M_Building_Bone",          # 55
    "M_Building_Painted_Planks", # 56
    "M_Building_Painted_Planks_Blue", # 57
    "M_Building_Salvaged_Planks", # 58
    "M_Building_Copper",        # 59
    "M_Coal",                   # 60
    "M_Building_Hajfin_Dungeon_Tarp",  # 61
)


def canonical_slot_index(name):
    """Canonical slot index for a material name, ignoring any _T1/_T2/_T3
    tier suffix. Returns None for unknown names."""
    if not name:
        return None
    base = name
    if len(base) > 3 and base[-3] == '_' and base[-2] == 'T' and base[-1] in '123':
        base = base[:-3]
    if base.startswith("M_Outbuilding_"):
        base = "M_Building_" + base[len("M_Outbuilding_"):]
    if base == "M_Building_WattleDaub":
        return 1
    if base == "M_Building_Dungeon_Wall":
        return 0
    if base == "M_Building_Dungeon_Floor":
        return 8
    if base == "M_Building_Dungeon_Beam":
        return 2
    if base in ("M_Building_Thatch", "M_Building_Hay"):
        return 15
    if base.startswith("M_Sign") or base.startswith("M_Building_Sign"):
        return 17
    try:
        return CANONICAL_SLOT_NAMES.index(base)
    except ValueError:
        return None


def prune_material_slots_for_bmesh(obj, bm):
    """Drop unused slots and deduplicate matching materials before ``to_mesh``.

    Slot surgery happens while the mesh still has no polygons, and the
    remap touches only bmesh face indices (plain ints with no Blender slot
    coupling), so no live mesh behavior can collapse the assignment. Call
    after :func:`setup_building_material_slots` and before ``bm.to_mesh``.
    Consolidates slots sharing the same material or name into a single slot
    to eliminate redundant draw calls in Unreal Engine while preserving canonical order.
    """
    try:
        n_slots = len(obj.data.materials)
    except Exception:
        return
    try:
        used = sorted({f.material_index for f in bm.faces
                       if f.is_valid and 0 <= f.material_index < n_slots})
    except Exception:
        return
    if not used:
        return

    # Deduplicate slots by material identity / name
    unique_mats = []
    mat_to_new_idx = {}
    remap = {}
    for old_idx in used:
        m = obj.data.materials[old_idx]
        # Deduplicate by material identity, never merely by display name:
        # two distinct textures can legitimately share a name (and merging
        # them once assigned the bakery sign texture to clay pots).
        mat_key = m.as_pointer() if m else None
        if mat_key in mat_to_new_idx:
            remap[old_idx] = mat_to_new_idx[mat_key]
        else:
            new_idx = len(unique_mats)
            mat_to_new_idx[mat_key] = new_idx
            remap[old_idx] = new_idx
            unique_mats.append(m)

    if len(unique_mats) == n_slots and all(remap.get(i) == i for i in range(n_slots)):
        return

    obj.data.materials.clear()
    for m in unique_mats:
        obj.data.materials.append(m)
    for f in bm.faces:
        if f.is_valid:
            f.material_index = remap.get(f.material_index, 0)


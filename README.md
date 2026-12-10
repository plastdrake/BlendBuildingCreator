# BlendBuildingCreator

[![Blender](https://img.shields.io/badge/Blender-5.2%20LTS-orange.svg)](https://www.blender.org/)
[![Version](https://img.shields.io/badge/Version-1.31.91-blue.svg)](https://github.com/plastdrake/BlendBuildingCreator)
[![License: GPL-3.0-or-later](https://img.shields.io/badge/License-GPL--3.0--or--later-blue.svg)](https://www.gnu.org/licenses/gpl-3.0.html)

A procedural building generator add-on for **Blender 5.2 LTS** (4.2+). It builds complete stylized fantasy, medieval and rustic buildings in one click — exterior, roof and a full walkable interior — with 78 ready-made presets across three material tiers.

## Installation

1. Download `blend_building_creator.zip`.
2. In Blender go to **Edit > Preferences > Get Extensions**, open the dropdown (top right), choose **Install from Disk...** and pick the zip.

Or copy the `blend_building_creator` folder into:
`%APPDATA%\Blender Foundation\Blender\5.2\extensions\user_default\`

## Quick start

1. Press `N` in the 3D Viewport and open the **Fantasy Building** tab.
2. Click **Create Fantasy Building**.
3. Pick a preset, then tune the sub-panels:
   - **Floors & Dimensions** — size, floors, footprint shape, wings, cantilever, foundation.
   - **Walk-in Interior & Stairs** — stairs, railings, ceiling beams.
   - **Openings & Framing** — doors, windows, shutters, timber framing.
   - **Roof & Details** — roof style, dormers, chimney, turret, loft hatch, clock spire.
   - **Wings, Balconies & Overhangs** — outcrops, balconies, pillared overhang, landmarks.
   - **Materials & Colors** — material tier and surface colors.
4. Click **Finalize Mesh** to bake the result into a standard editable mesh.

### Batch FBX export

Use **Export All Preset Tiers (FBX)** in the main panel to generate and export one
FBX per preset tier. The batch covers every T1, T2, and T3 entry and writes stable
names such as `Artisan_Baker_T1`, `Artisan_Baker_T2`, and `Artisan_Baker_T3`.
The export uses mesh modifiers, Apply Transform, and **Smoothing: Edge**. Choose
the destination folder in the export dialog; generated buildings are removed from
the scene by default after each export, with an option to keep them.

The same export engine is available from the terminal:

```text
blender --background --python tools/generate_all_fbx.py
```

The Fantasy Building sidebar provides an expandable **Exporting** section.
**Export All Presets & Tiers (FBX)** opens a separate PowerShell window and
runs the export in a background Blender process, so the main Blender interface
remains responsive.
The button uses the installed add-on's batch-export module, so it also works
when the add-on is installed as a Blender extension rather than from the
repository folder.
The **Selected Scope** controls use dependent dropdowns: choose a category,
then all presets in that category or one preset, then all tiers or one tier.
**Export Selected Scope (FBX)** launches the matching background export.
The PowerShell window shows the current preset, completed count, file size,
object count, and vertex count. It exports every valid preset and every tier
using the same modifier, transform, and Edge smoothing FBX settings.

### Modular cave-dungeon kit

In **Interior Furnishing & Props**, choose the **Dungeon** category to create
the expanded 42-piece Hajfin cave-dungeon kit: modular stairs, smooth curved
stone arches, pillars, platforms and bridges; driftwood wall panels, arched
portal walls, doorway walls and barred lookout windows; cages, barred gates, pit
grates and spike traps; lanterns, braziers, a chandelier and candles; stocked
bookcases, an apothecary table, cauldron, treasure chest, coin hoard, barrels,
crates, sacks, clay jars, ropes, anchors, curved whale-rib arches, shark-jaw
trophies and the fish-drying rack. The set reuses Hajfin driftwood, bone, iron,
rope and nautical props alongside the dungeon stone and timber materials, with
grain-aligned wood UVs and the existing per-face UV mapping for the stone, books
and nautical props. The brazier contains a hollow bowl and a dedicated `M_Coal`
material, with no flame geometry or emissive fire so a particle effect can be
added in Unreal Engine.
Use **Testbake All Dungeon Props** to place the full set in a spaced test grid.
Set the destination in **Exporting > Selected Scope > Export Directory**, then
choose **Dungeon** in **Selected Scope > Category** and click **Export Selected
Scope (FBX)** to write one FBX per piece. The prop catalogue also has an
**Export Dungeon Props (FBX)** shortcut when its Dungeon category is selected.

These are Blender Python scripts and must be run by Blender; the regular Python
interpreter does not provide Blender's `bpy` module. Do not run it with
`python tools/generate_all_fbx.py`.
If a script is double-clicked or started with the regular Python interpreter,
it now displays an explanatory error and writes the traceback to the matching
`tools/*_error.log` file.

On Windows, if Blender is not on `PATH`, use its full executable path, for
example:

```powershell
& "C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" --background --python tools\generate_all_fbx.py
```

The default output folder is `fbx_exports` next to the current `.blend` file
(or Blender's current working directory when the file has not been saved).
During a UI export, Blender's progress indicator and status bar show the current
preset and completed count. Terminal exports print the same count and filename.
Always run the command from an existing PowerShell/Command Prompt window so
errors remain visible; failed exports also write a traceback to
`tools/generate_all_fbx_error.log`.

## Documentation

Full architectural guides, developer references, and system breakdowns are available in the [`docs/`](docs/README.md) directory:

- 📖 **[Documentation Hub](docs/README.md)** — Complete index and system overview.
- 🏗️ **[Architecture & Pipeline](docs/ARCHITECTURE_AND_PIPELINE.md)** — BMesh pipeline, context data flow, UV mapping, and baking.
- 🔨 **[Builders & Modular Components](docs/BUILDERS_AND_COMPONENTS.md)** — Footprints, walls, roofs, stairs, interiors, and accessories.
- 🏰 **[Fortifications & Fantasy Castle System](docs/FORTIFICATIONS_AND_CASTLES.md)** — Curtain walls, gatehouses, and the multi-tier castle generator.
- 🎨 **[Materials & Stylized Shaders](docs/MATERIALS_AND_SHADERS.md)** — 43-slot material index, procedural shaders, and UE export prep.
- 🏡 **[Presets & Compound Estates](docs/PRESETS_AND_ESTATES.md)** — All 78 presets across 3 tiers, training grounds, and outbuildings.
- 💻 **[Developer & Contributor Guide](docs/DEVELOPER_GUIDE.md)** — Adding builders, UI bindings, extension deployment, and headless testing.

## Presets

There are 78 presets (26 building families in 3 tiers each). Filter them by category in the preset panel.

| Category | Buildings |
| --- | --- |
| Civic | Town Hall (T-shaped, 40x40), Noble Manor (palatial, 100x100), Nasher's Manor (citadel estate + outbuildings, 200x200) |
| Military | Infantry Barracks (U-shaped, 40x40), Archery Range (butts field, 40x40), Knights Manor (fortified hall, 40x40), Healers' Chapel (nave + bell tower, 40x40), Mage Tower (round wizard tower, 20x20) |
| Industrial | Warehouse (L-shaped, 20x20), Lumbermill (rectangular, 20x20) |
| Residential | House 1 Small (12x12), House 2 Small (fairytale, 12x12), House 1 Medium (20x20), House 2 Medium (narrow, 12x20), House 3 Medium (L-shaped, 20x20 with courtyard) |
| Hospitality | Tavern (pub, 20x20), Tavern Long (narrow pub, 12x20), Inn (accommodation + pub, 40x40) |
| Artisan | Bakery, Tailor, Toolsmith, Jeweler, Brewery, Fisher, Furniture Maker, Butcher |
| Estate | Stable & Carriage Barn (16x12) |

Every building comes in three material tiers: **Tier 1 Logs**, **Tier 2 Planks** and **Tier 3 Stone/Stucco**.

## Features

**Footprints**
- Parametric width, depth, 1-5 floors, floor height and foundation height.
- Shapes: Rectangular, L-Shaped, T-Shaped, U-Shaped and an 8-sided Round Tower.
- Cantilever jettying (second floor only or every floor) with timber corbels and soffits.
- Tudor half-timber framing cut cleanly around every opening.
- Optional "Wonkiness" for a hand-built, crooked look.

**Openings**
- Single and double doors (arched stone or square timber) with iron hinges and a door open/close angle.
- Grounded stone entrance steps.
- Framed windows with recessed casings, sills, glass and open/closed shutters.

**Roofs**
- Fairytale sway roof, classic gable and conical turret spire.
- Solid inner ceiling decking, dormers, chimneys, roof turret, roof clock spire and an optional gable loft hatch.

**Walkable interiors**
- Straight switchback or spiral staircases with generated railings.
- Structural floor slabs and ceiling joists trimmed around stair openings.
- Timber walk-through portals between wings and the main hall.
- **Royal Throne Room**: 3-tier cut-stone dais, velvet runner, lion-paw royal throne chair, fabric baldachin canopy with valance, dual brass braziers, halberd racks, guard benches, and iron chandeliers.
- **Subterranean Adventure Level**: Walkable vaulted Wine Cellar with rustic oak barrel racks and stone pillars, Castle Dungeon with iron-barred cell gates and torture pells, and Secret Mural Passages running through the fortress foundations (ready for interactive secret doors in Unreal Engine).

**Civic landmarks** (Town Hall & Citadel)
- Attached clock tower, square corner turrets, elevated rampart walk with timber railing, side annex and oriels.

**Accessories**
- Mini-wing outcrops (with optional random width/depth), multi-balconies and a pillared overhang.
- Archetype props: warehouse crane, lumbermill sawmill, blacksmith forge, windmill sails, watchtower parapet, tavern porch, fisherman pier and bakery oven.
- **Hospitality dressing** (reusable on any building): covered veranda, hanging textured trade sign, soil-filled window boxes, courtyard well, barrels, crates, sacks, stools, benches, picnic tables, post/hanging lanterns, notice boards and cloth awnings.
- **Estate Compounds & Training Yard**: Stables, barracks, blacksmith forge, steward lodge, guardhouse, chapel, storehouse, and an enclosed 32m × 22m military training grounds with octagonal sparring ring, perimeter fence, hay-bale archery targets on the long side, swivel quintains, pell post, and weapon racks.

**Fortifications** (reusable on any preset/footprint)
- **Palisade** stockade: rough stakes or neat pickets enclosing the compound with a front gate (style, height and offset controls).
- **Stone curtain wall**: ashlar enclosing wall on a battered plinth with a wall-walk, crenellated merlons and a gated gatehouse (height, thickness and offset controls). Supersedes the palisade on the same defensive line.
- **Inner wall depth & crenellated inner parapets**: structural inner buttress piers and corbelled arched vaulting supporting the rampart walk, plus stone crenellated merlons with cut-stone caps matching the exterior battlements along the courtyard edge (with open breaches at stair landings so access is never blocked).
- **Castle drawbridge, stone causeway & parallel suspension chains**: functional drawbridge with iron hinge sleeves, grounded stone gateway threshold platform, 4-tier courtyard inner stone ramp, outer stone ditch abutment landing, and 5-tier outer stone approach ramp. Parallel 3D interlocking torus iron suspension chain runs anchored cleanly without criss-crossing.
- **Gatehouse fortifications, wide rampart stairs & tower access**: dual flanking D-bastion gate towers with outward-facing battlements, vertically oriented hoisted portcullis with downward-pointing spiked feet, wide (1.65m) stone rampart stairs with stepped stone balustrade parapets and newel posts, direct unobstructed access to the curtain wall-walk, and dedicated stone steps ascending directly onto the gate tower roof terraces.
- **Real arrow slits**: pierced arrow loops (with cut-stone reveals and a crosslet transom) in the bastion towers and curtain walls — genuine through-holes, not surface appliqués.
- **Banner** standards: timber poles with waving cloth banners and a heraldic **Banner colour**.
- **Crenellated battlements**: stone merlons or boxed timber hoarding capping the rampart walk.
- **Military props**: archery targets with painted rings, weapon racks and padded hay-filled training pells arranged along the courtyard walls, plus a wall-mounted shield over the entrance (the target face uses a dedicated ring shader and the pells use a handpainted hay shader).

## What's new in 1.31.87

- **Nasher's Manor Tier 3 Citadel & Castle Redesign**:
  - **Asymmetrical & Artistic Castle Silhouette**: Completely reshaped the main castle keep with an L-shaped projecting wing, soaring central donjon keep (45m tall), elevated corbelled skybridge, and front barbican gatehouse.
  - **Strict Tower Roof Typology**: Pure architectural distinction between towers — towers with pointy conical roofs have ZERO merlons (Scholar's Tower, rear watchtower, central keep spire), while fortress bastions feature open flat stone fighting decks with crenellated merlons and machicolations with ZERO conical roofs.
  - **Walkable Ramparts Wing**: The right wing features a flat stone roof deck with crenellated merlons and perimeter walkways over solid ashlar masonry.
  - **Subterranean Adventure Level**: Fully walkable subterranean level ($Z = -3.6\text{m}$) featuring a vaulted Wine Cellar with stone pillars and barrel racks, Castle Dungeon with iron-barred cell gates, and Secret Mural Passages tunnelled inside the thick stone walls connecting the cellar to upper levels.
  - **Great Ballroom**: Stately interior hall with hammerbeam ceiling trusses, monumental double-flue fireplace, and raised dais.
  - **Organic Bailey Town Layout**: Outbuildings are repositioned along the perimeter curtain walls with varied organic rotations, clearing a magnificent open Cour d'Honneur around the fountain and training grounds with zero unnatural grid institutionalization.

## What's new in 1.31.85

- **Handpainted Stylized Castle Ashlar Stone Texture**:
  - Replaced the photo-realistic small-brick ashlar texture with a brand new, handcrafted, handpainted fantasy stylized castle stone texture (`ashlar_stone_diffuse.png`).
  - Features bold, chunky fortress masonry blocks with painted edge bevels, subtle stone chips, rich warm limestone/granite variation, and deep stylized mortar crevices.
  - **100% Seamless & Tileable**: Calibrated with wrap-around baseline leveling to ensure zero visible seams or edge line artifacts across repeating wall faces.
  - Scaled specifically for majestic fortress walls so blocks read with heroic, stylized fantasy proportions in-game and in renders.

## What's new in 1.31.83

- **Nasher's Manor Tier 3 Citadel & Walled Mini-City**:
  - **Castle Keep Transformation**: Redesigned the main keep as a monolithic ashlar stone fortress (no domestic timber framing, no wooden jetties, 0.65m fortress walls, 1.50m battered stone foundation, and stately castle embrasure fenestration with 3.8m spacing).
  - **Oriel Clutter Removed**: Completely eliminated oriel box clutter from the front facade, giving the keep clean, powerful fortress masonry.
  - **Colossal Corner Defense Towers**: Upgraded corner defense towers (size up to 3.2m–3.5m) with massive stone walls rising high above the citadel keep.
  - **Monumental Castle Portal & Royal Speech Balcony**: Arched stone entrance portal (2.6m × 3.4m) with a dedicated royal speech loggia balcony overhead for Lord Nasher to address the compound.
  - **Tier-Scaled Outbuildings & Walled Town Plan**: Outbuildings scale dynamically across tiers. Tier 3 features 11 distinct buildings forming an authentic medieval town inside the 200m bailey:
    - **Tenement Blocks**: Two-storey Garrison Tenement (26m × 9m) and Servants' & Craftsmen Tenement (24m × 8.5m).
    - **Noble Retainer Residences**: Multi-room 2-storey manors for key officials (Castellan, High Steward, Chamberlain, and Almoner) with noble dormers and private solar balconies.
    - **Civic & Military Infrastructure**: Master Equestrian Stables (26m × 12m), Ducal Armory & Foundry (16m × 8.5m), Granary Storehouse (15m × 8.5m), Gatehouse Watch Barracks (14m × 8m), Consecrated Chantry Chapel (14m × 8m), and 32m × 22m military drill arena.
    - **Clear Royal Avenue**: A grand 36m wide central thoroughfare runs unobstructed from the drawbridge and Cour d'Honneur fountain directly to the castle keep portal.
- **Tier Progression Alignment**:
  - **Tier 1**: Frontier baronial log manor with rustic interlocking logs, wood shingles, palisade stockade, and 4 rustic outbuildings.
  - **Tier 2**: Seignorial manor morphing into a fortress with stone ground floor, half-timbered upper levels, corner turrets, stone curtain wall, drawbridge, gate towers, and 6 medium-large outbuildings.
  - **Tier 3**: Full-blown monumental stone fortress castle citadel and complete walled mini-city.

## What's new in 1.31.81

- **Gatehouse, Drawbridge & Ramparts Overhaul**:
  - **Portcullis Rotation & Position**: Iron bars are strictly vertical, spiked cone tips face downwards, and the entire portcullis gate is hoisted overhead to ensure an unobstructed walkthrough portal for players.
  - **Parallel Suspension Chains**: Corrected chain geometry to run parallel on each side directly from deck corners to wall hawse holes, completely eliminating the criss-crossing "X".
  - **Stone Causeway Platform & Approach Ramps**: Added an elevated stone threshold platform flush with the drawbridge deck, a wide 4-tier stone approach ramp sloping into the courtyard bailey with side curbs, and an outer stone abutment landing across the ditch with a 5-tier ramp descending smoothly to outside ground level.
  - **Wide Rampart Access Stairs**: Widened courtyard rampart stairs to 1.65m with solid stepped cut-stone balustrades, coping, and pyramid-capped entrance newel posts.
  - **Wall-Walk & Gate Tower Direct Access**: Left generous open breaches at the upper stair landings so the curtain wall-walk is directly accessible, and added dedicated solid cut-stone flights of stairs with balustrades rising directly from the rampart landing onto the flanking gate tower roof terraces.
  - **Crenellated Inner Battlements ("Sticky-Up Bits")**: Replaced the solid plain cut-stone parapet along the inner bailey edge with authentic crenellated stone merlons with cut-stone caps matching the outer battlements.

## What's new in 1.31.0

- **Lord Nasher's Manor & Citadel Estate Expansion (200m × 200m plot)**:
  - Scaled the grand noble estate plot from 100m × 100m to 200m × 200m, transforming the compound into a full fortified mini-castle-city.
  - Progressive tier-based outbuilding expansion across T1, T2, and T3 (Stables, Barracks, Blacksmith, Steward's Lodge, Guardhouse, Chapel, Storehouse), corner bastion defense towers, palatial annexes, and courtyard dressing.
- **Castle Gatehouse, Drawbridge & Suspension Chains**:
  - Fully articulated wooden drawbridge deck with heavy iron edge strapping and pivot brackets, resting flat (`drawbridge_angle = 0.0`) across an entrance ditch pit curb with a matching outer stone ramp abutment for seamless player entry.
  - Procedural **3D interlocking torus iron chain runs** linking the outer drawbridge deck directly to iron eye-bolts anchored in the gatehouse portal arch.
  - Hoisted heavy iron portcullis (`raised = 2.15m+`) positioned overhead to maintain clear walkthrough passage.
  - Symmetrically shifted flanking D-bastion gate towers with 180° outward-facing stone crenellations and arrow slits framing the gatehouse portal.
  - Twin stone rampart access stairs flanking the gatehouse inside the bailey providing walk-up access to the curtain wall ramparts.
- **Curtain Wall Architectural Depth & Safety Parapets**:
  - Added rhythmic structural inner buttress piers and corbelled arched vaulting along the inside of all curtain wall runs.
  - Added cut-stone inner safety parapet curbs with bevelled coping along the inner edge of the rampart walk.
- **Royal Throne Room Interior**:
  - Full palatial throne room furnishing generator: 3-tier cut-stone dais, ceremonial velvet runner carpet, high-backed lion-paw throne chair, overhead fabric baldachin canopy with valance, dual brass braziers, halberd polearm racks, courtyard benches, and dual hanging iron chandeliers.
- **Military Training Grounds & Archery Yard**:
  - Dedicated 26m × 18m enclosed military training yard in the forward bailey clear of the stables.
  - Sunk timber posts (without bulky stone plinths), four straw archery target butts, timber shooting rail, arrow barrels, two swivel quintain dummies, central rope-wrapped training pell post, two weapon racks, proud-mounted heraldic tournament shields with iron stand-off brackets, inward-facing spectator benches, armorer's crates, cooling trough, and a fluttering standard pole.
- **Multi-Balcony System & Outbuilding Balconies**:
  - Multi-balcony generation on grand estates and palaces: ceremonial central balcony, dual flanking balconies on upper floors, and solar balconies.
  - Upper observation balconies integrated on estate outbuildings including the steward's lodge and gatehouse quarters.

## What's new in 1.29.0

- **Four new preset families** (12 presets), each with its own reusable accessory kit and archetype:
  - **Archery Range** (40x40, Military): a new `archery` module builds a shooting-line rail fence, an open thatched shooting pavilion and rows of straw target butts. The painted target faces are reused straight from `military_props` (DRY).
  - **Knights Manor** (40x40, Civic): fortified hall composed from the existing curtain-wall, bastion and estate modules, plus a new reused **portcullis** (`gatehouse` module) hung in the gatehouse and a new **tournament yard** (`tournament` module) of rotary jousting quintains, weapon racks and standards.
  - **Healers' Chapel** (40x40, Sacred): a new `chapel` module adds a polygonal chancel apse, a stone bell tower with an open louvred belfry, hung bell, spire and cross, a decorative rose window and a churchyard of graves, planters, bench and lantern.
  - **Mage Tower** (20x20, Arcane): the round-tower footprint was **completely rebuilt to be genuinely round** (16-facet smooth shell instead of an 8-sided prism), with real arched door and windows, jettied floors, a ring balcony belvedere, a corbelled side tourelle and a tall spire crowned with a glowing arcane crystal.
- All four new families live under the **Military** category in the preset filter (the previously unreachable **Estate** category is also now exposed).
- **Architecture refactor (SOLID / GRASP / DRY)**:
  - New `generator/poly.py` owns all curved-shell maths (segment frames, annular slabs, corner posts, corbels, wall rings) so the round tower and the chapel apse share one implementation.
  - New `base_settings()` helper in `presets.py` gives every new preset one complete, explicit baseline, so a preset can never inherit the previous building's optional features.
  - The square-spire roof is now a public `tower.build_square_spire_roof`, reused by the clock tower, corner turret and chapel bell tower.
- **Tests**: `tools/test_addon.py` updated for the 22-slot material set and the four new archetypes; the four circular/tower presets and all new families verify within their plot bounds.

## What's new in 1.26.0

- **Tavern (20m x 20m) Preset Standardization**:
  - All three Tavern tiers (T1, T2, T3) now share a consistent, stately rectangular coaching tavern silhouette, eliminating the jarring jump to an L-shaped layout at Tier 3.
  - Fixed $20\text{m} \times 20\text{m}$ plot fit across all tiers: removed the $4.2\text{m}$ asymmetrical side annex from T2/T3 that breached the plot by 1.25m, and eliminated the massive 4m Y-axis plot overflow on T3.
  - Explicit `roof_orientation: 'FRONT_BACK'` locks the sway roof ridge so the iconic front gable and beer-mug sign face the street consistently across all tiers.
  - Garden well placement in `hospitality.py` is clamped within plot bounds ($|X|, |Y| \le 9.1\text{m}$) so taverns keep their courtyard well neatly in the side beer garden without exceeding the plot.

## What's new in 1.25.0

- **Warehouse Tier 1 Temporary Supply Stockpile**: Rebuilt Warehouse Tier 1 into a lightweight, realistic supply stockpile covered by canvas tarp and timber lean-to awnings, stacked crate clusters, barrel racks, sawn lumber piles, and earthenware clay pots. Cleaned up orphan chock geometry and removed diagonal guy ropes and ground stakes.
- **Lumbermill Cargo Bay & Dock Overhaul**:
  - Moved freight portals to the front crane side with recessed jambs and lower lintel beams that completely eliminate coplanar face battles with the building walls.
  - Sawn lumber piles now stage neatly on the cargo dock platform, leaving entrance corridors completely open.
  - Round timber log piles rotated ~85° perpendicular to the facade and staged further out in the yard on heavy timber runner sleepers.
  - Tier 3 platform depth increased to 3.2m outwards, with ground and upper swivel cranes repositioned outwards to comfortably clear the dock and swing freely.
  - Fixed 2nd-floor crane diagonal braces so all support struts land squarely on the turntable disc.
- **Tier 3 Lumbermill Side Rampart Walk**: Added an elevated timber rampart walk and sloped descent ramp along the free left gable wall, with a walk-in upper door on the loft floor.
- **Customizable Rampart Door Width**: Added a `rampart_door_width` slider (exposed in both Openings and Fortifications panels), defaulting to a wide 2.0m double-leaf door on Tier 3 Lumbermill.
- **Door Batten Wood Grain Alignment**: Fixed UV orientation across all doors, double doors, and hatches so the wood grain on horizontal support battens and ledgers flows naturally along the length of the board instead of across it.
- **New Stylized PBR Textures**: Integrated dedicated textures for earthenware clay pots (`clay_diffuse.png`), canvas tarp canopies (`tarp_fabric_diffuse.png`), and hemp rope cords (`rope_diffuse.png`).

## What's new in 1.24.0

- **Annex roof joins the main roof.** A full-height side annex now ties its cross-gable roof into the main roof with the same valley rafters the wings use. The deck is extended and notch-cut along the valley to the true apex (where the annex ridge meets the main slope), so the roof surface reaches the connection frame and the annex ridge no longer runs into the attic.
- **Wing lantern at the pillar.** A wing-corner lantern now mounts on the wing's outer side face at the corner post instead of on the windowed front face.
- **Balcony keeps clear of the gable ladder.** Balconies prefer the eave facades (where the loft/gable ladder never goes), so they no longer overlap the ladder to the gable hatch.
- **Wonkiness off.** All building presets now default to zero fantasy wonkiness.
- **Fewer windows.** Facades no longer get a forced window on every short segment, and the effective window spacing is sparser, so buildings read with a sensible number of windows per floor.
- **Dormers and chimney clear the annex.** Main-roof dormers that would land in a full-height annex's roof band are dropped, and the chimney is pushed out of that band, so nothing collides with the annex roof.
- **Natural roof orientation.** Presets no longer inherit a fixed front-to-back ridge: orientation now defaults to Auto, so the ridge always runs along the building's long axis and the gable ends are the short walls.
- **No balcony inside an annex.** Balconies now avoid whichever facade a side annex occupies (not just the town-hall composer's), so a balcony can't end up buried inside the annex.
- **Annex gable texture fixed.** The annex gable wall was textured in the roof's local frame and came out rotated/misaligned against the rest of the building; its UVs are now remapped in world space.
- **Lantern glass is a real light.** The lantern pane uses a dedicated emissive material (a 20th canonical slot), the fake interior candle geometry is gone, and the cage (roof cone included) is now properly UV-unwrapped.
- **Lantern holder off the posts.** Wall lanterns stand a few centimetres further off the wall so the bracket plate no longer sinks into the corner/veranda posts.
- **Door rivets on the strap.** Hinge-strap rivets were laid out from the hinge instead of the strap centre, so the outermost one fell onto the door frame; they now sit on the strap.
- **Flower boxes under the sill.** The trough stands off far enough to clear the projecting timber sill.
- **Sack props no longer crash.** A reuse of the cone helper in the sack builder was missing its import (only surfaced when sacks were generated).

## What's new in 1.23.0

- **Wing lanterns sit on the wall.** The wing-mounted lantern was hanging off the jettied upper-wall plane in mid-air; it now mounts on the wing's ground-storey footprint with the ground-floor skin offset, so it sits flush like the other lantern.
- **Annex sign respects log walls.** The annex gable sign now accounts for a Tier-1 annex being built entirely from logs (bulging skin) versus the flush stone/plank/stucco of other tiers, so it lands at the right depth.
- **Cleaner log annexes.** A log annex's eave (non-gable) walls now drop their top log so it can't poke into the roof overlap, and the logs where the annex meets the main hall no longer saddle-over-run into the main building's interior.

## What's new in 1.22.0

- **Corner posts on every stone base.** Tier-1 log cabins keep their oak corner posts on the stone ground storey too (previously the whole ground-floor frame was skipped on Tier 1). Only the infill/brace timbering stays off the masonry.
- **Signs sit on the right wall again.** Wing gable signs now track the wing's *top* storey bounds, so they no longer bury themselves in a jettied log wall - and the annex gable sign anchors to the annex's true outer face instead of the main hall's (jettied) half-width, so it no longer floats in mid-air.
- **Signs clear their brace.** The board hangs lower on its straps, so the diagonal support sits fully above it instead of crossing the face.
- **Wing-aware lanterns.** When a wing occupies a front corner, the lantern detects it and mounts on the wing's own outer wall instead of burying itself inside the wing block.
- **Tier detection fixed.** Wall props consulted a non-existent "building material" flag that always read as log, pushing signs/lanterns/planters off flush stucco and plank walls; they now key off the real material tier.

## What's new in 1.21.0

- **Tier-2 walls are planks, not planks-on-stucco.** Removed the physical 3D plank siding that was layered over a stucco core (and its now-unused builder). Tier-2 walls are a clean surface textured with the facade-plank material, so the timber frame reads on top of real planks rather than a board shell.
- **Timber corner posts back on stone foundations.** The stone ground storey keeps its oak corner posts again (they were being skipped wholesale with the rest of the ground-floor timbering). Only the infill/brace timbering stays off the stone base.
- **Wall props are floor-aware.** Sign, lanterns and flower boxes use the correct wall thickness per storey, so on a thin stone ground floor they sit dead flush against the wall again instead of floating at the log-crest offset.

## What's new in 1.20.0

- **Signs on every gable.** The trade sign now also hangs on each wing's gable and on the annex's own gable (as well as the main roof gable ends). Where a loft hatch sits low in a gable, the sign is raised near the apex so it clears the hatch instead of hanging in the middle of it.
- **Notice board fixed.** A leftover duplicate placement was overriding the new shape-aware one (so it always ended up in the L-shaped spot). Removed, and the board now clears the jettied upper floor - beside the door against the facade for rectangle/square plans, on the wing wall for L-shaped plans. Its pinned papers now use the clock-face material.
- **Lanterns avoid windows.** Wall lanterns slide along the facade to the clearest spot, so they no longer sit in the middle of a window (or the door).
- **Double doors.** Tavern / Tavern Long / Inn doors are now at least 1.7m wide, so they build as double doors.
- **Plain log annexes.** Tier-1 annexes drop the timber corner posts and the top log on their eave sides (the one that poked through the roof); half-timbered tiers keep their framing.

## What's new in 1.19.0

- **Trade sign now hangs from the roof gables.** Instead of one sign beside the door, a large bracket sign is hung on every exposed gable end of the main roof (front and back for a front-back ridge, left and right for a rotated one). Gable ends already taken by a wing or the side annex are skipped. Buildings whose roof raises no gable (hip roofs) keep the beside-the-door sign as a fallback.

## What's new in 1.18.0

- **Sign + lanterns sit on the wall now.** Both are mounted at a storey-relative height on the facade (the old fixed ~3.5m mount floated above the wall top on single-storey buildings) and their brackets are longer so the board/lantern clears the logs. The trade sign is also bigger.
- **Bucket handle.** Removed the ring from the rope; the bucket now has a proper forged bail handle arcing over the top and the rope runs down through it and is lashed at the apex, so they read as connected.
- **Well clearance.** The well sits further from the building and the hood is more compact, so its roof no longer reaches into the main building's timber framing.
- **Flower boxes restored** to their previous stand-off so they sit under the sill instead of inside it.
- **Smarter yard props:** the bench picks whichever side of the door is free (so it no longer vanishes), and the notice board leans on the wing wall for L-shaped buildings but turns to sit against the facade beside the door for rectangular/square ones.

## What's new in 1.17.0

- **Annex portal:** generic side annexes (taverns/inns/etc.) now open into the main hall with a framed walk-through doorway on every floor the annex spans, matching the Town Hall annex.
- **Wall props actually bolt on:** the trade sign and corner lanterns now mount flush against the wall (log crest aware) and reach far enough out to clear it - no more floating brackets.
- **Well cleaned up:** the well roof's shingle slabs are fixed in place (they were stuck at the world origin, floating inside the building), the fake water table and inner shaft are gone (the lid covers it), and the hood sits down on its posts.
- **Well bucket fixed:** it's raised, now has a solid floor, and the rope runs all the way down to a forged tie-loop set into its rim so the two connect.
- **Tavern entrance tidied:** the bench moves to the wall on the **left** of the door and the notice board to the **right**, angled out toward the street; the notice board's backing no longer pokes through its top/bottom rails.

## What's new in 1.16.0

- **Clear material tiers:** Tier 1 builds stacked rounded **logs**, Tier 2 now builds physical **wood-plank siding** (overlapping weatherboards, or board-and-batten when the plank direction is vertical) instead of smooth stucco, and Tier 3 stays **stucco over an ashlar stone base**. The tiers read as three genuinely different constructions.
- Plank walls cut cleanly around every door/window, with the sealed interior core kept recessed behind the boards so the planks are the visible skin (no plaster poking through).

## What's new in 1.15.0

- **Overhang-aware facade mounting:** the trade sign, corner lanterns, window boxes and the veranda awning now attach to the correct outer face of the storey they sit on (and clear the log bulge), so nothing buries into a jettied wall or shows up inside the interior any more.
- **Veranda anchored to the outer face:** the porch/awning is built off the outermost front wall, so its roof no longer clips into the upper storey or the ceiling.
- **Well off the doorstep:** the well now sits to the **left** of the entrance instead of straight in the dooring line.
- **Rebuilt well:** proper framed gable hood (fascia + raked barge boards) resting directly on the posts - no more floating beams or bare edges - plus a truly **hollow** bucket and a small rope-tie loop on the rim (the rope now ends where it would be knotted, instead of dangling from a big ring).
- **Correct rope UVs:** rope is unwrapped so the strand texture (`rope_diffuse`) runs along the length with a single strand wrapping the circumference, instead of smearing around.
- **Annex matches the walls:** a log (Tier 1) building now gets a plain log annex - no half-timbering over logs.
- **Hay bales removed** entirely (bring your own in-engine) and the notice board is turned ~100° clockwise to sit along the entrance path.

## What's new in 1.14.0

- **Simpler window boxes:** the planters are now plain timber troughs with a soil fill, seated right under the sill — no fake plants, lid or iron brackets; drop your own flowers in-engine.
- **Wall lanterns:** the corner lanterns hang from the facade on forged brackets (no more posts), with a narrower cage, no stray cross-wires, and hook/ring geometry that actually links. The veranda no longer sits in the doorway.
- **Cleaner sign:** removed the loose iron rings/scrolls; the support brace now actually braces the arm, the board sits close to the wall beside the door and angles a few degrees toward the entrance.
- **Round well:** smooth masonry shaft and coping (no block-by-block stones), a fitted lid, a real banded bucket, a proper windlass crank, and a new rope material (19 slots).
- **Reusable side annex:** the Town Hall's half-timbered annex is extracted into a generic `annex` module and is now available on any building (added to the Tavern/Inn tiers).
- **Tavern/Inn tier fix:** restored the Tier 1/2/3 material progression (they had all been flattened to Tier 2) and rotated the Inn's main roof 90° (`LEFT_RIGHT`).
- **Tidier beer garden:** benches moved out of the doorway into the table cluster, and the front balcony is kept clear of the raised veranda.

## What's new in 1.13.0

- **Two taverns + a grand inn:** Hospitality is now three families — **Tavern** (20x20), **Tavern Long** (12x20, narrow) and **Inn** (40x40). Top tiers fill most of their plot with building plus garden/well/props.
- **All doors ship closed** (Door Open Angle 0 in every preset).
- **Higher-quality handmade props** (chunky, slightly wonky, game-ready): lathe-turned **barrels** with staves and three iron hoops, planked **crates** with iron corner straps, braced **stools**, slatted **benches**, heavy A-frame **picnic tables**, hand-forged **post/hanging lanterns** and **sacks**.
- **Textured hanging signs:** a large light-plank sign carrying a handpainted **beer-mug (tavern)** or **bed (inn)** icon decal, hung high on the frontage facing the street.
- **Soil-filled window boxes:** the planters are now proper wooden troughs with iron brackets and a tilable **dirt** fill (no fake foliage) — drop your own flowers in-engine.
- **Veranda roof fixed:** the lean-to now uses the same shingle UV orientation and scale as the main roofs, with fascia/barge/flashing boards covering the exposed slab edges.
- **Two new material slots** (`M_Building_Dirt`, `M_Building_Sign`) for **18** total.
- **Tidier beer-garden layout:** furniture sits in clusters clear of the entrance path instead of blocking the door.

## What's new in 1.12.0

- **New Hospitality category:** tiered **Tavern** (public house) and **Inn** (accommodation + pub) families, each in three tiers, plus a new `INN` archetype.
- **Reusable prop modules:** new generic `furniture`, `lighting`, `garden` and `signage` modules (barrels, crates, sacks, stools, benches, picnic tables, post/hanging lanterns, flower boxes, wells, hay bales, hanging trade signs, notice boards and cloth awnings) usable by any building.
- **Refactor for SOLID/GRASP:** the generic balcony moved out of `tavern.py` into `balcony.py`, the hanging sign moved into `signage.py`, and the veranda porch now returns its post so signage composes onto it. New `hospitality.py` holds only the tavern/inn composition.
- **New UI toggles (any building):** Covered Veranda, Hanging Trade Sign, Window Flower Boxes, Yard Props & Furniture, and Courtyard Well.
- **Window boxes align to real windows:** the wall phase now records window sill centres on the generation context, so flower boxes, awnings, lanterns and baskets can line up with the actual openings.

## What's new in 1.31.90
 
- **Modular Citadel Fortress & Massive Scale Overhaul:** Nasher's Manor Tier 3 is now a sprawling $90\text{m} \times 56\text{m} \times 46\text{m}$ high interconnected modular fortress complex on a $200\text{m} \times 200\text{m}$ grand estate.
- **Walkable Interior Round Towers & Spiral Stairs:** Round towers feature hollow defensive masonry, floor slabs, and fully walkable spiral stairs (`build_spiral_staircase`) connecting all levels with clean walk-through doorways into adjacent palace wings and subterranean chambers.
- **Strict Aesthetic Tower Roof Rules:** Spire towers have steep conical witch-hat roofs with zero merlons; Bastions have 360° crenellated merlons, signal fire braziers, and rooftop stair hoods with zero conical roofs.
- **Monumental Donjon Keep & Gothic Faceted Pyramid Roof:** Central Keep ($22\text{m} \times 20\text{m} \times 46\text{m}$) rises from ground foundations as an imposing bastion with machicolations, corner bartizans, and an authentic 4-sided gothic pyramid roof.
- **Great Royal Ballroom & Fortress Citadel Ramparts Wings:** Double-height Great Ballroom with hammerbeam timber trusses and traceried stained-glass windows on the West; 100% flat stone ramparts fighting deck with machicolations and full perimeter merlons on the East.
- **Grand Unobstructed Entrance Portal:** Carved stone buttress piers, open pointed archway, hoisted iron portcullis with > 2.85m clearance, flared stone stairs, and terrace. Zero blocking geometry.
- **Subterranean Adventure:** Fully walkable vaulted Wine Cellar, iron-barred Castle Dungeon, and secret mural passages with stair connections.
- **Organic Bailey Village Quarters:** Outbuildings organized into 6 functional defensive quarters hugging outer curtain walls, clearing a spacious 80m central Cour d'Honneur.
 
 ## What's new in 1.11.3

- **Painted pell bullseye:** the training dummy's paper plate and lashing cords are gone; the ring is now a painted red circle that conforms to the barrel, so it can never read as a detached plate (the paper panel was removed entirely).
- **Heritage banners:** the gable crest is a single flat heraldic banner hanging behind the timber gable framing (was a kite shield), pushed clear of the roof and scaled up. Shields now flank only the main entrance instead of ringing the outer walls.
- **Cleaner gatehouse:** the entrance piers are pulled in and deepened, and the lintel deepened, so the timber frame reaches through the wall without z-fighting the masonry and covers the stone head of the opening.
- **Seamless wall-to-tower plinths:** the corner bastion's cut-stone plinth is a continuous ring and every curtain-wall run tucks its plinth under the tower band, closing the notch of bare masonry where the wall met the tower.
- **Tier 3 rampart walk restored:** the elevated side rampart walk and its long descent ramp are back on the citadel barracks, running between the building and the curtain wall.

## What's new in 1.11.2

- **Square paper target on the pell:** the training dummy's painted bullseye is replaced by a flat square paper scoring target lashed onto the chest with four corner cords and knots. Being a separate proud plate, it can never read as embedded in the hay.
- **Weapon racks moved off windows:** the racks now flank the gate against the front enclosure wall (which has no windows) and face into the courtyard, instead of clipping the wing windows.
- **Roomier barracks (all tiers):** increased the enclosure offset for a clear walkway around the building, shortened the wings and narrowed the courtyard. T1/T2/T3 now measure roughly 27/34/39 m wide and 22/25/32 m deep.
- **Tier 3 curtain wall pushed out:** the wall offset was raised to 5.5 m so the curtain clears the building's corner turrets with a wide walkway, while the compound still fits inside 40x40 m.
- **Square roof turret:** the Tier 3 barracks roof spire turret defaults to the 4-sided **Square Belfry** style.

## What's new in 1.11.1

- **Plot fits 40x40:** the Tier 3 Infantry Barracks footprint was slimmed (33x11.5 m → 29x10.5 m) so the whole compound, curtain wall and corner towers measure under 40x40 m with a roomier drill yard.
- **Curtain-wall corners sealed:** bastion towers straddle the compound boundary (full width across X, half in Y), so the side runs now meet the towers cleanly instead of leaving a gap at the corners.
- **Cleaner gatehouse:** removed the bulky projecting lintel + keystone boss that read as a stray slab above the entrance; replaced with a slim flush lintel band and slimmer piers.
- **Fewer, better-placed shields:** mounted higher (clear of the arrow-slit heads) and spaced much wider by default.
- **Drill-yard layout:** archery targets line one wing wall and training pells the opposite wall, both facing into the courtyard so they face each other; weapon racks stand at the inner ends. New **Weapon Racks / Training Pells / Archery Targets** counts (Tier 3 defaults 2/3/3).
- **Better training pell:** removed the odd metal base brackets, the painted bullseye now sits proud of the barrel (no longer embedded), and the stuffed torso/head use a new handpainted **hay/burlap** material (`M_Building_Hay`, the 16th material slot).
- **Raised banners** so the hanging cloth clears the crenellated parapet, and fixed a crossbar finial spike that pointed 180 degrees the wrong way.

## What's new in 1.11.0

- **Reusable stone curtain wall** (any preset/footprint): a new `curtain_wall` module builds an ashlar enclosure with a battered plinth, a crenellated wall-walk, and a gated gatehouse. It supersedes the palisade on the shared defensive line, so towers, walls, gates, banners and shields all align. New UI toggles for **height**, **thickness** and **offset**.
- **Genuine arrow slits:** bastion towers and the curtain wall now have real through-wall arrow loops (cut with the host-wall opening system and dressed with cut-stone reveals, sill, lintel and a crosslet transom) instead of applied stone/iron "window" blocks.
- **Dedicated archery-target material:** a new procedural `M_Building_Target` shader paints the scoring rings and gold bullseye from radial UVs, so the target face no longer borrows the wall/iron materials. The add-on now generates 15 material slots.
- **Nicer training pell:** the old shield-quintain (whose shield clipped through the arm) is replaced by a padded burlap pell with a painted bullseye, stuffed head, cross arms with rope-wrapped ends, rope bindings and a bracketed round timber base — matching the reference art.
- **Fixes:** palisade stake/post UV stretching (per-face planar mapping so the bark grain no longer smears on the sides); arrow fletching was rotated 180° (now flares toward the archer); removed the mis-rotated shield bolts; and the **gable heraldic crest** now works — the crossed swords lie flat in the gable plane and the crest mounts on a true gable instead of being buried under the eave.
- **Infantry Barracks Tier 3** now reads as a stone-walled fortress: curtain wall + gatehouse + real ramparts replace the wooden palisade.

## What's new in 1.10.0

- **New reusable fortification modules** (any preset, any footprint, via new UI toggles): pointed-stake or picket **palisade** with a front gate, heraldic **banner** standards, **crenellated battlements** (stone merlons or timber hoarding) on the rampart walk, and **military props** (weapon racks, wall shields, training dummies).
- **Banner material:** a new heraldic cloth shader and **Banner colour** picker (the add-on now generates 14 material slots).
- **Infantry Barracks** use the new fortifications across all three tiers; applying a preset no longer inherits a previous building's fortification state.

## What's new in 1.9.2

- **Rampart walks fit better:** the reusable side rampart now spans the full side wall (instead of a fixed 7 m) and the upper door is centred on the walk, so the descent ramp no longer blocks it. The walk is skipped when a wing projects from the same side.
- **Smarter loft hatch placement:** the gable loft hatch scores potential overlaps (rampart, tower, corner turrets, porch, wings, outcrops, balcony, doors) and, when both main gables are obstructed, falls back to a free front/back wing gable for the hatch and ladder.

## What's new in 1.9.1

- **Infantry Barracks fortifications:** Tier 2 and Tier 3 now use the reusable side rampart walk, and the Tier 3 clock tower was removed so the barracks reads as a walled citadel with corner towers and a roof spire.
- **Barracks roof orientation:** the main roof of every barracks tier is now rotated 90 degrees (ridge runs side-to-side).

## What's new in 1.9.0

- **Infantry Barracks overhaul:** all three tiers rebuilt. Tier 1 is a log camp with a stone gate porch, Tier 2 a plank headquarters with oriel outcrops and a gable loft hatch, Tier 3 a fortified citadel with a clock gate-tower, twin corner towers, a roof spire and scattered oriels.
- **Rampart walks are now reusable:** the **Side Rampart** option works on any footprint (U-shaped, L-shaped, rectangular), not just T-shaped town halls.
- **Internal refactor for maintainability:** the 3,600-line orchestrator was split into focused modules (`floors`, `roof/attic`, `roof/details`, `shapes`, `round_tower`, `style`) and the town-hall-only landmark code became reusable `tower`, `rampart` and `porch` modules. Generated geometry is unchanged.

## License

Licensed under [GPL-3.0-or-later](https://www.gnu.org/licenses/gpl-3.0.html), matching the Blender extension manifest.

"""Single source of truth for every standalone / furnishable prop (GRASP).

The registry extracts the prop builders that used to live implicitly inside
preset composers (``furniture``, ``lighting``, ``garden``, ``signage``) plus
the new indoor catalogue (``interior_furniture``) into one declarative table.

* ``PropSpec`` — Information Expert: what a prop is, its category and defaults.
* ``PROP_REGISTRY`` — only place that maps key -> builder (OCP: add a prop by
  adding one entry, never by editing dispatch/operators/UI).
* ``build_prop`` — Polymorphism: one call builds any prop by key.

Builders are resolved lazily by module attribute so this module never imports
bpy and stays unit-testable outside Blender.
"""

from dataclasses import dataclass, field
from typing import Any, Callable, Dict, List, Tuple

# Category -> label, kept small so the UI dropdown stays readable.
PROP_CATEGORIES: Tuple[Tuple[str, str], ...] = (
    ('SEATING', "Seating",),
    ('TABLES', "Tables",),
    ('SLEEP', "Sleep",),
    ('STORAGE', "Storage",),
    ('WORK', "Work & Trade",),
    ('KITCHEN', "Kitchen & Hearth",),
    ('LIGHT', "Lighting",),
    ('YARD', "Yard & Garden",),
    ('SIGN', "Signs & Boards",),
    ('ARCANE', "Arcane & Magical",),
    ('HAJFIN', "Hajfin & Pirate",),
    ('DUNGEON', "Dungeon",),
)


@dataclass(frozen=True)
class PropSpec:
    """Declarative description of one buildable prop."""
    key: str
    label: str
    category: str
    description: str
    # (module_name_inside_accessories, builder_function_name)
    builder: Tuple[str, str]
    # Default kwargs for build_prop when the caller passes none.
    defaults: Dict[str, Any] = field(default_factory=dict)
    # Approx footprint radius (m) used by the furnishing composer for clearance.
    clearance: float = 0.6


def _spec(key, label, category, desc, module, func, clearance=0.6, **defaults):
    return PropSpec(key=key, label=label, category=category, description=desc,
                    builder=(module, func), defaults=defaults, clearance=clearance)


# NOTE: signatures are all build_*(bm, x, y, z_ground/z_top/z_ceiling, ang, ...).
# The registry records which vertical anchor each builder uses.
PROP_REGISTRY: Dict[str, PropSpec] = {}
for _s in (
    # --- Extracted existing yard / tavern props (were preset-locked) ---
    _spec('BARREL', "Barrel", 'YARD', "Staved ale barrel (upright or lying)",
          'furniture', 'build_barrel', 0.45, radius=0.34, height=0.74),
    _spec('CRATE', "Crate", 'YARD', "Braced shipping crate",
          'furniture', 'build_crate', 0.45, size=0.58),
    _spec('HAY_BALE', "Hay Bale", 'YARD', "Tied golden straw thatch hay bale",
          'furniture', 'build_hay_bale', 0.55),
    _spec('HAY', "Hay Bale", 'YARD', "Tied golden straw thatch hay bale",
          'furniture', 'build_hay_bale', 0.55),
    _spec('HAY_PILE', "Hay Pile", 'YARD', "Loose scattered golden straw / hay pile",
          'furniture', 'build_hay_pile', 0.50),
    _spec('TROUGH', "Feed Trough", 'YARD', "Open timber feeding manger filled with straw",
          'furniture', 'build_feed_trough', 0.65),
    _spec('FEED_TROUGH', "Feed Trough", 'YARD', "Open timber feeding manger filled with straw",
          'furniture', 'build_feed_trough', 0.65),
    _spec('SACK', "Grain Sack", 'YARD', "Tied burlap grain sack",
          'furniture', 'build_sack', 0.35, scale=1.0),
    _spec('CLAY_POT', "Clay Pot", 'YARD', "Earthenware storage jar with lid",
          'furniture', 'build_clay_pot', 0.30, radius=0.22, height=0.48),
    _spec('STOOL', "Stool", 'SEATING', "Three-legged taproom stool",
          'furniture', 'build_stool', 0.35, radius=0.22, height=0.48),
    _spec('BENCH', "Bench", 'SEATING', "Heavy timber bench, optional backrest",
          'furniture', 'build_bench', 1.05, length=1.75),
    _spec('PICNIC_TABLE', "Picnic Table", 'TABLES', "A-frame tavern table + benches",
          'furniture', 'build_picnic_table', 1.35, length=2.05),
    _spec('POST_LANTERN', "Post Lantern", 'LIGHT', "Standing yard lantern post",
          'lighting', 'build_post_lantern', 0.40, height=2.55),
    _spec('HANGING_LANTERN', "Wall Lantern", 'LIGHT', "Bracket lantern (wall-mounted)",
          'lighting', 'build_hanging_lantern', 0.35),
    _spec('CHAIN_LANTERN', "Chain Lantern", 'LIGHT', "Ceiling-hung chain lantern",
          'lighting', 'build_chain_lantern', 0.30),
    _spec('WELL', "Well", 'YARD', "Stone well with windlass and bucket",
          'garden', 'build_well', 1.15, radius=0.66, wall_h=0.62),
    _spec('FLOWER_BOX', "Flower Box", 'YARD', "Soil-filled window planter",
          'garden', 'build_flower_box', 0.55, length=0.95),
    _spec('HANGING_SIGN', "Hanging Sign", 'SIGN', "Bracket trade sign with emblem",
          'signage', 'build_hanging_sign', 0.70),
    _spec('NOTICE_BOARD', "Notice Board", 'SIGN', "Roofed notice board with papers",
          'signage', 'build_notice_board', 0.75, width=1.10, post_h=1.70),
    _spec('AWNING', "Cloth Awning", 'SIGN', "Wall-mounted cloth awning + valance",
          'signage', 'build_awning', 0.90, width=1.45, depth=1.10),
    # --- New indoor catalogue ---
    _spec('BED', "Bed", 'SLEEP', "Timber bed with straw mattress + blanket",
          'interior_furniture', 'build_bed', 1.55, length=2.45, width=1.55),
    _spec('BUNK_BED', "Bunk Bed", 'SLEEP', "Military bunk bed: two dressed berths, safety rail + ladder",
          'interior_furniture', 'build_bunk_bed', 1.65, length=2.45, width=1.35),
    _spec('WEAPON_RACK', "Weapon Rack", 'WORK', "Standing rack of spears, axes and shields",
          'military_props', 'build_weapon_rack', 0.85),
    _spec('TRAINING_DUMMY', "Training Dummy", 'WORK', "Straw sword-practice dummy on a post",
          'military_props', 'build_training_dummy', 0.55),
    _spec('ARCHERY_TARGET', "Archery Target", 'WORK', "Straw target butt on tripod with embedded arrows",
          'military_props', 'build_archery_target', 0.85),
    _spec('ROYAL_THRONE', "Royal Throne", 'SEATING', "Carved royal throne chair on a stepped dais with heraldic crest and velvet cushion",
          'interior_furniture', 'build_royal_throne', 1.45, dais=True),
    _spec('WALL_BANNER', "Wall Banner", 'DECORATION', "Hanging heraldic cloth banner mounted on an iron wall bracket",
          'banner', 'build_wall_banner', 0.60),
    _spec('BANNER_POLE', "Banner Pole", 'DECORATION', "Standing timber standard with iron spearhead and hanging heraldic banner",
          'banner', 'build_banner_pole', 0.50),
    _spec('CHAIR', "Chair", 'SEATING', "High-back tavern chair",
          'interior_furniture', 'build_chair', 0.45),
    _spec('INDOOR_TABLE', "Dining Table", 'TABLES', "Rectangular indoor table",
          'interior_furniture', 'build_indoor_table', 1.35, length=2.10, width=1.15),
    _spec('ROUND_TABLE', "Round Table", 'TABLES', "Round pedestal table",
          'interior_furniture', 'build_round_table', 0.90, radius=0.70),
    _spec('SHELF', "Shelf", 'STORAGE', "Open goods shelf with jars + cloth",
          'interior_furniture', 'build_shelf', 1.05, width=1.65, height=2.20),
    _spec('WARDROBE', "Wardrobe", 'STORAGE', "Double-door cupboard",
          'interior_furniture', 'build_wardrobe', 1.05, width=1.55, height=2.40),
    _spec('CHEST', "Chest", 'STORAGE', "Low iron-strapped storage chest",
          'interior_furniture', 'build_chest', 0.80, width=1.15),
    _spec('DESK', "Desk", 'WORK', "Writing desk with drawers",
          'interior_furniture', 'build_desk', 1.15, width=1.85),
    _spec('COUNTER', "Bar Counter", 'WORK', "Tavern serving counter",
          'interior_furniture', 'build_counter', 1.65, length=2.8),
    _spec('HEARTH', "Hearth", 'KITCHEN', "Stone fireplace with mantel",
          'interior_furniture', 'build_hearth', 1.10, width=1.6, height=1.5),
    _spec('BOOKSHELF', "Bookshelf", 'STORAGE', "Tall shelf with book rows",
          'interior_furniture', 'build_bookshelf', 1.05, width=1.65, height=2.45),
    _spec('BOOKSHELF_NEAT', "Bookshelf (Ordered)", 'STORAGE', "Ordered bookcase, even runs",
          'interior_furniture', 'build_bookshelf_neat', 1.05, width=1.65, height=2.45),
    _spec('BOOK_SINGLE', "Book (Single)", 'STORAGE', "One book, spine out",
          'interior_furniture', 'build_book_single', 0.20),
    _spec('BOOK_PILE_SMALL', "Book Pile (Small)", 'STORAGE', "Small pile of flat books",
          'interior_furniture', 'build_book_pile_small', 0.30),
    _spec('BOOK_PILE_LARGE', "Book Pile (Large)", 'STORAGE', "Large pile of flat books",
          'interior_furniture', 'build_book_pile_large', 0.40),
    _spec('CAULDRON', "Stove Pot", 'KITCHEN', "Lidded stove pot with top handle",
          'interior_furniture', 'build_cauldron', 0.35),
    _spec('KITCHEN_STOVE', "Kitchen Stove", 'KITCHEN', "Cast-iron cookstove with burners and oven",
          'interior_furniture', 'build_kitchen_stove', 0.85, width=0.95, depth=0.75, height=1.05),
    _spec('CHANDELIER', "Chandelier", 'LIGHT', "Hanging candle-ring chandelier",
          'interior_furniture', 'build_chandelier', 0.60, radius=0.45),
    _spec('RUG_CRIMSON', "Rug (Crimson Ornate)", 'SLEEP', "Ornate woven carpet with medallion and tassels",
          'interior_furniture', 'build_rug', 1.80, width=2.4, length=3.6, rug_style=1),
    _spec('RUG_SAPPHIRE', "Rug (Sapphire Royal)", 'SLEEP', "Royal blue damask carpet with tassels",
          'interior_furniture', 'build_rug', 1.80, width=2.4, length=3.6, rug_style=2),
    _spec('RUG_FOREST', "Rug (Forest Woven)", 'SLEEP', "Sage and terracotta woven geometric carpet with tassels",
          'interior_furniture', 'build_rug', 1.80, width=2.4, length=3.6, rug_style=3),
    _spec('CARPET_RUNNER', "Unified Carpet Runner", 'INTERIOR', "Continuous ceremonial textile fabric carpet runner",
          'interior_furniture', 'build_carpet_runner', 1.60, width=1.40, length=6.00),
    _spec('SCATTER_TABLEWARE', "Table Clutter", 'TABLES', "Pewter tankards, ceramic plates, bottles, and candles",
          'interior_furniture', 'build_table_scatter', 0.40),
    _spec('PEWTER_TANKARD', "Pewter Mug", 'TABLES', "Hollow pewter tavern tankard with ear handle",
          'interior_furniture', 'build_pewter_tankard', 0.20),
    _spec('SOFA', "Sofa (Damask)", 'SEATING', "Luxurious 2-3 seater upholstered sofa with brocade damask cushions",
          'interior_furniture', 'build_sofa', 1.35, length=2.40, depth=1.05),
    _spec('ARMCHAIR', "Armchair", 'SEATING', "Plush fireside armchair with damask cushions and rolled arms",
          'interior_furniture', 'build_armchair', 0.85, width=1.10, depth=1.02),
    _spec('BOTTLE', "Glass Bottle", 'TABLES', "Slender glass wine/ale bottle with cork stopper",
          'interior_furniture', 'build_bottle', 0.15),
    _spec('BOTTLE_CLUSTER', "Bottle Cluster", 'TABLES', "Trio of wine, spirits, and potion bottles with corks",
          'interior_furniture', 'build_bottle_cluster', 0.25),
    _spec('PUMPKIN', "Pumpkin", 'KITCHEN', "Segmented orange pumpkin with green stem",
          'interior_furniture', 'build_pumpkin', 0.35, radius=0.20),
    _spec('FOODPREP_CLUTTER', "Foodprep Clutter", 'KITCHEN', "Butcher cutting board, cleaver, bread, cheese, prep bowl",
          'interior_furniture', 'build_foodprep_clutter', 0.40),
    _spec('POTTED_PLANT_SMALL', "Potted Plant (Small)", 'TABLES', "Tabletop terracotta pot with lush green leaves",
          'interior_furniture', 'build_potted_plant_small', 0.25),
    _spec('POTTED_PLANT_LARGE', "Potted Plant (Floor)", 'YARD', "Large ornamental urn with tall indoor ficus/shrub",
          'interior_furniture', 'build_potted_plant_large', 0.65),
    _spec('POTTED_HERB', "Potted Herb Bowl", 'KITCHEN', "Earthenware kitchen bowl with culinary herbs",
          'interior_furniture', 'build_potted_herb', 0.25),
    _spec('FOLDED_CLOTH', "Folded Cloth Stack", 'STORAGE', "Neat stack of folded linens and kitchen towels",
          'interior_furniture', 'build_folded_cloth', 0.30),
    _spec('LOG_PILE', "Log Pile", 'STORAGE', "Stacked round timber logs",
          'interior_furniture', 'build_log_pile', 1.20, length=2.10, radius=0.17, rows=3),
    _spec('PLANK_PILE', "Plank Pile", 'STORAGE', "Stacked sawn planks",
          'interior_furniture', 'build_plank_pile', 1.15, length=2.0, width=0.28, layers=6),
    _spec('STONE_PILE', "Stone Block Stack", 'STORAGE', "Stacked cut-stone blocks",
          'interior_furniture', 'build_stone_pile', 1.10, length=1.8, width=0.95, layers=4),
    _spec('SPELLBOOK_PEDESTAL', "Spellbook Pedestal", 'ARCANE', "Ornate wizard lectern with open grimoire, glowing crystal, and candles",
          'interior_furniture', 'build_spellbook_pedestal', 0.55),
    _spec('ARCANE_ORRERY', "Arcane Orrery", 'ARCANE', "Celestial armillary sphere with gimbaled rings and glowing mana orb",
          'interior_furniture', 'build_arcane_orrery', 0.65),
    _spec('ALCHEMY_STATION', "Alchemy Station", 'ARCANE', "Wizard's distillation workstation with alembic, flasks, and mortar",
          'interior_furniture', 'build_alchemy_station', 1.20, length=2.1, width=0.9),
    _spec('SCRYING_POOL', "Scrying Pool", 'ARCANE', "Carved cut-stone divination basin with glowing magical water",
          'interior_furniture', 'build_scrying_pool', 1.05, radius=0.90),
    _spec('ENCHANTING_TABLE', "Enchanting Table", 'ARCANE', "Arcane altar with levitating crystal focus, runic ring, and tome",
          'interior_furniture', 'build_enchanting_table', 0.95, radius=0.75),
    _spec('MAGIC_CAULDRON', "Ritual Cauldron", 'ARCANE', "Large bubbling iron cauldron with glowing potion, tripod legs, and embers",
          'interior_furniture', 'build_magic_cauldron', 0.70, radius=0.48),
    _spec('MORTAR_AND_PESTLE', "Mortar & Pestle", 'ARCANE', "Cut-stone apothecary mortar with true hollow bowl, herbal mash, and resting pestle",
          'interior_furniture', 'build_mortar_and_pestle', 0.30),
    _spec('GRAND_BOOKCASE', "Grand Arcane Bookcase", 'STORAGE', "Extra-tall 3.2m library bookcase with grimoires, scrolls, and ladder",
          'interior_furniture', 'build_grand_bookcase', 1.30, width=2.4, height=3.2),
    _spec('ARCANE_CIRCLE', "Arcane Summoning Circle", 'ARCANE', "Floor runic sigil with concentric metallic rings, glowing core, and candles",
          'interior_furniture', 'build_arcane_circle', 2.30, radius=2.2),
    # --- Artisan trade workstations & shop goods (craft-specific) ---
    _spec('BREAD_LOAF', "Bread Loaf", 'KITCHEN', "Crusty loaf for counters and tables",
          'artisan_props', 'build_bread_loaf', 0.25, length=0.30),
    _spec('BREAD_RACK', "Bread Cooling Rack", 'WORK', "Post-frame rack with three loaf-laden shelves",
          'artisan_props', 'build_bread_rack', 1.00, width=1.50),
    _spec('MEAT_RACK', "Meat Rack", 'WORK', "Wall rack with three shelves crowded with butcher cuts",
          'artisan_props', 'build_meat_rack', 1.00, width=1.40),
    _spec('DOUGH_BOWL', "Dough Proving Bowl", 'KITCHEN', "Clay bowl with a risen dough dome",
          'artisan_props', 'build_dough_bowl', 0.25),
    _spec('MASH_TUN', "Brewing Mash Tun", 'WORK', "Open staved vat with iron bands, wort surface and paddle",
          'artisan_props', 'build_mash_tun', 0.85, radius=0.55, height=1.00),
    _spec('KEG_RACK', "Keg Rack", 'WORK', "Low rack with two lying ready kegs",
          'artisan_props', 'build_keg_rack', 0.90, length=1.30),
    _spec('BOTTLE_CRATE', "Bottle Crate", 'WORK', "Open crate with six bottled brews",
          'artisan_props', 'build_bottle_crate', 0.45),
    _spec('BUTCHER_BLOCK', "Butcher Block", 'WORK', "Stump block with cleaver and fresh cuts",
          'artisan_props', 'build_butcher_block', 0.55),
    _spec('SAUSAGE_STRING', "Sausage Rail", 'WORK', "Hanging rail with strings of linked sausages",
          'artisan_props', 'build_sausage_string', 0.85, width=1.30),
    _spec('FISH_RAIL', "Fish Rail", 'WORK', "Hanging rail with the artist's fish",
          'artisan_props', 'build_fish_rail', 0.85, width=1.30),
    _spec('DRESS_FORM', "Tailor Dress Form", 'WORK', "Linen torso on a stand with sash and tape",
          'artisan_props', 'build_dress_form', 0.45),
    _spec('CLOTH_BOLT_BIN', "Cloth Bolt Bin", 'WORK', "Open bin with three upright cloth bolts",
          'artisan_props', 'build_cloth_bolt_bin', 0.50),
    _spec('STRONGBOX', "Strongbox", 'STORAGE', "Iron-banded lockbox with lock plate and studs",
          'artisan_props', 'build_strongbox', 0.50),
    _spec('GEM_TRAY', "Gem Tray", 'WORK', "Velvet tray with cut stones and gold coins",
          'artisan_props', 'build_gem_tray', 0.30),
    _spec('RING_TRAY', "Ring Tray", 'WORK', "Padded tray of neatly aligned rings",
          'artisan_props', 'build_ring_tray', 0.20, width=0.36),
    _spec('BALANCE_SCALE', "Balance Scale", 'WORK', "Standing scale with twin pans and weights",
          'artisan_props', 'build_balance_scale', 0.45),
    _spec('ANVIL', "Anvil", 'WORK', "Smith's anvil on a stump with horn and heel",
          'artisan_props', 'build_anvil', 0.70),
    _spec('GRINDSTONE', "Grindstone", 'WORK', "Treadle grinding wheel over a water trough",
          'artisan_props', 'build_grindstone', 0.70),
    _spec('TOOL_RACK', "Tool Rack", 'WORK', "Wall rack with hammers, tongs and poker",
          'artisan_props', 'build_tool_rack', 0.80, width=1.20),
    _spec('JOINER_BENCH', "Joiner Workbench", 'WORK', "Workbench with front vice, mallet and board",
          'artisan_props', 'build_joiner_bench', 1.10, length=1.70),
    _spec('SAWBUCK', "Sawbuck", 'WORK', "Log bucking stand with log and hand saw",
          'artisan_props', 'build_sawbuck', 0.90),
    _spec('FISH', "Fish", 'KITCHEN', "Fresh (or smoked) fish for stalls and racks",
          'artisan_props', 'build_fish', 0.25, length=0.34),
    _spec('FISH_DRYING_RACK', "Fish Drying Rack", 'WORK', "Tall A-frame with hanging smoked fish",
          'artisan_props', 'build_fish_drying_rack', 1.00, width=1.60),
    _spec('ROPE_COIL', "Rope Coil", 'WORK', "Coiled mooring rope",
          'artisan_props', 'build_rope_coil', 0.30),
    _spec('FISH_STRINGER', "Fish Stringer", 'WORK', "Ceiling-hung curing fish on rope drops",
          'artisan_props', 'build_fish_stringer', 0.30, drops=3),
    _spec('MARKET_DISPLAY', "Market Display", 'WORK', "Stepped three-tier goods display with backdrop",
          'artisan_props', 'build_market_display', 1.10, width=1.50),
    _spec('SMITH_TOOL_RACK', "Smith Tool Rack", 'WORK', "Wall rack of finished smith tools (axe, pickaxe, hoe)",
          'artisan_props', 'build_smith_tool_rack', 1.10, width=1.20),
    _spec('HORSESHOE', "Horseshoe", 'WORK', "Lucky iron horseshoe",
          'artisan_props', 'build_horseshoe', 0.20),
    _spec('AXE', "Felling Axe", 'WORK', "Forged felling axe with a flared steel bit",
          'artisan_props', 'build_axe', 0.55, length=0.62),
    _spec('PICKAXE', "Pickaxe", 'WORK', "Forged T-head pickaxe",
          'artisan_props', 'build_pickaxe', 0.58, length=0.66),
    _spec('HOE', "Hoe", 'WORK', "Forged offset hoe blade on a wooden haft",
          'artisan_props', 'build_hoe', 0.55, length=0.64),
    _spec('RING_GOLD', "Gold Ring", 'WORK', "Claw-set gold ring",
          'artisan_props', 'build_ring', 0.18, metal='gold', variant=0),
    _spec('RING_SILVER', "Silver Ring", 'WORK', "Engraved silver band",
          'artisan_props', 'build_ring', 0.18, metal='silver', variant=2),
    _spec('BRACELET', "Gold Bracelet", 'WORK', "Gem-set gold bangle",
          'artisan_props', 'build_bracelet', 0.22, metal='gold'),
    _spec('NECKLACE', "Necklace", 'WORK', "Fine chain necklace with a pendant",
          'artisan_props', 'build_necklace', 0.22, metal='gold'),
    _spec('BROOCH', "Brooch", 'WORK', "Gem-set oval brooch",
          'artisan_props', 'build_brooch', 0.18, metal='gold'),
    _spec('COIN_STACK', "Coin Stack", 'WORK', "Stack of trade coins with spares",
          'artisan_props', 'build_coin_stack', 0.15, metal='gold'),
    _spec('WOODEN_BOWL', "Wooden Bowl", 'WORK', "Turned bowl with spoon",
          'artisan_props', 'build_wooden_bowl', 0.25),
    _spec('MEAT', "Meat Cut", 'KITCHEN', "Artist butcher cut",
          'artisan_props', 'build_meat', 0.25, length=0.34, variant=0),
    _spec('MEAT_SMALL', "Meat Cut (Small)", 'KITCHEN', "Artist small butcher cut",
          'artisan_props', 'build_meat', 0.20, length=0.20, variant=1),
    _spec('CLEAVER', "Meat Cleaver", 'WORK', "Artist Cleaver.fbx mesh with wooden haft and steel blade",
          'artisan_props', 'build_cleaver', 0.40, length=0.36),
    _spec('WINE_RACK', "Wine Rack", 'WORK', "Cellar rack of lying wine bottles",
          'artisan_props', 'build_wine_rack', 0.80, width=1.10),
    # --- Hajfin & Pirate props ---
    _spec('HAJFIN_BED', "Pirate Bed", 'HAJFIN', "Artist Bed.fbx rough straw bed with timber frame, blanket and pillow", 'hajfin_props', 'build_hajfin_bed', 1.10, length=1.95, width=1.10),
    _spec('HAJFIN_WHALE_RIB_ARCH', "Whale Rib Arch", 'HAJFIN', "Curved whale rib archway bound with hemp rope",
          'hajfin_props', 'build_whale_rib_arch', 1.40, width=2.4, height=3.2),
    _spec('HAJFIN_SHARK_JAW_TOTEM', "Shark Jaw Totem", 'HAJFIN', "Driftwood totem post crowned with gaping shark jaw",
          'hajfin_props', 'build_shark_jaw_totem', 0.65, height=2.6),
    _spec('HAJFIN_BONE_COUNTER', "Bone Trading Counter", 'HAJFIN', "Driftwood & whale vertebrae trade counter with bone slab",
          'hajfin_props', 'build_scrimshaw_bone_counter', 1.20, width=2.2, depth=0.8),
    _spec('HAJFIN_HARPOON_RACK', "Whaling Harpoon Rack", 'HAJFIN', "A-frame rack holding barbed whaling harpoons with rope lanyards",
          'hajfin_props', 'build_harpoon_rack', 0.95, width=1.6, height=1.75),
    _spec('HAJFIN_DRIFTWOOD_THRONE', "Chieftain Driftwood Throne", 'HAJFIN', "Grand pirate throne with flaring fin backrest and ribs",
          'hajfin_props', 'build_chieftain_driftwood_throne', 1.10, scale=1.0),
    _spec('HAJFIN_GROG_BARRELS', "Pirate Grog Barrels", 'HAJFIN', "Cluster of 3 grog casks on pallet with iron tap",
          'hajfin_props', 'build_pirate_grog_barrels', 0.85, scale=1.0),
    _spec('HAJFIN_FISH_DRYING_RACK', "Fish & Net Hanging Rack", 'HAJFIN', "Two driftwood posts with crossbeam, net and hung fish",
          'hajfin_props', 'build_fish_hanging_rack', 1.10, width=1.8, height=1.65),
    _spec('HAJFIN_DORSAL_FIN_CREST', "Dorsal Fin Crest", 'HAJFIN', "Stylized shark dorsal fin roof ornament with scrimshaw bone trim",
          'hajfin_props', 'build_dorsal_fin_crest', 0.60, scale=1.0),
    _spec('HAJFIN_BARREL', "Hajfin Grog Barrel", 'HAJFIN', "Artist Barrel.fbx with weathered timber staves, iron hoops, and silver studs",
          'hajfin_props', 'build_single_hajfin_barrel', 0.65, scale=0.55),
    _spec('HAJFIN_BEAST_SKULL', "Sea Monster Beast Skull", 'HAJFIN', "Artist Skull.fbx menacing carved shark skull with jagged jaws",
          'hajfin_props', 'build_hajfin_beast_skull_prop', 0.60, scale=1.0),
    _spec('HAJFIN_SKULL_TOTEM', "Beast Skull Totem", 'HAJFIN', "Tribal timber totem post impaled with a massive sea-monster skull",
          'hajfin_props', 'build_skull_totem_post', 0.70, height=2.8),
    _spec('HAJFIN_CRATE', "Hajfin Cargo Crate", 'HAJFIN', "Artist Crate.fbx heavy weathered timber trade crate with iron banding",
          'hajfin_props', 'build_single_hajfin_crate', 0.85, scale=0.75),
    # --- Modular cave-dungeon kit ---
    _spec('DUNGEON_STAIR', "Dungeon Stair Flight", 'DUNGEON',
          "Broad six-step stone-and-timber stair flight with thick treads and no railings",
          'dungeon_kit', 'build_dungeon_stair', 1.8,
          width=2.2, depth=3.0, rise=1.5, steps=6),
    _spec('DUNGEON_TIMBER_STAIR', "Hajfin Timber Stair", 'DUNGEON',
          "Open plank stair with braced stringers, rope-lashed posts and a timber handrail",
          'dungeon_kit', 'build_dungeon_timber_stair', 1.25,
          width=1.8, depth=2.4, rise=1.55, steps=7),
    _spec('DUNGEON_PILLAR', "Dungeon Pillar", 'DUNGEON',
          "Textured stone support column with a restrained base and capital",
          'dungeon_kit', 'build_dungeon_pillar', 0.8,
          height=3.2, radius=0.30),
    _spec('DUNGEON_ARCHWAY', "Dungeon Grand Archway", 'DUNGEON',
          "Broad, chunky smooth-curved stone arch for grand cave halls and passages",
          'dungeon_kit', 'build_dungeon_archway', 2.6,
          opening_width=4.0, height=4.8, thickness=0.68, depth=1.0, segments=40),
    _spec('DUNGEON_DOORWAY', "Dungeon Arched Doorway", 'DUNGEON',
          "Chunky smooth-curved stone portal without timber trim",
          'dungeon_kit', 'build_dungeon_doorway', 1.6,
          opening_width=2.4, height=3.2, thickness=0.50, depth=0.65, segments=36),
    _spec('DUNGEON_WALL_PANEL', "Dungeon Wall Panel", 'DUNGEON',
          "Textured stone wall slab with a simple exposed timber frame",
          'dungeon_kit', 'build_dungeon_wall_panel', 1.6,
          width=3.0, height=3.0, thickness=0.42),
    _spec('DUNGEON_HAJFIN_WALL', "Hajfin Driftwood Wall Panel", 'DUNGEON',
          "Clean timber frame over textured Hajfin driftwood boarding",
          'dungeon_kit', 'build_dungeon_hajfin_wall_panel', 1.8,
          width=4.0, height=3.2, thickness=0.30),
    _spec('DUNGEON_HAJFIN_ARCH_WALL', "Hajfin Arched Portal Wall", 'DUNGEON',
          "Driftwood wall segment with a smooth timber-lined arch passage",
          'dungeon_kit', 'build_dungeon_hajfin_arch_wall', 1.9,
          width=4.4, height=3.6, thickness=0.36,
          opening_width=2.0, arch_height=3.12),
    _spec('DUNGEON_HAJFIN_DOOR_WALL', "Hajfin Doorway Wall", 'DUNGEON',
          "Framed driftwood wall segment with a full-height rectangular doorway",
          'dungeon_kit', 'build_dungeon_hajfin_door_wall', 1.9,
          width=4.4, height=3.6, thickness=0.36,
          opening_width=1.65, opening_height=2.65),
    _spec('DUNGEON_HAJFIN_DOOR', "Hajfin Plank Door", 'DUNGEON',
          "Separate reinforced driftwood door with cross-bracing, iron straps and a ring pull",
          'dungeon_kit', 'build_dungeon_hajfin_door', 0.9,
          width=1.75, height=2.8, thickness=0.16, plank_count=5),
    _spec('DUNGEON_HAJFIN_WINDOW_WALL', "Hajfin Lookout Window Wall", 'DUNGEON',
          "Hajfin plank wall with a barred lookout opening and deep timber trim",
          'dungeon_kit', 'build_dungeon_hajfin_window_wall', 1.6,
          width=4.0, height=3.2, thickness=0.30,
          opening_width=1.25, opening_height=0.90, opening_z=2.0),
    _spec('DUNGEON_PLATFORM', "Dungeon Flagstone Platform", 'DUNGEON',
          "Single textured stone landing slab with a clean, uninterrupted top face",
          'dungeon_kit', 'build_dungeon_platform', 1.4,
          width=2.4, depth=2.4, thickness=0.42),
    _spec('DUNGEON_TIMBER_PLATFORM', "Hajfin Timber Platform", 'DUNGEON',
          "Raised plank deck with heavy timber supports and iron-fastened corners",
          'dungeon_kit', 'build_dungeon_timber_platform', 1.1,
          width=3.0, depth=2.4, height=0.72, plank_count=9),
    _spec('DUNGEON_WALKWAY', "Dungeon Rope Walkway", 'DUNGEON',
          "Suspended catenary rope bridge with sagging planks and rope handrails",
          'hajfin_props', 'build_rope_bridge_feature', 1.2,
          span=4.5, width=1.5, sag=0.22, post_height=1.15, with_pylons=True),
    _spec('DUNGEON_FISH_RACK', "Dungeon Fish-Drying Rack", 'DUNGEON',
          "Reuse the Hajfin driftwood, netting, rope and hung-fish rack",
          'hajfin_props', 'build_fish_hanging_rack', 1.1,
          width=1.8, height=1.65),
    _spec('DUNGEON_HARPOON_RACK', "Dungeon Spear Rack", 'DUNGEON',
          "Upright timber rack holding three clearly visible iron-tipped spears",
          'dungeon_kit', 'build_dungeon_weapon_rack', 0.95,
          width=1.6, height=2.0),
    _spec('DUNGEON_BRAZIER', "Hajfin Iron Brazier", 'DUNGEON',
          "Hollow tripod brazier with charred coal and no baked flame",
          'dungeon_kit', 'build_dungeon_brazier', 0.75),
    _spec('DUNGEON_CAGE', "Suspended Iron Cage", 'DUNGEON',
          "Round barred cage suspended from four interlocking chains",
          'dungeon_kit', 'build_dungeon_cage', 1.25, radius=0.62, height=2.1),
    _spec('DUNGEON_CELL_GATE', "Spiked Cell Gate", 'DUNGEON',
          "Modular timber-and-iron barred gate with hinges and lock",
          'dungeon_kit', 'build_dungeon_cell_gate', 0.85,
          width=1.55, height=2.45, depth=0.18),
    _spec('DUNGEON_PIT_GRATE', "Dungeon Pit Grate", 'DUNGEON',
          "Heavy iron floor grate for covering pits and drains",
          'dungeon_kit', 'build_dungeon_pit_grate', 1.1, size=1.8),
    _spec('DUNGEON_SPIKE_TRAP', "Dungeon Spike Trap", 'DUNGEON',
          "Removable timber trap panel with a dense field of iron spikes",
          'dungeon_kit', 'build_dungeon_spike_trap', 1.0, size=1.55),
    _spec('DUNGEON_CHAIN_COIL', "Loose Chain Coil", 'DUNGEON',
          "Heavy interlinked iron chain laid in a compact spiral coil",
          'dungeon_kit', 'build_dungeon_chain_coil', 0.9, links=36),
    _spec('DUNGEON_WALL_LANTERN', "Hajfin Wall Lantern", 'DUNGEON',
          "Forged iron bracket and caged lantern for cave walls",
          'dungeon_kit', 'build_dungeon_wall_lantern', 0.45),
    _spec('DUNGEON_CHAIN_LANTERN', "Hajfin Chain Lantern", 'DUNGEON',
          "Caged lantern suspended from a long ceiling chain",
          'dungeon_kit', 'build_dungeon_chain_lantern', 0.5),
    _spec('DUNGEON_CHANDELIER', "Cavern Chandelier", 'DUNGEON',
          "Large multi-candle iron chandelier with a long chain drop",
          'dungeon_kit', 'build_dungeon_chandelier', 0.95, radius=0.70),
    _spec('DUNGEON_HAJFIN_BANNER', "Hajfin Bone-Fin Banner", 'DUNGEON',
          "Torn-edged sea-blue shark standard on a spiked driftwood crossbar",
          'dungeon_kit', 'build_dungeon_hajfin_banner', 0.85),
    _spec('DUNGEON_CAMP_AWNING', "Hajfin Camp Awning", 'DUNGEON',
          "Open-sided sailcloth market canopy with stone-footed posts and guy ropes",
          'dungeon_kit', 'build_dungeon_camp_awning', 1.8,
          width=3.0, length=4.2, height=2.35),
    _spec('DUNGEON_GREAT_BOOKCASE', "Hajfin Archive Bookcase", 'DUNGEON',
          "Tall stocked bookcase with mixed ledgers, grimoires and a ladder",
          'interior_furniture', 'build_grand_bookcase', 1.4,
          width=2.4, height=3.2, depth=0.42),
    _spec('DUNGEON_BOOKSHELF', "Hajfin Bookshelf", 'DUNGEON',
          "Weathered bookcase with uneven rows of colorful books",
          'interior_furniture', 'build_bookshelf', 1.0,
          width=1.65, height=2.45),
    _spec('DUNGEON_BOOK_PILE', "Dungeon Book Pile", 'DUNGEON',
          "Loose stack of books and records for a keeper's desk",
          'interior_furniture', 'build_book_pile_large', 0.4),
    _spec('DUNGEON_TREASURE_CHEST', "Open Hajfin Treasure Chest", 'DUNGEON',
          "Open driftwood chest with forged iron bands and visible gold loot",
          'dungeon_kit', 'build_dungeon_treasure_chest', 0.75),
    _spec('DUNGEON_GROG_CASKS', "Hajfin Grog Casks", 'DUNGEON',
          "Three weathered Hajfin casks on a pallet, including a tapped barrel",
          'hajfin_props', 'build_pirate_grog_barrels', 0.9, scale=0.9),
    _spec('DUNGEON_HAJFIN_BARREL', "Hajfin Grog Barrel", 'DUNGEON',
          "Single artist-built driftwood barrel with iron hoops and silver studs",
          'hajfin_props', 'build_single_hajfin_barrel', 0.55, scale=0.55),
    _spec('DUNGEON_CARGO_CRATE', "Hajfin Cargo Crate", 'DUNGEON',
          "Heavy artist-built crate with weathered Hajfin timber and iron banding",
          'hajfin_props', 'build_single_hajfin_crate', 0.75, scale=0.75),
    _spec('DUNGEON_SACK', "Dungeon Supply Sack", 'DUNGEON',
          "Tied burlap stores sack for cave provisions",
          'furniture', 'build_sack', 0.4, scale=1.0),
    _spec('DUNGEON_CLAY_URN', "Dungeon Clay Storage Jar", 'DUNGEON',
          "Large hand-built clay jar for water, oil or salted fish",
          'furniture', 'build_clay_pot', 0.4,
          radius=0.28, height=0.62, pot_type='JAR'),
    _spec('DUNGEON_COIN_STACK', "Dungeon Coin Hoard", 'DUNGEON',
          "Stack of loose trade coins for treasure and tabletop dressing",
          'artisan_props', 'build_coin_stack', 0.35, metal='gold', count=12),
    _spec('DUNGEON_ROPE_COIL', "Hajfin Rope Coil", 'DUNGEON',
          "Coiled working rope in the Hajfin maritime style",
          'artisan_props', 'build_rope_coil', 0.4),
    _spec('DUNGEON_SHIP_ANCHOR', "Hajfin Ship Anchor", 'DUNGEON',
          "Salvaged iron anchor and hawser as a wall or floor trophy",
          'hajfin_props', 'build_ship_anchor_feature', 0.75,
          pitch=-0.20, scale=0.8),
    _spec('DUNGEON_WHALE_RIB_ARCH', "Whale-Rib Dungeon Arch", 'DUNGEON',
          "Smooth, unbound whale rib forms a distinctive Hajfin passage arch",
          'hajfin_props', 'build_whale_rib_arch', 1.9, width=3.0, height=3.8),
    _spec('DUNGEON_WHALE_SKULL_GATE', "Whale Skull Cave Gate", 'DUNGEON',
          "Oversized sea-beast skull crowns a smooth whale-rib entrance arch",
          'dungeon_kit', 'build_dungeon_whale_skull_gate', 2.4, scale=1.0),
    _spec('DUNGEON_WHALE_SPINE_BEAM', "Whale Spine Beam", 'DUNGEON',
          "Chunky, uneven vertebrae form a modular bone lintel or structural beam",
          'dungeon_kit', 'build_dungeon_whale_spine_beam', 1.5,
          length=3.0, scale=1.0),
    _spec('DUNGEON_WHALE_FIN_BUTTRESS', "Whale Fin Bone Buttress", 'DUNGEON',
          "Open fan-shaped whale-fin skeleton for walls, corners and cave supports",
          'dungeon_kit', 'build_dungeon_whale_fin_buttress', 1.3,
          width=2.4, height=3.0, scale=1.0),
    _spec('DUNGEON_SHARK_JAW_TOTEM', "Hajfin Shark-Maw Totem", 'DUNGEON',
          "Driftwood post crowned with an open, inward-toothed shark maw",
          'hajfin_props', 'build_shark_jaw_totem', 0.7, height=2.6),
    _spec('DUNGEON_REEF_CLUSTER', "Hajfin Reef Coral Cluster", 'DUNGEON',
          "Rough reef stones with branching coral, barnacles, shells and a pearl",
          'dungeon_kit', 'build_dungeon_reef_cluster', 0.9, scale=1.0),
    _spec('DUNGEON_BENCH', "Dungeon Bench", 'DUNGEON',
          "Rugged timber bench for cells, guard posts and mess halls",
          'furniture', 'build_bench', 1.0, length=1.8, with_back=False),
    _spec('DUNGEON_CANDLE_CLUSTER', "Dungeon Candle Cluster", 'DUNGEON',
          "Three reused iron candlesticks for shelves and work tables",
          'dungeon_kit', 'build_dungeon_candle_cluster', 0.65),
    _spec('DUNGEON_APOTHECARY_TABLE', "Hajfin Apothecary Table", 'DUNGEON',
          "Alchemy workbench crowded with glassware and mixing tools",
          'interior_furniture', 'build_alchemy_station', 1.3,
          length=2.1, width=0.9),
    _spec('DUNGEON_MAGIC_CAULDRON', "Dungeon Ritual Cauldron", 'DUNGEON',
          "Iron cauldron with glowing liquid and ember details",
          'interior_furniture', 'build_magic_cauldron', 0.75,
          radius=0.48, height=0.72),
    _spec('DUNGEON_BOTTLE_CLUSTER', "Dungeon Bottle Cluster", 'DUNGEON',
          "Mixed glass bottles for an apothecary shelf or treasure stash",
          'interior_furniture', 'build_bottle_cluster', 0.35),
    _spec('ROPE_BRIDGE', "Rope Bridge", 'HAJFIN',
          "Free-standing suspended rope bridge with plank walkway, handrails and pylons",
          'hajfin_props', 'build_rope_bridge_feature', 1.20,
          span=8.0, width=1.35, sag=0.45, post_height=1.35, with_pylons=True),
    _spec('SHIP_ANCHOR', "Ship Anchor", 'HAJFIN',
          "Salvaged iron ship anchor with a hawser spiralled up the shank and a rope coil at its foot",
          'hajfin_props', 'build_ship_anchor_feature', 0.90,
          pitch=-0.20, scale=1.0),
    _spec('CROWS_NEST', "Crow's Nest Mast", 'HAJFIN',
          "Salvaged mainmast with crow's nest basket, yardarm, furled white sail, ratlines and lantern",
          'hajfin_props', 'build_crows_nest_feature', 1.30,
          height=9.5, mast_radius=0.26, with_lantern=True,
          with_ratlines=True, with_yardarm=True),
):
    PROP_REGISTRY[_s.key] = _s


def _resolve(spec: PropSpec) -> Callable:
    import importlib
    mod_name, func_name = spec.builder
    mod = importlib.import_module(f".{mod_name}", package=__package__)
    return getattr(mod, func_name)


def list_props(category: str = 'ALL') -> List[PropSpec]:
    """All specs, optionally filtered by category key."""
    vals = sorted(PROP_REGISTRY.values(), key=lambda s: s.label)
    if category in (None, 'ALL', ''):
        return vals
    return [s for s in vals if s.category == category]


def get_spec(key: str) -> PropSpec:
    return PROP_REGISTRY[key]


def prop_enum_items(category: str = 'ALL'):
    """Blender EnumProperty items callback payload (static list)."""
    return [(s.key, s.label, s.description) for s in list_props(category)]


CEILING_MOUNTED = {'CHAIN_LANTERN', 'CHANDELIER', 'FISH_STRINGER'}


def build_prop(bm, key: str, x: float = 0.0, y: float = 0.0,
               z: float = 0.0, ang: float = 0.0, **params):
    """Build any registered prop into ``bm`` (polymorphic entry point).

    ``z`` is the ground level for floor props, the mount height for wall
    pieces (sign/lantern/awning) or the ceiling anchor for ``CEILING_MOUNTED``
    keys. ``ang`` is the yaw in every case: it is translated to each
    builder's own angle parameter name. Caller params override spec defaults.
    """
    prop_layer = bm.faces.layers.int.get('bbc_is_prop')
    if prop_layer is None:
        prop_layer = bm.faces.layers.int.new('bbc_is_prop')
    imported_layer = bm.faces.layers.int.get('bbc_imported_asset')
    if imported_layer is None:
        imported_layer = bm.faces.layers.int.new('bbc_imported_asset')

    n0 = len(bm.faces)
    spec = get_spec(key)
    fn = _resolve(spec)
    kwargs = dict(spec.defaults)
    kwargs.update(params or {})
    if key == 'CLEAVER':
        from .artisan_meshdata import PROP_MESHES
        if 'cleaver' not in PROP_MESHES:
            return []
    if key == 'CHAIN_LANTERN':
        kwargs.pop('ang', None)
        res = fn(bm, x, y, z_ceiling=z, **kwargs)
    elif key == 'FISH_STRINGER':
        kwargs.pop('ang', None)
        res = fn(bm, x, y, z_ceiling=z, **kwargs)
    elif key == 'CHANDELIER':
        kwargs.pop('z_top', None)
        res = fn(bm, x, y, z_top=z, ang=ang, **kwargs)
    elif key == 'HANGING_LANTERN':
        kwargs.pop('z_top', None)
        res = fn(bm, x, y, z_top=z + 2.1, arm_ang=ang, **kwargs)
    elif key == 'HANGING_SIGN':
        kwargs.pop('z_top', None)
        res = fn(bm, x, y, z_top=z + 2.6, run_ang=ang, **kwargs)
    elif key == 'AWNING':
        kwargs.pop('z_top', None)
        res = fn(bm, x, y, z_top=z + 2.4, ang=ang, **kwargs)
    elif key == 'FLOWER_BOX':
        kwargs.pop('z_base', None)
        res = fn(bm, x, y, z_base=z + 0.8, ang=ang, **kwargs)
    else:
        res = fn(bm, x, y, z_ground=z, ang=ang, **kwargs)

    # Protect all newly built prop faces from downstream re-unwrapping passes
    for f in list(bm.faces)[n0:]:
        if f.is_valid:
            f.tag = True
            f[prop_layer] = 1
            f[imported_layer] = 1

    return res

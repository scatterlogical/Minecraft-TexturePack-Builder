"""Additional trial donors for Productive Trees, hive faces, wooden rails and food."""

import json
import re
import zlib
from collections import defaultdict

from .Flora import _wood_source, _wood_target


def _path(namespace, path):
    return f"assets/{namespace}/textures/{path}.png"


def _member(specification):
    namespace, name = specification.split(":", 1)
    return _path(namespace, name)


def _by_family(groups):
    return {species: family for family, names in groups.items() for species in names.split()}


# Use one family for each species across its related blocks. Alternate families provide missing roles
# (e.g. Extra Trees supplies bark and cut wood, but has no matching stripped logs or signs).
_TIMBER = _by_family({
    "birch": "ash aspen balsa beech beliy_naliv_apple hornbeam whitebeam white_ipe white_poplar",
    "pale_oak": "dogwood white_willow great_sallow silver_lime",
    "fir": "balsam_fir douglas_fir silver_fir western_hemlock",
    "pine": "bull_pine loblolly_pine european_larch lawson_cypress juniper monkey_puzzle",
    "redwood": "cedar sequoia red_maple hawthorn rowan red_crepe_myrtle",
    "spruce": "yew iroko wenge teak zebrano almond coffee coffea sweet_chestnut",
    "dark_oak": "black_locust black_cherry cacao carob dark_oak blackthorn logwood walnut hazel",
    "maple": "sugar_maple sweetgum ginkgo brown_amber copper_beech brazil_nut pecan butternut",
    "oak": "alder apple cork_oak cultivated_pear elm boxwood bay bay_leaf ipe sand_pear pistachio",
    "azalea": "flowering_crabapple prairie_crabapple sweet_crabapple red_delicious_apple golden_delicious_apple",
    "willow": "rippling_willow granny_smith_apple greenheart avocado olive elderberry swamp_gum",
    "acacia": "allspice nutmeg clove persimmon osage_orange yellow_meranti sandalwood apricot old_fustic",
    "cherry": "sour_cherry wild_cherry pink_ipe pink_ivory tuscarora_crepe_myrtle peach sparkle_cherry",
    "blossom": "cherry_plum nectarine plum moonlight_magic_crepe_myrtle rose_gum",
    "mangrove": "rosewood brazilwood red_banana padauk cocobolo pomegranate socotra_dragon rubber_tree",
    "jungle": "mango star_fruit baobab grandidiers_baobab cempedak jackfruit breadfruit cashew pandanus kapok",
    "palm": "asai_palm coconut date_palm plantain banana papaya salak",
    "mahogany": "mahogany aquilaria sycamore_fig candlenut sugar_apple soursop holly copoazu cinnamon star_anise",
    "jacaranda": "purple_crepe_myrtle purple_ipe purpleheart purple_blackthorn",
    "magic": "blue_yonder blue_mahoe rainbow_gum slimy_delight foggy_blast water_wonder",
    "umbran": "black_ember night_fuchsia ceylon_ebony myrtle_ebony cave_dweller purple_spiral",
    "hellbark": "firecracker flickering_sun soul_tree",
    "ancient": "time_traveller thunder_bolt",
    "maple_citrus": ("buddhas_hand citron key_lime lemon finger_lime lime satsuma tangerine orange mandarin "
                     "kumquat grapefruit pomelo"),
})
_FOLIAGE = _by_family({
    "biomesoplenty:red_maple": "copper_beech red_crepe_myrtle red_maple",
    "biomesoplenty:orange_maple": "sugar_maple sweetgum",
    "biomesoplenty:yellow_maple": "ginkgo yellow_meranti",
    "biomesoplenty:flowering_oak": "dogwood white_ipe whitebeam elderberry",
    "biomesoplenty:jacaranda": "purple_crepe_myrtle purple_ipe purple_blackthorn",
    "biomesoplenty:magic": "blue_yonder blue_mahoe slimy_delight",
    "biomesoplenty:rainbow_birch": "rainbow_gum",
    "biomesoplenty:snowblossom": "moonlight_magic_crepe_myrtle",
    "minecraft:cherry": "pink_ipe pink_ivory tuscarora_crepe_myrtle cherry_plum sour_cherry",
    "minecraft:flowering_azalea": "flowering_crabapple prairie_crabapple sweet_crabapple red_delicious_apple",
    "minecraft:azalea": "golden_delicious_apple granny_smith_apple beliy_naliv_apple black_cherry",
    "minecraft:oak": ("ginkgo_summer blackcurrant redcurrant blackberry hawthorn alder ash beech rowan cherry "
                      "european_larch chestnut white_poplar apricot"),
    "minecraft:jungle": ("papaya soursop cempedak jackfruit cashew carob avocado grandidiers_baobab "
                         "breadfruit allspice nutmeg clove persimmon"),
    "minecraft:birch": "silver_lime",
})
_ALTERNATE = {
    "maple": "oak", "willow": "oak", "maple_citrus": "birch", "spruce": "pine", "dark_oak": "umbran",
    "oak": "maple", "acacia": "mahogany", "birch": "fir", "fir": "spruce", "redwood": "mangrove",
    "palm": "jungle", "pine": "spruce", "mahogany": "jungle", "mangrove": "mahogany", "cherry": "blossom",
    "jungle": "palm", "pale_oak": "birch", "azalea": "oak", "blossom": "cherry", "magic": "warped",
    "hellbark": "crimson", "jacaranda": "cherry", "umbran": "dark_oak", "ancient": "dark_oak",
}
_BINNIE = _by_family({
    "apple": ("beliy_naliv_apple golden_delicious_apple granny_smith_apple red_delicious_apple "
              "flowering_crabapple prairie_crabapple sweet_crabapple"),
    "pear": "cultivated_pear sand_pear", "box": "boxwood", "locust": "black_locust",
    "cherry": "cherry_plum black_cherry wild_cherry sour_cherry sparkle_cherry",
    "gingko": "ginkgo", "elder": "elderberry", "maclura": "osage_orange",
    "fig": "sycamore_fig", "eucalyptus": "rose_gum", "eucalyptus2": "swamp_gum",
    "eucalyptus3": "rainbow_gum", "cypress": "lawson_cypress", "hemlock": "western_hemlock",
    "fir": "silver_fir balsam_fir", "syzgium": "clove", "banana": "plantain red_banana",
})
_FACES = (
    ("log", "log_top"), ("planks",), ("stripped_log", "stripped_log_top"),
    ("door_bottom", "door_top"), ("trapdoor",), ("leaves",), ("item/door",),
)
_WOODS = ("biomesoplenty", "minecraft", "quark", "biomeswevegone", "regions_unexplored", "forestry", "tfc")


def _choices(species, family, role, extra_planks):
    if role in {"log", "planks"}:
        extra = _BINNIE.get(species, species.replace("_", ""))
        if family == "maple_citrus" and role == "planks":
            extra = "citrus"
        if role == "log":
            yield [_path("extratrees", f"blocks/logs/{extra}{face}") for face in ("Bark", "Trunk")]
        elif extra in extra_planks:
            yield [extra_planks[extra]]
    if role == "leaves" and species in _FOLIAGE:
        ns, leaf = _FOLIAGE[species].split(":")
        yield [_path(ns, f"block/{leaf}_leaves")]
    if role == "leaves":
        cultivar = _by_family({
            "cherry": "cherry cherry_plum pink_ipe pink_ivory sour_cherry tuscarora_crepe_myrtle",
            "plum": "blackcurrant redcurrant", "green_apple": "ginkgo_summer zebrano ipe",
            "peach": "nectarine rose_gum",
        }).get(species)
        if cultivar:
            yield [_path("tfc", "blocks/fruit_trees/leaves/" + cultivar)]
    group = next(pair for pair in _FACES if pair[0] == role)
    if family == "maple_citrus":
        family = "maple"
    for timber in (species, family, _ALTERNATE.get(family)):
        if not timber:
            continue
        for namespace in _WOODS:
            yield [_wood_source(namespace, timber, face) for face in group]


def _wood_rows(targets, sources):
    species_names = set()
    for name in targets:
        if not name.startswith("assets/productivetrees/textures/"):
            continue
        leaf = name.rsplit("/", 1)[-1][:-4]
        species_names.add(re.sub("(_hanging_sign|_sign|_bottom|_top)$", "", leaf))
    extra = {n.rsplit("/", 1)[1][:-4].lower(): n for n in sources
             if n.startswith("assets/extratrees/textures/blocks/planks/")}
    for species in sorted(species_names):
        family = _TIMBER.get(species, species)
        for group in _FACES:
            members = [_wood_target(species, role) for role in group]
            if not all(member in targets for member in members):
                continue
            for choices in _choices(species, family, group[0], extra):
                if all(choice and choice in sources for choice in choices):
                    for target, source in zip(members, choices):
                        yield target, source, f"wood or botanical relative for {species} {group[0]}"
                    break


# Croptopia's full-face overlays use a bud, blossom, green fruit, harvest-ready fruit.
# Only apply to the eight-stage Productive Trees leaf cubes, never its hanging fruit meshes.
_FRUIT = _by_family({
    "nutmeg": "allspice clove ginkgo star_anise", "date": "asai_palm carob olive salak",
    "almond": "beech candlenut copper_beech hazel pistachio",
    "apple": "beliy_naliv_apple flowering_crabapple golden_delicious_apple granny_smith_apple",
    "cherry": "black_cherry elderberry hawthorn rowan sour_cherry sparkle_cherry",
    "plum": "blackthorn cherry_plum coffea firecracker juniper purple_blackthorn",
    "walnut": "brazil_nut butternut sweet_chestnut", "lemon": "buddhas_hand citron finger_lime",
    "lime": "key_lime", "orange": "mandarin satsuma tangerine", "persimmon": "osage_orange pomegranate",
    "grapefruit": "pomelo", "pear": "sand_pear", "avocado": "soursop sugar_apple",
    "apricot": "prairie_crabapple sweet_crabapple", "mango": "papaya",
})
_PINK = {"cherry", "cashew", "nectarine", "peach", "starfruit", "fig"}
_YELLOW = {"avocado", "mango", "date", "pecan", "persimmon", "walnut"}


def _fruit_rows(targets, sources):
    for species, fruit in _FRUIT.items():
        color = "pink" if fruit in _PINK else "yellow" if fruit in _YELLOW else "white"
        names = (color + "_tree_bud", color + "_tree_flower", fruit + "_unripe", fruit + "_ripe")
        donors = [_path("croptopia", "block/" + name) for name in names]
        group = [_path("productivetrees", f"block/fruit/{species}/stage_{age}") for age in range(8)]
        if all(path in targets for path in group) and all(path in sources for path in donors):
            for target, index in zip(group, (0, 0, 1, 1, 2, 2, 2, 3)):
                yield target, donors[index], f"{fruit} fruit overlay for {species}, retaining harvest age"


# For the expansion-box edges keep the wood and face role, but give each cube an independent frame.
# The separate honey overlay is left intact on tinted variants. Vanilla has a dedicated full front for oak.
_HIVE_WOODS = _by_family({
    "acacia": "acacia rosewood", "bamboo": "bamboo yucca", "birch": "birch aspen kousa white_cedar",
    "spruce": "spruce fir river", "crimson": "crimson hellbark", "cherry": "cherry wisteria jacaranda",
    "dark_oak": "dark_oak grimwood umbran", "oak": "oak dead driftwood willow", "jungle": "jungle palm",
    "mangrove": "mangrove mahogany redwood", "warped": "warped magic", "maple": "maple",
    "prismarine": "snake_block",
})


def _hive_rows(targets, sources):
    for target in sorted(targets):
        if not target.startswith("assets/productivebees/textures/block/advanced_beehive/"):
            continue
        name = target.rsplit("/", 1)[-1][:-4]
        if name.startswith("oak_beehive_"):
            face = name[12:].split("_")[0]
            if name.endswith("_honey"):
                face = "front_honey"
            donor = _path("minecraft", "block/beehive_" + face)
        else:
            species = target.split("/")[-2]
            face = name.split("_")[0]
            if species not in _HIVE_WOODS or face not in {"end", "side", "front"}:
                continue
            material = _HIVE_WOODS[species]
            if material == "maple":
                donor = _path("autumnity", "block/maple_beehive_" + face)
            elif material == "prismarine" and face != "front":
                # The snake block hive and expansion box are crafted from prismarine shards.
                donor = _path("minecraft", "block/dark_prismarine" if face == "end" else "block/prismarine_bricks")
            elif face == "front" or material == "oak":
                donor = _path("minecraft", "block/beehive_" + face)
            else:
                part = "bottom" if face == "end" else "side"
                donor = _path("sophisticatedstorage", f"block/{material}_barrel_{part}")
                if donor not in sources:
                    donor = _path("minecraft", "block/beehive_" + face)
        if donor in sources:
            yield target, donor, "advanced hive end, entrance or wood side with independent edges"


# Steam 'n' Rails compatibility sprites use namespaces of the optional wood mods.
# Match portal vs plain track, mip vs main rail, crossing vs straight and all three gauges independently.
_TRACKS = _by_family({
    "acacia": "baobab maple zelkova", "birch": "aspen ash frostbright ghaf white_cedar white_mangrove",
    "spruce": "cypress douglas_fir pine sugi", "dark_oak": "blackwood dusk ebony hickory lunar nightshade witch_hazel",
    "cherry": "wisteria edified rose", "jungle": "chestnut joshua kapok", "oak": "sycamore cika olive",
    "bamboo": "green_enchanted palo_verde", "mangrove": "sequoia rosewood holly", "crimson": "embur lament",
    "warped": "blue_enchanted bluebright skyris sythian rainbow_eucalyptus", "ender": "bulbis ether imparius starlit",
})
_TRACK_NAMESPACES = {"tfc", "natures_spirit", "blue_skies", "hexcasting", "byg", "create_dd"}


def _track_rows(targets, sources):
    for target in sorted(targets):
        if "/textures/block/track/" not in target or target.split("/")[1] not in _TRACK_NAMESPACES:
            continue
        species, name = target.split("/")[-2:]
        if species not in _TRACKS or not name.endswith("_" + species + ".png"):
            continue
        kind = name[:-(len(species) + 5)]
        if kind not in {"portal_track", "portal_track_mip", "standard_track", "standard_track_crossing",
                        "standard_track_mip"}:
            continue
        wood = _TRACKS[species]
        donor = _path("railways", f"block/track/{wood}/{kind}_{wood}")
        if donor in sources:
            yield target, donor, f"wooden rail {species} to {wood}, same track role"


def _model_path(namespace, name):
    return f"assets/{namespace}/models/item/{name}.json"


def _special_tracks(originals, active):
    # In Steam 'n' Rails 1.20 BDcraft, the two gauge-specific item parents use slot #1.
    # The phantom master uses the same UV layout as the oak master, including unfinished tracks.
    gauges = {"oak_wide": [2907, "6aec195b"], "oak_narrow": [2909, "9eb6a224"],
              "incomplete_oak_wide": [1990, "9fef9a6a"], "incomplete_oak_narrow": [1990, "11f2466e"]}
    master = "railways:block/track/_bdc/phantom_trackmaster"
    if _member(master) in active:
        for name, signature in gauges.items():
            model = "track_" + name
            path = _model_path("railways", model.replace("oak", "phantom"))
            if path not in originals or path in active or active.get(_model_path("railways", model)) != signature:
                continue
            yield path, json.dumps({"parent": "railways:item/" + model,
                                    "textures": {"1": master, "particle": master}}).encode("ascii")
    # Use only the lower plate and beam for the unfinished monorail, leaving the cap off.
    path = _model_path("railways", "track_incomplete_monorail")
    parent = _model_path("railways", "track_monorail")
    if path not in originals or path in active or active.get(parent) != [2069, "05dba672"]:
        return
    if _path("railways", "block/monorail/monorail") not in active:
        return
    plate = {side: {"texture": "#0", "uv": [0, 0, 4, 0.5]} for side in ("north", "south", "east", "west")}
    beam = {side: {"texture": "#0", "uv": [0, 8, 6 if side in ("north", "south") else 4, 10]}
            for side in ("north", "south", "east", "west")}
    plate["up"] = plate["down"] = beam["up"] = {"texture": "#0", "uv": [0, 4, 6, 8]}
    parts = [{"from": [3, 0, 4], "to": [13, 1, 12], "faces": plate},
             {"from": [3, 1, 5], "to": [13, 5, 11], "faces": beam}]
    yield path, json.dumps({"parent": "railways:item/track_monorail", "elements": parts}).encode("ascii")


def _sign_woods(species):
    family = _TIMBER.get(species, species)
    if family == "maple_citrus":
        family = "maple"
    for wood in dict.fromkeys((species, family, _ALTERNATE.get(family))):
        if wood:
            yield wood


def signs(originals, active):
    """Pair intact vanilla-layout sign sheets. Entity textures are outside the block and item atlas."""
    prefix = "assets/productivetrees/textures/"
    folders = ("entity/signs", "entity/signs/hanging", "gui/hanging_signs")
    for target in sorted(name for name in originals if name.startswith(prefix) and name.endswith(".png")):
        folder, _, filename = target[len(prefix):].rpartition("/")
        if folder not in folders or target in active or target + ".mcmeta" in originals:
            continue
        for wood in _sign_woods(filename[:-4]):
            for namespace in ("biomesoplenty", "quark", "minecraft"):
                source = _path(namespace, folder + "/" + wood)
                if source in active and source + ".mcmeta" not in active and active[source] != originals[target]:
                    yield target, source
                    break
            else:
                continue
            break


def redirect(originals, active, records):
    """Inherit verified BDcraft item models and adapt compatible block geometry."""
    edits = {}

    def inherit(target, parent_namespace, parent):
        source = _model_path(parent_namespace, parent)
        if target in originals and target not in active and source in active and source != target:
            edits[target] = json.dumps({"parent": f"{parent_namespace}:item/{parent}"}).encode("ascii")
            return True
        return False

    assigned = {row["target"] for row in records}
    for path in sorted(originals):
        if path in active or not path.endswith(".json"):
            continue
        if path.startswith("assets/productivetrees/models/item/"):
            name = path.rsplit("/", 1)[-1][:-5]
            role = next((tag for tag in ("hanging_sign", "sign", "door") if name.endswith("_" + tag)), None)
            if not role:
                continue
            species = name[:-(len(role) + 1)]
            icon = _wood_target(species, "item/" + role)
            if icon not in originals or icon in active or role == "door" and icon in assigned:
                continue
            for wood in _sign_woods(species):
                done = False
                for namespace in ("biomesoplenty", "quark", "minecraft"):
                    if role != "door":
                        face = _path(namespace, f"item/{wood}_sign")
                        if face not in active or _model_path("minecraft", "_bdc/" + role) not in active:
                            continue
                    elif _path(namespace, f"block/{wood}_door_top") not in active:
                        continue
                    if inherit(path, namespace, f"{wood}_{role}"):
                        done = True
                        break
                if done:
                    break
        elif path.startswith("assets/railways/models/item/track_"):
            stem = path.rsplit("/", 1)[-1][:-5]
            parts = re.fullmatch(r"track_(incomplete_)?(.+?)(_wide|_narrow)?", stem)
            if not parts:
                continue
            phase, species, gauge = parts.groups()
            for namespace in sorted(_TRACK_NAMESPACES):
                if not species.startswith(namespace + "_"):
                    continue
                material = species[len(namespace) + 1:]
                wood = _TRACKS.get(material, material)
                if _path("biomesoplenty", f"block/track/_bdc/{material}_trackmaster") in active:
                    wood = "biomesoplenty_" + material
                donor = f"track_{phase or ''}{wood}{gauge or ''}"
                sheet = _path("railways", f"block/track/_bdc/{wood}_trackmaster")
                if wood.startswith("biomesoplenty_"):
                    sheet = _path("biomesoplenty", f"block/track/_bdc/{material}_trackmaster")
                if sheet in active:
                    inherit(path, "railways", donor)
                break
    edits.update(_special_tracks(originals, active))
    edits.update(_crate_variants(originals, active, assigned))
    edits.update(_pot_templates(originals, active))
    return edits


# Prefer a same-name food before trying a related cultivar or similar dish.
_FOODS = ("croptopia", "farmersdelight", "thermal", "createaddition", "autumnity", "aquaculture",
          "pamhc2trees", "pamhc2crops", "pamhc2foodcore", "pamhc2foodextended", "extratrees",
          "forestry", "tfc", "harvestcraft", "minecraft")


def _food_index(sources):
    index = defaultdict(list)
    for source in sorted(sources):
        ns = source.split("/")[1]
        if ns not in _FOODS or "/textures/item" not in source:
            continue
        parts = source.split("/")
        if len(parts) > 5 and parts[4] not in {"fruits", "food"}:
            continue
        stem = parts[-1][:-4].lower().removesuffix("item")
        stem = re.sub(r"[ _-]|00[12]$", "", stem)
        index[stem].append(source)
    return {stem: min(paths, key=lambda p: (_FOODS.index(p.split("/")[1]), "/items/" in p, p))
            for stem, paths in index.items()}


_FRUITS = {
    "akebia": "plum", "asai_berry": "blackberry", "baobab_fruit": "breadfruit", "beliy_naliv_apple": "green_apple",
    "buddhas_hand": "buddha_hand", "carob": "tamarind date", "cashew_fruit": "cashew",
    "cempedak": "jackfruit", "cherry_plum": "damson_plum plum", "citron": "lemon", "copoazu": "coconut",
    "ginkgo_nut": "gingko_nut", "golden_delicious_apple": "golden_apple", "hala_fruit": "pineapple",
    "haw": "cranberry", "mandarin": "manderin orange", "osage_orange": "osangeorange grapefruit",
    "planet_peach": "peach", "sloe": "blackthorn plum", "snake_fruit": "lychee", "socotra_dragon_sap": "sap",
    "star_anise": "nutmeg", "sweetsop": "soursop pear", "rowan": "currant cranberry", "juniper_berry": "blueberry",
    "flowering_crabapple": "crabapple", "prairie_crabapple": "crabapple", "sweet_crabapple": "crabapple",
    "roasted_coffee_bean": "coffee_beans", "roasted_ginkgo_nut": "gingko_nut",
    "bay_leaf": "bay_laurel", "cured_rubber": "rubber", "date_palm_juice": "date_juice",
}
_HERBS = {
    "bay_leaf": "tea", "chive": "greenonion", "cilantro": "spinach", "dill": "asparagus",
    "lemongrass": "leek", "mint": "basil", "mustard": "mustard", "oregano": "tea",
    "parsley": "celery", "peppercorn": "pepper", "rosemary": "hops", "sage": "kale", "thyme": "basil",
    "basil": "basil",
}
_CROPS = {
    "corn": "corn", "eggplant": "eggplant", "tomato": "tomato", "pinto": "blackbean", "pea": "greenbean",
    "green_pepper": "bellpepper", "rice": "rice", "sesame": "barley", "wasabi": "radish", "soy": "soybean",
    "cucumber": "cucumber",
}
_DISHES = {
    "barley_loaf": "bread", "rye_loaf": "bread", "pumpernickel_loaf": "bread", "bread_slice": "toast",
    "barley_slice": "toast", "rye_slice": "toast", "pumpernickel_slice": "toast", "garlic_bread_slice": "garlic_bread",
    "bagel": "doughnut", "bagel_cream_cheese": "cheese_danish", "bagel_with_salmon": "salmon_sandwich tuna_sandwich",
    "beef_cheddar": "cheesesteak cheeseburger", "biscuits_blackberry_jam": "toast_with_jam",
    "biscuits_gravy": "biscuits_and_gravy",
    "black_forest_cake": "chocolate_sprinkle_cake chocolate_cake", "black_forest_cupcake": "chocolate_cupcake",
    "blueberry_cheesecake": "sweet_berry_cheesecake", "raspberry_cheesecake": "sweet_berry_cheesecake",
    "broccoli_cheddar_soup": "creamed_broccoli_soup", "camel_milk_bucket": "milk_bucket", "chef_salad": "mixed_salad",
    "chicken_berry_salad": "chicken_salad fruit_salad", "chicken_cutlet": "chicken_cuts", "chips": "potato_chips",
    "chicken_dumplings": "chicken_and_dumplings", "chicken_rice_soup": "chicken_soup",
    "chicken_noodle": "chicken_noodle_soup", "cook_pan": "frying_pan", "cook_pot": "cooking_pot",
    "cooked_chicken_cutlet": "cooked_chicken_cuts", "cooked_salmon_steak": "cooked_salmon_slice",
    "cooked_sausage": "sausage", "cooked_sausages": "sausage", "corn_chowder": "corn_soup leek_soup",
    "cornbread_stuffing": "corn_bread", "cream_bucket": "milk_bucket", "cream_cheese": "cheese",
    "cup_milk": "milk_bottle", "cup_water": "water_bottle", "dinner_plate": "plate", "eggplant_sliced": "eggplant",
    "eggs": "egg", "eggs_fried": "fried_egg", "empty_pot": "cooking_pot", "garden_salad": "leafy_salad",
    "garlic_clove": "garlic", "goat_milk_bucket": "milk_bucket", "graham_crackers": "cracker",
    "green_pepper": "bellpepper", "green_pepper_seeds": "bellpepper_seed",
    "sour_cream": "cream", "whipped_cream": "whipping_cream",
    "ground_ginger": "ginger", "ground_peppercorn": "ground_pepper black_pepper pepper",
    "ground_turmeric": "turmeric", "guacamole_chips": "guacamole", "ham_swiss": "ham_and_cheese_sandwich",
    "guide_book": "croptopia_guidebook", "minced_garlic": "garlic", "minced_onion": "onion",
    "monte_cristo": "ham_sandwich", "oats_item": "oat oats", "oil": "cooking_oil olive_oil", "pan": "frying_pan",
    "pea_soup": "split_pea_soup", "pineapple_cake": "pineapple_upside_down_cake", "pinto_beans": "beans bean",
    "plum_pudding": "figgy_pudding", "ranch": "salad_dressing", "reuben": "ham_sandwich",
    "rice_item": "rice", "salami": "sausage", "salami_rye": "bacon_sandwich", "salami_slice": "pepperoni",
    "salmon_steak": "salmon_slice", "sheep_milk_bucket": "milk_bucket", "sliced_apples": "apple_slice apple",
    "sliced_potato": "potato_chips", "snickerdoodle_cookie": "honey_cookie", "spiced_pears": "pear",
    "squash_soup": "pumpkin_soup", "strawberry_cake": "fruit_cake", "strawberry_cupcake": "red_velvet_cupcake",
    "sweet_roll": "cinnamon_roll", "vegetable_medley": "veggie_salad", "wellington": "beef_wellington",
    "yellow_cake": "sponge_cake cake", "yellow_cupcake": "sprinkles_cupcake",
    "cheesecake_slice": "sweet_berry_cheesecake_slice", "parsley": "celery", "pepperoni_slice": "pepperoni",
    "plum_pudding_slice": "figgy_pudding", "pea": "split_pea_soup", "biscuits_raspberry_jam": "toast_with_jam",
    "chicken": "roast_chicken", "eggplant": "ratatouille", "lamb": "roasted_mutton_chops cooked_mutton",
    "lasagna": "pasta_with_meatballs", "meatloaf": "beef_patty", "pears": "fruit_salad pear", "pork": "ham",
    "roast": "honey_glazed_ham", "salmon": "grilled_salmon", "charcuterie": "rice_roll_medley_block",
}
_CHEESES = ("aged_", "raw_", "feta", "chevre", "ricotta", "caravane")
_SUSHI = {
    "cleaver_knife": "iron_knife", "dried_seaweed": "dried_kelp", "book": "croptopia_guidebook",
    "ingredient/avocado_slices": "avocado", "ingredient/cucumber_slices": "cucumber",
    "ingredient/imitation_crab": "crab_legs", "ingredient/nori_sheets": "dried_kelp",
    "ingredient/sesame_seed": "sesame_seeds sesame", "ingredient/tobiko": "roe caviar",
    "ingredient/tuna_fillet": "tuna", "ingredient/wasabi_paste": "wasabi miso_paste",
    "maki/avocado_maki": "sushi_maki", "maki/crab_maki": "futomaki", "maki/cucumber_maki": "kelp_roll_slice",
    "maki/salmon_maki": "salmon_roll", "maki/tuna_maki": "tuna_roll", "mochi/matcha": "mochi",
    "nigiri/salmon_nigiri": "salmon_roll", "nigiri/shrimp_nigiri": "sushi", "nigiri/tuna_nigiri": "tuna_roll",
    "onigiri/onigiri": "onigiri", "plant/wasabi_root": "wasabi radish", "wasabi_seeds": "radish_seed",
    "gunkan/salmon_gunkan": "salmon_roll", "gunkan/tuna_gunkan": "tuna_roll", "gunkan/wakame_gunkan": "kelp_roll",
    "temaki/chicken_temaki": "egg_roll", "temaki/salmon_temaki": "salmon_roll", "temaki/shrimp_temaki": "sushi",
    "temaki/tuna_temaki": "tuna_roll",
}


def _edible_candidates(ns, stem):
    if ns == "sushigocrafting":
        if stem.startswith("california/"):
            if "tobiko" in stem:
                yield "futomaki"
            if "cucumber" in stem:
                yield "sushi_maki"
            if "cheese" in stem:
                yield "sushi"
            yield next((meat + "_roll" for meat in ("tuna", "salmon") if meat in stem), "sushi")
        yield from _SUSHI.get(stem, "").split()
        return
    if ns == "productivetrees":
        stem = stem.removeprefix("fruit/").removesuffix("_single").removesuffix("_two")
        yield stem
        yield from _FRUITS.get(stem, "").split()
        yield stem.removeprefix("roasted_").removeprefix("toasted_")
        return
    if stem in ("cook_pan", "cook_pot", "empty_pot"):
        yield from _DISHES[stem].split()
        return
    if "_plate_" in stem or stem.startswith("unbaked_") or stem.endswith(("_pan", "_pot")):
        meal = re.split("_plate_|_meal|_dish", stem.removeprefix("unbaked_"))[0]
        meal = meal.removesuffix("_pan").removesuffix("_pot")
        yield from _DISHES.get(meal, "").split()
        if stem.endswith("_pot"):
            yield meal + "_soup"
            yield from _DISHES.get(meal + "_soup", "").split()
        yield meal
        yield stem
        return
    if stem.startswith(("cup_", "pitcher_")):
        drink = stem.split("_", 1)[1]
        drink = {"berry": "cranberry", "fruit_punch": "fruit_punch"}.get(drink, drink)
        yield from _DISHES.get("cup_" + drink, "").split()
        yield drink + "_juice"
        yield drink
        return
    if stem.startswith(("fresh_", "chopped_")) or stem.endswith("_seeds"):
        herb = stem.removeprefix("fresh_").removeprefix("chopped_").removesuffix("_seeds")
        if herb in _HERBS:
            for variant in (herb, herb + "s", _HERBS[herb]):
                yield variant + "_seed" if stem.endswith("_seeds") else variant
    yield stem
    yield from _DISHES.get(stem, "").split()
    if stem.endswith("_wedge") or stem.startswith(_CHEESES):
        yield "cheese_slice" if stem.endswith("_wedge") else "cheese_wheel"
        yield "cheese"
    if stem.endswith("_pie"):
        yield "meat_pie"
    if stem.endswith("_pie_slice"):
        if stem.startswith(("pork", "lamb", "chicken", "beef")):
            yield "shepherds_pie"
        yield "apple_pie_slice"
    if stem.endswith("_cake_slice"):
        if "chocolate" in stem or "forest" in stem:
            yield "chocolate_pie_slice"
        yield "cake_slice"
    if stem.endswith("_cheesecake_slice"):
        yield "sweet_berry_cheesecake_slice"


def _edible_rows(targets, sources):
    index = _food_index(sources)
    for target in sorted(targets):
        if "/textures/item/" not in target:
            continue
        namespace = target.split("/")[1]
        if namespace not in {"productivetrees", "sushigocrafting", "herbsandharvest"}:
            continue
        stem = target.split("/textures/item/")[1][:-4]
        if namespace == "productivetrees" and "/" in stem and not stem.startswith("fruit/"):
            continue
        for option in _edible_candidates(namespace, stem):
            path = index.get(option.replace("_", ""))
            if path:
                yield target, path, f"food and ingredient family {stem} via {option}"
                break


def _plant_rows(targets, sources):
    pattern = re.compile(r"assets/(herbsandharvest|sushigocrafting)/textures/block/(.+?)(?:_(herb|crop))?_stage_?(\d+)")
    for target in sorted(targets):
        match = pattern.fullmatch(target[:-4])
        if not match:
            continue
        namespace, species, category, age_text = match.groups()
        family = (_HERBS if category == "herb" else _CROPS).get(species)
        age = int(age_text)
        # Of the taller plants, ages 0-7 are the lower cross and 8-12 form the upper cross.
        # Only substitute first growth. A one-block plant above a short lower stalk would float.
        if not family or age > 3:
            continue
        candidates = [_path("croptopia", f"block/{family}_crop_stage{age}")]
        if species == "rice":
            candidates.insert(0, _path("farmersdelight", f"block/rice_stage{age}"))
        for choice in candidates:
            if choice in sources:
                yield target, choice, f"{family} growth stage {age} for {species}"
                break


_FOOD_FACES = {
    "cauldron/cauldron_side": "minecraft:block/cauldron_side",
    "cauldron/cauldron_side_hot": "minecraft:block/cauldron_side",
    "cauldron/cauldron_top_hot": "minecraft:block/cauldron_top",
    "cauldron/cauldron_inner_hot": "minecraft:block/cauldron_inner",
    "dessert/cake/stripped_oak_log": "minecraft:block/stripped_oak_log",
    "dessert/cake/stripped_spruce_log": "minecraft:block/stripped_spruce_log",
    "dessert/pie/crust_bottom": "farmersdelight:block/pie_bottom",
    "dessert/pie/pie_bottom": "farmersdelight:block/pie_bottom",
    "dessert/pie/pie_side": "farmersdelight:block/pie_side",
    "dessert/pie/pie_top": "farmersdelight:block/apple_pie_top",
    "dessert/pie/pie_top2": "farmersdelight:block/sweet_berry_cheesecake_top",
    "dessert/pie/apple_top": "farmersdelight:block/apple_pie_top",
    "dessert/pie/blueberry_top": "farmersdelight:block/sweet_berry_cheesecake_top",
    "dessert/pie/cherry_top": "farmersdelight:block/sweet_berry_cheesecake_top",
    "dessert/pie/peach_top": "farmersdelight:block/apple_pie_top",
    "dessert/pie/blueberry_cheesecake_top": "farmersdelight:block/sweet_berry_cheesecake_top",
    "dessert/pie/raspberry_cheesecake_top": "farmersdelight:block/sweet_berry_cheesecake_top",
    "dessert/pie/cheesecake_top": "farmersdelight:block/sweet_berry_cheesecake_top",
    "dessert/cake/carrot_side": "thermal:block/carrot_cake_side",
    "dessert/cake/chocolate_frosting_side": "thermal:block/chocolate_cake_side",
    "dessert/cake/chocolate_frosting_top": "thermal:block/chocolate_cake_top",
    "dessert/cake/yellow_side": "createaddition:block/honey_cake/side",
    "dessert/cake/yellow_top": "createaddition:block/honey_cake/top",
    "dessert/cake/pineapple_side": "thermal:block/spice_cake_side",
    "dessert/cake/pineapple_top": "thermal:block/spice_cake_top",
    "dessert/cake/sprinkles_side": "minecraft:block/cake_side",
    "dessert/cake/sprinkles_top": "minecraft:block/cake_top",
    "dessert/cake/strawberry_side": "minecraft:block/cake_side",
    "churn/churn_side": "minecraft:block/barrel_side", "churn/churn_bottom": "minecraft:block/barrel_bottom",
    "churn/churn_top": "minecraft:block/barrel_top", "churn/churn_top_open": "minecraft:block/barrel_top_open",
    "service/quartz_block_bottom": "minecraft:block/quartz_block_bottom",
    "tree/cinnamon/cinnamon_bark_1": "croptopia:block/cinnamon_log",
    "tree/cinnamon/cinnamon_bark_2": "croptopia:block/stripped_cinnamon_log",
    "basket/basketweave": "farmersdelight:block/basket_side",
    "basket/basketweave2": "farmersdelight:block/basket_bottom",
    "cauldron/cauldron_bottom_hot": "minecraft:block/cauldron_inner",
    "churn/barrel": "minecraft:block/barrel_side", "churn/stick": "minecraft:block/stripped_oak_log",
    "dessert/cake/pink_drip_top": "thermal:block/potion_cake_top",
    "dessert/cake/pink_drip_frosting_side": "thermal:block/potion_cake_side_frosting",
    "dessert/cake/strawberry_piped_side": "minecraft:block/cake_side",
    "dessert/pudding/pudding_top": "thermal:block/spice_cake_top",
    "dessert/pudding/pudding_side": "thermal:block/spice_cake_side",
    "dessert/pudding/pudding_bottom": "thermal:block/spice_cake_bottom",
    "dessert/pudding/pudding_inside": "thermal:block/spice_cake_inner",
    "fruit_leaves": "biomesoplenty:block/flowering_oak_leaves",
    "leaves/oak_leaves": "biomesoplenty:block/origin_leaves",
    "grape_vine": "croptopia:block/grape_crop_stage2", "grape_vine_full": "croptopia:block/grape_crop_stage3",
    "cheese/cauldron_states/milk": "cookingforblockheads:block/milk",
    "service/juices/milk": "cookingforblockheads:block/milk", "churn/dairy": "cookingforblockheads:block/milk",
}


def _food_blocks(targets, sources):
    for target in sorted(targets):
        if target.startswith("assets/herbsandharvest/textures/block/"):
            name = target.split("/textures/block/")[1][:-4]
            source = _FOOD_FACES.get(name)
            if re.fullmatch("cheese/(aged|raw)_(cheddar|gouda|parmesan|swiss)(_top|_inside)?", name):
                face = "top" if name.endswith("_top") else "inner" if name.endswith("_inside") else "side"
                source = f"thermal:block/cheese_wheel_{face}"
            elif re.fullmatch("cheese/(chevre|feta|ricotta|caravane)", name):
                source = "thermal:block/cheese_wheel_side"
            elif re.fullmatch("dessert/pie/(apple|blueberry|cherry|lemon|peach)_side", name):
                source = "farmersdelight:block/pie_side"
            elif name.startswith("savory_pie/"):
                face = "side" if name.endswith("_side") else "top"
                source = f"farmersdelight:block/shepherds_pie_{face}"
            if source and _member(source) in sources:
                yield target, _member(source), "meal, dessert or kitchen block face"
    for herb, crop in _HERBS.items():
        target = _path("herbsandharvest", "block/placeable_" + herb + "_herb")
        yield target, _path("croptopia", f"block/{crop}_crop_stage3"), "mature cross-model herb"
    for name in ("dinner_plate", "holiday_dinner_plate", "delftware_dinner_plate"):
        yield _path("herbsandharvest", "item/" + name), _path("bibliocraft", "items/plate"), "tableware"
    yield _path("herbsandharvest", "item/cup"), _path("actuallyadditions", "item/empty_cup"), "empty cup"
    for name, source in {
        "avocado_log": "minecraft:block/jungle_log", "avocado_log_top": "minecraft:block/jungle_log_top",
        "avocado_log_bottom": "minecraft:block/jungle_log_top", "avocado_leaves": "biomesoplenty:block/palm_leaves",
        "cutting_board": "farmersdelight:block/cutting_board", "fermentation_barrel": "minecraft:block/barrel_side",
        "dried_seaweed_top": "minecraft:block/dried_kelp_top", "dried_seaweed_side": "minecraft:block/dried_kelp_side",
        "dried_seaweed_bottom": "minecraft:block/dried_kelp_top",
    }.items():
        yield _path("sushigocrafting", "block/" + name), _member(source), "matching sushi crop or preparation block"


_CRATE_WOODS = {"ash": "birch", "whitebeam": "oak", "pomegranate": "acacia", "teak": "jungle", "walnut": "dark_oak"}


def _crate_variants(originals, active, assigned):
    """Keep the five original slat families and label each crate with the actual named fruit sprite."""
    base = "assets/productivetrees/models/block/base_crate.json"
    if base in active or originals.get(base) != [1133, "67dd5735"]:
        return
    prefix = "assets/productivetrees/models/block/crates/"
    for path in sorted(n for n in originals if n.startswith(prefix) and n.endswith("_crate.json")):
        fruit = path[len(prefix):-len("_crate.json")]
        if path in active or _path("productivetrees", "block/crate/" + fruit) in active:
            continue
        if fruit == "red_delicious_apple":
            label = "minecraft:item/apple"
            if _path("minecraft", "item/apple") not in active:
                continue
        else:
            icon = _path("productivetrees", "item/fruit/" + fruit)
            if icon not in originals or icon not in assigned and icon not in active and fruit != "sparkling_cherry":
                continue
            label = "productivetrees:item/fruit/" + fruit
        for species, wood in _CRATE_WOODS.items():
            # Verify v1.1.1's original crop, material and parent before changing its geometry.
            material = "productivetrees:block/crate/" + species + "/"
            expected = {"parent": "productivetrees:block/base_crate", "textures": {
                "bottom": material + "bottom", "crop": "productivetrees:block/crate/" + fruit,
                "side": material + "side", "top": material + "top",
            }}
            data = json.dumps(expected, indent=2).encode("ascii")
            if originals[path] != [len(data), f"{zlib.crc32(data):08x}"]:
                continue
            slats = "chisel:block/shipping_crate/" + wood + "_planks"
            if _member(slats) not in active:
                slats = f"minecraft:block/{wood}_planks"
            if _member(slats) in active:
                yield path, _crate_model(slats, label)
            break


def _crate_model(material, fruit):
    # Use a solid crate behind the label so the transparent fruit icon cannot leave holes.
    faces = ("north", "east", "south", "west", "up", "down")
    elements = [{"from": [0, 0, 0], "to": [16, 16, 16],
                 "faces": {face: {"texture": "#wood", "cullface": face} for face in faces}}]
    for face, axis, offset in (("north", 2, -0.01), ("south", 2, 16.01), ("east", 0, 16.01),
                               ("west", 0, -0.01), ("up", 1, 16.01)):
        start, end = [3] * 3, [13] * 3
        start[axis] = end[axis] = offset
        elements.append({"from": start, "to": end, "shade": False,
                         "faces": {face: {"texture": "#fruit", "uv": [0, 0, 16, 16], "cullface": face}}})
    return json.dumps({"parent": "minecraft:block/block", "render_type": "minecraft:cutout",
                       "textures": {"wood": material, "fruit": fruit, "particle": material},
                       "elements": elements}, separators=(",", ":")).encode("ascii")


# Botany Pots 21.1.44 uses the normal vanilla sprite for the sides of each pot. Its top is a
# separate, mostly transparent sprite. Use four narrow faces to keep the soil visible through the rim.
def _pot_templates(originals, active):
    prefix = "assets/botanypots/"
    if any(name.startswith(prefix + "textures/block/") and name.endswith("_pot_top.png") for name in active):
        return
    for name, expected in (("pot", [764, "4b730f30"]), ("hopper_pot", [1248, "0c16ad60"])):
        path = prefix + "models/block/template/" + name + ".json"
        if path in active or originals.get(path) != expected:
            continue
        if not any(n.startswith("assets/minecraft/textures/block/") and n.endswith("_terracotta.png") for n in active):
            continue
        yield path, _pot_model(name == "hopper_pot")


def _pot_model(hopper):
    def panel(texture, uv):
        return {"texture": "#" + texture, "uv": uv}

    def walls(texture, x1, y1, x2, y2):
        return {"north": panel(texture, [x2, y1, x1, y2]), "east": panel(texture, [x1, y1, x2, y2]),
                "south": panel(texture, [x2, y1, x1, y2]), "west": panel(texture, [x1, y1, x2, y2])}

    textures = {"particle": "#material"}
    outside = walls("material", 0, 0, 12, 8)
    inside = walls("material", 1, 7, 11, 0)
    inside["up"] = panel("material", [3, 3, 13, 13])
    elements = [{"from": [2, 0, 2], "to": [14, 8, 14], "faces": outside},
                {"from": [13, 8, 13], "to": [3, 1, 3], "faces": inside}]
    for x1, z1, x2, z2 in ((2, 2, 14, 3), (2, 13, 14, 14), (2, 3, 3, 13), (13, 3, 14, 13)):
        face = panel("material", [x1 - 2, z1 - 2, x2 - 2, z2 - 2])
        elements.append({"from": [x1, 8, z1], "to": [x2, 8, z2], "faces": {"up": face}})
    if hopper:
        for role in ("hopper_outside", "hopper_inside", "hopper_top"):
            textures[role] = "minecraft:block/" + role
        band = walls("hopper_outside", 2, 3, 14, 7)
        band["up"] = panel("hopper_top", [2, 2, 14, 14])
        band["down"] = dict(panel("hopper_inside", [2, 2, 14, 14]), cullface="down")
        elements.append({"from": [1.75, -0.25, 1.75], "to": [14.25, 4.25, 14.25], "faces": band})
    else:
        outside["down"] = dict(panel("material", [0, 0, 12, 12]), cullface="down")
    return json.dumps({"parent": "minecraft:block/block", "render_type": "minecraft:cutout",
                       "textures": textures, "elements": elements}, separators=(",", ":")).encode("ascii")


def _extras(targets, sources):
    for name, source in {
        "item/pollen": "forestry:items/pollen.0", "item/maple_sap_bucket": "thermal:item/sap_bucket",
        "item/dracaena_sap": "minecraft:item/resin_clump",
        "item/fruit/socotra_dragon_sap": "minecraft:item/resin_clump",
        "item/sandalwood_oil": "autumnity:item/sap_bottle",
        "block/coconut_sprout": "biomesoplenty:block/palm_sapling",
    }.items():
        yield _path("productivetrees", name), _member(source), "matching orchard resource"
    for name, source in {
        "item/honey_bucket2": "productivebees:item/honey_bucket",
        "block/advanced_beehive/rainbow_eucalypsus_front": "minecraft:block/beehive_front",
        "block/centrifuge/heated_top": "productivebees:block/centrifuge/top",
        "block/advanced_beehive/tinted/comb/front": "minecraft:block/bee_nest_front",
        "block/advanced_beehive/tinted/concrete/front": "minecraft:block/beehive_front",
        "block/advanced_beehive/tinted/concrete/side": "minecraft:block/white_concrete",
    }.items():
        yield _path("productivebees", name), _member(source), "hive, centrifuge or honey product"
    for name, source in {
        "block/bee_extractor": "thermal:block/devices/device_hive_extractor",
        "block/beehive_alveary": "forestry:blocks/apiculture/alveary.entrance",
        "block/beehive_dragon": "productivebees:block/dragon_egg_hive",
        "block/beehive_export": "forestry:blocks/apiculture/alveary.valve",
        "block/beehive_stacker": "forestry:blocks/apiculture/alveary.swarmer.off",
        "block/beehive_overclocker": "forestry:blocks/apiculture/alveary.fan.on",
        "block/beehive_treater": "forestry:blocks/apiculture/alveary.stabiliser",
        "block/scented_plank": "forestry:blocks/apiculture/alveary.plain",
        "block/machine_end": "thermal:block/machines/machine_top",
        "block/machine_side": "thermal:block/machines/machine_side",
        "block/centrifuge_gearbox": "create:block/gearbox",
        "block/centrifuge_heater": "forestry:blocks/apiculture/alveary.heater.on",
        "item/electrode_iron": "railcraft:item/iron_electrode",
        "item/electrode_netherite": "railcraft:item/carbon_electrode",
        "block/beehive_core_face": "minecraft:block/beehive_front",
        "block/beehive_side": "minecraft:block/beehive_side", "block/beehive_end": "minecraft:block/beehive_end",
        "block/centrifuge_core_face": "productivebees:block/centrifuge/powered_side",
        "block/centrifuge_end": "productivebees:block/centrifuge/top",
        "block/centrifuge_side": "productivebees:block/centrifuge/side",
        "item/guide_book": "productivebees:item/book",
        "item/royal_treat": "productivebees:item/honey_treat",
        "item/honey_jelly": "forestry:items/honeyDrop.0",
    }.items():
        yield _path("modularbees", name), _member(source), "modular hive or centrifuge"
    # Petrified honey models use the translucent vanilla honey cube. Preserve dye and translucency.
    for target in sorted(targets):
        match = re.fullmatch(r"assets/productivebees/textures/block/petrified_honey/(.+)_(top|bottom|side)\.png",
                             target)
        if not match:
            continue
        color = match.group(1)
        source = _path("minecraft", f"block/{color}_stained_glass")
        if color == "honey":
            source = _path("minecraft", "block/honey_block_side")
        yield target, source, "translucent petrified honey with matching glass color"
    for face in ("bottom", "side", "top", "handle"):
        yield (_path("farmersdelight", "block/wooden_basket_" + face),
               _path("farmersdelight", "block/basket_" + face), "same basket face")
    for stage in range(4):
        yield (_path("farmersdelight", "block/tomatoes_old_stage" + str(stage)),
               _path("croptopia", "block/tomato_crop_stage" + str(stage)), "matching tomato growth stage")


def propose(targets, sources):
    remaining = set(targets)
    families = (_wood_rows, _fruit_rows, _hive_rows, _track_rows, _edible_rows, _plant_rows, _food_blocks, _extras)
    for rules in families:
        for target, source, rule in rules(remaining, sources):
            if target in remaining and source in sources:
                remaining.remove(target)
                yield target, source, rule, "trial"

"""Botanical sprite matches. Paths and roles only. Never rewrite animation metadata or pixels."""

import re


def _texture(namespace, path):
    return f"assets/{namespace}/textures/{path}.png"


# Botanical relatives are trial substitutions, even where the common name looks similar.
# Keep different woods distinct when several BDcraft versions of a family are available.
# Each row chooses one donor for all available faces of the same wood.
_WOOD_FAMILIES = {
    "asai_palm": ("tfc", "palm"),
    "balsam_fir": ("biomesoplenty", "fir"),
    "black_cherry": ("forestry", "cherry"),
    "blue_mahoe": ("forestry", "mahoe"),
    "bull_pine": ("biomesoplenty", "pine"),
    "butternut": ("forestry", "walnut"),
    "cedar": ("tfc", "white_cedar"),
    "ceylon_ebony": ("biomeswevegone", "ebony"),
    "cherry_plum": ("forestry", "plum"),
    "coconut": ("biomesoplenty", "palm"),
    "cork_oak": ("tfc", "oak"),
    "date_palm": ("biomeswevegone", "palm"),
    "elm": ("tfc", "white_elm"),
    "european_larch": ("regions_unexplored", "larch"),
    "grandidiers_baobab": ("biomeswevegone", "baobab"),
    "great_sallow": ("forestry", "willow"),
    "lawson_cypress": ("biomeswevegone", "cypress"),
    "lemon": ("forestry", "citrus"),
    "loblolly_pine": ("biomeswevegone", "pine"),
    "myrtle_ebony": ("forestry", "ebony"),
    "orange": ("forestry", "citrus"),
    "pecan": ("tfc", "hickory"),
    "pink_ipe": ("forestry", "ipe"),
    "purple_ipe": ("forestry", "ipe"),
    "rainbow_gum": ("biomeswevegone", "rainbow_eucalyptus"),
    "red_maple": ("biomesoplenty", "maple"),
    "rippling_willow": ("biomeswevegone", "willow"),
    "rose_gum": ("regions_unexplored", "eucalyptus"),
    "salak": ("forestry", "palm"),
    "silver_fir": ("biomeswevegone", "fir"),
    "silver_lime": ("forestry", "lime"),
    "socotra_dragon": ("regions_unexplored", "socotra"),
    "sour_cherry": ("biomeswevegone", "cherry"),
    "sugar_maple": ("autumnity", "maple"),
    "swamp_gum": ("regions_unexplored", "eucalyptus"),
    "sweet_chestnut": ("tfc", "chestnut"),
    "white_ipe": ("forestry", "ipe"),
    "white_poplar": ("forestry", "poplar"),
    "white_willow": ("biomesoplenty", "willow"),
    "wild_cherry": ("minecraft", "cherry"),
    "zebrano": ("forestry", "zebrawood"),
}

# Older ATM10 releases can omit Biomes We Have Gone wood. Keep fallback families separate when possible.
_FALLBACKS = {
    "date_palm": ("regions_unexplored", "palm"),
    "grandidiers_baobab": ("regions_unexplored", "baobab"),
    "lawson_cypress": ("regions_unexplored", "cypress"),
    "loblolly_pine": ("tfc", "pine"),
    "rippling_willow": ("tfc", "willow"),
}

# These extra PT files lack a corresponding JSON model reference in 1.1.1.
_NATIVE_WOODS = {"acacia", "birch", "cherry", "dark_oak", "jungle", "mangrove", "oak", "spruce"}

# Atomic pairs prevent mixing bark/end-grain or upper/lower door styles across donors.
_ROLES = (
    ("log", "log_top"),
    ("stripped_log", "stripped_log_top"),
    ("door_bottom", "door_top"),
    ("planks",),
    ("trapdoor",),
    ("leaves",),
    ("item/door",),
    ("item/sign",),
    ("item/hanging_sign",),
)

_FORESTRY = {"log": "bark", "log_top": "heart", "planks": "planks"}
_TFC = {
    "door_bottom": "door/lower", "door_top": "door/upper", "log": "log", "log_top": "top",
    "planks": "planks", "trapdoor": "trapdoor", "leaves": "leaves",
}


def _wood_source(namespace, species, role):
    if namespace == "forestry":
        if role in _FORESTRY:
            return _texture(namespace, f"blocks/wood/{_FORESTRY[role]}.{species}")
        return None
    if namespace == "tfc":
        if role in _TFC:
            return _texture(namespace, f"blocks/wood/{_TFC[role]}/{species}")
        if role == "item/door":
            return _texture(namespace, f"items/wood/door/{species}")
        return None
    if namespace == "biomeswevegone":
        if role == "item/door":
            if species == "cherry":
                return _texture(namespace, "item/cherry/cherry_door")
            folder = "rainbow_eucalyptus_door" if species == "rainbow_eucalyptus" else species
            return _texture(namespace, f"item/{folder}/door")
        if role.startswith("item/"):
            return None
        return _texture(namespace, f"block/{species}/{role}")
    if role.startswith("item/"):
        return _texture(namespace, f"item/{species}_{role[5:]}")
    if role.startswith("stripped_"):
        return _texture(namespace, f"block/stripped_{species}_{role[9:]}")
    return _texture(namespace, f"block/{species}_{role}")


def _wood_target(species, role):
    if role.startswith("item/"):
        name = species if role == "item/door" else f"{species}_{role[5:]}"
        return _texture("productivetrees", f"{role}/{name}")
    if role.startswith("door_"):
        return _texture("productivetrees", f"block/door/{species}_{role[5:]}")
    if role.startswith("stripped_"):
        suffix = "_top" if role.endswith("_top") else ""
        return _texture("productivetrees", f"block/stripped/{species}{suffix}")
    return _texture("productivetrees", f"block/{role}/{species}")


def _woods(targets, sources):
    families = ("biomeswevegone", "biomesoplenty", "croptopia", "minecraft", "regions_unexplored", "tfc", "forestry")
    species_names = set(_WOOD_FAMILIES)
    for target in targets:
        if target.startswith("assets/productivetrees/textures/"):
            leaf = target.rsplit("/", 1)[1][:-4]
            for suffix in ("_hanging_sign", "_bottom", "_top", "_sign"):
                if leaf.endswith(suffix):
                    leaf = leaf[:-len(suffix)]
                    break
            species_names.add(leaf)
    for species in sorted(species_names):
        choices = [(namespace, species) for namespace in families]
        if species in _WOOD_FAMILIES:
            preferred = _WOOD_FAMILIES[species]
            if species in _FALLBACKS and _wood_source(*preferred, "log") not in sources:
                preferred = _FALLBACKS[species]
            choices.append(preferred)
        for roles in _ROLES:
            if roles[0] == "stripped_log" and species in _NATIVE_WOODS:
                continue
            group = [_wood_target(species, role) for role in roles]
            if not all(target in targets for target in group):
                continue
            for namespace, donor in choices:
                names = [_wood_source(namespace, donor, role) for role in roles]
                if not all(name and name in sources for name in names):
                    continue
                # Stripped logs use a tint index in the PT model. Foliage can depend on the donor's biome tint.
                trial = species != donor or roles[0] in ("stripped_log", "leaves")
                reason = "matching species and wood face" if species == donor else f"related wood {species} -> {donor}"
                for target, source in zip(group, names):
                    yield target, source, reason, "trial" if trial else "standard"
                break


# The three Flashing Archwood models are cube_all variants. Keep a yellow canopy
# and use the same matching sapling as the primary leaf. Exclude animated bark.
def _archwood(targets, sources):
    amber = (
        ("biomesoplenty", "yellow_maple"),
        ("autumnity", "yellow_maple"),
        ("aether", "natural/golden_oak"),
        ("quark", "yellow_blossom"),
    )
    available = []
    for namespace, species in amber:
        leaves = _texture(namespace, f"block/{species}_leaves")
        sapling = _texture(namespace, f"block/{species}_sapling")
        if leaves in sources and sapling in sources:
            available.append((leaves, sapling))
    if available:
        for index, suffix in enumerate(("", "_1", "_2")):
            target = _texture("ars_elemental", f"block/yellow_archwood_leaves{suffix}")
            if target in targets:
                source = available[index][0] if index < len(available) else available[0][0]
                yield target, source, "yellow foliage substitute for Flashing Archwood", "standard"
        target = _texture("ars_elemental", "block/yellow_archwood_sapling")
        if target in targets:
            yield target, available[0][1], "yellow sapling matched to Flashing Archwood foliage", "standard"
    # The stripped models already reference Ars Nouveau end grain directly.
    target = _texture("ars_elemental", "block/yellow_archwood_log_top")
    source = _texture("ars_nouveau", "block/archwood_log_top")
    if target in targets and source in sources:
        yield target, source, "Ars Nouveau Archwood end grain", "standard"


# These flower names come from Croptopia's own crop_stage0/1 models.
_BLOSSOMS = {
    "white": "almond apple apricot grapefruit kumquat lemon lime nutmeg orange pear plum",
    "pink": "cashew cherry fig nectarine peach starfruit",
    "yellow": "avocado date mango pecan persimmon walnut",
}
_CULTIVARS = {
    "cultivated_pear": "pear", "red_delicious_apple": "apple", "date_palm": "date",
    "star_fruit": "starfruit", "sycamore_fig": "fig", "wild_cherry": "cherry",
}


def _fruit_stages(targets, sources):
    # Both target mods and Croptopia use full-face fruit overlays on leaf cubes.
    # Pam's fruit stages are cross-plane plants and deliberately excluded.
    for color, species_list in _BLOSSOMS.items():
        for species in species_list.split():
            stages = (f"{color}_tree_bud", f"{color}_tree_flower", f"{species}_unripe", f"{species}_ripe")
            sprites = [_texture("croptopia", f"block/{stage}") for stage in stages]
            if not all(sprite in sources for sprite in sprites):
                continue
            # Only the harvest-ready age gets the ripe artwork. PT has eight ages and can tint its crop layer.
            for tree in [species] + [key for key, fruit in _CULTIVARS.items() if fruit == species]:
                prefix = f"block/fruit/{tree}/stage_"
                group = [_texture("productivetrees", prefix + str(age)) for age in range(8)]
                if all(target in targets for target in group):
                    for target, index in zip(group, (0, 0, 1, 1, 2, 2, 2, 3)):
                        yield target, sprites[index], f"{tree} fruit overlay, eight ages to four stages", "trial"
            group = [_texture("herbsandharvest", f"block/{species}_fruit_stage{age}") for age in range(3)]
            if all(target in targets for target in group):
                for target, source in zip(group, sprites[1:]):
                    yield target, source, f"{species} flower, unripe and ripe overlays", "trial"


def _fruit_items(targets, sources):
    for target in sorted(targets):
        if not target.startswith("assets/productivetrees/textures/item/fruit/"):
            continue
        fruit = target.rsplit("/", 1)[1][:-4]
        if fruit == "acorn":
            continue  # PT 1.1.1 does not reference this path in a model.
        short_name = fruit.replace("_", "")
        candidates = (
            ("croptopia", f"item/{fruit}"),
            ("croptopia", f"item/{short_name}"),
            ("pamhc2trees", f"item/{short_name}item"),
            ("pamhc2crops", f"item/{short_name}item"),
            ("pamhc2foodcore", f"item/{short_name}item"),
            ("forestry", f"items/fruits/{fruit}"),
            ("harvestcraft", f"items/{short_name}Item"),
            ("tfc", f"items/food/{fruit}"),
        )
        for namespace, name in candidates:
            source = _texture(namespace, name)
            if source in sources:
                yield target, source, "same named fruit, nut or preparation", "standard"
                break


def _cultivars(targets, sources):
    for species, fruit in (
        ("granny_smith_apple", "green_apple"), ("red_delicious_apple", "red_apple"),
        ("wild_cherry", "cherry"), ("lemon", "lemon"), ("olive", "olive"), ("orange", "orange"),
        ("peach", "peach"), ("plum", "plum"),
    ):
        target = _texture("productivetrees", f"block/leaves/{species}")
        source = _texture("tfc", f"blocks/fruit_trees/leaves/{fruit}")
        if target in targets and source in sources:
            yield target, source, f"fruit tree foliage for {species}", "trial"

    for species, namespace, name in (
        ("red_delicious_apple", "tfc", "items/food/red_apple"),
        ("granny_smith_apple", "tfc", "items/food/green_apple"),
        ("black_cherry", "forestry", "items/fruits/cherry"),
        ("sour_cherry", "tfc", "items/food/cherry"),
        ("wild_cherry", "croptopia", "item/cherry"),
    ):
        target = _texture("productivetrees", f"item/fruit/{species}")
        source = _texture(namespace, name)
        if target in targets and source in sources:
            yield target, source, f"cultivar of {name.rsplit('/', 1)[1]}", "trial"


def _related_trees(targets, sources):
    for target in sorted(targets):
        found = re.fullmatch(r"assets/herbsandharvest/textures/(?:block|item)/([a-z_]+)_fruit_sapling\.png", target)
        if found or target in (_texture("sushigocrafting", "block/avocado_sapling"),
                                _texture("sushigocrafting", "item/avocado_sapling")):
            species = found[1] if found else "avocado"
            for namespace in ("croptopia", "pamhc2trees"):
                source = _texture(namespace, f"block/{species}_sapling")
                if source in sources:
                    yield target, source, "same species sapling sprite", "standard"
                    break
    for suffix, role in (("bark", "log"), ("stripped_cinnamon_bark", "stripped_log"),
                         ("top", "log_top"), ("leaves_side", "leaves"), ("sapling", "sapling")):
        name = suffix if suffix.startswith("stripped_") else "cinnamon_" + suffix
        target = _texture("herbsandharvest", f"block/tree/cinnamon/{name}")
        source = _wood_source("croptopia", "cinnamon", role)
        if target in targets and source in sources:
            yield target, source, "same cinnamon tree face", "standard"
    for namespace, species, donor_namespace, donor in (
        ("silentgear", "netherwood", "biomesoplenty", "hellbark"),
        ("naturesaura", "ancient", "quark", "ancient"),
    ):
        for roles in _ROLES + (("sapling",), ("item/boat",)):
            group = [_wood_source(namespace, species, role) for role in roles]
            matches = [_wood_source(donor_namespace, donor, role) for role in roles]
            if all(target in targets for target in group) and all(source in sources for source in matches):
                for target, source in zip(group, matches):
                    yield target, source, f"themed tree set {species} -> {donor}", "trial"


def propose(targets, sources):
    """Yield ordinary atlas textures only. Caller filters coverage, CTM and animation metadata."""
    families = (_archwood, _woods, _fruit_stages, _fruit_items, _cultivars, _related_trees)
    remaining = set(targets)
    for family in families:
        for target, source, reason, confidence in family(remaining, sources):
            if target in remaining and target != source:
                remaining.remove(target)
                yield target, source, reason, confidence
    for namespace, path, donor, role in (
        ("productivetrees", "item/sawdust", "mekanism", "item/sawdust"),
        ("productivetrees", "item/rubber", "industrialforegoing", "item/rubber"),
        ("productivetrees", "item/maple_syrup", "pamhc2trees", "item/maplesyrupitem"),
        ("twilightforest", "block/rainbow_oak_sapling", "twilightforest", "block/rainboak_sapling"),
    ):
        target, source = _texture(namespace, path), _texture(donor, role)
        if target in remaining and source in sources:
            yield target, source, "same tree resource under an alternate name", "standard"

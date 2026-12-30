"""Network parts and centred variable-card overlays, built from installed sprites only."""
from copy import deepcopy
import json
import re

from .TechModels import _BLOCK, _ITEM, _badge, _color, _icon, _panel, _path


_LIGHT = {"active": "lime", "error": "red", "inactive": "gray"}
_PORT = {"item": "barrel_top", "energy": "gold_block", "fluid": "lapis_block", "block": "stone_bricks",
         "player": "pink_concrete"}
_END = {"exporter": "orange", "importer": "cyan", "interface_filter": "purple", "interface": "white",
        "player_simulator": "magenta"}


def _tunnel(name, model, pieces):
    match = re.fullmatch(r"(importer|exporter|interface_filter|interface)_(world_)?(item|energy|fluid|block)"
                         r"(?:_(active|inactive|error))?", name)
    if match:
        port, world, material, state = match.groups()
    elif name.startswith("player_simulator_") and name[17:] in _LIGHT:
        port, world, material, state = "player_simulator", True, "player", name[17:]
    else:
        return
    if set(model["textures"]) != {"texture"} or len(pieces) != 1:
        return
    shape = pieces[0]
    origin = [3, 3, 13] if world else [5, 5, 12]
    if shape.get("from") != origin or shape.get("to") != ([13, 13, 16] if world else [11, 11, 16]):
        return
    # Keep the exact length and footprint. Put a coloured collar on the destination end.
    # The thin status ring stays independent of the medium and flow direction.
    bands = ["signal", "body", "collar"] if state else ["body", "collar"]
    if port == "importer":
        bands.reverse()
    textures = {"body": _BLOCK + _PORT[material], "particle": "#body", "collar": _color(_END[port])}
    if state:
        textures["signal"] = _color(_LIGHT[state])
    parts = []
    start = origin[2]
    for index, key in enumerate(bands):
        part = deepcopy(shape)
        end = start + (16 - origin[2] - (len(bands) - 1) * 0.75 if key == "body" else 0.75)
        part["from"][2], part["to"][2] = start, end
        for side in list(part["faces"]):
            if side in ("north", "south"):
                if index != (0 if side == "north" else len(bands) - 1):
                    del part["faces"][side]
                    continue
                texture = "body"
            else:
                texture = key
            part["faces"][side].update(texture="#" + texture, uv=[0, 0, 16, 16])
        parts.append(part)
        start = end
    return dict(model, textures=textures, elements=parts)


_TERMINALS = {"terminal_scripting": "bookshelf", "terminal_storage": "barrel_top",
              "terminal_crafting_job": "crafting_table_top"}
_CRAFT = {"interface_crafting": "white", "interface_crafting_attuned": "lime",
          "interface_crafting_attuned_error": "red", "interface_crafting_enumerated": "cyan"}


def _part(model, originals, protected):
    parent = model.get("parent", "")
    if not isinstance(parent, str) or not parent.startswith("integrated") or ":" not in parent:
        return
    path = "assets/" + parent.replace(":", "/models/") + ".json"
    if path in protected or path not in originals:
        return
    pieces = deepcopy(originals[path].get("elements", []))
    if not pieces:
        return
    slots = model["textures"]
    name = slots.get("texture", "").split("/")[-1]
    if parent in {"integratedtunnels:block/connector", "integratedtunnels:block/world_interface"}:
        return _tunnel(name, model, pieces)
    if parent == "integratedcrafting:block/interface_crafting" and name in _CRAFT and len(pieces) == 10:
        textures = {"texture": _BLOCK + "crafting_table_top", "keys": _color(_CRAFT[name]), "particle": "#texture"}
        for index, part in enumerate(pieces):
            for face in part["faces"].values():
                face.update(texture="#keys" if index else "#texture", uv=[0, 0, 16, 16])
        return dict(model, textures=textures, elements=pieces)
    if set(slots) != {"back", "front"}:
        return
    front = slots["front"].split("/")[-1]
    back = slots["back"].split("/")[-1]
    state = front.split("_")[-1]
    if parent == "integrateddynamics:block/part_panel" and back.split("_")[-1] in _LIGHT:
        if front not in {"panel_front_light", "panel_front_dark"}:
            return
        screen = _BLOCK + "sea_lantern" if front.endswith("light") else _color("black")
        casing = _color(_LIGHT[back.split("_")[-1]])
    elif parent in {"integratedterminals:block/terminal", "integratedscripting:block/terminal"} and front in _TERMINALS:
        screen, casing = _BLOCK + _TERMINALS[front], _BLOCK + "iron_block"
    elif parent == "integrateddynamics:block/part_writer" and front.startswith("crafting_writer_front_"):
        if state not in _LIGHT:
            return
        screen, casing = _color(_LIGHT[state]), _BLOCK + "crafting_table_top"
    elif parent in {"integrateddynamics:block/part_connector_mono_directional",
                    "integrateddynamics:block/part_connector_omni_directional"}:
        screen = _color("gray" if front.endswith("_inactive") else "lime")
        casing = _BLOCK + ("copper_block" if "_mono_" in back else "diamond_block")
    else:
        return
    for part in pieces:
        for side, face in part["faces"].items():
            if face.get("texture") not in {"#front", "#back"}:
                return
            if side in ("north", "south"):
                face["uv"] = [0, 0, 16, 16]
    return dict(model, elements=pieces, textures={"front": screen, "back": casing, "particle": "#back"})


# Use the instrument's note block substrate as its visual key.
_INSTRUMENT = {
    "banjo": "hay_block_side", "basedrum": "stone", "bass": "oak_planks", "bell": "gold_block",
    "bit": "emerald_block", "chime": "packed_ice", "cow_bell": "soul_sand", "didgeridoo": "pumpkin_side",
    "flute": "clay", "guitar": "red_wool", "harp": "dirt", "hat": "glass", "iron_xylophone": "iron_block",
    "pling": "glowstone", "snare": "sand", "xylophone": "bone_block_side",
}

# A slash denotes a block texture. Unmarked symbols are items.
_SUBJECT = {
    "fe": "redstone", "fluid": "water_bucket", "inventory": "/barrel_top", "ic2/eu": "gold_ingot",
    "tesla": "blaze_rod", "world": "/grass_block_side", "world/weather": "/light_blue_concrete",
    "entity": "rotten_flesh", "block": "/stone_bricks", "charsetpipe": "/hopper_top",
    "machine": "/furnace_front", "network": "/cyan_concrete", "network/energy": "/redstone_block",
    "redstone": "redstone", "temperature": "blaze_powder", "extradimensional": "ender_pearl",
    "refinedstorage/network": "/diamond_block", "refinedstorage/inventory": "cyan_bundle",
    "refinedstorage/fluid": "axolotl_bucket", "refinedstorage": "/diamond_block", "recipehandler": "book",
    "effect": "potion", "audio": "/note_block", "itemnetwork": "bundle", "fluidnetwork": "bucket",
    "energy": "/gold_block", "item": "iron_ingot", "recipe": "/crafting_table_top", "player": "leather_boots",
    "world/block/block": "/bricks", "world/entity/energy": "golden_carrot", "world/entity/fluid": "cod_bucket",
    "world/entity/item": "bone", "world/entityitem": "leather", "world/fluid": "lava_bucket",
    "world/item/block": "/oak_planks",
}
_MARK = {
    "applicable": "ender_eye", "hascontents": "bundle", "isprovider": "gold_ingot", "isreceiver": "/hopper_top",
    "empty": "bucket", "full": "lava_bucket", "nonempty": "water_bucket", "fillratio": "glass_bottle",
    "canwork": "iron_pickaxe", "haswork": "/iron_ore", "isworker": "iron_axe", "isworking": "blaze_powder",
    "clock": "/repeater", "high": "/redstone_lamp_on", "low": "/redstone_lamp", "nonlow": "/comparator",
    "istemperature": "magma_cream", "defaulttemperature": "iron_ingot", "temperature": "fire_charge",
    "maxtemperature": "lava_bucket", "mintemperature": "snowball", "amount": "gold_nugget", "capacity": "bucket",
    "animal": "beef", "mob": "bone", "player": "leather_boots", "entity": "armor_stand", "item": "iron_ingot",
    "isday": "/sunflower_front", "isnight": "ender_pearl", "clear": "/sunflower_front", "raining": "water_bucket",
    "thunder": "trident", "tps": "/repeater", "light": "glowstone_dust", "posx": "/red_concrete",
    "posy": "/lime_concrete", "posz": "/blue_concrete", "itemframerotation": "item_frame",
    "playercount": "leather_helmet", "random": "ender_eye", "ticktime": "/comparator", "tanks": "/cauldron_side",
    "totalamount": "gold_ingot", "totalcapacity": "/iron_block", "count": "gold_nugget", "slots": "/iron_block",
    "slotsfilled": "/gold_block", "elementcount": "/chain", "batterycount": "gold_ingot", "consumptionrate": "coal",
    "max": "/gold_block", "stored": "gold_nugget", "comparator": "/comparator", "value": "paper",
    "daytime": "glowstone_dust", "lightlevel": "/glowstone", "raincountdown": "bucket",
    "content": "iron_ingot", "itemframecontents": "glow_item_frame", "contents": "bundle", "entities": "bone",
    "players": "leather_boots", "capacities": "bucket", "fluidstacks": "water_bucket", "itemstacks": "bundle",
    "recipes": "/crafting_table_top", "craftableitems": "/crafting_table_top", "craftingitems": "iron_pickaxe",
    "time": "/repeater", "totaltime": "book", "tile": "writable_book", "variablebyid": "name_tag",
    "biome": "/oak_sapling", "dimension": "ender_pearl", "worldname": "name_tag", "pulse": "/repeater",
    "cancelcraft": "barrier", "particle": "firework_star", "craft": "/crafting_table_top", "sound": "goat_horn",
    "text": "writable_book", "countmax": "/gold_block", "countbyfluid": "glass_bottle", "countbyitem": "iron_ingot",
    "interfaces": "/chain", "filter": "/hopper_top", "click": "iron_pickaxe", "craftingingredients": "wheat",
    "craftingjobs": "iron_pickaxe", "block": "/bricks", "shifter": "minecart", "shifterfluid": "water_bucket",
}
_TYPE = {"boolean": "red", "inventory": "brown", "integer": "yellow", "list": "purple", "operator": "lime",
         "long": "orange", "fluidstack": "blue", "string": "pink", "double": "light_blue", "itemstack": "green",
         "any": "white", "entity": "light_gray", "nbt": "magenta"}


def _sprite(symbol):
    return _BLOCK + symbol[1:] if symbol.startswith("/") else _ITEM + symbol


def _aspect(sprite):
    _, _, path = sprite.partition(":")
    if path in {"aspect/read/boolean/ic2/eu/isprovider", "aspect/read/boolean/ic2/eu/isreceiver"}:
        return
    folder, direction, *middle, action = path.split("/")
    if folder not in {"aspect", "aspects"} or direction not in {"read", "write"}:
        return
    kind = middle.pop(0) if middle and middle[0] in _TYPE else None
    subject = "/".join(middle)
    if not subject:
        if action not in {"redstone", "block", "entity", "fluid", "itemstack"}:
            return
        subject = "inventory" if action == "itemstack" else action
        action = "value"
    if subject == "audio/instrument" and action in _INSTRUMENT:
        base, emblem = "/" + _INSTRUMENT[action], "/note_block"
    elif subject in _SUBJECT:
        base = _SUBJECT[subject]
        emblem = _MARK.get(action.removeprefix("is") if action in {"isempty", "isnonempty", "isfull"} else action)
    else:
        return
    # The card and its four value-type corners are separate baked models. Stay inside
    # the centre tile, just above the generated item's surfaces at z = 7.5 and 8.5.
    textures = {"base": _sprite(base), "mode": _color("cyan" if direction == "read" else "orange")}
    pieces = [_panel("base", 3.5, 4.5, 7, 7, 0.55, False), _panel("mode", 3.5, 3.5, 9, 1, 0.6, False)]
    if kind:
        textures["type"] = _color(_TYPE[kind])
        pieces.append(_panel("type", 10, 3.5, 2.5, 1, 0.7, False))
    if emblem:
        textures["emblem"] = _sprite(emblem)
        pieces.append(_panel("emblem", 8, 7.5, 4.5, 4.5, 0.75, False))
    elif (action in {"caninsert", "canextract", "export", "import"}
          or action.startswith(("recipeinput", "recipeoutput"))):
        inward = action in {"caninsert", "import"} or action.startswith("recipeinput")
        textures["arrow"] = _color("lime" if inward else "orange")
        pieces.append(_panel("arrow", 7.5, 8, 5, 1, 0.7, False))
        for index in (1, 2):
            x = 7.5 + index if inward else 11.5 - index
            for offset in (-index, index):
                pieces.append(_panel("arrow", x, 8 + offset, 1, 1, 0.7, False))
        if action.endswith(("list", "single")):
            for index in range(3 if action.endswith("list") else 1):
                pieces.append(_panel("arrow", 4, 5 + 2 * index, 2, 1, 0.7, False))
    else:
        return
    return _icon(textures, pieces)


# Match data type and capacity independently. Keep the storage hardware as the
# main surface with the medium at the top and the tier running along the foot.
_MEDIUM = {"energy": "redstone_block", "soul": "soul_sand", "source": "amethyst_block", "chemical": "lime_concrete"}
_TIERS = {
    "energy": "64k 256k 1024k 4096k 8192k 65536k 262144k 1048576k 8388608k infinite",
    "soul": "1k 8k 64k 512k 32768k 262144k 2097152k infinite",
    "source": "64b 256b 1024b 8192b 65536b 262144b 1048576b 8388608b infinite",
    "chemical": "8192b",
}
_RANKS = ("stone", "copper_block", "iron_block", "gold_block", "lapis_block", "diamond_block",
          "emerald_block", "purpur_block", "netherite_block")


def _storage(stem, model):
    matched = re.fullmatch(r"(\d+[bk]|infinite)_(energy|soul|source|chemical)_storage_(part|disk|block)", stem)
    if not matched:
        return
    capacity, medium, form = matched.groups()
    tiers = _TIERS[medium].split()
    if capacity not in tiers or len(model["textures"]) != 1:
        return
    rank = "crying_obsidian" if capacity == "infinite" else _RANKS[tiers.index(capacity)]
    textures = {"tier": _BLOCK + rank, "medium": _BLOCK + _MEDIUM[medium]}
    if form != "block":
        if model["parent"] not in {"minecraft:item/generated", "item/generated"}:
            return
        textures = {"disk": "refinedstorage:item/64k_storage_" + form, **textures}
        return _icon(textures, [_panel("disk", 0, 0, 16, 16, solid=False), _panel("medium", 1, 10, 5, 5, 0.7),
                                _panel("tier", 3, 2, 10, 2, 0.7)])
    if model["parent"] not in {"block/cube_all", "minecraft:block/cube_all"}:
        return
    donor = "creative" if capacity == "infinite" else "64k"
    textures.update(face=f"refinedstorage:block/storage_block/{donor}_storage_block", particle="#face")
    pieces = []
    for key, low, high in (("tier", 0, 2), ("face", 2, 14), ("medium", 14, 16)):
        faces = {}
        for side in ("north", "south", "east", "west", "up", "down"):
            if (side == "up" and high < 16) or (side == "down" and low > 0):
                continue
            uv = [0, 0, 16, 16] if side in {"up", "down"} else [0, 16 - high, 16, 16 - low]
            faces[side] = {"texture": "#" + key, "cullface": side, "uv": uv}
        pieces.append({"from": [0, low, 0], "to": [16, high, 16], "faces": faces})
    return {"parent": "minecraft:block/block", "textures": textures, "elements": pieces}


_BADGES = {
    "ae2importexportcard:item/block_picker_card": ("ae2:item/basic_card", _BLOCK + "stone_bricks"),
    "ae2importexportcard:item/import_card": ("ae2:item/basic_card", _ITEM + "green_bundle"),
    "ae2importexportcard:item/export_card": ("ae2:item/basic_card", _ITEM + "orange_bundle"),
    "ae2netanalyser:item/network_analyser": ("ae2:item/wireless_terminal", "ae2:item/fluix_crystal"),
    "ae2netanalyser:item/tick_analyser": ("ae2:item/wireless_terminal", _BLOCK + "repeater"),
    "integrateddynamics:item/variable_transformer_input": ("ae2:item/logic_processor", _ITEM + "green_bundle"),
    "integrateddynamics:item/variable_transformer_output": ("ae2:item/logic_processor", _ITEM + "orange_bundle"),
    "integrateddynamics:item/logic_director": ("ae2:item/certus_quartz_wrench", "ae2:item/logic_processor"),
    "integrateddynamics:item/portable_logic_programmer": ("ae2:item/wireless_terminal", "ae2:item/logic_processor"),
    "integrateddynamics:item/proto_chorus": (_ITEM + "chorus_fruit", "integrateddynamics:item/menril_berries"),
    "integrateddynamics:item/enhancement_offset": ("ae2:item/advanced_card", _ITEM + "arrow"),
    "integratedterminals:item/terminal_storage_portable": ("ae2:item/wireless_terminal", _BLOCK + "barrel_top"),
    "integratedscripting:item/scripting_disk": ("refinedstorage:item/1k_storage_disk", _ITEM + "writable_book"),
}


def _machine(path, model, originals, protected):
    if not path.startswith("assets/integrateddynamics/models/block/"):
        return
    name = path.rsplit("/", 1)[1][:-5]
    base = name.removesuffix("_on")
    manual = re.fullmatch(r"squeezer(?:_top_[1-7]|_full)?", base)
    if not manual and base not in {"mechanical_drying_basin", "mechanical_squeezer"}:
        return
    parent = "assets/integrateddynamics/models/block/" + base + ".json"
    if parent in protected or parent not in originals:
        return
    pieces = deepcopy(originals[parent].get("elements", []))
    if not pieces or "loader" in model:
        return
    casing = "integrateddynamics:block/menril_planks" if manual else _BLOCK + "iron_block"
    signal = _BLOCK + ("redstone_lamp_on" if name.endswith("_on") else "redstone_lamp")
    textures = {"frame": casing, "particle": "#frame"}
    if model["textures"].get("particle") == "integrateddynamics:block/menril_log":
        textures["particle"] = "integrateddynamics:block/menril_log"
    for piece in pieces:
        low, high = piece["from"][1], piece["to"][1]
        if manual:
            key = "frame" if high > 2 else "boards"
            if key == "boards":
                textures["boards"] = "integrateddynamics:block/menril_log"
        elif base == "mechanical_squeezer":
            key = "signal" if piece.get("name") == "center" else "frame"
        else:
            key = "signal" if low == 12 or high <= 2 else "frame"
        if key == "signal":
            textures[key] = signal
        for face in piece["faces"].values():
            if face.get("texture") not in {"#side", "#y", "#texture"}:
                return
            face.update(texture="#" + key, uv=[0, 0, 16, 16])
    return dict(model, textures=textures, elements=pieces)


def generate(originals, covered, protected):
    result = {}
    prefixes = ("assets/integrated", "assets/refinedtypes/", "assets/refinedstorage_mekanism_integration/",
                "assets/ae2importexportcard/", "assets/ae2netanalyser/")
    for path, model in originals.items():
        if path in protected or not path.startswith(prefixes) or not path.endswith(".json") or "/models/" not in path:
            continue
        if not isinstance(model, dict) or "loader" in model:
            continue
        slots = model.get("textures")
        if not isinstance(slots, dict) or not slots or not all(isinstance(v, str) and ":" in v for v in slots.values()):
            continue
        namespace = path.split("/")[1]
        if any(not v.startswith(namespace + ":") for v in slots.values()):
            continue
        if set(model) != {"parent", "textures"}:
            updated = _machine(path, model, originals, protected)
        elif "/models/block/part_" in path or "/models/item/part_" in path:
            updated = _part(model, originals, protected)
        elif "/models/aspect/" in path and set(slots) == {"layer0"}:
            if model["parent"] not in ("item/generated", "builtin/generated") or slots["layer0"].count("/") < 2:
                continue
            updated = _aspect(slots["layer0"])
        elif namespace in {"refinedtypes", "refinedstorage_mekanism_integration"}:
            updated = _storage(path.rsplit("/", 1)[1][:-5], model)
        elif "/models/item/" in path and set(slots) == {"layer0"} and slots["layer0"] in _BADGES:
            if model["parent"] not in ("item/generated", "minecraft:item/generated", "cyclopscore:item/flat"):
                continue
            updated = _badge(*_BADGES[slots["layer0"]])
        elif (path == "assets/integratedscripting/models/block/scripting_drive.json"
              and set(slots) == {"top", "side", "front"} and model["parent"] == "block/orientable"):
            updated = dict(model, textures={"top": "ae2:block/drive/drive_top", "front": "ae2:block/drive/drive_front",
                                            "side": "integrateddynamics:block/menril_planks"})
        else:
            updated = _machine(path, model, originals, protected)
        if not updated:
            continue
        new = {_path(v) for v in updated["textures"].values() if ":" in v}
        removed = {_path(v) for v in slots.values()} - new
        if removed and removed.isdisjoint(covered) and removed.isdisjoint(protected) and new <= covered:
            result[path] = json.dumps(updated, separators=(",", ":")).encode("ascii")
    return result

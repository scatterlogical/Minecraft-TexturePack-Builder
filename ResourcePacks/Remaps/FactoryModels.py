"""Retain the machine mesh, culling, rotations, emissivity flags and state logic while rebinding faces."""

from copy import deepcopy
import json
import re


MC = "minecraft:block/"
MEK = "mekanism:block/"
IE = "immersiveengineering:block/"
ORI = "oritech:block/"
PNC = "pneumaticcraft:block/"
MI = "modern_industrialization:block/"
JD = "justdirethings:block/"
EIO = "enderio:block/"

# A packed machine skin cannot be used as a single replacement. Rebind existing mesh parts separately.
# Assign a function colour to each assembly while retaining the original dimensions and transforms.
PARTS = {
    "accelerator_controller": "cyan", "accelerator_motor": "orange", "accelerator_ring": "light_blue",
    "accelerator_sensor": "yellow", "advanced_augment_station": "blue", "arcane_augment_station": "purple",
    "simple_augment_station": "green", "block_destroyer_head": "red", "block_placer_head": "yellow",
    "block_fertilizer_head": "lime", "ceiling_light": "white", "charger_block": "orange",
    "creative_storage_block": "magenta", "destroyer_block": "red", "energy_pipe": "orange",
    "fluid_pipe": "blue", "item_pipe": "yellow", "item_pipe_motor": "orange", "item_filter_block": "green",
    "large_storage_block": "light_blue", "small_storage_block": "green", "particle_collector_block": "purple",
    "placer_block": "yellow", "fertilizer_block": "lime", "power_pole_block": "orange",
    "pump_trunk_block": "blue", "reactor_absorber_port": "cyan", "reactor_controller": "lime",
    "reactor_rod": "lime", "reactor_energy_port": "yellow", "reactor_fuel_port": "green",
    "reactor_heat_pipe": "orange", "reactor_redstone_port": "red", "reactor_reflector": "white",
    "reactor_vent": "light_gray", "superconductor": "purple", "tech_button": "red",
    "tech_lever": "gray", "tech_lever_on": "red", "machine_inventory_proxy_addon": "brown",
}
ADDONS = {
    "machine_acceptor": "yellow", "machine_burst": "orange", "machine_capacitor": "light_blue",
    "machine_efficiency": "green", "machine_fluid": "blue", "machine_hunter": "red",
    "machine_processing": "cyan", "machine_redstone": "red", "machine_silk_touch": "white",
    "machine_speed": "yellow", "machine_ultimate": "purple", "machine_yield": "lime",
    "steam_boiler": "brown", "quarry": "gray", "crop_filter": "lime",
}


def _path(sprite):
    return "assets/" + sprite.replace(":", "/textures/") + ".png"


def _role(stem, part, index):
    state = re.fullmatch(r"(.+)_addon_(on|off|powered)", stem)
    name = part.get("name", "").lower()
    if state and state[1] in ADDONS:
        # The original on/off pair must remain distinct even for unnamed Blockbench components.
        if name == "glass_case":
            return MC + "glass"
        if name == "base" or index == 0:
            return ORI + "machine_plating_block"
        if state[2] == "powered":
            return MC + "redstone_block"
        if state[2] == "on":
            return MC + (ADDONS[state[1]] + "_glazed_terracotta" if index % 2 else "sea_lantern")
        return MC + (ADDONS[state[1]] + "_concrete" if index % 2 else "gray_concrete")
    if stem not in PARTS:
        return
    if "screen" in name:
        return MEK + "models/digital_miner_screen_cmd"
    if "gold" in name:
        return MC + "gold_block"
    if "redstone" in name:
        return MC + "redstone_block"
    if "blade" in name or "screw" in name:
        return MC + "iron_block"
    if "cable" in name and "junction" not in name:
        return ORI + "carbon_plating_block"
    if name in ("base", "frame", "edge", "support", "panel", "plate", "sidewall", "frame_side", "rail"):
        return ORI + "machine_plating_block"
    if name in ("stator", "coil", "pipe", "transformerbox"):
        return MC + "copper_block"
    if name in ("page_left", "page_right"):
        return MC + "birch_planks"
    if name in ("table", "chest_like"):
        return MC + "spruce_planks"
    if stem == "ceiling_light":
        return MC + ("sea_lantern" if index else "iron_block")
    if stem in ("energy_pipe", "fluid_pipe", "item_pipe", "superconductor"):
        return ORI + "steel_block" if "frame" in name else MC + PARTS[stem] + "_concrete"
    if not name and index % 3 == 0 and stem not in ("tech_lever", "tech_lever_on", "reactor_rod"):
        return ORI + "iron_plating_block"
    return MC + PARTS[stem] + "_concrete"


def _part_material(sprite, part, index):
    if sprite.startswith(ORI):
        return _role(sprite[len(ORI):], part, index)
    if sprite.startswith("mekmm:block/large_machine/") and sprite.endswith("/base"):
        name = part.get("name", "").lower()
        if "glass" in name or "window" in name:
            return MC + "glass"
        if "cable" in name or "pipe" in name:
            return MEK + "block_steel"
        if "port" in name or "connector" in name:
            return MEK + "induction_port"
        if "coil" in name:
            return MC + "copper_block"
        if "base" in name or "bottom" in name:
            return MEK + "base/base_bottom"
        if "panel" in name or "cover" in name:
            return MEK + "boiler_casing"
        return MEK + "induction_casing"
    if sprite.startswith(JD + "raw_") and sprite.endswith("_ore"):
        ore = sprite[len(JD + "raw_"):-4]
        if ore in ("blazegold", "celestigem", "ferricore", "eclipsealloy"):
            return JD + ore + "_block"
        if ore in COAL:
            return COAL[ore]


COAL = {"coal_t1": MEK + "block_charcoal", "coal_t2": "chisel:block/solid_bricks/coal_block",
        "coal_t3": "chisel:block/ornate/coal_block", "coal_t4": "chisel:block/prism/coal_block"}


def _materials():
    pairs = {
        ORI + "biomass_block": MC + "dried_kelp_side",
        ORI + "plastic_block_top": MC + "quartz_block_top",
        ORI + "plastic_block_side": MC + "quartz_block_side",
        ORI + "energy_pipe_duct_block": MEK + "induction_port",
        ORI + "item_pipe_duct_block": IE + "metal_device/fluid_placer_side_out",
        ORI + "fluid_pipe_duct_block": MEK + "boiler_valve_input",
        ORI + "superconductor_duct_block": MEK + "induction_port_output",
        ORI + "reactor_cold_indicator_block": MC + "blue_concrete",
        ORI + "reactor_medium_indicator_block": MC + "yellow_concrete",
        ORI + "reactor_hot_indicator_block": MC + "red_concrete",
        ORI + "reactor_condenser": IE + "metal_decoration/radiator",
        ORI + "resource_node_redstone": MC + "redstone_ore",
        ORI + "machine_extender": IE + "metal_decoration/light_engineering",
        ORI + "machine_extender_off": IE + "metal_decoration/heavy_engineering",
        EIO + "end_steel_block": "chisel:block/plates/iron_block",
        EIO + "clear_glass": "chipped:block/glass/clear_leaded_glass",
        EIO + "farming_station_side": EIO + "machine_side",
        EIO + "vat_back": EIO + "machine_back",
        EIO + "void_chassis": ORI + "carbon_plating_block",
        EIO + "ensouled_chassis": EIO + "soul_machine_side",
        EIO + "item_conduit_in": EIO + "item_conduit_in_out_in",
        EIO + "item_conduit_out": EIO + "item_conduit_in_out_out",
        EIO + "vibrant_capacitor_bank": EIO + "vibrant_side",
        IE + "stone_decoration/concrete_reinforced": "chisel:block/encased_bricks/gray_concrete",
        IE + "stone_decoration/concrete_reinforced_tile": "chisel:block/tiles_medium/gray_concrete",
        IE + "metal_device/electromagnet": IE + "metal_decoration/coil_hv_side",
        IE + "metal_device/electromagnet_bottom": IE + "metal_decoration/coil_hv_top",
        IE + "metal_device/electromagnet_top": IE + "metal_decoration/coil_mv_top",
        IE + "wooden_decoration/basic_engineering": IE + "wooden_decoration/treated_wood_horizontal",
        IE + "metal_decoration/resonanz_engineering": IE + "metal_decoration/redstone_engineering",
        IE + "panzerglass": "quark:block/framed_glass",
        IE + "window_glass": MC + "glass",
        IE + "cushion": MC + "red_wool",
        IE + "wooden_device/machine_interface": IE + "wooden_device/barrel_side",
        IE + "wooden_device/machine_interface_back": IE + "metal_device/barrel_up_none",
        IE + "wooden_device/machine_interface_front": IE + "metal_device/fluid_pump_side_in",
        PNC + "generic/side_panel": EIO + "machine_side",
        PNC + "generic/bottom_panel": EIO + "machine_bottom",
        PNC + "pressure_chamber/reinforced_valve": PNC + "pressure_chamber/valve",
        PNC + "pressure_chamber/reinforced_valve_formed": PNC + "pressure_chamber/valve_formed",
        PNC + "pressure_chamber/window": "quark:block/framed_glass",
        PNC + "elevator_caller_front": PNC + "elevator_caller",
        PNC + "drone_interface_front": EIO + "wireless_charger_front",
        PNC + "drone_interface_front_on": EIO + "wireless_charger_front_active",
        PNC + "aerial_interface_front": EIO + "wired_charger_front",
        PNC + "aerial_interface_top": EIO + "machine_top",
        PNC + "programmable_controller_front": MEK + "models/digital_miner_screen_cmd",
        PNC + "programmable_controller_top": MEK + "induction_casing",
        PNC + "creative_compressed_iron_block": EIO + "creative_power",
        MI + "casings/steel_crate": "chisel:block/crate_dark/iron_block",
        MI + "casings/bricked_bronze": "chisel:block/solid_bricks/orange_concrete",
        MI + "casings/bricked_steel": "chisel:block/brick/iron_block",
        MI + "creative_storage_unit": EIO + "creative_capacitor_bank",
        MI + "fusion_chamber": MEK + "induction_casing",
        MI + "quartz_ore": MC + "nether_quartz_ore",
        "extended_industrialization:block/polished_silver_machine_casing": IE + "metal/storage_silver",
        "extended_industrialization:block/steel_plated_bricks": "chisel:block/plates/iron_block",
        "extended_industrialization:block/casings/large_steel_crate": "chisel:block/crate_light/iron_block",
        JD + "charcoal": MEK + "block_charcoal",
        JD + "droppert1_side": MC + "furnace_side",
        JD + "droppert1_top": MC + "dropper_front_vertical",
        JD + "time_crystal_cluster": MC + "amethyst_cluster",
        JD + "time_crystal_cluster_small": MC + "small_amethyst_bud",
        JD + "time_crystal_cluster_medium": MC + "medium_amethyst_bud",
        JD + "time_crystal_cluster_large": MC + "large_amethyst_bud",
    }
    for stem, material in (("metal_decoration/steel", "iron"), ("wooden_decoration/treated", "dark_oak"),
                           ("wooden_decoration/treated_framed", "spruce")):
        for shape in ("door_bottom", "door_top", "trapdoor"):
            name = (stem + "_" + shape).replace("framed_door_", "door_framed_")
            name = name.replace("framed_trapdoor", "trapdoor_framed")
            pairs[IE + name] = MC + material + "_" + shape
    for metal in ("aluminum", "steel"):
        prefix = IE + "metal_decoration/" + metal + "_scaffolding"
        pairs[prefix + "_open_sides"] = prefix + "_open"
        pairs[prefix + "_open_u"] = prefix + "_top_grate_top"
    for tier in range(1, 5):
        pairs[JD + f"coalblock_t{tier}"] = COAL[f"coal_t{tier}"]
    for machine, original in (("cnc_lathe", "precision_sawmill"), ("cnc_rolling_mill", "crusher"),
                              ("cnc_stamper", "combiner"), ("presser", "osmium_compressor"),
                              ("recycler", "enrichment_chamber")):
        pairs["mekmm:block/" + machine + "/front_active"] = MEK + original + "/front_active"
    pairs["mekmm:block/cnc_rolling_mill/side_active"] = MEK + "crusher/side_active"
    pairs["mekmm:block/presser/side_active"] = MEK + "osmium_compressor/left_active"
    for name, variant in (("painting", "advanced/injecting"), ("pigment_extracting", "basic/crushing")):
        pairs[f"mekmm:block/factory/{name}/{name}_factory_front_active"] = MEK + f"factory/{variant}/front_active"
    for tier in ("basic", "advanced", "elite", "ultimate"):
        pairs[f"mekmm:block/chemical_tank/{tier}_valve"] = MEK + f"models/chemical_tank_{tier}_valve"
    return pairs


def _screen(sprite):
    if not sprite.startswith("mekmm:block/large_machine/"):
        return
    return {
        "screen_cmd": MEK + "models/digital_miner_screen_cmd",
        "screen_logo": MEK + "models/digital_miner_screen_hello",
        "screen_off": MEK + "models/digital_miner_screen_blank",
        "light_off": MC + "gray_concrete", "light_on": MC + "sea_lantern",
        "coil_off": IE + "metal_decoration/coil_mv_side", "coil_on": MC + "magma",
        "rod": MEK + "block_steel",
    }.get(sprite.rsplit("/", 1)[-1])


def _active_front(model, covered, protected):
    front = model.get("textures", {}).get("north", "")
    if not isinstance(front, str) or not front.startswith(EIO) or not front.endswith("_front_active"):
        return
    base = front[:-7]
    if (_path(front) in covered or _path(front) in protected or _path(base) not in covered
            or set(model) != {"parent", "textures"} or set(model["textures"]) != {"north"}):
        return
    lamp = MC + ("redstone_lamp_on" if "smelter" in front or "generator" in front else "sea_lantern")
    if _path(lamp) not in covered:
        return
    # Keep the inactive parent's texture slots. Partition the active front into an uncut face plus a status strip.
    sides = {side: {"texture": "#" + side, "cullface": side} for side in ("south", "up", "down", "east", "west")}
    pieces = [{"from": [0, 0, 0], "to": [16, 16, 16], "faces": sides}]
    for y, high, key in ((0, 2, "indicator"), (2, 16, "north")):
        face = {"texture": "#" + key, "cullface": "north", "uv": [0, 0, 16, 16]}
        pieces.append({"from": [0, y, 0], "to": [16, high, 16], "faces": {"north": face}})
    return {"parent": model["parent"], "textures": {"indicator": lamp, "north": base}, "elements": pieces}


def _map_parts(model, key, sprite, covered, active):
    # Bind each inspected mesh face to its own material. Project by face dimensions instead of sampling tiny
    # arbitrary regions of an unrelated packed texture. Preserve mirrored UVs, rotation and emissive data.
    changed = []
    for index, part in enumerate(model.get("elements", [])):
        if not isinstance(part, dict) or "from" not in part or "to" not in part:
            return
        for side, face in part.get("faces", {}).items():
            if face.get("texture") != "#" + key:
                continue
            material = _part_material(sprite, part, index)
            if sprite == ORI + "reactor_rod":
                if part["to"][1] - part["from"][1] >= 10:
                    material = MC + ("lime_concrete" if active else "green_terracotta")
                else:
                    material = ORI + "iron_plating_block"
            if sprite == ORI + "tech_button" and active and index:
                material = MC + "redstone_block"
            if not material or _path(material) not in covered:
                return
            x, y, z = (abs(high - low) for low, high in zip(part["from"], part["to"]))
            w, h = (x, y) if side in ("north", "south") else (z, y) if side in ("east", "west") else (x, z)
            uv = face.get("uv", [0, 0, 16, 16])
            width = min(16, max(2, w))
            height = min(16, max(2, h))
            u = width * (0.5 if uv[2] >= uv[0] else -0.5)
            v = height * (0.5 if uv[3] >= uv[1] else -0.5)
            changed.append((face, material, [round(coord, 4) for coord in (8 - u, 8 - v, 8 + u, 8 + v)]))
    if not changed:
        return
    slots = model["textures"]
    slots[key] = changed[0][1]
    for face, material, uv in changed:
        slot = next((name for name, value in slots.items() if value == material), None)
        if slot is None:
            slot = "factory_" + str(len(slots))
            slots[slot] = material
        face.update(texture="#" + slot, uv=uv)
    if slots.get("particle") == sprite:
        slots["particle"] = "#" + key
    return True


def generate(originals, covered, protected):
    changes = {}
    direct = _materials()
    namespaces = {"oritech", "mekmm", "enderio", "justdirethings", "immersiveengineering", "pneumaticcraft",
                  "modern_industrialization", "extended_industrialization"}
    for path, original in originals.items():
        if path in protected or "/models/" not in path or path.split("/")[1] not in namespaces:
            continue
        if "loader" in original or not isinstance(original.get("textures"), dict):
            continue
        slots = original["textures"]
        if not all(isinstance(sprite, str) for sprite in slots.values()):
            continue
        model = None
        if path.startswith("assets/enderio/models/block/"):
            parent = original.get("parent", "")
            if not isinstance(parent, str):
                continue
            parent_path = "assets/" + parent.replace(":", "/models/") + ".json"
            layout = originals.get(parent_path, {})
            if layout.get("parent") == "minecraft:block/cube" and parent_path not in protected:
                model = _active_front(original, covered, protected)
        if model is None:
            model = deepcopy(original)
            for key, sprite in slots.items():
                if sprite.startswith("#") or _path(sprite) in protected or _path(sprite) in covered:
                    continue
                donor = direct.get(sprite) or _screen(sprite)
                if donor and _path(donor) in covered:
                    model["textures"][key] = donor
                elif key != "particle" and sprite.startswith((ORI, JD + "raw_", "mekmm:block/large_machine/")):
                    _map_parts(model, key, sprite, covered, path.endswith("_on.json"))
        if model != original:
            changes[path] = json.dumps(model, sort_keys=True, separators=(",", ":")).encode("ascii")
    return changes

"""Material bindings for the solid parts of Create vehicle models and their moving assemblies."""
from copy import deepcopy
import json
import re

from . import DetailModels

_MC = "minecraft:block/"
_CREATE = "create:block/"
_IRON = _CREATE + "industrial_iron_block"
_DARK = _CREATE + "dark_metal_block"
_BRASS = _CREATE + "brass_block"
_COPPER = _CREATE + "copper_plating"
_ANDESITE = _CREATE + "andesite_casing"
_RAIL = _CREATE + "railway_casing"
_BEARING = _CREATE + "mechanical_bearing_side"
_OFF = _CREATE + "copper_redstone_plate"
_ON = _OFF + "_powered"
_PURPLE = _MC + "purpur_block"
_BLUE = _MC + "light_blue_concrete"


def _group(table, material, keys):
    for key in keys.split():
        table[key] = material


def _bindings():
    tables = {}
    aero = tables["aeronautics"] = {
        "levitite": _MC + "end_stone", "pearlescent_levitite": _MC + "pearlescent_froglight_side",
        "propeller": _IRON, "propeller_wood": _MC + "spruce_planks", "smart_propeller": _BRASS,
        "custom_break_particles/propeller": _IRON, "propeller_bearing": _BEARING,
        "gyroscopic_propeller_bearing": _CREATE + "clockwork_bearing_side",
        "mounted_potato_cannon/mounted_potato_cannon_1": _COPPER,
        "mounted_potato_cannon/mounted_potato_cannon_2": _MC + "stripped_spruce_log",
    }
    _group(aero, _IRON, "steam_vent/steam_vent_base")
    _group(aero, _BRASS, "steam_vent/steam_vent_head_brass")
    _group(aero, _MC + "iron_block", "steam_vent/steam_vent_head")

    controls = tables["aeroworks"] = {
        "controls/consoles/control_stand": _ANDESITE, "controls/consoles/controldesk": _CREATE + "brass_casing",
        "controls/joystick/joystick": _DARK, "controls/lever/copper_arm": _COPPER,
        "controls/lever/lever": _MC + "stripped_spruce_log", "controls/pedal/pedal": _IRON,
        "controls/throttle/copper/arm": _COPPER, "controls/throttle/copper/quadrant": _CREATE + "copper_casing",
        "controls/throttle/copper/quadrant_side": _COPPER, "controls/yoke/copper/arm": _COPPER,
        "controls/yoke/copper/handle": _DARK, "controls/yoke/yoke": _MC + "stripped_dark_oak_log",
        "joystick/brass/antenna": _IRON, "joystick/brass/block": _CREATE + "brass_casing",
        "joystick/brass/handle": _MC + "polished_blackstone", "joystick/brass/handle_stand": _BRASS,
        "gyroscope/block": _CREATE + "brass_gearbox",
    }
    for prefix in ("controls/throttle/", "controls/throttle/copper/"):
        for code, dye in (("b", "blue"), ("g", "green"), ("r", "red"), ("o", "orange")):
            controls[prefix + "handle_" + code] = _MC + dye + "_concrete"

    tables["create_submarine"] = {
        "ballast/above": _CREATE + "fluid_tank_top", "ballast/ballast_all": _CREATE + "fluid_tank",
        "ballast/below": _CREATE + "copper_underside", "bottom_pipe": _COPPER,
        "barometer/barometer_frame": _BRASS, "command_sub/base_master": _CREATE + "brass_casing",
        "decompression_chamber/decompression_chamber": _CREATE + "industrial_iron_block",
        "decompression_chamber/decompression_chamber_out": _CREATE + "fan_side",
        "custom_break_particles/propeller": _COPPER, "propeller": _COPPER, "arresting_hook/arresting_hook_0": _IRON,
        "pump_controller/pump_base": _CREATE + "copper_casing", "pump_controller/pump_base_seized": _RAIL,
        "pump_controller/pump_underside": _CREATE + "copper_underside",
        "pump_controller/pump_underside_seized": _MC + "weathered_copper",
        "rockcutting_base": _CREATE + "mechanical_saw_top", "sonar/sonar_base": _RAIL,
        "sonar/sonar_pillar": _BRASS, "sonar/sonar_plate": _COPPER, "sonar/sonar_a": _IRON,
        "steel_cable/connector_steel_knot": _IRON, "steel_cable_particle": _DARK, "steel_cable": _DARK,
        "submarine_propeller/2x2_base": _IRON, "submarine_propeller/3x3_base": _IRON,
        "water_thruster": _CREATE + "fan_casing", "oxygene_diffuser": _CREATE + "fan_side",
    }
    tables["offroad"] = {
        "borehead_bearing_bottom": _CREATE + "gearbox_top", "borehead_bearing_gearbox": _CREATE + "gearbox",
        "borehead_bearing_side": _BEARING, "custom_break_particles/suspension_mount": _IRON,
        "suspension_0": _IRON, "suspension_1": _DARK, "rockcutting_base": _CREATE + "mechanical_saw_top",
    }
    sim = tables["simulated"] = {
        "absorber/absorber": _IRON, "analog_transmission/block_inside_off": _DARK,
        "analog_transmission/block_inside_on": _BRASS, "analog_transmission/block_off": _CREATE + "gearshift_off",
        "analog_transmission/block_on": _CREATE + "gearshift_on", "auger_shaft/extended_side": _IRON,
        "directional_gearshift/differential_interior": _DARK, "custom_break_particles/winch_2": _IRON,
        "directional_gearshift/differential_powered": _CREATE + "gearshift_on",
        "directional_gearshift/differential_unpowered": _CREATE + "gearshift_off",
        "dock": _RAIL, "dock_2": _IRON, "dock_powered": _CREATE + "gearshift_on",
        "handle/iron_handle": _IRON, "laser_pointer/laser_pointer": _BRASS,
        "optical_sensor/optical_sensor_bottom": _RAIL, "paddle": _MC + "oak_planks",
        "redstone_inductor/spool": _COPPER, "redstone_magnet/redstone_magnet_particle": _IRON,
        "spring/large_spring_end": _IRON, "spring/small_spring_end": _IRON, "spring/spring_end": _IRON,
        "swivel_bearing": _BEARING, "torsion_spring": _IRON, "torsion_spring_inside": _DARK,
        "throttle_lever/throttle_lever_0": _BRASS,
    }
    _group(sim, _OFF, "auger_shaft/auger_redstone_off redstone_accumulator/diode_off")
    _group(sim, _ON, "auger_shaft/auger_redstone_on redstone_accumulator/diode")
    prop = tables["createpropulsion"] = {
        "cable_block": _DARK, "cable_hub": _CREATE + "gearbox", "cable_relay_block": _CREATE + "copper_gearbox",
        "advanced_tilt_adapter": _CREATE + "brass_casing", "tilt_adapter": _ANDESITE,
        "platinum_casing": _MC + "iron_block", "reaction_wheel": _BEARING, "stirling": _CREATE + "copper_casing",
        "wing": _MC + "white_wool", "tempered_wing": _IRON, "solid_burner_side": _MC + "blast_furnace_side",
        "solid_burner_top": _MC + "blast_furnace_top", "redstone_converter_on": _ON,
        "redstone_converter_off": _OFF,
    }
    _group(prop, _PURPLE, "creative_thruster creative_vector_thruster creative_thruster_multiblock_2x2x2 "
                         "creative_thruster_multiblock_3x3x3")
    _group(prop, _BLUE, "ion_thruster stuff/2x2x2_ion_thruster stuff/3x3x3_ion_truster")
    _group(prop, _IRON, "thruster thruster_multiblock_2x2x2 thruster_multiblock_3x3x3 vector_thruster")
    _group(prop, _COPPER, "liquid_vector_thruster liquid_burner")
    thrust = tables["createthrusters"] = {
        "advanced_data_link/advanced_data_link_base": _CREATE + "brass_casing", "advanced_display_back": _DARK,
        "aileron_bearing/body": _IRON, "aileron_bearing/heads": _BRASS, "aileron_bearing/swivel_bearing": _BEARING,
        "andesite_cable/cable": _CREATE + "andesite_block", "axis": _CREATE + "axis",
        "blackstone-alloy": _MC + "polished_blackstone", "blackstone_casing": _RAIL,
        "claw/claw_base_powered": _ON, "claw/claw_base_unpowered": _OFF, "claw/claw_part": _IRON,
        "creative_rcsthruster": _PURPLE, "rcsthruster": _IRON, "diagnostic_tablet/back": _DARK,
        "fuel_oxidizer/fuel_oxidizer_scoop": _IRON, "gyroscopic_propeller_bearing": _BEARING,
        "industrial_motor/motor_terminal_on": _ON, "industrial_motor/motor_terminal_off": _OFF,
        "joystick_handle": _DARK, "rope_knot": _MC + "stripped_spruce_log",
        "ship_docking_connector/dock": _RAIL, "ship_docking_connector/dock_2": _IRON,
        "ship_port": _CREATE + "brass_casing", "thruster_bearing/metal_bearing_plate": _IRON,
        "thruster_bearing/propeller_bearing": _BEARING, "thruster_bearing/swivel_bearing": _BEARING,
        "universal_display_adaptor/universal_display_adapter_arm": _BRASS,
        "universal_display_adaptor/universal_display_adapter_core": _ANDESITE, "vector_bearing": _BEARING,
    }
    for role, base in (("thruster_fluid", _COPPER), ("thruster_solid", _IRON), ("truncated_thruster", _RAIL)):
        thrust["thruster/" + role + "_unpowered"] = base
        thrust["thruster/" + role + "_powered"] = base
    _group(thrust, _BLUE, "thruster/ion_engine thruster/ion_engine_powered")
    tables["simulatedcoasters"] = {
        "coaster_anchor/anchor_shaft_casing_front": _CREATE + "gearbox_top",
        "coaster_anchor/track_anchorpoint_nub": _IRON, "coaster_cart/bearing_base_bottom": _RAIL,
        "coaster_cart/bearing_base_side": _CREATE + "railway_casing_side", "coaster_cart/bearing_side": _BEARING,
        "coaster_track/track_anchorpoint_connection": _IRON, "coaster_track/track_anchorpoint_connection_side": _DARK,
        "coaster_track/track_anchorpoint_girder_chainlift": _CREATE + "encased_chain_drive",
        "rivet/rivet": _IRON, "balloon/red_balloon": _MC + "red_wool",
    }
    tables["coastersengineered"] = {
        "coaster_casing": _RAIL, "coaster_casing_side": _CREATE + "railway_casing_side",
        "coaster_observer": _MC + "observer_back", "coaster_observer_powered": _MC + "observer_back_on",
        "coaster_observer_bottom": _MC + "observer_top", "coaster_observer_top": _MC + "observer_front",
        "linear_motor_fin": _IRON, "linear_motor_fin_powered": _MC + "redstone_block",
        "splashdown_scoop": _CREATE + "industrial_iron_block_top",
    }
    tables["coasterfins"] = {
        "coaster_fin_blue": _MC + "blue_concrete", "coaster_fin_red": _MC + "red_concrete",
        "coaster_fin_edge": _IRON, "coaster_fin_frame": _DARK, "coaster_sensor_bottom": _RAIL,
        "coaster_sensor_plate": _MC + "gold_block", "coaster_sensor_side": _IRON,
        "coaster_sensor_top": _CREATE + "depot_top", "fog_machine_heater": _MC + "blast_furnace_side",
        "fog_machine_nozzle": _IRON, "fog_machine_side": _ANDESITE, "fog_machine_tank": _CREATE + "fluid_tank",
        "fog_machine_vent": _CREATE + "fan_side",
    }
    return {ns + ":block/" + key: material for ns, table in tables.items() for key, material in table.items()}


_BINDINGS = _bindings()


def _upgrade(role, level):
    materials = {"haunting": "soul_soil", "smoking": "smoker_front", "smelting": "furnace_front",
                 "propulsion": "blast_furnace_front"}
    marks = {"haunting": "cyan_concrete", "smoking": "light_gray_concrete",
             "smelting": "orange_concrete", "propulsion": "lime_concrete"}
    base = DetailModels._box("frame", 1, 1, 6, 15, 15, 10)
    screen = DetailModels._box("symbol", 3, 5, 5.5, 13, 14, 6)
    screen["faces"]["north"]["uv"] = [0, 0, 16, 16]
    parts = [base, screen, DetailModels._box("panel", 2, 2, 5.5, 14, 4, 6)]
    for i in range(level):
        x = 3 + 2.75 * i
        parts.append(DetailModels._box("mark", x, 2.25, 5, x + 1.75, 3.75, 5.5))
    return DetailModels._model({"frame": _BRASS, "panel": _DARK, "symbol": _MC + materials[role],
                                "mark": _MC + marks[role]}, parts)


def _track(finished):
    parts = [DetailModels._box("sleeper", 1, 5, z, 15, 7, z + 2) for z in (1, 7, 13)]
    parts.append(DetailModels._box("rail", 3, 7, 0, 5, 9, 16))
    if finished:
        parts.append(DetailModels._box("rail", 11, 7, 0, 13, 9, 16))
    return DetailModels._model({"rail": _IRON, "sleeper": _RAIL}, parts)


def _item(layer):
    match = re.fullmatch(r"createthrusters:item/(?:processing_upgrade_(\w+)_t|upgrade_propulsion_)([1-4])", layer)
    if match and match[1] in (None, "smoking", "smelting", "haunting"):
        return _upgrade(match[1] or "propulsion", int(match[2]))
    if layer in ("simulatedcoasters:item/coaster_track", "simulatedcoasters:item/incomplete_coaster_track"):
        return _track("incomplete" not in layer)
    if layer == "simulatedcoasters:item/rivet":
        return DetailModels._model({"cap": _IRON, "pin": _DARK},
                                   [DetailModels._box("cap", 4, 11, 4, 12, 14, 12),
                                    DetailModels._box("pin", 6, 1, 6, 10, 11, 10)])
    if layer == "simulatedcoasters:item/red_balloon":
        return DetailModels._model({"balloon": _MC + "red_wool", "cord": _MC + "brown_wool"},
                                   [DetailModels._box("balloon", 3, 6, 3, 13, 15, 13),
                                    DetailModels._box("balloon", 5, 4, 5, 11, 6, 11),
                                    DetailModels._box("cord", 7.5, 0, 7.5, 8.5, 4, 8.5)])


def _uv(element, side):
    # Packed part sheets do not use the donor's scale. Centre a crop at one texture unit per model unit.
    spans = [min(16, max(0.5, abs(a - b))) for a, b in zip(element["from"], element["to"])]
    width = spans[2] if side in ("east", "west") else spans[0]
    height = spans[2] if side in ("up", "down") else spans[1]
    return [round(v, 4) for v in (8 - width / 2, 8 - height / 2, 8 + width / 2, 8 + height / 2)]


def _nozzle(model, component, powered, reverse):
    # The originals draw the inside using a reversed cuboid. A solid sheet would seal the exhaust.
    # Replace both layers with a real, hollow rim and a recessed throat on the original axis.
    x, y, z = component["from"]
    right, top, back = component["to"]
    if not (right - x > 3 and top - y > 3 and back - z > 2) or component.get("rotation", {}).get("angle", 0):
        return False
    model["textures"].update(rim=_BRASS if powered else _IRON, throat=_MC + "shroomlight" if powered else _DARK)
    inserts = [
        DetailModels._box("rim", x, y, z, right, y + 1, back),
        DetailModels._box("rim", x, top - 1, z, right, top, back),
        DetailModels._box("rim", x, y + 1, z, x + 1, top - 1, back),
        DetailModels._box("rim", right - 1, y + 1, z, right, top - 1, back),
    ]
    throat = back - 1.5 if reverse else z + 0.5
    inserts.append(DetailModels._box("throat", x + 1, y + 1, throat, right - 1, top - 1, throat + 1))
    for piece in inserts:
        for side, face in piece["faces"].items():
            face["uv"] = _uv(piece, side)
        model["elements"].append(piece)
    return True


def _material(name):
    if "copper" in name:
        return _COPPER
    if "brass" in name or name in ("band", "connector", "struts"):
        return _BRASS
    if name in ("flap", "tiptop", "nozzle", "axis", "rod", "handle", "axle", "shaft"):
        return _IRON
    if name in ("nozzle_inner", "nozzle_interior", "inside_tip", "exhaust", "metal2"):
        return _DARK
    return None


def _bind(doc, path, swaps):
    model = deepcopy(doc)
    model["textures"].update(swaps)
    elements = model.get("elements", [])
    names = {e.get("name"): e for e in elements}
    if "nozzle" in names and ("nozzle_interior" in names or "nozzle_inner" in names):
        if not path.startswith(("assets/createthrusters/models/block/thruster/", "assets/createpropulsion/models/")):
            return None
        removed = {"nozzle", "nozzle_interior", "nozzle_inner", "rear_ring"}
        model["elements"] = [e for e in elements if e.get("name") not in removed]
        if not _nozzle(model, names["nozzle"], "_powered" in path, "nozzle_interior" in names):
            return None
    for element in model.get("elements", []):
        name = str(element.get("name", "")).lower()
        accent = _material(name)
        for side, face in element.get("faces", {}).items():
            slot = face.get("texture", "")[1:]
            if slot not in swaps:
                continue
            if any(a == b for a, b in zip(element["from"], element["to"])):
                return None
            if "tintindex" in face or face.get("neoforge_data"):
                return None
            face["uv"] = _uv(element, side)
            if accent and accent != swaps[slot] and len(elements) > 1:
                key = "flight_" + accent.rsplit("/", 1)[-1]
                model["textures"][key] = accent
                face["texture"] = "#" + key
    return model


def generate(originals, covered, protected):
    """Override only known solid bindings. Leave custom loaders, planes, effects and live gauges intact."""
    result = {}
    families = tuple("assets/" + name + "/models/" for name in sorted({k.split(":")[0] for k in _BINDINGS}))
    for path, doc in originals.items():
        if path in protected or not path.startswith(families) or "loader" in doc or "porting_lib:loader" in doc:
            continue
        textures = doc.get("textures", {})
        if not isinstance(textures, dict) or not all(isinstance(t, str) for t in textures.values()):
            continue
        if "block/redstone_torch_off" in textures.values():
            continue
        if "layer0" in textures:
            if set(textures) != {"layer0"} or doc.get("parent") not in ("item/generated", "minecraft:item/generated"):
                continue
            original = DetailModels._png(textures["layer0"])
            if original in covered or original in protected:
                continue
            model = _item(textures["layer0"])
            if not model or "overrides" in doc:
                continue
            model["display"] = {"gui": {"rotation": [20, 210, 0], "scale": [0.8] * 3}}
        else:
            if "focused_engine" in path or "ship_coupler" in path or "laser" in path:
                continue
            swaps = {key: _BINDINGS[value] for key, value in textures.items() if value in _BINDINGS
                     and DetailModels._png(value) not in covered and DetailModels._png(value) not in protected}
            if not swaps:
                continue
            model = _bind(doc, path, swaps)
            if not model:
                continue
        introduced = set(model["textures"].values()) - set(textures.values())
        if all(DetailModels._png(t) in covered for t in introduced if not t.startswith("#")):
            result[path] = json.dumps(model, sort_keys=True, separators=(",", ":")).encode("ascii")
    return result

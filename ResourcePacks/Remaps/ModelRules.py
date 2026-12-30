"""Apply shape-specific generators only after the original sprite selection is final."""
import json

from . import ModelAudit
from . import ChipModels
from . import DecorModels
from . import DetailModels
from . import FactoryModels
from . import FlightModels
from . import FusionModels
from . import GearModels
from . import GroveModels
from . import PondModels
from . import RealmModels
from . import TechModels
from . import WildModels
from . import WorkshopModels
from . import SystemsModels

RULES = (
    ChipModels,
    DecorModels,
    DetailModels,
    FactoryModels,
    FlightModels,
    FusionModels,
    GearModels,
    GroveModels,
    PondModels,
    RealmModels,
    TechModels,
    WildModels,
    WorkshopModels,
    SystemsModels,
)


def generate(originals, covered, sources, overrides, plain, flat_fusion, mod_assets):
    protected = set(sources) | set(overrides)
    output, counts = {}, {}
    for module in RULES:
        extra = {"flat_models": plain} if flat_fusion and module is FusionModels else {}
        proposals = module.generate(originals, covered, protected, **extra)
        count = 0
        for name, content in sorted(proposals.items()):
            if name in protected or not ModelAudit.relevant(name):
                raise ValueError(f"Model conflict or invalid output: {name}")
            model = json.loads(content)
            if not isinstance(model, dict):
                raise ValueError(f"Invalid model: {name}")
            for value in ModelAudit.textures(model).values():
                sprite = ModelAudit.resource(value)
                if sprite and sprite not in mod_assets and sprite not in sources and sprite not in covered:
                    raise ValueError(f"Unresolved sprite in {name}: {value}")
            output[name] = content
            count += 1
        protected.update(proposals)
        counts[module.__name__.split(".")[-1]] = count
    return output, counts

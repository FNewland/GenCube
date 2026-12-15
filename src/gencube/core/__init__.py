"""GenCube shared core: part records, pin and port model, backbone profiles,
adapter builds, unit protocols, mission baseline, the two data tiers and the
stack conflict checker.

This package depends only on pydantic, pyyaml and jsonschema, and on nothing else
in GenCube, so that other projects can import it on its own.
"""

from . import vocab
from .adapter import AdapterBuild
from .check import Finding, StackCheckResult, check_boards, check_stack, format_result, proposal_to_build, supply_state
from .completeness import (
    DesignCompleteness,
    PartStatus,
    design_completeness,
    format_design,
    format_status,
    import_overlay,
    part_status,
    template_for,
)
from .errors import DataError, GencubeError, RefError, TierError
from .i18n import t
from .io import MODELS, dump_model, load_file, read_yaml, validate, write_yaml
from .mission import MissionProject, PayloadContract, StackList
from .options import apply_options
from .part import PartRecord, PinAssignment, slugify, stack_pin_names
from .profile import BackboneProfile, PortClassTable
from .protocol import UnitProtocol
from .schemas import export_schemas, json_schema
from .store import Catalogue, PrivateStore, assert_public, find_repo_root, private_values
from .values import Provenance, Range, Source, Value, local

__all__ = [
    "AdapterBuild", "BackboneProfile", "Catalogue", "DataError", "DesignCompleteness", "Finding", "GencubeError",
    "MODELS", "MissionProject", "PartRecord", "PartStatus", "PayloadContract", "PinAssignment", "PortClassTable",
    "PrivateStore", "Provenance", "Range", "RefError", "Source", "StackCheckResult", "StackList", "TierError",
    "UnitProtocol", "Value", "apply_options", "assert_public", "check_boards", "check_stack", "design_completeness",
    "dump_model", "export_schemas", "find_repo_root", "format_design", "format_result", "format_status",
    "import_overlay", "json_schema", "load_file", "local", "part_status", "private_values", "proposal_to_build", "read_yaml", "slugify",
    "stack_pin_names", "t", "template_for", "validate", "vocab", "write_yaml",
]

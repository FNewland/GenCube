"""GenCube configurator: from a MissionProject and the catalogue to a checked design.

``configure()`` resolves the parts, plans the stacks, runs the core stack check, proposes
adapter builds, allocates bus addresses, plans harnesses, rolls up mass, centre of gravity
and power, checks thermal and grounding classes, flags export status and reports whether
the design is complete. ``adapter_families()`` finds boards that can share one adapter
build. ``new_part_template()`` and ``check_part()`` are the custom-part workflow.

The package depends on ``gencube.core`` only.
"""

from .custom import check_part, new_part_template
from .design import Design, Parameters, configure
from .families import adapter_families
from .formfactor import FormFactor, load_form_factor
from .render import to_markdown, to_yaml

__all__ = [
    "Design", "FormFactor", "Parameters", "adapter_families", "check_part", "configure", "load_form_factor",
    "new_part_template", "to_markdown", "to_yaml",
]

"""GenCube generators: budgets, electrical ICD and harness list, test campaign and launch package.

Every document is produced from a resolved design in English and French, as Markdown plus one
machine-readable YAML file. The documents are drafts built on analysis: the platform is qualified only
when a qualification unit has been built and tested.
"""

from .build import DOCUMENTS, build_all, generate

__all__ = ["DOCUMENTS", "build_all", "generate"]

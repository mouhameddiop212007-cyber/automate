"""Vérifie que chaque exemple de la documentation PDF s'exécute.

Les exemples sont lus dans docs/documentation.md (la source du PDF) :
un exemple qui casse fait échouer la suite de tests.
"""

import importlib.util
import sys
from pathlib import Path

import pytest

DOCS = Path(__file__).resolve().parent.parent / "docs"
_spec = importlib.util.spec_from_file_location(
    "build_pdf", DOCS / "build_pdf.py"
)
assert _spec is not None and _spec.loader is not None
build_pdf = importlib.util.module_from_spec(_spec)
sys.modules["build_pdf"] = build_pdf
_spec.loader.exec_module(build_pdf)

EXAMPLES = build_pdf.extract_examples(
    (DOCS / "documentation.md").read_text(encoding="utf-8")
)


def test_la_documentation_contient_des_exemples() -> None:
    assert len(EXAMPLES) > 50


@pytest.mark.parametrize(
    "code", EXAMPLES, ids=[f"exemple_{i}" for i in range(1, len(EXAMPLES) + 1)]
)
def test_exemple_de_la_documentation(code: str) -> None:
    for module in build_pdf.required_modules(code):
        pytest.importorskip(module)
    build_pdf.run_example(code)

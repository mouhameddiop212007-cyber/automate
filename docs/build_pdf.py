"""Génère la documentation PDF à partir de docs/documentation.md.

Chaque bloc ```python du document est un exemple autonome : il est
exécuté dans un espace de noms vierge (et un dossier temporaire), et sa
sortie réelle est insérée juste après lui. Les sorties affichées dans le
PDF sont donc toujours exactes. Le PDF est ensuite produit par pandoc
(moteur xelatex).

Usage :
    python docs/build_pdf.py
"""

import contextlib
import io
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import List

DOCS = Path(__file__).resolve().parent
SOURCE = DOCS / "documentation.md"
BUILD = DOCS / "_build"
OUTPUT = DOCS / "documentation_automata_extensions.pdf"

BLOCK = re.compile(r"```python\n(.*?)```", re.S)
REQUIRES = re.compile(r"^# requiert : (\S+)", re.M)


def extract_examples(text: str) -> List[str]:
    """Code de chaque bloc ```python du document, dans l'ordre."""
    return BLOCK.findall(text)


def required_modules(code: str) -> List[str]:
    """Modules facultatifs déclarés par `# requiert : module`."""
    return REQUIRES.findall(code)


def run_example(code: str) -> str:
    """Exécute un exemple dans un espace de noms et un dossier vierges ;
    renvoie ce qu'il a affiché. Une exception est propagée."""
    out = io.StringIO()
    previous = os.getcwd()
    with tempfile.TemporaryDirectory() as tmp:
        os.chdir(tmp)
        try:
            with contextlib.redirect_stdout(out):
                exec(compile(code, "<exemple>", "exec"), {"__name__": "ex"})
        finally:
            os.chdir(previous)
    return out.getvalue()


def execute_document(text: str) -> str:
    """Le document, avec la sortie de chaque exemple insérée après lui."""
    count = 0

    def add_output(match: "re.Match[str]") -> str:
        nonlocal count
        count += 1
        code = match.group(1)
        try:
            output = run_example(code)
        except Exception as exc:
            raise SystemExit(
                f"L'exemple n°{count} a échoué : {exc!r}\n\n{code}"
            )
        block = match.group(0)
        if output.strip():
            block += "\n\n*Sortie :*\n\n```text\n" + output.rstrip() + "\n```"
        return block

    result = BLOCK.sub(add_output, text)
    print(f"{count} exemples exécutés sans erreur.")
    return result


def main() -> None:
    BUILD.mkdir(exist_ok=True)
    executed = BUILD / "documentation_executee.md"
    executed.write_text(
        execute_document(SOURCE.read_text(encoding="utf-8")),
        encoding="utf-8",
    )
    subprocess.run(
        [
            "pandoc",
            str(executed),
            "-o",
            str(OUTPUT),
            "--pdf-engine=xelatex",
            "--toc",
            "--toc-depth=2",
            "--number-sections",
            "--syntax-highlighting=tango",
        ],
        check=True,
    )
    print(f"PDF généré : {OUTPUT.relative_to(DOCS.parent)}")


if __name__ == "__main__":
    sys.path.insert(0, str(DOCS.parent))
    main()

import os
import difflib
from rich.console import Console
from rich.syntax import Syntax

console = Console()

def print_diff(original: str, corrected: str, filename: str):
    """
    Pretty-print unified diff between two code versions.
    """
    diff = difflib.unified_diff(
        original.splitlines(),
        corrected.splitlines(),
        fromfile=f"original/{filename}",
        tofile=f"fixed/{filename}",
        lineterm=""
    )
    diff_text = "\n".join(diff)
    console.rule("[bold cyan]🧠 Proposed Code Changes")
    if diff_text.strip():
        console.print(Syntax(diff_text, "diff", theme="monokai", line_numbers=False))
    else:
        console.print("[green]No visible changes detected.[/green]")


def safe_save(content: str, filename: str) -> str:
    """
    Saves corrected code safely under 'fixed_' prefix.
    """
    fixed_filename = f"fixed_{os.path.basename(filename)}"
    with open(fixed_filename, "w", encoding="utf-8") as f:
        f.write(content)
    return fixed_filename

"""Build the text-only Claude distribution in a new directory."""

import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PLUGIN = Path("plugins/altertable")
MANIFEST = PLUGIN / ".claude-plugin/plugin.json"


def build(output: Path) -> None:
    output.mkdir(parents=True)
    files = [
        Path(".claude-plugin/marketplace.json"),
        PLUGIN / ".mcp.json",
        PLUGIN / "LICENSE",
        PLUGIN / "README.md",
    ]
    files.extend(path.relative_to(ROOT) for path in (ROOT / PLUGIN / "skills").rglob("*.md"))
    for path in files:
        source = ROOT / path
        if source.is_symlink():
            raise ValueError(f"Expected a regular file: {path}")
        target = output / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(source.read_text(encoding="utf-8"), encoding="utf-8")

    manifest = json.loads((ROOT / MANIFEST).read_text(encoding="utf-8"))
    manifest.pop("icon", None)
    (output / MANIFEST).parent.mkdir(parents=True)
    (output / MANIFEST).write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    build(parser.parse_args().output)

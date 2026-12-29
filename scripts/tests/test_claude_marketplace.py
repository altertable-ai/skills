import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PLUGIN = Path("plugins/altertable")
MANIFEST = PLUGIN / ".claude-plugin/plugin.json"
MARKETPLACE = Path(".claude-plugin/marketplace.json")


def test_claude_marketplace_ships_only_text_and_preserves_the_plugin(tmp_path):
    output = tmp_path / "marketplace"
    subprocess.run(
        [sys.executable, ROOT / "scripts/build-claude-marketplace.py", output],
        check=True,
    )

    marketplace = json.loads((output / MARKETPLACE).read_text())
    assert output / marketplace["plugins"][0]["source"] == output / PLUGIN
    source = json.loads((ROOT / MANIFEST).read_text())
    source.pop("icon")
    assert json.loads((output / MANIFEST).read_text()) == source

    files = {path.relative_to(output) for path in output.rglob("*") if path.is_file()}
    expected = {MARKETPLACE, PLUGIN / ".mcp.json", PLUGIN / "LICENSE", PLUGIN / "README.md"}
    expected.update(path.relative_to(ROOT) for path in (ROOT / PLUGIN / "skills").rglob("*.md"))
    assert files == expected | {MANIFEST}
    for path in expected:
        assert (output / path).read_bytes() == (ROOT / path).read_bytes()

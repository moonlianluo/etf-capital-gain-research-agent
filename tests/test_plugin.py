import json
from pathlib import Path
from zipfile import ZipFile

from scripts.build_plugin_zip import build_plugin_zip


ROOT = Path(__file__).resolve().parents[1]
PLUGIN = ROOT / "plugins" / "etf-distribution-research"


def test_plugin_manifest_and_marketplace_paths_exist():
    manifest = json.loads((PLUGIN / "plugin.json").read_text(encoding="utf-8"))
    assert manifest["name"] == "etf-distribution-research"
    marketplace = json.loads((ROOT / ".agents" / "plugins" / "marketplace.json").read_text(encoding="utf-8"))
    assert marketplace["plugins"][0]["source"]["path"] == "./plugins/etf-distribution-research"
    assert (PLUGIN / "skills" / "research-etf-distributions" / "SKILL.md").is_file()


def test_plugin_zip_has_manifest_at_root():
    output = build_plugin_zip(ROOT, ROOT / ".tmp" / "plugin-test.zip")
    with ZipFile(output) as archive:
        names = set(archive.namelist())
    assert "plugin.json" in names
    assert "skills/research-etf-distributions/SKILL.md" in names
    assert ".codex-plugin/plugin.json" in names

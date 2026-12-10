from __future__ import annotations

from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile


def build_plugin_zip(root: Path, output: Path) -> Path:
    plugin = root / "plugins" / "etf-distribution-research"
    if not (plugin / "plugin.json").is_file():
        raise FileNotFoundError("Plugin manifest is missing")
    output.parent.mkdir(parents=True, exist_ok=True)
    with ZipFile(output, "w", ZIP_DEFLATED) as archive:
        for path in sorted(plugin.rglob("*")):
            if path.is_file():
                archive.write(path, path.relative_to(plugin).as_posix())
    return output


if __name__ == "__main__":
    project_root = Path(__file__).resolve().parents[1]
    result = build_plugin_zip(project_root, project_root / "dist" / "etf-distribution-research-plugin.zip")
    print(result)

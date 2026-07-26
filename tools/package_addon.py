"""Create conservative Bedrock archives: deflated MCPACKs, stored in one MCADDON."""
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZIP_STORED, ZipFile
import json
import sys


def pack_folder(source: Path, output: Path) -> None:
    with ZipFile(output, "w", ZIP_DEFLATED, compresslevel=9) as archive:
        for path in sorted(p for p in source.rglob("*") if p.is_file()):
            archive.write(path, path.relative_to(source).as_posix())

def validate_addon(path: Path) -> None:
    with ZipFile(path) as addon:
        names=addon.namelist()
        expected={"Cursefall-Behavior.mcpack","Cursefall-Resources.mcpack"}
        missing=expected-set(names)
        if missing:
            raise SystemExit(f"Missing nested pack(s): {', '.join(sorted(missing))}")
        for info in addon.infolist():
            if info.filename in expected and info.compress_type != ZIP_STORED:
                raise SystemExit(f"{info.filename} must be ZIP_STORED inside the mcaddon")
        with TemporaryDirectory(prefix="cursefall-validate-") as temporary:
            temporary=Path(temporary)
            addon.extractall(temporary)
            for nested in expected:
                nested_path=temporary/nested
                with ZipFile(nested_path) as pack:
                    pack.testzip()
                    manifest=json.loads(pack.read("manifest.json").decode("utf-8-sig"))
                    if "header" not in manifest or "modules" not in manifest:
                        raise SystemExit(f"{nested} manifest is missing Bedrock header/modules")
    print(f"Validated {path}")


if sys.argv[1:2] == ["--validate"]:
    validate_addon(Path(sys.argv[2]))
else:
    behavior, resources, output = map(Path, sys.argv[1:4])
    with TemporaryDirectory(prefix="cursefall-packs-") as temporary:
        temporary = Path(temporary)
        bp = temporary / "Cursefall-Behavior.mcpack"
        rp = temporary / "Cursefall-Resources.mcpack"
        pack_folder(behavior, bp)
        pack_folder(resources, rp)
        with ZipFile(output, "w", ZIP_STORED) as addon:
            addon.write(bp, bp.name)
            addon.write(rp, rp.name)

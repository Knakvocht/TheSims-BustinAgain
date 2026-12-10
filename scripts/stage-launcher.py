"""Stage title-owned launcher settings and optional local artwork.

Rebase local input paths for Explorer/shortcut launches. Never copy ROM/BIOS
data. Optional owner artwork is converted losslessly to the launcher's TGA
format inside ignored build output; no image pixels are committed.
"""

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import tomllib


def stage_config(source, destination, selected_rom=None):
    text = source.read_text(encoding="utf-8")
    data = tomllib.loads(text)
    rom = Path(selected_rom).resolve() if selected_rom else source.parent / data["rom"]["path"]
    if hashlib.sha1(rom.read_bytes()).hexdigest() != data["rom"]["sha1"]:
        raise ValueError("ROM identity mismatch; refusing launcher prefill")
    section = ""
    lines = []
    for line in text.splitlines():
        match = re.fullmatch(r"\s*\[([^]]+)\]\s*", line)
        if match:
            section = match[1]
        if section in ("rom", "bios", "save") and re.match(r"\s*path\s*=", line):
            value = data[section]["path"]
            if section == "rom" and selected_rom:
                value = str(rom)
                line = "path = " + json.dumps(value.replace("\\", "/"), ensure_ascii=False)
            if value and not Path(value).is_absolute():
                path = (source.parent / value).resolve()
                try:
                    value = os.path.relpath(path, destination.parent)
                except ValueError:  # distinct Windows volumes cannot be relative
                    value = str(path)
                line = "path = " + json.dumps(value.replace("\\", "/"), ensure_ascii=False)
        lines.append(line)
    destination.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--artwork", type=Path)
    parser.add_argument("--title-wordmark", type=Path,
                        help="Optional private title-screen wordmark; never committed")
    parser.add_argument("--rom", type=Path, help="Use the locally selected verified ROM")
    parser.add_argument("--bootstrap", action="store_true", help="Stage UI only; never read game input")
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=True)
    if not args.bootstrap:
        stage_config(root / "game.toml", output / "game.toml", args.rom)
    assets = output / "assets"
    assets.mkdir(exist_ok=True)
    from svg_icon import rasterize
    (assets / "img").mkdir(exist_ok=True)
    if args.title_wordmark:
        if not args.title_wordmark.is_file():
            raise FileNotFoundError(f"Title wordmark not found: {args.title_wordmark}")
        shutil.copyfile(args.title_wordmark, assets / "img/title_wordmark.png")
    rasterize(root / "assets/launcher/github.svg", assets / "img/github.tga")
    shutil.copyfile(root / "assets/launcher/theme_game.ini", assets / "theme_game.ini")
    if args.artwork:
        folder = assets / "img"
        folder.mkdir(exist_ok=True)
        if args.artwork.suffix.lower() == ".tga":
            data = args.artwork.read_bytes()
            if len(data) < 18 or data[2] != 2 or data[16] not in (24, 32):
                raise ValueError("Expected an uncompressed RGB/RGBA TGA")
            for name in ("boxart.tga", "brand_game.tga"):
                shutil.copyfile(args.artwork, folder / name)
        else:
            from PIL import Image
            with Image.open(args.artwork) as image:
                if image.mode not in ("RGB", "RGBA"):
                    raise ValueError("Local artwork must use RGB or RGBA; no implicit image edits")
                image.save(folder / "boxart.tga")
                image.save(folder / "brand_game.tga")
        print("Staged owner-supplied artwork locally; no artwork belongs in Git")
    print(f"Staged {'ROM-free launcher' if args.bootstrap else 'launcher and verified ROM path'}: {output}")


if __name__ == "__main__":
    main()

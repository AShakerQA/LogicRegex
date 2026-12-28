"""Check the layout of an unsigned LogicRegex.Extensions package from a local build."""

import argparse
from pathlib import Path
import re
import xml.etree.ElementTree as ET
import zipfile

ROOT = Path(__file__).resolve().parents[1]
PACKAGE = "LogicRegex.Extensions"
VERSION = re.compile(r"0\.(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)")
PROPERTIES = re.compile(r"package/services/metadata/core-properties/(?:nuget|[a-fA-F0-9]{32})\.psmdcp")


def project_version():
    version = ET.parse(ROOT / "Directory.Build.props").findtext("PropertyGroup/VersionPrefix")
    if not VERSION.fullmatch(version or ""):
        raise ValueError("Expected a 0.x.y development version")
    return version


def check_package(path, tfm):
    if not re.fullmatch(r"net[0-9]+\.[0-9]+", tfm):
        raise ValueError("Expected a single .NET target such as net10.0")
    manifest = f"{PACKAGE}.nuspec"
    assembly = f"lib/{tfm}/{PACKAGE}.dll"
    required = {manifest, assembly, "_rels/.rels", "[Content_Types].xml"}
    allowed = required | {"README.md", "LICENSE"}
    with zipfile.ZipFile(path) as archive:
        names = archive.namelist()
        if len(names) != len({name.casefold() for name in names}):
            raise ValueError("Duplicate package path")
        if required.difference(names) or archive.getinfo(assembly).file_size == 0:
            raise ValueError("Missing required package file or empty assembly")
        properties = [name for name in names if PROPERTIES.fullmatch(name)]
        if len(properties) != 1:
            raise ValueError("Expected one NuGet core properties file")
        for name in names:
            if name not in allowed and name not in properties:
                raise ValueError(f"Unexpected package file {name[:128]!a}")
        if archive.getinfo(manifest).file_size > 1024 * 1024:
            raise ValueError("Unexpectedly large manifest")
        package = ET.fromstring(archive.read(manifest))
        metadata = package.findall("{*}metadata")
        if package.tag.split("}")[-1] != "package" or len(metadata) != 1:
            raise ValueError("Expected one package metadata element")
        for key, expected in (("id", PACKAGE), ("version", project_version())):
            fields = metadata[0].findall("{*}" + key)
            if len(fields) != 1 or fields[0].text != expected:
                raise ValueError(f"Unexpected package {key}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("package", type=Path)
    parser.add_argument("--tfm", required=True)
    args = parser.parse_args()
    try:
        check_package(args.package, args.tfm)
    except (OSError, ValueError, ET.ParseError, zipfile.BadZipFile) as exc:
        parser.error(str(exc))
    print(f"Verified {PACKAGE} {project_version()} package layout for {args.tfm}")

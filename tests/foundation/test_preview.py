from io import BytesIO
import unittest
import xml.etree.ElementTree as ET
import zipfile

from scripts.check_package import PACKAGE, ROOT, check_package, project_version


def preview(*, missing_dep=False, changed_license=False, suffix="-preview.1",
            icon="logicregex.png", missing_icon=False, changed_icon=False):
    buf = BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        for name in ("_rels/.rels", "[Content_Types].xml",
                     "package/services/metadata/core-properties/nuget.psmdcp",
                     f"lib/net8.0/{PACKAGE}.dll"):
            z.writestr(name, "fixture")
        z.writestr("LICENSE", (ROOT / "LICENSE").read_bytes())
        z.writestr("README.md", (ROOT / "docs/package.md").read_bytes())
        if not missing_icon:
            png = (ROOT / "docs/images/logicregex.png").read_bytes()
            z.writestr("logicregex.png", b"unexpected" if changed_icon else png)
        root = ET.Element("package")
        meta = ET.SubElement(root, "metadata")
        for key, value in dict(id=PACKAGE, version=project_version() + suffix,
                               license="Other" if changed_license else "MIT",
                               readme="README.md", icon=icon, authors="AShakerQA").items():
            ET.SubElement(meta, key).text = value
        group = ET.SubElement(ET.SubElement(meta, "dependencies"), "group")
        project = ET.parse(ROOT / "src" / PACKAGE / f"{PACKAGE}.csproj")
        for ref in project.findall(".//PackageReference"):
            if ref.get("PrivateAssets") == "all":
                continue
            if missing_dep and ref.get("Include") == "Microsoft.Azure.Workflows.WebJobs.Extension":
                continue
            ET.SubElement(group, "dependency", id=ref.get("Include"), version=ref.get("Version"))
        z.writestr(f"{PACKAGE}.nuspec", ET.tostring(root))
    return buf


class PreviewTests(unittest.TestCase):
    def test_preview(self):
        check_package(preview(), "net8.0", preview=True)

    def test_reject_incorrect_icon(self):
        for args in (dict(missing_icon=True), dict(changed_icon=True), dict(icon="other.png")):
            with self.subTest(args=args), self.assertRaises(ValueError):
                check_package(preview(**args), "net8.0", preview=True)

    def test_reject_metadata_drift(self):
        for args in (dict(missing_dep=True), dict(changed_license=True), dict(suffix="")):
            with self.subTest(args=args), self.assertRaises(ValueError):
                check_package(preview(**args), "net8.0", preview=True)

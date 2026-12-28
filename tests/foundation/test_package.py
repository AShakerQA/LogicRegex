"""Synthetic archives test the policy without compiling or publishing LogicRegex."""

from io import BytesIO
import unittest
import zipfile

from scripts.check_package import PACKAGE, VERSION, check_package, project_version


def fixture(*, package_id=PACKAGE, version=None, extra=None, assembly=b"fixture", properties="nuget"):
    version = project_version() if version is None else version
    buf = BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        z.writestr("_rels/.rels", "")
        z.writestr("[Content_Types].xml", "")
        z.writestr("package/services/metadata/core-properties/" + properties + ".psmdcp", "")
        z.writestr(f"{PACKAGE}.nuspec", f"""
            <package xmlns="http://schemas.microsoft.com/packaging/2013/05/nuspec.xsd">
              <metadata><id>{package_id}</id><version>{version}</version></metadata>
            </package>""")
        if assembly is not None:
            z.writestr(f"lib/net10.0/{PACKAGE}.dll", assembly)
        if extra:
            z.writestr(extra, "unexpected")
    return buf


class PackageTests(unittest.TestCase):
    def test_version_policy(self):
        for value in ("0.1.0", "0.1.1", "0.2.0", "0.12.31"):
            self.assertIsNotNone(VERSION.fullmatch(value))
        for value in ("1.0.0", "2.1.1", "0.01.1", "0.1", "0.1.0.1", "0.1.0-rc"):
            self.assertIsNone(VERSION.fullmatch(value))

    def test_expected_contents(self):
        check_package(fixture(), "net10.0")
        check_package(fixture(properties="a" * 32), "net10.0")

    def test_reject_unrecognized_or_duplicate_core_properties(self):
        with self.assertRaises(ValueError):
            check_package(fixture(properties="extra"), "net10.0")
        extra = "package/services/metadata/core-properties/" + "b" * 32 + ".psmdcp"
        with self.assertRaises(ValueError):
            check_package(fixture(extra=extra), "net10.0")

    def test_reject_unreviewed_files(self):
        for item in ("AGENTS.md", ".agents/skills/demo/SKILL.md", "local.settings.json",
                     "../x", "README.MD", "lib/net10.0/logicregex.extensions.dll",
                     "lib/net10.0/Unexpected.dll", "build/custom.targets"):
            with self.subTest(item=item), self.assertRaises(ValueError):
                check_package(fixture(extra=item), "net10.0")

    def test_reject_wrong_identity_or_assembly(self):
        for change in (dict(package_id="Other"), dict(version="1.0.0"),
                       dict(version="0.99.99" if project_version() != "0.99.99" else "0.99.98"),
                       dict(assembly=None), dict(assembly=b"")):
            with self.subTest(change=change), self.assertRaises(ValueError):
                check_package(fixture(**change), "net10.0")

    def test_reject_wrong_target_and_invalid_zip(self):
        with self.assertRaises(ValueError):
            check_package(fixture(), "net8.0")
        with self.assertRaises(zipfile.BadZipFile):
            check_package(BytesIO(b"invalid"), "net10.0")

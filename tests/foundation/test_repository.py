"""Check policy defaults and ensure contributors can follow the skill links."""

import re
import unittest
import xml.etree.ElementTree as ET

from scripts.check_package import ROOT, project_version


class RepositoryTests(unittest.TestCase):
    def test_skill_index(self):
        index = (ROOT / "AGENTS.md").read_text(encoding="utf-8")
        links = re.findall(r"\]\((\.agents/skills/[^)]+/SKILL.md)\)", index)
        paths = {path.relative_to(ROOT).as_posix() for path in ROOT.glob(".agents/skills/*/SKILL.md")}
        self.assertEqual(set(links), paths)
        names = {path.split("/")[2] for path in paths}
        self.assertTrue({"testing-quality", "security-review", "release-hygiene",
                         "nuget-packaging", "regex-safety", "logic-apps-extensibility",
                         "dotnet-engineering", "supply-chain-security"}.issubset(names))
        for path in paths:
            with self.subTest(path=path):
                skill = ROOT / path
                content = skill.read_text(encoding="utf-8")
                self.assertTrue(content.startswith(f"---\nname: {skill.parent.name}\n"))
                self.assertRegex(content, r"\ndescription: [^\n]+\n---\n# .+\n\n\S")

    def test_local_document_links(self):
        for path in [*ROOT.glob("*.md"), *ROOT.glob("docs/*.md")]:
            for link in re.findall(r"\]\(([^)]+)\)", path.read_text(encoding="utf-8")):
                if not link.startswith("https://"):
                    self.assertTrue((path.parent / link).is_file(), f"{path.name} -> {link}")

    def test_pack_defaults(self):
        props = ET.parse(ROOT / "Directory.Build.props")
        self.assertEqual(props.findtext("PropertyGroup/IsPackable"), "false")
        self.assertEqual(props.findtext("PropertyGroup/GeneratePackageOnBuild"), "false")
        self.assertTrue(project_version().startswith("0."))
        ET.parse(ROOT / "Directory.Build.targets")

"""Exercise the repository build files with a disposable, dependency-free SDK probe."""

import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

from scripts.check_package import PACKAGE, ROOT, check_package, project_version


@unittest.skipUnless(shutil.which("dotnet"), "Requires the .NET SDK")
class SdkTests(unittest.TestCase):
    def test_build_and_pack_policy(self):
        with tempfile.TemporaryDirectory() as work:
            root = Path(work)
            for name in ("Directory.Build.props", "Directory.Build.targets"):
                shutil.copyfile(ROOT / name, root / name)
            # Use only the SDK's installed targeting packs, without external feeds.
            (root / "NuGet.Config").write_text(
                "<configuration><packageSources><clear /></packageSources></configuration>"
            )

            def dotnet(*args, error=None):
                result = subprocess.run(
                    ["dotnet", *args], cwd=root, stdout=subprocess.PIPE,
                    stderr=subprocess.STDOUT, text=True, timeout=90,
                    env={**os.environ, "DOTNET_CLI_TELEMETRY_OPTOUT": "1",
                         "DOTNET_NOLOGO": "1", "NUGET_PACKAGES": str(root / "cache")}
                )
                if error is None:
                    self.assertEqual(result.returncode, 0, result.stdout)
                else:
                    self.assertNotEqual(result.returncode, 0, result.stdout)
                    self.assertIn(error, result.stdout)
                return result.stdout.strip()

            major = int(dotnet("--version").split(".")[0])
            self.assertGreaterEqual(major, 8)
            tfm = f"net{major}.0"
            project = root / "Probe.csproj"
            project.write_text(f"""<Project Sdk="Microsoft.NET.Sdk">
                <PropertyGroup><AssemblyName>LogicRegex.Extensions</AssemblyName><TargetFramework>{tfm}</TargetFramework></PropertyGroup>
            </Project>""")
            dotnet("pack", "--output", "disabled")
            self.assertFalse(list(root.rglob("*.nupkg")))
            # Negative cases invoke only the guard target, never a major-version build.
            for prop, code in (("Version=1.0.0", "LR001"), ("PackageVersion=1.0.0", "LR002"),
                               ("Version=0.1.0-beta", "LR001"),
                               ("Version=0.1.1", None), ("Version=0.2.0", None)):
                dotnet("msbuild", "-target:CheckLogicRegexVersion", "-p:IsPackable=true",
                       f"-p:{prop}", error=code)
            dotnet("pack", "-p:IsPackable=true", "--output", "local")
            path = root / "local" / f"{PACKAGE}.{project_version()}.nupkg"
            check_package(path, tfm)

"""Stdlib checks on the committed .c4z package.

Reads only zip member names and the driver.xml member. Never prints
file contents.
"""

import re
import unittest
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BUILD = ROOT / "build"


def _local(tag):
    return tag.rsplit("}", 1)[-1]


def _packages():
    return sorted(BUILD.rglob("*.c4z"))


def _driver_root(zf):
    return ET.fromstring(zf.read("driver.xml"))


def _child_text(elem, name):
    for child in elem:
        if _local(child.tag) == name:
            return (child.text or "").strip()
    return None


class TestC4z(unittest.TestCase):
    def test_package_present_and_zip_opens(self):
        packages = _packages()
        self.assertTrue(packages, "no .c4z found under build/")
        for pkg in packages:
            with self.subTest(pkg=pkg.name):
                with zipfile.ZipFile(pkg) as zf:
                    self.assertTrue(zf.namelist())

    def test_required_members_and_no_plain_lua_or_salt(self):
        for pkg in _packages():
            with self.subTest(pkg=pkg.name):
                with zipfile.ZipFile(pkg) as zf:
                    names = zf.namelist()
                basenames = [Path(name).name for name in names]
                self.assertIn("driver.xml", basenames)
                self.assertIn("driver.lua.encrypted", basenames)
                self.assertFalse(
                    any(name.lower().endswith(".lua") for name in names),
                    "plain .lua member present",
                )
                self.assertFalse(
                    any("salt" in name.lower() for name in names),
                    "salt-like member name present",
                )

    def test_license_key_default_is_empty(self):
        for pkg in _packages():
            with self.subTest(pkg=pkg.name):
                with zipfile.ZipFile(pkg) as zf:
                    root = _driver_root(zf)
                found = False
                for elem in root.iter():
                    if _local(elem.tag) != "property":
                        continue
                    if (_child_text(elem, "name") or "").lower() != "license key":
                        continue
                    found = True
                    default = _child_text(elem, "default")
                    self.assertTrue(
                        default is None or default == "",
                        "license key default is not empty",
                    )
                self.assertTrue(found, "license key property not found")

    def test_version_matches_build_folder(self):
        for pkg in _packages():
            with self.subTest(pkg=pkg.name):
                rel = pkg.relative_to(BUILD)
                match = None
                for part in rel.parts:
                    match = re.fullmatch(r"v(\d+)", part)
                    if match:
                        break
                self.assertIsNotNone(match, "no vN folder in package path")
                with zipfile.ZipFile(pkg) as zf:
                    root = _driver_root(zf)
                version = _child_text(root, "version")
                self.assertIsNotNone(version, "version element not found")
                self.assertEqual(version, match.group(1))


if __name__ == "__main__":
    unittest.main()

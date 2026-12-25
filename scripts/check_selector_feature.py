#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import re
import xml.etree.ElementTree as ET
from pathlib import Path
from zipfile import ZipFile

FEATURE_ID = "eu.pro.dbeaver.indentfolding.feature"
BUNDLE_ID = "eu.pro.dbeaver.indentfolding"


def fail(message: str) -> None:
    raise SystemExit(message)


def check_repository(site: Path, version: str, ranges: dict[str, str]) -> None:
    with ZipFile(site / "content.jar") as content:
        metadata = ET.fromstring(content.read("content.xml"))

    def unit(name: str) -> ET.Element:
        matches = metadata.findall(f"./units/unit[@id='{name}']")
        if len(matches) != 1 or not matches[0].get("version", "").startswith(version + "."):
            fail(f"Expected one {name} for {version} in {site}")
        return matches[0]

    selector = unit(FEATURE_ID + ".feature.group")
    requirement = selector.find(f"./requires/required[@name='{BUNDLE_ID}']")
    if requirement is None or requirement.get("range") not in ("1.0.0", "[1.0.0,)"):
        fail("Packaged selector must allow implementations starting with 1.0.0")

    bundle = unit(BUNDLE_ID)
    for name, expected in ranges.items():
        dep = bundle.find(f"./requires/required[@namespace='osgi.bundle'][@name='{name}']")
        if dep is None or dep.get("range") != expected:
            fail(f"Expected {name} {expected} in packaged p2 metadata")

    # Tycho translates Bundle-RequiredExecutionEnvironment into an osgi.ee capability.
    java = bundle.find("./requires/requiredProperties[@namespace='osgi.ee']")
    if java is None or java.get("match") != "(&(osgi.ee=JavaSE)(version=21))":
        fail("The packaged plug-in must still be installable on Java 21")

    jar = site / "plugins" / f"{BUNDLE_ID}_{bundle.attrib['version']}.jar"
    with ZipFile(jar) as plugin:
        classes = [path for path in plugin.namelist() if path.endswith(".class")]
        if not classes:
            fail(f"No classes in {jar}")
        for path in classes:
            if plugin.read(path)[:8] != bytes.fromhex("CAFEBABE 0000 0041"):
                fail(f"{path} must target Java 21 (class version 65.0)")
    print(f"Verified p2 requirements and {len(classes)} Java 21 classes in {jar.name}")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--repository", type=Path, help="Also verify the generated p2 repository")
    args = parser.parse_args()

    feature_root = ET.parse(
        "features/eu.pro.dbeaver.indentfolding.feature/feature.xml"
    ).getroot()

    embedded_plugins = feature_root.findall("plugin")
    if embedded_plugins:
        fail(
            "Selector feature must not embed the implementation plug-in; "
            "use <requires><import plugin=...> instead"
        )

    imports = feature_root.findall("./requires/import")
    selector_imports = [
        node for node in imports if node.get("plugin") == BUNDLE_ID
    ]
    if len(selector_imports) != 1:
        fail(f"Expected exactly one selector import for {BUNDLE_ID}")

    selector_import = selector_imports[0]
    if selector_import.get("match") != "greaterOrEqual":
        fail("Selector implementation requirement must use match=greaterOrEqual")
    if selector_import.get("version") != "1.0.0":
        fail("Selector implementation minimum must remain 1.0.0 unless intentionally migrated")

    category_root = ET.parse("repository/category.xml").getroot()

    categorized_feature = False
    for feature in category_root.findall("feature"):
        if feature.get("id") == FEATURE_ID and feature.find("category") is not None:
            categorized_feature = True
            break
    if not categorized_feature:
        fail("Selector feature must be present in the user-facing p2 category")

    bundles = [
        node for node in category_root.findall("bundle")
        if node.get("id") == BUNDLE_ID
    ]
    if len(bundles) != 1:
        fail("Implementation bundle must be included exactly once in category.xml")
    if bundles[0].find("category") is not None:
        fail("Implementation bundle must not be assigned to a user-facing category")

    manifest = Path(
        "plugins/eu.pro.dbeaver.indentfolding/META-INF/MANIFEST.MF"
    ).read_text(encoding="utf-8")
    if "Require-Bundle:" not in manifest:
        fail("Implementation bundle is missing DBeaver Require-Bundle compatibility constraints")

    compatibility = json.loads(Path("compatibility.json").read_text(encoding="utf-8"))
    selector = compatibility.get("selectorFeature", {})
    if selector.get("id") != FEATURE_ID:
        fail("compatibility.json selector feature id does not match")
    if compatibility.get("selectionStrategy") != "latest-compatible-osgi-bundle":
        fail("compatibility.json selection strategy is not latest-compatible-osgi-bundle")

    bundle_version_match = re.search(
        r"^Bundle-Version:\s*(\d+\.\d+\.\d+)\.qualifier\s*$",
        manifest,
        re.MULTILINE,
    )
    if not bundle_version_match:
        fail("Cannot determine current implementation Bundle-Version")
    bundle_version = bundle_version_match.group(1)

    current = [
        item for item in compatibility["implementations"]
        if item["version"] == bundle_version
    ]
    if len(current) != 1:
        fail(f"Expected a single entry for {bundle_version} in compatibility.json")
    ranges = {
        "org.jkiss.dbeaver.model": current[0]["model"],
        "org.jkiss.dbeaver.ui.editors.sql": current[0]["sqlEditor"],
    }
    for name, expected in ranges.items():
        if f'{name};bundle-version="{expected}"' not in manifest:
            fail(f"Expected {name} {expected} in MANIFEST.MF")
    if args.repository:
        check_repository(args.repository, bundle_version, ranges)

    print(
        "Selector feature validation passed: "
        f"{FEATURE_ID} -> latest compatible {BUNDLE_ID}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
"""Static audit for FieldLog candidates (19967) — no Dart/Flutter SDK needed.

Usage: python3 verifier/static_audit.py <candidate-dir>
Exit 0 = no issues, 1 = issues found, 2 = usage error.

This is a STATIC audit only. It does NOT compile or run Dart code and is
not a substitute for `flutter analyze && flutter test` on an SDK machine.
Checks: import/export path resolution, pubspec package declaration and
dependency alignment, bracket/quote/comment balance, and zero residual
references to the legacy architecture (global mutable notes, bool done,
weakly-typed maps outside the data/domain layers, JSON in the UI layer).
"""
import re, sys
from pathlib import Path

issues, warnings = [], []


def issue(msg):
    issues.append(msg)
    print(f"ISSUE  {msg}")


def warn(msg):
    warnings.append(msg)
    print(f"WARN   {msg}")


def parse_pubspec(text):
    """Minimal pubspec parse: name, sdk constraint, dependency names."""
    name = None
    m = re.search(r"^name:\s*(\S+)", text, re.M)
    if m:
        name = m.group(1).strip("'\"")
    sdk = None
    m = re.search(r"^environment:\s*\n\s+sdk:\s*(.+)$", text, re.M)
    if m:
        sdk = m.group(1).strip()
    deps, dev_deps, section = {}, {}, None
    for line in text.splitlines():
        top = re.match(r"^(\w[\w-]*):", line)
        if top:
            section = top.group(1)
            continue
        entry = re.match(r"^  ([\w-]+):\s*(.*)$", line)
        if entry and section in ("dependencies", "dev_dependencies"):
            target = deps if section == "dependencies" else dev_deps
            target[entry.group(1)] = entry.group(2)
    # `sdk: flutter` sub-entries mark SDK-provided packages
    sdk_pkgs = set(re.findall(r"^  ([\w-]+):\s*\n\s+sdk:\s*flutter",
                              text, re.M))
    return name, sdk, deps, dev_deps, sdk_pkgs


def scan_balance(src):
    """Bracket/quote/comment balance; returns error string or None."""
    pairs = {"{": "}", "(": ")", "[": "]"}
    stack, i, quote = [], 0, None
    while i < len(src):
        ch = src[i]
        if quote:
            if ch == "\\":
                i += 2
                continue
            if ch == quote:
                quote = None
            i += 1
            continue
        if src.startswith("//", i):
            nl = src.find("\n", i)
            i = len(src) if nl < 0 else nl
            continue
        if src.startswith("/*", i):
            end = src.find("*/", i + 2)
            if end < 0:
                return "unterminated block comment"
            i = end + 2
            continue
        if ch in "'\"":
            quote = ch
        elif ch in pairs:
            stack.append(pairs[ch])
        elif ch in "})]":
            if not stack or stack.pop() != ch:
                return f"mismatched {ch!r} at offset {i}"
        i += 1
    if quote:
        return "unterminated string literal"
    if stack:
        return f"unclosed brackets, expecting {''.join(reversed(stack))}"
    return None


LEGACY_SYMBOLS = ["searchNotes", "loadNotes", "persistNotes", "savedJson"]


def main():
    if len(sys.argv) != 2:
        print(__doc__)
        return 2
    root = Path(sys.argv[1]).resolve()
    print(f"candidate: {root}")
    print("mode: static audit only (no Dart/Flutter SDK; not compiled)")

    pub_path = root / "pubspec.yaml"
    if not pub_path.is_file():
        issue("pubspec.yaml missing")
        name, sdk, deps, dev_deps, sdk_pkgs = None, None, {}, {}, set()
    else:
        name, sdk, deps, dev_deps, sdk_pkgs = parse_pubspec(
            pub_path.read_text(errors="replace"))
    if not name or not re.fullmatch(r"[a-z][a-z0-9_]*", name or ""):
        issue(f"pubspec package name missing/invalid: {name!r}")
    else:
        print(f"OK     pubspec package name: {name}")
    if not sdk:
        issue("pubspec environment.sdk constraint missing")
    else:
        print(f"OK     pubspec environment.sdk: {sdk}")
    declared = set(deps) | set(dev_deps)
    print(f"OK     pubspec declared dependencies: {sorted(declared)}")

    dart_files = sorted(root.rglob("*.dart"))
    if not dart_files:
        issue("no Dart files found")
    imported_pkgs = set()
    for path in dart_files:
        rel = str(path.relative_to(root))
        src = path.read_text(errors="replace")

        err = scan_balance(src)
        if err:
            issue(f"{rel}: bracket/quote balance: {err}")

        for uri in re.findall(r"^\s*(?:import|export)\s+'([^']+)'",
                              src, re.M):
            if uri.startswith("dart:"):
                continue
            if uri.startswith("package:"):
                pkg, _, rest = uri[len("package:"):].partition("/")
                imported_pkgs.add(pkg)
                if pkg == name:
                    if not (root / "lib" / rest).is_file():
                        issue(f"{rel}: self-package import unresolved: {uri}")
                elif pkg not in declared:
                    issue(f"{rel}: package:{pkg} imported but not declared "
                          f"in pubspec ({uri})")
                elif pkg in sdk_pkgs or pkg in ("flutter", "flutter_test"):
                    pass  # SDK-provided, path checked by SDK when present
                continue
            target = (path.parent / uri).resolve()
            if not target.is_file():
                issue(f"{rel}: relative import/export unresolved: {uri}")

        # legacy-architecture residuals
        for sym in LEGACY_SYMBOLS:
            if re.search(rf"\b{sym}\b", src):
                issue(f"{rel}: legacy symbol residual: {sym}")
        if re.search(r"^(?:var|List<[^>]+>|Map<[^>]+>|Set<[^>]+>|String|"
                     r"int|bool|double)\s+\w+\s*=[^=>]", src, re.M):
            issue(f"{rel}: top-level mutable state residual")
        if re.search(r"\bbool\s+done\b", src):
            issue(f"{rel}: legacy bool done residual")
        in_data = "/data/" in rel or rel.startswith("lib/data/")
        in_domain = "/domain/" in rel or rel.startswith("lib/domain/")
        if not in_data and ("['done']" in src or '["done"]' in src):
            issue(f"{rel}: v1 ['done'] access outside data layer")
        if not in_data and not in_domain and \
                re.search(r"Map<String,\s*dynamic>", src):
            issue(f"{rel}: weakly-typed Map<String, dynamic> outside "
                  "data/domain layers")
        if ("/ui/" in rel or rel.endswith("main.dart")) and \
                re.search(r"\bjson(?:Decode|Encode)\b", src):
            issue(f"{rel}: JSON encode/decode in UI/main layer")
        if "UnimplementedError" in src or re.search(r"\bTODO\b", src):
            issue(f"{rel}: stub/TODO residual")

    # pubspec dependency alignment
    external = {p for p in imported_pkgs if p != name}
    undeclared = external - declared
    if undeclared:
        issue(f"imported but undeclared packages: {sorted(undeclared)}")
    else:
        print(f"OK     imported packages align with pubspec: "
              f"{sorted(external)}")
    lib_src = "\n".join(p.read_text(errors="replace") for p in dart_files
                        if "lib" in p.parts)
    test_src = "\n".join(p.read_text(errors="replace") for p in dart_files
                         if "test" in p.parts)
    if "flutter" in deps and "package:flutter/" not in lib_src:
        warn("flutter declared but not imported in lib/")
    if "flutter_test" in dev_deps and not test_src:
        warn("flutter_test declared but no test/ Dart files")
    if test_src and "package:flutter_test/" not in test_src:
        warn("test files present but flutter_test not imported")
    for pkg in sorted(declared - external - {"flutter", "flutter_test"}):
        warn(f"declared dependency never imported: {pkg}")

    print(f"AUDIT: {'CLEAN' if not issues else 'ISSUES'} "
          f"({len(issues)} issues, {len(warnings)} warnings, "
          f"{len(dart_files)} Dart files)")
    return 1 if issues else 0


if __name__ == "__main__":
    sys.exit(main())

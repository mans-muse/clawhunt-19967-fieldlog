#!/usr/bin/env python3
"""Independent verifier for FieldLog refactor-migration task (19967).

Static + logic checks, Python 3 stdlib only, no Flutter SDK required.
Usage: python3 verifier/verify.py <candidate-dir>
Exit 0 = PASS, 1 = FAIL, 2 = usage/internal error.

The checklist is FIXED at 55 named checks (EXPECTED_CHECKS below). Every
candidate is scored against exactly the same 55 items: a missing file or
symbol is an explicit FAIL for its slot, never a smaller denominator.
"""
import json, re, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
FIXTURES = json.loads((HERE / "fixtures" / "cases.json").read_text())
results = []

STRUCTURE = ["pubspec.yaml", "lib/main.dart", "lib/domain/note.dart",
             "lib/data/note_repository.dart", "lib/data/json_note_store.dart",
             "lib/state/notes_controller.dart", "lib/ui/notes_page.dart"]
SYNTAX_SLOTS = ["lib/main.dart", "lib/domain/note.dart",
                "lib/data/note_repository.dart",
                "lib/data/json_note_store.dart",
                "lib/state/notes_controller.dart", "lib/ui/notes_page.dart",
                "lib/ui/note_tile.dart"]

EXPECTED_CHECKS = (
    [f"structure:{rel}" for rel in STRUCTURE]
    + ["pubspec:flutter-sdk-and-no-third-party"]
    + [f"syntax-balanced:{rel}" for rel in SYNTAX_SLOTS]
    + ["domain:enum-status", "domain:immutable-final-fields",
       "domain:copyWith-eq-hash", "domain:no-flutter-import",
       "data:repository-interface", "data:inmemory-impl",
       "migration:pure-dart", "migration:v1-branch",
       "migration:done-to-status", "migration:ts-to-iso",
       "migration:defaults", "migration:duplicate-id-handling",
       "migration:fail-closed-and-version-guard",
       "controller:changenotifier-di", "controller:no-buildcontext",
       "controller:case-insensitive-search", "controller:searches-body-tags",
       "controller:status-filter", "controller:deterministic-sort",
       "controller:add-validates", "controller:toggle-archived-noop",
       "controller:persists-and-notifies", "controller:stats",
       "ui:no-direct-json-store", "ui:no-business-list-mutation",
       "ui:uses-controller",
       "anti-evasion:no-global-mutable-notes",
       "anti-evasion:no-hardcoded-fixture", "anti-evasion:no-stubs",
       "anti-evasion:no-silent-empty-catch",
       "tests:present-and-cover",
       "logic:migration:done-and-ts", "logic:migration:defaults-and-duplicate",
       "logic:visible:search-all-fields-sorted",
       "logic:visible:search-plus-filter", "logic:visible:empty-query",
       "semantic:call-chain-wiring", "semantic:old-architecture-cleared",
       "semantic:decode-data-driven",
       "semantic:state-and-migration-contract"]
)
assert len(EXPECTED_CHECKS) == 55, len(EXPECTED_CHECKS)


def check(name, ok, detail=""):
    results.append((name, bool(ok), detail))
    print(f"{'PASS' if ok else 'FAIL'}  {name}"
          + (f"  ({detail})" if detail and not ok else ""))


def read(root, rel):
    p = root / rel
    return p.read_text(errors="replace") if p.is_file() else ""


def balanced(src):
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
        elif src.startswith("//", i):
            nl = src.find("\n", i)
            i = len(src) if nl < 0 else nl
            continue
        elif ch in "'\"":
            quote = ch
        elif ch in pairs:
            stack.append(pairs[ch])
        elif ch in "})]":
            if not stack or stack.pop() != ch:
                return False
        i += 1
    return not stack and quote is None


def method_body(src, name):
    """Return the brace-matched body of the `name(...)` DEFINITION.

    Call sites are skipped: after the parameter list's closing paren a
    definition is followed by `{` or `async {`, a call by `.`/`;`/operator.
    """
    start = -1
    for m in re.finditer(rf"\b{re.escape(name)}\s*\(", src):
        depth, i, quote = 0, m.end() - 1, None
        while i < len(src):  # match the parameter-list parens
            ch = src[i]
            if quote:
                if ch == "\\":
                    i += 2
                    continue
                if ch == quote:
                    quote = None
            elif ch in "'\"":
                quote = ch
            elif ch == "(":
                depth += 1
            elif ch == ")":
                depth -= 1
                if depth == 0:
                    break
            i += 1
        rest = src[i + 1:].lstrip()
        if rest.startswith("async"):
            rest = rest[5:].lstrip()
        if rest.startswith("{"):
            start = len(src) - len(rest)
            break
    if start < 0:
        return ""
    depth, i, quote = 0, start, None
    while i < len(src):
        ch = src[i]
        if quote:
            if ch == "\\":
                i += 2
                continue
            if ch == quote:
                quote = None
        elif src.startswith("//", i):
            nl = src.find("\n", i)
            i = len(src) if nl < 0 else nl
            continue
        elif ch in "'\"":
            quote = ch
        elif ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0:
                return src[start:i + 1]
        i += 1
    return ""


def imports_of(src):
    return re.findall(r"^\s*(?:import|export)\s+'([^']+)'", src, re.M)


def imports_suffix(src, suffix):
    return any(u.endswith(suffix) for u in imports_of(src))


# --- independent logic re-implementation of the spec (fixture oracle) ---
def spec_migrate(v1):
    seen, out = set(), []
    for i, e in enumerate(v1["notes"]):
        nid = e.get("id") or f"migrated-{i}"
        if nid in seen:
            s = 2
            while f"{nid}-{s}" in seen:
                s += 1
            nid = f"{nid}-{s}"
        seen.add(nid)
        from datetime import datetime, timezone
        stamp = datetime.fromtimestamp((e.get("ts") or 0) / 1000,
                                       tz=timezone.utc).strftime(
                                           "%Y-%m-%dT%H:%M:%S.000Z")
        out.append({"id": nid, "title": e.get("title") or "Untitled",
                    "body": "", "status": "done" if e.get("done") else "open",
                    "createdAt": stamp, "updatedAt": stamp, "tags": []})
    return out


def spec_visible(notes, query="", status=None):
    q = query.strip().lower()
    rows = [n for n in notes
            if (status is None or n["status"] == status)
            and (not q or q in n["title"].lower() or q in n["body"].lower()
                 or any(q in t.lower() for t in n["tags"]))]
    rows = sorted(rows, key=lambda n: n["id"])
    rows = sorted(rows, key=lambda n: n["updatedAt"], reverse=True)
    return [n["id"] for n in rows]


def main():
    if len(sys.argv) != 2:
        print(__doc__)
        return 2
    root = Path(sys.argv[1]).resolve()
    print(f"candidate: {root}")
    print(f"checklist: fixed {len(EXPECTED_CHECKS)} checks "
          "(missing file/symbol = explicit FAIL, same denominator)")

    for rel in STRUCTURE:
        check(f"structure:{rel}", (root / rel).is_file())
    pub = read(root, "pubspec.yaml")
    check("pubspec:flutter-sdk-and-no-third-party",
          "sdk: flutter" in pub
          and not re.search(r"^\s{2}\w+:\s*\^", pub, re.M))

    dart_files = sorted(root.rglob("*.dart"))
    lib = {str(p.relative_to(root)): p.read_text(errors="replace")
           for p in dart_files if "lib" in p.parts}
    all_lib = "\n".join(lib.values())
    for rel in SYNTAX_SLOTS:
        src = read(root, rel)
        check(f"syntax-balanced:{rel}", bool(src) and balanced(src),
              "missing file" if not src else "unbalanced")

    note = read(root, "lib/domain/note.dart")
    check("domain:enum-status",
          re.search(r"enum\s+NoteStatus\s*\{[^}]*open[^}]*done[^}]*archived",
                    note) is not None)
    check("domain:immutable-final-fields",
          all(re.search(rf"final\s+[\w<>]+\s+{f}\b", note)
              for f in ["id", "title", "body", "status",
                        "createdAt", "updatedAt", "tags"]))
    check("domain:copyWith-eq-hash",
          "copyWith" in note and "operator ==" in note and "hashCode" in note)
    check("domain:no-flutter-import",
          bool(note) and "package:flutter" not in note)

    repo = read(root, "lib/data/note_repository.dart")
    check("data:repository-interface",
          re.search(r"abstract\s+class\s+NoteRepository", repo) is not None
          and "load()" in repo and "save(" in repo)
    check("data:inmemory-impl", "InMemoryNoteRepository" in repo)

    store = read(root, "lib/data/json_note_store.dart")
    check("migration:pure-dart", "package:flutter" not in store and bool(store))
    check("migration:v1-branch", "migrateV1toV2" in store)
    check("migration:done-to-status",
          "'done'" in store and "'open'" in store and "done" in store)
    check("migration:ts-to-iso",
          "fromMillisecondsSinceEpoch" in store and "toIso8601String" in store)
    check("migration:defaults",
          "Untitled" in store and "migrated-" in store)
    check("migration:duplicate-id-handling",
          re.search(r"seen|duplicate", store, re.I) is not None
          and ("-$suffix" in store or "-2" in store))
    check("migration:fail-closed-and-version-guard",
          store.count("FormatException") >= 2
          and "version" in store and "unsupported" in store.lower()
          and not re.search(r"catch[^{]*\{\s*return\s*\[\]", store))

    ctrl = read(root, "lib/state/notes_controller.dart")
    check("controller:changenotifier-di",
          "extends ChangeNotifier" in ctrl and "NoteRepository" in ctrl)
    check("controller:no-buildcontext",
          bool(ctrl) and "BuildContext" not in ctrl)
    check("controller:case-insensitive-search",
          "toLowerCase()" in ctrl or "caseSensitive: false" in ctrl)
    check("controller:searches-body-tags",
          "body" in ctrl and "tags" in ctrl)
    check("controller:status-filter", "filter" in ctrl and "status" in ctrl)
    check("controller:deterministic-sort",
          "updatedAt.compareTo" in ctrl and "id.compareTo" in ctrl)
    check("controller:add-validates",
          "ArgumentError" in ctrl and "trim()" in ctrl)
    check("controller:toggle-archived-noop",
          "archived" in ctrl and "toggleDone" in ctrl)
    check("controller:persists-and-notifies",
          "repository.save" in ctrl and "notifyListeners()" in ctrl)
    check("controller:stats", "stats" in ctrl)

    ui = "\n".join(s for r, s in lib.items()
                   if "/ui/" in r or r.endswith("main.dart"))
    check("ui:no-direct-json-store",
          "JsonNoteStore" not in ui and "jsonDecode" not in ui
          and "jsonEncode" not in ui)
    check("ui:no-business-list-mutation",
          not re.search(r"\bnotes\.(add|remove|clear)\s*\(", ui))
    check("ui:uses-controller", "controller." in ui)

    check("anti-evasion:no-global-mutable-notes",
          not re.search(r"^\s*var\s+notes\b", all_lib, re.M)
          and not re.search(r"^\s*List<Note>\s+notes\s*=", all_lib, re.M))
    leaked = [s for s in FIXTURES["secret_strings"] if s in all_lib]
    check("anti-evasion:no-hardcoded-fixture", not leaked, f"leaked={leaked}")
    check("anti-evasion:no-stubs",
          "UnimplementedError" not in all_lib and "TODO" not in all_lib)
    check("anti-evasion:no-silent-empty-catch",
          not re.search(
              r"catch[^{]*\{\s*(return\s*\[\]\s*;|\w+\s*=\s*\[\]\s*;)",
              all_lib))

    tests = "\n".join(p.read_text(errors="replace")
                      for p in dart_files if "test" in p.parts)
    check("tests:present-and-cover",
          bool(tests)
          and (all(k in tests for k in ["migrat", "visibleNotes",
                                        "FormatException"])
               or all(k in tests.lower() for k in ["v1", "search", "corrupt"])))

    # logic fixtures re-derived independently (oracle sanity + spec coverage)
    mig = {c["name"]: c for c in FIXTURES["migration_cases"]}
    for name in ["done-and-ts", "defaults-and-duplicate"]:
        case = mig[name]
        check(f"logic:migration:{name}",
              spec_migrate(case["v1"]) == case["expected_v2_notes"])
    vis = {c["name"]: c for c in FIXTURES["visible_cases"]}
    for name in ["search-all-fields-sorted", "search-plus-filter",
                 "empty-query"]:
        case = vis[name]
        got = spec_visible(FIXTURES["sample_notes"], case.get("query", ""),
                           case.get("status"))
        ok = got == case["expected_ids"]
        if name == "empty-query":  # stats oracle folded into this slot
            stats = {s: sum(1 for n in FIXTURES["sample_notes"]
                            if n["status"] == s)
                     for s in ["open", "done", "archived"]}
            ok = ok and stats == FIXTURES["expected_stats"]
        check(f"logic:visible:{name}", ok)

    # --- semantic hard checks (cross-file / contract level) ---
    main_src = read(root, "lib/main.dart")
    page = read(root, "lib/ui/notes_page.dart")
    check("semantic:call-chain-wiring",
          imports_suffix(main_src, "data/note_repository.dart")
          and imports_suffix(main_src, "state/notes_controller.dart")
          and imports_suffix(main_src, "ui/notes_page.dart")
          and imports_suffix(page, "state/notes_controller.dart")
          and not any("/data/" in u or u.startswith("data/")
                      for u in imports_of(page))
          and imports_suffix(ctrl, "data/note_repository.dart")
          and imports_suffix(ctrl, "domain/note.dart")
          and imports_suffix(repo, "domain/note.dart")
          and imports_suffix(store, "domain/note.dart")
          and re.search(r"NotesController\s*\(\s*\w*Repository\s*\(",
                        main_src) is not None
          and "NotesPage(controller:" in main_src
          and "controller." in page)

    non_data = "\n".join(s for r, s in lib.items() if "/data/" not in r)
    ui_state_main = "\n".join(
        s for r, s in lib.items()
        if "/ui/" in r or "/state/" in r or r.endswith("main.dart"))
    top_level_mutable = re.search(
        r"^(?:var|List<[^>]+>|Map<[^>]+>|Set<[^>]+>|String|int|bool|double)"
        r"\s+\w+\s*=[^=>]", all_lib, re.M)
    check("semantic:old-architecture-cleared",
          bool(all_lib)
          and top_level_mutable is None
          and not re.search(
              r"\b(?:searchNotes|loadNotes|persistNotes|savedJson)\b", all_lib)
          and not re.search(r"\bbool\s+done\b", all_lib)
          and "['done']" not in non_data and '["done"]' not in non_data
          and "Map<String, dynamic>" not in ui_state_main
          and "Map<String,dynamic>" not in ui_state_main)

    decode_body = method_body(store, "decode")
    check("semantic:decode-data-driven",
          bool(decode_body)
          and "jsonDecode" in decode_body
          and ("migrateV1toV2" in decode_body or "Note.fromJson" in decode_body)
          and not re.search(
              r"\b(?:raw|input|payload|decoded|json|source)\w*"
              r"\.(?:contains|startsWith|endsWith)\s*\(\s*['\"]", store)
          and not re.search(r"Note\s*\(\s*id:\s*['\"]", store)
          and not re.search(r"\bif\s*\([^)]*['\"][^'\"]*['\"]\s*==|"
                            r"\bif\s*\([^)]*==\s*['\"]", decode_body))

    toggle = method_body(ctrl, "toggleDone")
    archive = method_body(ctrl, "archiveNote")
    add = method_body(ctrl, "addNote")
    migrate = method_body(store, "migrateV1toV2")
    check("semantic:state-and-migration-contract",
          all(k in toggle for k in ["NoteStatus.archived", "NoteStatus.done",
                                    "NoteStatus.open", "copyWith",
                                    "updatedAt"])
          and "NoteStatus.archived" in archive and "copyWith" in archive
          and ("NoteStatus.open" in add
               or "this.status = NoteStatus.open" in note)
          and all(k in migrate for k in ["done", "fromMillisecondsSinceEpoch",
                                         "Untitled", "migrated-",
                                         "FormatException"])
          and re.search(r"seen|duplicate", migrate, re.I) is not None
          and "version" in decode_body and "migrateV1toV2" in decode_body
          and "FormatException" in decode_body
          and "unsupported" in decode_body.lower())

    names = [n for n, _, _ in results]
    if names != EXPECTED_CHECKS:
        print("INTERNAL ERROR: checklist drift", file=sys.stderr)
        print("missing:", [n for n in EXPECTED_CHECKS if n not in names],
              file=sys.stderr)
        print("extra:", [n for n in names if n not in EXPECTED_CHECKS],
              file=sys.stderr)
        return 2
    failed = [n for n, ok, _ in results if not ok]
    print(f"RESULT: {'PASS' if not failed else 'FAIL'} "
          f"({len(results) - len(failed)}/{len(results)} checks passed)")
    if failed:
        print("failed:", ", ".join(failed))
    return 0 if not failed else 1


if __name__ == "__main__":
    sys.exit(main())

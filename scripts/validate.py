#!/usr/bin/env python3
"""Checks every part in this repository, and the example factories, against the Open Factory Spec's JSON Schemas.

Usage: python3 scripts/validate.py <open-factory-spec>/schemas .
Needs: pip install jsonschema pyyaml"""
import json, os, re, sys, glob
import yaml
from jsonschema import Draft202012Validator
from referencing import Registry, Resource

schemas_dir, root = sys.argv[1], sys.argv[2]
BASE = "https://ofs.local/schemas/"
registry = Registry()
schemas = {}
for p in glob.glob(os.path.join(schemas_dir, "*.json")):
    name = os.path.basename(p)
    s = json.load(open(p, encoding="utf-8"))
    s = dict(s); s["$id"] = BASE + name
    schemas[name] = s
    registry = registry.with_resource(BASE + name, Resource.from_contents(s))

def validator(name, pointer=None):
    s = {"$ref": BASE + name + (pointer or "")}
    return Draft202012Validator(s, registry=registry)

class Strict(yaml.SafeLoader):
    pass
def no_dupes(loader, node, deep=False):
    keys = set()
    for k, _ in node.value:
        key = loader.construct_object(k, deep=deep)
        if key in keys:
            raise yaml.constructor.ConstructorError(None, None, f"duplicate key {key!r}", k.start_mark)
        keys.add(key)
    return loader.construct_mapping(node, deep)
Strict.add_constructor(yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, no_dupes)

def load_yaml(text):
    return yaml.load(text, Loader=Strict)

def frontmatter(path):
    text = open(path, encoding="utf-8").read()
    m = re.match(r"^---\n(.*?)\n---\n?(.*)$", text, re.S)
    if not m:
        raise ValueError("no frontmatter")
    return load_yaml(m.group(1)) or {}, m.group(2)

checks = []  # (path, schema, pointer, loader)
def add(pattern, schema, kind, pointer=None):
    for p in sorted(glob.glob(os.path.join(root, pattern), recursive=True)):
        checks.append((p, schema, pointer, kind))

# The shared-source directory itself.
add("warp-factory-component-exports.yaml", "component-exports.schema.json", "yaml")
add("blueprints/*.yaml", "factory.schema.json", "yaml", "#/$defs/blueprint")
add("workers/*/worker.md", "worker.schema.json", "fm")
add("runners/*.yaml", "runner.schema.json", "yaml")
add("scorers/*/scorer.md", "scorer.schema.json", "fm")
add("automations/*/automation.md", "automation.schema.json", "fm")
add("settings/*.yaml", "settings.schema.json", "yaml")
# Example factories.
add("examples/*/factory.yaml", "factory.schema.json", "yaml")
add("examples/*/imports/*.yaml", "import.schema.json", "yaml")
add("examples/*/workers/*/worker.md", "worker.schema.json", "fm")
add("examples/*/runners/*.yaml", "runner.schema.json", "yaml")
add("examples/*/automations/*/automation.md", "automation.schema.json", "fm")
add("examples/*/scorers/*/scorer.md", "scorer.schema.json", "fm")

errors = 0
for path, schema, pointer, kind in checks:
    rel = os.path.relpath(path, root)
    try:
        data = load_yaml(open(path, encoding="utf-8").read()) if kind == "yaml" else frontmatter(path)[0]
    except Exception as e:
        print(f"FAIL {rel}: cannot parse: {e}"); errors += 1; continue
    errs = sorted(validator(schema, pointer).iter_errors(data), key=lambda e: list(e.path))
    if errs:
        errors += len(errs)
        for e in errs:
            print(f"FAIL {rel}: /{'/'.join(map(str, e.path))}: {e.message[:300]}")
    else:
        print(f"ok   {rel}")

# Skills: SKILL.md needs name and description, and the name must match its folder.
for p in sorted(glob.glob(os.path.join(root, "skills/*/SKILL.md"))):
    fm, _ = frontmatter(p)
    folder = os.path.basename(os.path.dirname(p))
    ok = fm.get("name") == folder and fm.get("description")
    print(("ok   " if ok else "FAIL ") + os.path.relpath(p, root)); errors += 0 if ok else 1

print(f"\n{len(checks)} files checked against the schemas, {errors} problem(s)")
sys.exit(1 if errors else 0)

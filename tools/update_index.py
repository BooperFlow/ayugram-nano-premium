#!/usr/bin/env python3
"""Regenerate extera-plugins.json (the index AyuGram/exteraGram's plugin catalog reads)."""
import ast, hashlib, json, os, datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = "BooperFlow/ayugram-nano-premium"


def meta(path):
    tree = ast.parse(open(path, encoding="utf-8").read())
    out = {}
    for node in tree.body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
            name = node.targets[0].id
            if name.startswith("__") and name.endswith("__") and isinstance(node.value, ast.Constant):
                out[name.strip("_")] = node.value.value
    return out


plugins = []
for fn in sorted(os.listdir(os.path.join(ROOT, "plugins"))):
    if not fn.endswith(".plugin"):
        continue
    rel = "plugins/" + fn
    path = os.path.join(ROOT, rel)
    data = open(path, "rb").read()
    m = meta(path)
    plugins.append({
        "id": m["id"],
        "name": m["name"],
        "version": m["version"],
        "description": m.get("description", ""),
        "author": m.get("author", ""),
        "file": rel,
        "sha256": hashlib.sha256(data).hexdigest(),
        "size": len(data),
        "category": m.get("category", "ai"),
        "updated_at": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    })

index = {"schema": 1, "name": "Nano Premium", "homepage": "https://github.com/" + REPO, "plugins": plugins}
with open(os.path.join(ROOT, "extera-plugins.json"), "w", encoding="utf-8") as f:
    json.dump(index, f, ensure_ascii=False, indent=2)
    f.write("\n")
print(json.dumps(index, ensure_ascii=False, indent=2))

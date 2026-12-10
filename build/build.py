#!/usr/bin/env python3
"""
Fallback builder for when Lune + darklua are not available.
Does the same COMPILE / INSERT steps as build/build.lua but skips darklua
minification (the output is larger, but functionally identical).

Usage (from the repo root):  python3 build/build.py
"""
import base64, json, re, pathlib

root = pathlib.Path(__file__).resolve().parent.parent
cfg = json.loads((root / "build/config.json").read_text(encoding="utf-8"))
tags = cfg["tags"]

def resolve(path: str) -> pathlib.Path:
    if path.startswith("@"):
        tag = path.split("/")[0]
        path = path.replace(tag, tags[tag], 1)
    return root / path

main = (root / cfg["main"]).read_text(encoding="utf-8")

# "COMPILE: @path" -> base64 of the file
def compile_sub(m):
    data = resolve(m.group(1)).read_bytes()
    return base64.b64encode(data).decode()
main = re.sub(r'(?<=")\s*COMPILE:\s*(@[^"]+?)(?=")', compile_sub, main)

# --INSERT: @path -> raw file contents
def insert_sub(m):
    return resolve(m.group(1)).read_text(encoding="utf-8")
main = re.sub(r'--\s*INSERT:\s*(@?[^\s]+)', insert_sub, main)

frame = (root / cfg["frame"]).read_text(encoding="utf-8")
(root / cfg["output"]).write_text(frame + "\n" + main, encoding="utf-8")
print("Built", cfg["output"], f"({len(frame + main):,} bytes)")

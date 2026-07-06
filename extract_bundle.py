"""
Extracts and decompresses assets from the Reach standalone HTML bundle.
Outputs the unpacked HTML with blob URLs replaced by inline content where possible.
"""
import base64
import gzip
import json
import re
from pathlib import Path

HTML_PATH = r"C:\Users\LENOVO\Desktop\rag_ass\Reach - Standalone.html"
OUT_DIR = Path("reach_extracted")
OUT_DIR.mkdir(exist_ok=True)

html = Path(HTML_PATH).read_text(encoding="utf-8")

# Extract manifest JSON
manifest_match = re.search(
    r'<script type="__bundler/manifest">(.*?)</script>',
    html, re.DOTALL
)
if not manifest_match:
    print("No manifest found.")
    exit(1)

manifest = json.loads(manifest_match.group(1))
print(f"Found {len(manifest)} assets in manifest.")

# Extract template
template_match = re.search(
    r'<script type="__bundler/template">(.*?)</script>',
    html, re.DOTALL
)
template = json.loads(template_match.group(1)) if template_match else None

# Decode and save each asset
uuid_to_filename = {}
for uuid, entry in manifest.items():
    raw = base64.b64decode(entry["data"])
    if entry.get("compressed"):
        try:
            raw = gzip.decompress(raw)
        except Exception as e:
            print(f"  Could not decompress {uuid}: {e}")

    mime = entry.get("mime", "application/octet-stream")
    ext_map = {
        "text/javascript": ".js",
        "text/css": ".css",
        "text/html": ".html",
        "application/json": ".json",
        "image/png": ".png",
        "image/svg+xml": ".svg",
        "image/jpeg": ".jpg",
        "image/webp": ".webp",
        "font/woff2": ".woff2",
        "font/woff": ".woff",
    }
    ext = ext_map.get(mime, ".bin")
    filename = f"{uuid[:8]}{ext}"
    out_path = OUT_DIR / filename
    
    if mime.startswith("text/") or mime == "application/json":
        out_path.write_text(raw.decode("utf-8", errors="replace"), encoding="utf-8")
    else:
        out_path.write_bytes(raw)
    
    uuid_to_filename[uuid] = filename
    print(f"  Saved {filename} ({mime}, {len(raw)} bytes)")

# Rebuild template with local file references
if template:
    rebuilt = template
    for uuid, filename in uuid_to_filename.items():
        rebuilt = rebuilt.replace(uuid, filename)
    (OUT_DIR / "index.html").write_text(rebuilt, encoding="utf-8")
    print(f"\nRebuilt HTML saved to reach_extracted/index.html")

print("\nDone. Open reach_extracted/index.html in a browser.")

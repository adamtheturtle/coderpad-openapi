"""Check published CoderPad endpoints and field changes without credentials."""

import argparse
import concurrent.futures
import difflib
import hashlib
import json
from pathlib import Path
import re
import sys
import subprocess

ROOT = Path(__file__).resolve().parents[1]
INDEX = "https://developers.coderpad.io/llms.txt"
PAGES = re.compile(r"https://developers\.coderpad\.io/reference/[a-zA-Z0-9_-]+\.md")
SNAPSHOT = ROOT / "scripts" / "reference.json"
METHODS = {"get", "post", "put", "delete", "patch", "head", "options", "trace"}


def fetch(url):
    return subprocess.check_output(
        ["curl", "--fail", "--silent", "--show-error", "--location",
         "--proto", "=https", "--retry", "2", "--max-time", "45", url],
        text=True,
    )


def parse(text):
    definition = text.split("OpenAPI definition", 1)[1]
    return json.JSONDecoder().raw_decode(definition[definition.index("{"):])[0]


def endpoints(document):
    for path, operations in document["paths"].items():
        normalized = re.sub(r"\{[^}]+\}", "{}", path.removeprefix("/api/").strip("/"))
        for method, operation in operations.items():
            if method in METHODS:
                yield f"{method.upper()} /{normalized}", operation


def contract(value, document, seen=(), names=False):
    """Expand referenced schemas and omit editorial text, retaining named fields."""
    if isinstance(value, list):
        return [contract(item, document, seen) for item in value]
    if not isinstance(value, dict):
        return value
    result = {}
    for key, item in value.items():
        if not names and key in {"example", "examples", "summary", "description", "externalDocs"}:
            continue
        if not names and key == "$ref" and item.startswith("#/") and item not in seen:
            target = document
            for part in item[2:].split("/"):
                target = target[part.replace("~1", "/").replace("~0", "~")]
            result[key] = contract(target, document, (*seen, item))
        else:
            result[key] = contract(item, document, seen, not names and key in {"properties", "headers"})
    return result


def fingerprint(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True).encode()).hexdigest()


def inventory(pages):
    result = {}
    for url, document in pages:
        entries = list(endpoints(document))
        if not entries:
            raise ValueError(f"No operations found in {url}")
        for endpoint, operation in entries:
            if endpoint in result:
                raise ValueError(f"Duplicate endpoint {endpoint}")
            result[endpoint] = {
                "reference": url,
                "contract": fingerprint(contract(operation, document)),
                "servers": [server["url"] for server in document.get("servers", [])],
            }
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--update", action="store_true", help="Save reviewed upstream signatures")
    parser.add_argument("--directory", type=Path, help="Read cached index and Markdown files")
    args = parser.parse_args()

    def load(url):
        if args.directory:
            return (args.directory / ("index" if url == INDEX else url.split("/")[-1])).read_text()
        return fetch(url)

    urls = sorted(set(PAGES.findall(load(INDEX))))
    if not urls:
        raise ValueError("No reference links in the documentation index")
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        current = inventory(zip(urls, map(parse, pool.map(load, urls)), strict=True))
    local = {
        name for spec in ROOT.glob("*openapi.json")
        for name, _ in endpoints(json.loads(spec.read_text()))
    }
    print(f"Checked {len(current)} published operations against {len(local)} local operations.")
    if current.keys() != local:
        print("Missing locally:", sorted(current.keys() - local))
        print("Only local:", sorted(local - current.keys()))
        return 1
    rendered = json.dumps(current, indent=2, sort_keys=True) + "\n"
    if args.update:
        SNAPSHOT.write_text(rendered)
        return 0
    previous = SNAPSHOT.read_text()
    if rendered != previous:
        sys.stdout.writelines(difflib.unified_diff(previous.splitlines(True), rendered.splitlines(True),
                                                   fromfile="reviewed", tofile="published", n=4))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())

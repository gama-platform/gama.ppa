"""Add the packages downloaded in <site>/download/ to the Debian repository served from <site>.

usage: update_repository.py <site> [--pre-release]

A stable release replaces every package of the repository.
A pre-release is added next to the current stable packages, renamed <package>-alpha,
and replaces the previous pre-release.
"""

import gzip
import os
import subprocess
import sys

from jinja2 import Environment, FileSystemLoader

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def read_stanzas(text):
    return [s.strip("\n") + "\n" for s in text.split("\n\n") if s.strip()]


def field(stanza, name):
    for line in stanza.splitlines():
        if line.startswith(f"{name}: "):
            return line.split(": ", 1)[1]
    raise KeyError(f"{name} is missing from:\n{stanza}")


def main(site, pre_release):
    packages_file = os.path.join(site, "Packages")

    # Paths are relative to the site: ./download/<tag>/<file>, redirected by _redirects
    scanned = subprocess.run(
        ["dpkg-scanpackages", "--multiversion", "."],
        cwd=site, check=True, capture_output=True, text=True,
    ).stdout
    new_packages = read_stanzas(scanned)
    if not new_packages:
        sys.exit(f"No package found in {site}/download/")

    kept = []
    if pre_release:
        new_packages = [s.replace(f"Package: {field(s, 'Package')}\n", f"Package: {field(s, 'Package')}-alpha\n", 1)
                        for s in new_packages]
        with open(packages_file) as f:
            kept = [s for s in read_stanzas(f.read()) if not field(s, "Package").endswith("-alpha")]

    stanzas = kept + new_packages
    # Same layout as dpkg-scanpackages: a blank line after each package
    index = "".join(s + "\n" for s in stanzas).encode()
    with open(packages_file, "wb") as f:
        f.write(index)
    with open(packages_file + ".gz", "wb") as f:
        f.write(gzip.compress(index, mtime=0))

    # Removed first, otherwise apt-ftparchive lists the old Release in the new one
    release_file = os.path.join(site, "Release")
    if os.path.exists(release_file):
        os.remove(release_file)
    release = subprocess.run(["apt-ftparchive", "release", "."], cwd=site, check=True, capture_output=True).stdout
    with open(release_file, "wb") as f:
        f.write(release)

    packages = [{
        "name": field(s, "Package"),
        "version": field(s, "Version"),
        "architecture": field(s, "Architecture"),
        "description": field(s, "Description"),
        "file": field(s, "Filename").removeprefix("./"),
        "debfile": os.path.basename(field(s, "Filename")),
    } for s in stanzas]

    template = Environment(loader=FileSystemLoader(os.path.join(ROOT, "templates"))).get_template("index.html")
    with open(os.path.join(site, "index.html"), "w") as f:
        f.write(template.render(
            all_packages=packages,
            latest_packages=[p for p in packages if not p["name"].endswith("-alpha")],
            alpha_packages=[p for p in packages if p["name"].endswith("-alpha")],
        ))
    print(index.decode())


if __name__ == "__main__":
    args = sys.argv[1:]
    if len(args) not in (1, 2) or args[1:] not in ([], ["--pre-release"]):
        sys.exit(__doc__)
    main(args[0], args[1:] == ["--pre-release"])

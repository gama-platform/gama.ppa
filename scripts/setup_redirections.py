import glob
import os
import sys

import apt_pkg

from jinja2 import Template

# This script redirects each package of the `Packages` file to its Github release:
# 1. With the _headers file (used by apt)
# 2. With a html page per package (used by browsers)
# and removes the html pages of the packages which aren't in the repository anymore

apt_pkg.init()

if len(sys.argv) != 2:
    print(f"usage: python {sys.argv[0]} <repository>")
    exit(1)

repo = sys.argv[1]
packages = []

with open("Packages", "r") as fp:
    for p in apt_pkg.TagFile(fp):
        file = os.path.basename(p["Filename"]).removesuffix(".html")
        # GAMA_<tag>_Linux[...].deb
        # The version of the package can't be used as tag: it is 2025.6.4 for the release 2025.06.4
        packages.append({"file": file, "tag": file.split("_")[1]})

for old_page in glob.glob("*.deb.html"):
    os.remove(old_page)

with open("templates/_headers_template", "r") as f:
    headers = Template(f.read()).render(repo=repo, packages=packages)
with open("__site/_headers", "w") as fw:
    fw.write(headers)

with open("templates/package_template", "r") as f:
    template_deb_file = Template(f.read())
for p in packages:
    with open(f"{p['file']}.html", "w") as fw:
        fw.write(template_deb_file.render(repo=repo, tag=p["tag"], file=p["file"]))

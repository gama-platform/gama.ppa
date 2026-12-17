import os

import apt_pkg

from jinja2 import Template 

apt_pkg.init()

alpha_packages = []
latest_packages = []

with open('Packages', 'r') as f:
    packages = apt_pkg.TagFile(f)
    for pkg in packages:
        package = { 
            "name": pkg['Package'] ,
            "version": pkg['Version'],
            "description": pkg['Description'],
            "architecture": pkg['Architecture'],
            "file": pkg['Filename'].removeprefix("./"),
            "debfile": os.path.basename(pkg['Filename'])
        }

        if pkg['Package'].endswith('alpha'):
            alpha_packages.append(package)
        else:
            latest_packages.append(package)

    all_packages = latest_packages + alpha_packages

    with open('index.html', 'w') as f_index:
        template = Template(open('templates/index_template', 'r').read())
        f_index.write(template.render(
            all_packages=all_packages,
            latest_packages=latest_packages,
            alpha_packages=alpha_packages
        ))

    with open('README.md', 'w') as f_md:
        template = Template(open('templates/README_template', 'r').read())
        f_md.write(template.render(
            all_packages=all_packages,
            latest_packages=latest_packages,
            alpha_packages=alpha_packages
        ))

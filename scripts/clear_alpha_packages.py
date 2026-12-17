import apt_pkg

# This script is called to purge the alpha packages from the Packages file


apt_pkg.init()

packagefile_new_content = []

with open('Packages', 'r') as f:
    packages = apt_pkg.TagFile(f)
    for pkg in packages:
        if not pkg['Package'].endswith('alpha'):
            packagefile_new_content.append(pkg)

with open('Packages', 'w') as fw:
    for pkg in packagefile_new_content:
        fw.write(str(pkg))
"""Build lingua-<version>.nvda-addon from the source files in this folder.

Every source file sits at the root of this repository, so the whole add-on can be
read in one place. This script puts them into the layout NVDA needs and zips it.
"""

import os
import zipfile

ROOT = os.path.dirname(os.path.abspath(__file__))
DIST = os.path.join(ROOT, "dist")

# Repository file -> path inside the add-on package.
LAYOUT = (
	("manifest.ini", "manifest.ini"),
	("lingua.py", "synthDrivers/lingua/__init__.py"),
	("langs.py", "synthDrivers/lingua/langs.py"),
	("engines.py", "synthDrivers/lingua/engines.py"),
	("routes.py", "synthDrivers/lingua/routes.py"),
	("plugin.py", "globalPlugins/lingua/__init__.py"),
	("readme.html", "doc/en/readme.html"),
)


def readManifest():
	values = {}
	with open(os.path.join(ROOT, "manifest.ini"), encoding="utf-8") as stream:
		for line in stream:
			if "=" not in line or line.lstrip().startswith("#"):
				continue
			key, value = line.split("=", 1)
			values[key.strip()] = value.strip().strip('"')
	return values


def build():
	values = readManifest()
	os.makedirs(DIST, exist_ok=True)
	target = os.path.join(DIST, "%s-%s.nvda-addon" % (values["name"], values["version"]))
	with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as archive:
		for source, inside in LAYOUT:
			archive.write(os.path.join(ROOT, source), inside)
	print(target)
	return target


if __name__ == "__main__":
	build()

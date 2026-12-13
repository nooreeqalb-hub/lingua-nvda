"""Which engine and voice read each language, and which language each script uses.

Two things are remembered in one small file: the route for every language, and
the language chosen for each script. A file written by an earlier version, which
held only the four routes, is still read.
"""

import json
import os

import globalVars
import logHandler

from . import langs

log = logHandler.log

FILE_NAME = "lingua.json"
FORMAT = 2

ENGINES = ("eloquence", "espeak")


def _path():
	try:
		return os.path.join(globalVars.appArgs.configPath, FILE_NAME)
	except Exception:
		return None


def default_routes(has_eloquence):
	"""eSpeak NG for every language, and Eloquence for English when it is there."""
	routes = {}
	for lang in langs.languages():
		routes[lang] = {"engine": "espeak", "voice": langs.voice_of(lang)}
	if has_eloquence:
		routes["en"] = {"engine": "eloquence", "voice": None}
	return routes


def default_scripts():
	return langs.default_scripts()


def _read(path):
	try:
		with open(path, encoding="utf-8") as handle:
			saved = json.load(handle)
	except Exception:
		log.warning("Lingua: could not read %s, using the defaults" % path, exc_info=True)
		return None
	if not isinstance(saved, dict):
		return None
	return saved


def _apply_routes(routes, saved, has_eloquence):
	if not isinstance(saved, dict):
		return
	for lang, route in saved.items():
		if lang not in routes or not isinstance(route, dict):
			continue
		engine = route.get("engine")
		if engine not in ENGINES:
			continue
		if engine == "eloquence" and not has_eloquence:
			continue
		voice = route.get("voice")
		if voice is not None and not isinstance(voice, str):
			continue
		routes[lang] = {"engine": engine, "voice": voice}


def _apply_scripts(scripts, saved):
	if not isinstance(saved, dict):
		return
	for script, lang in saved.items():
		available = langs.choices(script)
		if not available:
			continue
		if lang == langs.AUTO or lang in available:
			scripts[script] = lang


def load(has_eloquence):
	"""The saved routes and script choices, with the defaults for anything missing."""
	routes = default_routes(has_eloquence)
	scripts = default_scripts()
	path = _path()
	if not path or not os.path.isfile(path):
		return routes, scripts
	saved = _read(path)
	if saved is None:
		return routes, scripts
	if "routes" in saved or "scripts" in saved:
		# Written by this version: the routes and the script choices side by side.
		_apply_routes(routes, saved.get("routes"), has_eloquence)
		_apply_scripts(scripts, saved.get("scripts"))
	else:
		# Written by 1.0.0, when the file was the routes themselves.
		_apply_routes(routes, saved, has_eloquence)
	return routes, scripts


def save(routes, scripts):
	path = _path()
	if not path:
		return False
	try:
		with open(path, "w", encoding="utf-8") as handle:
			json.dump(
				{"version": FORMAT, "routes": routes, "scripts": scripts},
				handle,
				ensure_ascii=False,
				indent=1,
			)
		return True
	except Exception:
		log.warning("Lingua: could not save %s" % path, exc_info=True)
		return False

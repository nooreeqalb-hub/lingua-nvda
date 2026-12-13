"""Which engine and voice reads each language."""

import json
import os

import globalVars
import logHandler

log = logHandler.log

FILE_NAME = "lingua.json"

DEFAULTS = {
	"en": {"engine": "eloquence", "voice": None},
	"hi": {"engine": "espeak", "voice": "hi"},
	"ur": {"engine": "espeak", "voice": "ur"},
	"ar": {"engine": "espeak", "voice": "ar"},
}

ESPEAK_VOICES = {"hi": "hi", "ur": "ur", "ar": "ar", "en": None}


def _path():
	try:
		return os.path.join(globalVars.appArgs.configPath, FILE_NAME)
	except Exception:
		return None


def default_routes(has_eloquence):
	routes = {}
	for lang, route in DEFAULTS.items():
		routes[lang] = dict(route)
	if not has_eloquence:
		routes["en"] = {"engine": "espeak", "voice": None}
	return routes


def load(has_eloquence):
	"""The saved routes, or the defaults when there is nothing usable saved."""
	routes = default_routes(has_eloquence)
	path = _path()
	if not path or not os.path.isfile(path):
		return routes
	try:
		with open(path, encoding="utf-8") as handle:
			saved = json.load(handle)
	except Exception:
		log.warning("Lingua: could not read %s, using the defaults" % path, exc_info=True)
		return routes
	if not isinstance(saved, dict):
		return routes
	for lang, route in saved.items():
		if lang not in routes or not isinstance(route, dict):
			continue
		engine = route.get("engine")
		if engine not in ("eloquence", "espeak"):
			continue
		if engine == "eloquence" and not has_eloquence:
			continue
		routes[lang] = {"engine": engine, "voice": route.get("voice")}
	return routes


def save(routes):
	path = _path()
	if not path:
		return False
	try:
		with open(path, "w", encoding="utf-8") as handle:
			json.dump(routes, handle, ensure_ascii=False, indent=1)
		return True
	except Exception:
		log.warning("Lingua: could not save %s" % path, exc_info=True)
		return False

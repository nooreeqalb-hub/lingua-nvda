"""What each script is read with: a synthesizer, a voice and a language.

One small file remembers, for every script Lingua knows, which synthesizer reads
it, which of that synthesizer's voices, and which language of the script it is.
Nothing here is worked out from what happens to be installed; the defaults only
keep the way Lingua read before settings existed, so a person who never opens
the settings hears no change.
"""

import json
import os

import globalVars
import logHandler

from . import engines, langs

log = logHandler.log

FILE_NAME = "lingua.json"
FORMAT = 3


def _path():
	try:
		return os.path.join(globalVars.appArgs.configPath, FILE_NAME)
	except Exception:
		return None


def default_voice(driver, language):
	"""The voice a script gets before anyone chooses one.

	eSpeak NG is given the voice of the script's language, which is how Lingua
	has always read every language but English. Any other synthesizer is left
	with the voice its own settings already have, so English sounds the way the
	person set it.
	"""
	if driver != engines.ESPEAK:
		return None
	if not language or language == langs.AUTO:
		return None
	return langs.voice_of(language)


def default_scripts(previous=None):
	"""The scripts as Lingua reads them for someone who never opens the settings.

	Latin, and so English, is read with the synthesizer the person was already
	using before Lingua, in the voice they had set there. Every other script is
	read with eSpeak NG, in the first language of that script.
	"""
	latin = previous or engines.ESPEAK
	if not engines.is_installed(latin):
		latin = engines.ESPEAK
	scripts = {}
	for script in langs.SCRIPTS:
		language = langs.choices(script)[0]
		if script == "latin":
			# Latin is left with whatever voice that synthesizer is already on,
			# so English sounds the way the person had it.
			scripts[script] = {"driver": latin, "voice": None, "language": language}
			continue
		scripts[script] = {
			"driver": engines.ESPEAK,
			"voice": default_voice(engines.ESPEAK, language),
			"language": language,
		}
	return scripts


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


def _valid_language(script, language):
	if language == langs.AUTO:
		return True
	return language in langs.choices(script)


def _apply_new(scripts, saved):
	"""Read the file this version writes: one entry per script."""
	for script, entry in saved.items():
		if script not in scripts or not isinstance(entry, dict):
			continue
		language = entry.get("language")
		if not _valid_language(script, language):
			continue
		driver = entry.get("driver")
		if not isinstance(driver, str) or not engines.is_installed(driver):
			continue
		voice = entry.get("voice")
		if voice is not None and not isinstance(voice, str):
			continue
		scripts[script] = {"driver": driver, "voice": voice, "language": language}


def _apply_old(scripts, saved):
	"""Read a file written before the settings existed.

	1.1.x kept a route per language, with an engine and a voice, and the
	language chosen for each script beside it. 1.0.0 kept only the routes. Both
	are turned into one entry per script, keeping the voice each language had.
	"""
	old_routes = saved.get("routes")
	if not isinstance(old_routes, dict):
		old_routes = saved
	old_scripts = saved.get("scripts")
	if not isinstance(old_scripts, dict):
		old_scripts = {}
	for script, entry in scripts.items():
		language = old_scripts.get(script)
		if language != langs.AUTO and language not in langs.choices(script):
			language = entry["language"]
		entry["language"] = language
		route = old_routes.get(language) if language != langs.AUTO else None
		if not isinstance(route, dict):
			# Nothing saved for this language: give it the voice it comes with.
			entry["voice"] = None if script == "latin" else default_voice(entry["driver"], language)
			continue
		driver = route.get("engine")
		if not isinstance(driver, str) or not engines.is_installed(driver):
			continue
		entry["driver"] = driver
		voice = route.get("voice")
		entry["voice"] = voice if isinstance(voice, str) else default_voice(driver, language)


def load(previous=None):
	"""The saved choice for every script, with the defaults for anything missing."""
	scripts = default_scripts(previous)
	path = _path()
	if not path or not os.path.isfile(path):
		return scripts
	saved = _read(path)
	if saved is None:
		return scripts
	if saved.get("version") == FORMAT and isinstance(saved.get("scripts"), dict):
		_apply_new(scripts, saved["scripts"])
	else:
		_apply_old(scripts, saved)
	return scripts


def save(scripts):
	path = _path()
	if not path:
		return False
	try:
		with open(path, "w", encoding="utf-8") as handle:
			json.dump(
				{"version": FORMAT, "scripts": scripts},
				handle,
				ensure_ascii=False,
				indent=1,
			)
		return True
	except Exception:
		log.warning("Lingua: could not save %s" % path, exc_info=True)
		return False

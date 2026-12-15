"""Starting and stopping other NVDA synthesizers from inside Lingua.

Each engine is an ordinary NVDA synthesizer driver, imported the same way NVDA
imports one for itself, and kept alive while Lingua is the active synthesizer.
Lingua writes its own driver; it borrows no code from other add-ons.

Lingua keeps no list of which synthesizers are suitable and never looks for a
particular one. Whatever NVDA has installed can be chosen, by the person using
it, in Lingua's settings.
"""

import importlib
import threading

import config
import logHandler
import synthDriverHandler

log = logHandler.log

# Synthesizers that are themselves routers. Never use one of these as an engine.
ROUTERS = ("lingua", "autoTTS", "AutoLang", "worldvoice", "multiLang", "multilang")

ESPEAK = "espeak"
ESPEAK_LABEL = "eSpeak NG"


def driver_module(name):
	"""The module for a synthesizer driver name, or None when it cannot be imported."""
	if not name or name in ROUTERS:
		return None
	try:
		module = importlib.import_module("synthDrivers.%s" % name)
	except Exception:
		return None
	if getattr(module, "SynthDriver", None) is None:
		return None
	return module


def is_installed(name):
	return driver_module(name) is not None


def installed_drivers():
	"""Every synthesizer Lingua can use, as (name, label), in NVDA's own order."""
	found = []
	seen = set()
	try:
		catalogue = synthDriverHandler.getSynthList()
	except Exception:
		log.warning("Lingua: could not list the installed synthesizers", exc_info=True)
		catalogue = []
	for entry in catalogue:
		try:
			name = entry[0]
			description = entry[1]
		except Exception:
			continue
		if name in ROUTERS or name in seen or not is_installed(name):
			continue
		seen.add(name)
		found.append((name, (description or name).strip()))
	if ESPEAK not in seen and is_installed(ESPEAK):
		found.append((ESPEAK, ESPEAK_LABEL))
	return found


def driver_label(name):
	"""How a synthesizer is named out loud."""
	for key, label in installed_drivers():
		if key == name:
			return label
	return name


def previous_synth():
	"""The synthesizer the person was using before Lingua, when Lingua can use it.

	This is the only synthesizer Lingua knows anything about, and it is known
	from NVDA's own setting, not by looking for a particular driver. When there
	is none, or it is a router that cannot be nested, eSpeak NG is used.
	"""
	try:
		name = config.conf["speech"]["synth"]
	except Exception:
		name = None
	if not name or name in ROUTERS or name == "auto":
		return ESPEAK
	if not is_installed(name):
		return ESPEAK
	return name


def driver_voices(name):
	"""The voices a synthesizer offers, as {id: label}, without keeping it running."""
	module = driver_module(name)
	if module is None:
		return {}
	driver = None
	voices = {}
	try:
		driver = module.SynthDriver()
		driver.initSettings()
		for key, info in (driver.availableVoices or {}).items():
			label = (getattr(info, "name", "") or "").strip()
			language = (getattr(info, "language", "") or "").strip()
			if label and language:
				label = "%s (%s)" % (label, language)
			voices[str(key)] = label or str(key)
	except Exception:
		log.warning("Lingua: could not ask %s for its voices" % name, exc_info=True)
	finally:
		if driver is not None:
			try:
				driver.terminate()
			except Exception:
				pass
	return voices


class Engine:
	"""One synthesizer driver, started on demand."""

	def __init__(self, key, label=None):
		self.key = key
		self.label = label or driver_label(key)
		self.driver = None
		self.error = None

	@property
	def running(self):
		return self.driver is not None

	def start(self):
		"""Start the driver. Returns the driver, or None with self.error set."""
		if self.driver is not None:
			return self.driver
		module = driver_module(self.key)
		if module is None:
			self.error = "not installed"
			return None
		try:
			driver = module.SynthDriver()
			driver.initSettings()
			try:
				# The voice and the speed this synthesizer was last given.
				driver.loadSettings()
			except Exception:
				log.warning("Lingua: %s has no settings to load" % self.label, exc_info=True)
		except Exception as error:  # a broken engine must never take Lingua down
			log.error("Lingua: %s (%s) could not start" % (self.label, self.key), exc_info=True)
			self.error = str(error) or error.__class__.__name__
			self.driver = None
			return None
		self.driver = driver
		self.error = None
		log.info("Lingua: started %s (%s)" % (self.label, self.key))
		return driver

	def stop(self):
		driver, self.driver = self.driver, None
		if driver is None:
			return
		try:
			driver.cancel()
		except Exception:
			log.error("Lingua: %s did not cancel cleanly" % self.label, exc_info=True)
		try:
			driver.terminate()
		except Exception:
			log.error("Lingua: %s did not stop cleanly" % self.label, exc_info=True)

	def speak(self, speechSequence):
		self.driver.speak(speechSequence)

	def cancel(self):
		if self.driver is not None:
			try:
				self.driver.cancel()
			except Exception:
				log.error("Lingua: %s did not cancel cleanly" % self.label, exc_info=True)

	def set_voice(self, voiceId):
		"""Pick a voice by id, using a nearby voice of the same language if need be.

		A driver may name a language by an accent ("en-us" rather than "en"), and
		one build may not have every voice another has. Trying the plain id first,
		then the accents of it, then any voice whose own language is the one asked
		for, keeps a language reachable on whatever is installed.
		Returns True when a voice was set, False when this engine has none for it.
		"""
		if self.driver is None or not voiceId:
			return True
		candidates = self.voice_ids(voiceId)
		candidates.append(voiceId)
		for candidate in candidates:
			try:
				self.driver.voice = candidate
				return True
			except Exception:
				continue
		log.warning("Lingua: %s has no voice %r" % (self.label, voiceId))
		return False

	def has_voice(self, voiceId):
		"""Whether this engine can speak a language at all, without changing anything."""
		if self.driver is None:
			return False
		if not voiceId:
			return True
		try:
			available = self.driver.availableVoices
		except Exception:
			return True
		if not available:
			# This driver does not list its voices; let the attempt decide.
			return True
		return bool(self.voice_ids(voiceId))

	def voice_name(self, voiceId):
		"""The name a synthesizer gives one of its voices, or None."""
		if self.driver is None or not voiceId:
			return None
		try:
			info = (self.driver.availableVoices or {}).get(voiceId)
		except Exception:
			return None
		name = (getattr(info, "name", "") or "").strip() if info is not None else ""
		return name or None

	def voice_ids(self, voiceId):
		"""The ids this engine offers for a language, best first, without the raw id."""
		wanted = str(voiceId).lower()
		try:
			available = self.driver.availableVoices
		except Exception:
			available = {}
		found = []
		try:
			keys = {str(key).lower(): key for key in available}
		except Exception:
			keys = {}
		if wanted in keys:
			found.append(keys[wanted])
		for key in sorted(keys):
			if key.startswith(wanted + "-") or key.startswith(wanted + "_"):
				found.append(keys[key])
		try:
			for key, info in available.items():
				language = (getattr(info, "language", "") or "").lower()
				if language == wanted or language.startswith(wanted + "-") or language.startswith(wanted + "_"):
					found.append(key)
		except Exception:
			pass
		seen = set()
		ordered = []
		for key in found:
			if key in seen:
				continue
			seen.add(key)
			ordered.append(key)
		return ordered


class EngineHost:
	"""Keeps one driver per synthesizer, and remembers what failed."""

	def __init__(self):
		self.engines = {}
		self._lock = threading.RLock()

	def get(self, key):
		"""The engine for a synthesizer, made on first use; None when not installed."""
		if not key:
			return None
		with self._lock:
			engine = self.engines.get(key)
			if engine is not None:
				return engine
			if not is_installed(key):
				return None
			engine = Engine(key)
			self.engines[key] = engine
			return engine

	def start(self, key):
		engine = self.get(key)
		if engine is None:
			return None
		return engine.start()

	def start_all(self, keys):
		started = {}
		for key in keys:
			started[key] = self.start(key)
		return started

	def stop_all(self):
		with self._lock:
			for engine in self.engines.values():
				engine.stop()

	def cancel_all(self):
		for engine in self.engines.values():
			engine.cancel()

	def failures(self):
		return {key: engine for key, engine in self.engines.items() if not engine.running}

	def labels(self):
		return {key: engine.label for key, engine in self.engines.items()}

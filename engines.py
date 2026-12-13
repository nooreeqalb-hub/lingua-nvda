"""Starting and stopping other NVDA synthesizers from inside Lingua.

Each engine is an ordinary NVDA synthesizer driver, imported the same way NVDA
imports one for itself, and kept alive while Lingua is the active synthesizer.
Lingua writes its own driver; it borrows no code from other add-ons.
"""

import importlib
import threading

import logHandler
import synthDriverHandler

log = logHandler.log

# Names the Eloquence driver ships under, most likely first.
ELOQUENCE_MODULES = ("eloquence", "ibmeci", "ibmtts", "eloquence_thunder", "eloquence3")
# Synthesizers that are themselves routers. Never use one of these as an engine.
ROUTERS = ("lingua", "autoTTS", "AutoLang", "worldvoice", "multiLang", "multilang")

ESPEAK_LABEL = "eSpeak NG"


class Engine:
	"""One synthesizer driver, started on demand."""

	def __init__(self, key, module, label):
		self.key = key
		self.module = module
		self.label = label
		self.driver = None
		self.error = None

	@property
	def running(self):
		return self.driver is not None

	def start(self):
		"""Start the driver. Returns the driver, or None with self.error set."""
		if self.driver is not None:
			return self.driver
		try:
			module = importlib.import_module("synthDrivers.%s" % self.module)
			driver = module.SynthDriver()
			driver.initSettings()
		except Exception as error:  # a broken engine must never take Lingua down
			log.error("Lingua: %s (%s) could not start" % (self.label, self.module), exc_info=True)
			self.error = str(error) or error.__class__.__name__
			self.driver = None
			return None
		self.driver = driver
		self.error = None
		log.info("Lingua: started %s (%s)" % (self.label, self.module))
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

		eSpeak NG names some languages by an accent ("en-us" rather than "en"), and
		an older or newer eSpeak NG may not have every language at all. Trying the
		plain id first, then the accents of it, then any voice whose own language is
		the one asked for, keeps a language reachable on whatever build is installed.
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


def _driver_module(name):
	"""The module for a synthesizer driver name, or None when it cannot be imported."""
	try:
		module = importlib.import_module("synthDrivers.%s" % name)
	except Exception:
		return None
	if getattr(module, "SynthDriver", None) is None:
		return None
	return module


def find_eloquence():
	"""The module name of the Eloquence driver installed on this machine, or None."""
	for name in ELOQUENCE_MODULES:
		if _driver_module(name) is not None:
			return name
	# Fall back to whatever name this machine gives it.
	try:
		catalogue = synthDriverHandler.getSynthList()
	except Exception:
		log.warning("Lingua: could not list the installed synthesizers", exc_info=True)
		return None
	for name, description in catalogue:
		if name in ROUTERS or name in ELOQUENCE_MODULES:
			continue
		text = ("%s %s" % (name, description or "")).lower()
		if "eloquence" in text or "ibm tts" in text or "ibmtts" in text:
			if _driver_module(name) is not None:
				return name
	return None


class EngineHost:
	"""Keeps one driver per engine, and remembers what failed."""

	def __init__(self, eloquence_module=None):
		self.engines = {}
		self._lock = threading.RLock()
		self.eloquence_module = eloquence_module
		self.engines["espeak"] = Engine("espeak", "espeak", ESPEAK_LABEL)
		if eloquence_module:
			self.engines["eloquence"] = Engine("eloquence", eloquence_module, "Eloquence")

	def get(self, key):
		with self._lock:
			return self.engines.get(key)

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

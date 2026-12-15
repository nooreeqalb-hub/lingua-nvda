# Lingua: one NVDA synthesizer that reads each language with its own engine.
# Copyright (C) 2026 The Lingua project. GPL-2.0-or-later, the same licence as NVDA.
"""Lingua's synthesizer driver.

NVDA talks to this driver. The driver splits every utterance into runs of one
language, hands each run to the synthesizer chosen for that script, and reports
back to NVDA when the last run has finished. It starts its engines itself; it
does not depend on another add-on to do it.

Which synthesizer, voice and language each script is read with is the person's
own choice, made in Lingua's settings. Lingua never looks for a particular
synthesizer, never prefers one, and never mentions one by name.
"""

import threading

import logHandler
import synthDriverHandler
import ui
import wx
from speech.commands import (
	BreakCommand,
	CharacterModeCommand,
	IndexCommand,
	LangChangeCommand,
	PitchCommand,
	RateCommand,
	VolumeCommand,
)
from synthDriverHandler import (
	SynthDriver as BaseSynthDriver,
	VoiceInfo,
	synthDoneSpeaking,
	synthIndexReached,
)

from . import engines, langs, routes

log = logHandler.log

# A voice nobody has chosen yet, told apart from a chosen "no particular voice".
UNSET = object()

SUPPORTED_COMMANDS = frozenset(
	{
		IndexCommand,
		LangChangeCommand,
		PitchCommand,
		RateCommand,
		VolumeCommand,
		BreakCommand,
		CharacterModeCommand,
	},
)


class SynthDriver(BaseSynthDriver):
	name = "lingua"
	description = "Lingua (a voice for each language)"
	supportedCommands = SUPPORTED_COMMANDS
	supportedNotifications = frozenset({synthIndexReached, synthDoneSpeaking})
	# Rate, pitch and voice are the engines' business. Which synthesizer and
	# voice read each script is chosen in Lingua's settings, not here.
	supportedSettings = frozenset()

	@classmethod
	def check(cls):
		return True

	def __init__(self):
		super().__init__()
		self._lock = threading.RLock()
		self._runs = []
		self._run_index = 0
		self._timer = None
		self._awaiting = False
		self._pending_notice = None
		self._notices = []
		self._announced = set()
		self._announced_voice = set()
		self._previous = engines.previous_synth()
		self._host = engines.EngineHost()
		self._scripts = routes.load(self._previous)
		self._start_engines()
		synthIndexReached.register(self._relay_index)
		synthDoneSpeaking.register(self._relay_done)
		# Say once, out loud, which synthesizer each script got and how to test it.
		self._speak_soon(self._ready_text())

	def _ready_text(self):
		"""One short line naming what the scripts got, and the way to test them."""
		parts = list(self._notices)
		self._notices = []
		by_driver = {}
		for script in sorted(self._scripts):
			route = self._scripts.get(script) or {}
			driver = route.get("driver") or engines.ESPEAK
			engine = self._host.get(driver)
			label = engine.label if engine is not None else engines.driver_label(driver)
			by_driver.setdefault(label, []).append(script)
		parts.append("Lingua is ready.")
		for label, scripts in by_driver.items():
			names = [langs.script_name(script) for script in scripts]
			if len(names) == 1:
				parts.append("%s is read with %s." % (names[0], label))
			elif len(names) <= 4:
				joined = ", ".join(names[:-1]) + " and " + names[-1]
				parts.append("%s are read with %s." % (joined, label))
			else:
				parts.append("%s and %d more scripts are read with %s." % (names[0], len(names) - 1, label))
		parts.append(
			"To test every language, open the NVDA menu, Tools, Lingua, Test every language. "
			"To choose the voice for a script, open the same menu, Lingua settings.",
		)
		return " ".join(parts)

	# Starting up

	def _start_engines(self):
		"""Start one engine per synthesizer a script is set to, and eSpeak NG too."""
		wanted = []
		for script in sorted(self._scripts):
			key = (self._scripts.get(script) or {}).get("driver") or engines.ESPEAK
			if key not in wanted:
				wanted.append(key)
		if engines.ESPEAK not in wanted:
			wanted.append(engines.ESPEAK)
		for key in wanted:
			engine = self._host.get(key)
			if engine is None:
				self._fall_back_from(key)
				continue
			if engine.start() is None:
				self._fall_back_from(key)
		floor = self._host.get(engines.ESPEAK)
		if floor is None or not floor.running:
			# Lingua has nothing to speak with. Refuse to load, so NVDA keeps
			# (or returns to) a synthesizer that works.
			self._host.stop_all()
			raise RuntimeError("Lingua could not start eSpeak NG, so it cannot speak at all.")

	def _fall_back_from(self, key):
		"""Give the scripts that wanted a broken synthesizer eSpeak NG, and say so."""
		engine = self._host.get(key)
		label = engine.label if engine is not None else engines.driver_label(key)
		affected = [
			script for script in sorted(self._scripts)
			if (self._scripts.get(script) or {}).get("driver") == key
		]
		if not affected:
			return
		for script in affected:
			language = (self._scripts.get(script) or {}).get("language") or langs.choices(script)[0]
			self._scripts[script] = {
				"driver": engines.ESPEAK,
				"voice": routes.default_voice(engines.ESPEAK, language),
				"language": language,
			}
		names = ", ".join(langs.script_name(script) for script in affected)
		self._notices.append(
			"Lingua: %s could not start. %s is read with %s." % (label, names, engines.ESPEAK_LABEL),
		)

	def _speak_soon(self, text):
		"""Say something through NVDA once we are back in the event loop."""
		try:
			wx.CallAfter(ui.message, text)
		except Exception:
			log.error("Lingua: could not speak the startup notice", exc_info=True)

	# Speaking

	def speak(self, speechSequence):
		runs = langs.split(speechSequence, self._script_languages())
		log.info("Lingua: speaking %d run(s): %s" % (len(runs), [lang for lang, _items in runs]))
		if not runs:
			# Nothing to say, but NVDA is still waiting to hear that we finished.
			synthDoneSpeaking.notify(synth=self)
			return
		with self._lock:
			self._cancel_timer()
			self._runs = runs
			self._run_index = 0
		self._speak_run()

	def _speak_run(self):
		"""Speak the current run, then wait for its engine to finish."""
		while True:
			with self._lock:
				if self._run_index >= len(self._runs):
					finished = True
					items = []
					lang = None
				else:
					finished = False
					lang, items = self._runs[self._run_index]
			if finished:
				self._finish()
				return
			engine = self._engine_for(lang)
			if engine is None:
				# Nothing can read this run. Skip it rather than leave NVDA silent.
				log.warning("Lingua: no engine for %r" % lang)
				with self._lock:
					self._run_index += 1
				continue
			items = list(items)
			notice, self._pending_notice = self._pending_notice, None
			voice_notice = self._set_voice(engine, lang)
			for extra in (voice_notice, notice):
				if extra:
					items.insert(0, extra + " ")
			log.info("Lingua: run %d of %d on %s (%s)" % (self._run_index + 1, len(self._runs), engine.label, lang))
			self._arm_timer(items)
			self._awaiting = True
			try:
				engine.speak(items)
			except Exception:
				log.error("Lingua: %s failed to speak" % engine.label, exc_info=True)
				self._awaiting = False
				self._cancel_timer()
				with self._lock:
					self._run_index += 1
				continue
			return

	def _set_voice(self, engine, lang):
		"""Give a run the voice its script is set to.

		No voice chosen means the synthesizer's own voice, which is what English
		gets by default so it sounds the way the person set it. If the chosen
		voice is not there, say so once and use English rather than stay silent.
		"""
		route = self._route_for(lang)
		voice = route.get("voice")
		if voice is None and route.get("language") == langs.AUTO:
			# Automatic: each language it can land on keeps its own voice.
			voice = langs.voice_of(lang)
		if voice is None:
			return None
		if engine.set_voice(voice):
			return None
		if lang in self._announced_voice:
			return None
		self._announced_voice.add(lang)
		log.warning("Lingua: %s has no voice for %r" % (engine.label, lang))
		engine.set_voice("en")
		return "Lingua: there is no %s voice here. Reading it with the English voice." % (
			langs.english_name(lang),
		)

	def _engine_for(self, lang):
		"""The working engine for a language, falling back to eSpeak NG once, loudly."""
		route = self._route_for(lang)
		key = route.get("driver") or engines.ESPEAK
		engine = self._host.get(key)
		if engine is not None and engine.start() is not None:
			return engine
		if key == engines.ESPEAK:
			return None
		label = engine.label if engine is not None else engines.driver_label(key)
		self._fall_back_from(key)
		if key not in self._announced:
			self._announced.add(key)
			self._pending_notice = "Lingua: %s could not start. %s is read with %s." % (
				label,
				langs.english_name(lang),
				engines.ESPEAK_LABEL,
			)
		return self._engine_for(lang)

	def _finish(self):
		with self._lock:
			self._runs = []
			self._run_index = 0
			self._awaiting = False
		synthDoneSpeaking.notify(synth=self)

	# Relaying what the engines report

	def _relay_index(self, synth=None, index=None):
		if synth is None or synth is self or not self._is_child(synth):
			return
		synthIndexReached.notify(synth=self, index=index)

	def _relay_done(self, synth=None):
		if synth is None or synth is self or not self._is_child(synth):
			return
		if not self._awaiting:
			# A late report from an utterance that is already over.
			return
		self._awaiting = False
		self._cancel_timer()
		with self._lock:
			self._run_index += 1
		# The report arrives on the engine's own thread; speak the next run on
		# NVDA's main thread, where synthesizer settings belong.
		try:
			wx.CallAfter(self._speak_run)
		except Exception:
			log.error("Lingua: could not continue after a run", exc_info=True)

	def _is_child(self, synth):
		for engine in self._host.engines.values():
			if engine.driver is synth:
				return True
		return False

	# The watchdog: an engine that never says it finished must not stop NVDA

	def _arm_timer(self, items):
		self._cancel_timer()
		text = langs.text_of(items)
		seconds = min(30.0, max(2.0, len(text) / 10.0 + 2.0))
		index = self._run_index
		timer = threading.Timer(seconds, self._on_timeout, args=(index,))
		timer.daemon = True
		self._timer = timer
		timer.start()

	def _cancel_timer(self):
		timer, self._timer = self._timer, None
		if timer is not None:
			try:
				timer.cancel()
			except Exception:
				pass

	def _on_timeout(self, index):
		with self._lock:
			if index != self._run_index or not self._runs:
				return
			log.warning("Lingua: no end-of-speech report, moving on")
			self._awaiting = False
			self._run_index += 1
		try:
			wx.CallAfter(self._speak_run)
		except Exception:
			log.error("Lingua: could not move on after a timeout", exc_info=True)

	# Stopping

	def cancel(self):
		self._cancel_timer()
		with self._lock:
			self._runs = []
			self._run_index = 0
			self._awaiting = False
		self._host.cancel_all()

	def terminate(self):
		for action, handler in (
			(synthIndexReached, self._relay_index),
			(synthDoneSpeaking, self._relay_done),
		):
			try:
				action.unregister(handler)
			except Exception:
				pass
		self._cancel_timer()
		with self._lock:
			self._runs = []
			self._run_index = 0
			self._awaiting = False
		self._host.stop_all()
		try:
			super().terminate()
		except Exception:
			pass

	# What each script is read with

	def _route_for(self, lang):
		"""The chosen synthesizer, voice and language for a language's script."""
		script = langs.script_of_language(lang)
		route = self._scripts.get(script) if script else None
		if not isinstance(route, dict):
			route = self._scripts.get("latin") or {}
		if not route.get("driver"):
			route = {"driver": engines.ESPEAK, "voice": None, "language": "en"}
		return route

	def _script_languages(self):
		"""The language each script is set to, for splitting text into runs."""
		return {
			script: (route or {}).get("language") or langs.choices(script)[0]
			for script, route in self._scripts.items()
		}

	def script_language(self, script):
		"""The language a script is set to, or its default."""
		route = self._scripts.get(script) or {}
		language = route.get("language")
		if language:
			return language
		available = langs.choices(script)
		return available[0] if available else None

	def script_settings(self, script):
		"""What one script is read with, as a copy the settings dialog may change."""
		route = self._scripts.get(script)
		if not isinstance(route, dict):
			route = routes.default_scripts(self._previous).get(script) or {}
		return dict(route)

	def set_script_settings(self, script, driver=None, voice=UNSET, language=None):
		"""Choose what reads one script, and remember it. False when it is not possible."""
		if script not in langs.SCRIPTS:
			return False
		route = self.script_settings(script)
		if driver is not None:
			if not engines.is_installed(driver):
				return False
			route["driver"] = driver
		if language is not None:
			if language != langs.AUTO and language not in langs.choices(script):
				return False
			route["language"] = language
		if voice is not UNSET:
			route["voice"] = voice
		self._scripts[script] = route
		return routes.save(self._scripts)

	def set_script_language(self, script, lang):
		"""Choose the language for one script, and remember it."""
		return self.set_script_settings(script, language=lang)

	def apply_scripts(self, scripts):
		"""Take the settings dialog's choice for every script, and save them once."""
		updated = dict(self._scripts)
		for script, route in scripts.items():
			if script not in langs.SCRIPTS or not isinstance(route, dict):
				continue
			language = route.get("language")
			if language != langs.AUTO and language not in langs.choices(script):
				continue
			driver = route.get("driver")
			if not isinstance(driver, str) or not engines.is_installed(driver):
				continue
			voice = route.get("voice")
			if voice is not None and not isinstance(voice, str):
				continue
			updated[script] = {"driver": driver, "voice": voice, "language": language}
		self._scripts = updated
		return routes.save(self._scripts)

	@property
	def scripts(self):
		return {script: dict(route) for script, route in self._scripts.items()}

	# What the commands ask about

	def _label_for(self, lang):
		"""How one language is read, in words a listener can act on."""
		route = self._route_for(lang)
		key = route.get("driver") or engines.ESPEAK
		engine = self._host.get(key)
		label = engine.label if engine is not None else engines.driver_label(key)
		if engine is not None and not engine.running:
			return "%s, not working" % label
		voice = route.get("voice")
		if voice is None and route.get("language") == langs.AUTO:
			voice = langs.voice_of(lang)
		if voice:
			if engine is not None and engine.running and not engine.has_voice(voice):
				return "%s, no %s voice" % (label, langs.english_name(lang))
			if voice != langs.voice_of(lang):
				name = engine.voice_name(voice) if engine is not None else None
				return "%s, voice %s" % (label, name or voice)
		if not langs.has_own_voice(lang):
			borrowed = langs.borrowed_voice_name(lang)
			if borrowed:
				return "%s with the %s voice" % (label, borrowed)
		return label

	def _line_for(self, lang):
		return "%s, %s. %s" % (langs.english_name(lang), self._label_for(lang), langs.sample(lang))

	def test_text(self):
		"""One sentence per language Lingua is set to read, each named in English first.

		Spoken as a single utterance, so the name of a voice is heard before its
		sentence: a language that stays silent is named out loud before it goes quiet.
		"""
		return " ".join(self._line_for(lang) for lang in langs.configured(self._script_languages()))

	def all_test_text(self):
		"""One sentence for every language eSpeak NG can speak, named in English first."""
		return " ".join(self._line_for(lang) for lang in langs.languages())

	def status_text(self):
		"""What each script is read with, in as few words as it takes."""
		by_driver = {}
		for script in sorted(self._scripts):
			route = self._scripts.get(script) or {}
			driver = route.get("driver") or engines.ESPEAK
			by_driver.setdefault(driver, []).append(script)
		parts = ["Lingua."]
		for driver, scripts in by_driver.items():
			label = engines.driver_label(driver)
			engine = self._host.get(driver)
			if engine is not None and not engine.running:
				label = "%s, not working" % label
			names = [langs.script_name(script) for script in scripts]
			if len(scripts) == 1:
				parts.append("%s script is read with %s." % (names[0], label))
			elif len(scripts) <= 4:
				joined = ", ".join(names[:-1]) + " and " + names[-1]
				parts.append("%s are read with %s." % (joined, label))
			else:
				parts.append("%s and %d more scripts are read with %s." % (names[0], len(names) - 1, label))
		for script in langs.multi_choice_scripts():
			parts.append(
				"%s script: %s." % (langs.script_name(script), langs.choice_name(self.script_language(script))),
			)
		return " ".join(parts)

# Lingua: one NVDA synthesizer that reads each language with its own engine.
# Copyright (C) 2026 The Lingua project. GPL-2.0-or-later, the same licence as NVDA.
"""Lingua's synthesizer driver.

NVDA talks to this driver. The driver splits every utterance into runs of one
language, hands each run to the engine chosen for that language, and reports
back to NVDA when the last run has finished. It starts its engines itself; it
does not depend on another add-on to do it.
"""

import threading

import config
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
	description = "Lingua (one voice per language)"
	supportedCommands = SUPPORTED_COMMANDS
	supportedNotifications = frozenset({synthIndexReached, synthDoneSpeaking})
	# No settings of our own: rate, pitch and voice are the engines' business.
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
		self._previous_synth = self._remember_previous_synth()
		self._eloquence_module = engines.find_eloquence()
		self._host = engines.EngineHost(self._eloquence_module)
		self._routes = routes.load(bool(self._eloquence_module))
		self._start_engines()
		synthIndexReached.register(self._relay_index)
		synthDoneSpeaking.register(self._relay_done)
		# Say once, out loud, which engine each language got and how to test it.
		self._speak_soon(self._ready_text())

	def _ready_text(self):
		"""One line naming what each language got, and the way to test it."""
		parts = list(self._notices)
		self._notices = []
		by_engine = {}
		for lang in langs.LANGUAGES:
			engine = self._host.get(self._routes.get(lang, {}).get("engine") or "espeak")
			label = engine.label if engine is not None else engines.ESPEAK_LABEL
			by_engine.setdefault(label, []).append(langs.english_name(lang))
		parts.append("Lingua is ready.")
		for label, names in by_engine.items():
			joined = ", ".join(names[:-1]) + " and " + names[-1] if len(names) > 1 else names[0]
			verb = "is" if len(names) == 1 else "are"
			parts.append("%s %s read with %s." % (joined, verb, label))
		parts.append(
			"To test every language, open the NVDA menu, Tools, Lingua, Test every language.",
		)
		return " ".join(parts)

	# Starting up

	def _remember_previous_synth(self):
		"""The synthesizer NVDA was using before Lingua, for a way back."""
		try:
			name = config.conf["speech"]["synth"]
		except Exception:
			name = None
		if not name or name in ("auto", "lingua"):
			return "espeak"
		return name

	def _start_engines(self):
		wanted = []
		for lang in langs.LANGUAGES:
			key = self._routes[lang]["engine"]
			if key not in wanted:
				wanted.append(key)
		if "espeak" not in wanted:
			wanted.append("espeak")
		for key in wanted:
			engine = self._host.get(key)
			if engine is None:
				continue
			if engine.start() is None:
				self._fall_back_from(key)
		floor = self._host.get("espeak")
		if floor is None or not floor.running:
			# Lingua has nothing to speak with. Refuse to load, so NVDA keeps
			# (or returns to) a synthesizer that works.
			self._host.stop_all()
			raise RuntimeError("Lingua could not start eSpeak NG, so it cannot speak at all.")

	def _fall_back_from(self, key):
		"""Route the languages that wanted a broken engine to eSpeak, and say so."""
		engine = self._host.get(key)
		label = engine.label if engine is not None else key
		affected = [lang for lang in langs.LANGUAGES if self._routes[lang]["engine"] == key]
		if not affected:
			return
		for lang in affected:
			self._routes[lang] = {"engine": "espeak", "voice": routes.ESPEAK_VOICES.get(lang)}
		names = ", ".join(langs.english_name(lang) for lang in affected)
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
		runs = langs.split(speechSequence)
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
			if notice:
				items.insert(0, notice + " ")
			log.info("Lingua: run %d of %d on %s (%s)" % (self._run_index + 1, len(self._runs), engine.label, lang))
			engine.set_voice(self._routes.get(lang, {}).get("voice"))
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

	def _engine_for(self, lang):
		"""The working engine for a language, falling back to eSpeak once, loudly."""
		route = self._routes.get(lang) or self._routes.get("en") or {"engine": "espeak"}
		key = route.get("engine") or "espeak"
		engine = self._host.get(key)
		if engine is not None and engine.start() is not None:
			return engine
		if key == "espeak":
			return None
		label = engine.label if engine is not None else key
		self._routes[lang] = {"engine": "espeak", "voice": routes.ESPEAK_VOICES.get(lang)}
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

	# What the commands ask about

	def test_text(self):
		"""One sentence per language, each named in English first.

		Spoken as a single utterance, so the name of a voice is heard before its
		sentence: a language that stays silent is named out loud before it goes quiet.
		"""
		lines = []
		for lang in langs.LANGUAGES:
			route = self._routes.get(lang, {})
			engine = self._host.get(route.get("engine") or "espeak")
			label = engine.label if engine is not None else "no voice"
			if engine is not None and not engine.running:
				label = "%s, not working" % engine.label
			lines.append("%s, %s. %s" % (langs.english_name(lang), label, langs.sample(lang)))
		return " ".join(lines)

	def status_text(self):
		parts = []
		for engine in self._host.engines.values():
			parts.append("%s is %s" % (engine.label, "working" if engine.running else "not working"))
		if len(self._host.engines) == 1:
			parts.append("Eloquence is not installed")
		route_parts = []
		for lang in langs.LANGUAGES:
			engine = self._host.get(self._routes.get(lang, {}).get("engine") or "espeak")
			route_parts.append("%s: %s" % (langs.english_name(lang), engine.label if engine else "nothing"))
		return "Lingua. %s. %s." % (", ".join(parts), "; ".join(route_parts))

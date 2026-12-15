# Lingua: menu commands, the one-press voice test, and the language for a script.
# Copyright (C) 2026 The Lingua project. GPL-2.0-or-later, the same licence as NVDA.
"""Lingua's commands and settings.

The settings say, for each script, which synthesizer reads it, which of that
synthesizer's voices, and which language of the script it is. Everything listed
there is something NVDA actually has; nothing is chosen by looking for a
particular synthesizer.
"""

import globalPluginHandler
import gui
import logHandler
import scriptHandler
import speech
import synthDriverHandler
import ui
import wx

from synthDrivers.lingua import engines, langs, routes

log = logHandler.log

NOT_ACTIVE = (
	"Lingua is not the voice NVDA is using yet. "
	"The list of synthesizers is opening now. "
	"Choose Lingua and press Enter, then run the test again. "
	"To go back to your old voice, open the same list and choose it."
)

HELP = (
	"Lingua reads each language with its own voice. "
	"Choose Lingua in the list of synthesizers, NVDA control S. "
	"Then open the NVDA menu, Tools, Lingua, Test every language, "
	"or press NVDA control alt L. "
	"Every script, English included, is read with the synthesizer, voice and language "
	"you choose in the NVDA menu, Tools, Lingua, Lingua settings. "
	"Until you change them, English keeps the voice you already had, and every other "
	"language is read with eSpeak NG. "
	"Where one script is used by several languages, the language can also be changed "
	"from the same menu with Language for a script: press it until you hear the one you want. "
	"If a voice cannot start, Lingua says so out loud and reads that script with eSpeak NG. "
	"To go back to your old voice, press NVDA control S and choose it."
)

# The scripts in the order the settings list them: English first, then the two
# Rosh reads most, then the rest by name.
FIRST_SCRIPTS = ("latin", "devanagari", "arabic")

DEFAULT_VOICE_LABEL = "The synthesizer's own voice"


def _active_lingua():
	synth = synthDriverHandler.getSynth()
	if synth is not None and getattr(synth, "name", "") == "lingua":
		return synth
	return None


def _clear_the_queue():
	"""Drop anything stuck waiting, so the test is heard even after a jam."""
	for name in ("cancelSpeech", "cancel"):
		func = getattr(speech, name, None)
		if not callable(func):
			continue
		try:
			func()
			return
		except Exception:
			log.error("Lingua: %s failed" % name, exc_info=True)


def _script_order():
	first = [name for name in FIRST_SCRIPTS if name in langs.SCRIPTS]
	rest = sorted(
		(name for name in langs.SCRIPTS if name not in first),
		key=lambda name: langs.script_name(name),
	)
	return first + rest


class LinguaSettingsPanel(gui.settingsDialogs.SettingsPanel):
	"""One script at a time: which synthesizer, which voice, which language."""

	title = "Lingua"

	def makeSettings(self, settingsSizer):
		helper = gui.guiHelper.BoxSizerHelper(self, sizer=settingsSizer)
		intro = wx.StaticText(
			self,
			label=(
				"Choose what reads each script: the synthesizer, the voice and the language. "
				"Only synthesizers and voices installed in NVDA are listed. "
				"Changes take effect when you press OK."
			),
		)
		try:
			intro.Wrap(self.GetClientSize().width or 500)
		except Exception:
			pass
		helper.addItem(intro)
		synth = _active_lingua()
		if synth is not None:
			self._scripts = synth.scripts
		else:
			self._scripts = routes.load(engines.previous_synth())
		self._order = _script_order()
		self._drivers = engines.installed_drivers()
		self._voiceIds = [None]
		self._voiceCache = {}
		self.scriptChoice = helper.addLabeledControl(
			"&Script:", wx.Choice, choices=[langs.script_name(name) for name in self._order]
		)
		self.driverChoice = helper.addLabeledControl("&Synthesizer:", wx.Choice, choices=[])
		self.voiceChoice = helper.addLabeledControl("&Voice:", wx.Choice, choices=[])
		self.languageChoice = helper.addLabeledControl("&Language:", wx.Choice, choices=[])
		self._current = self._order[0]
		self.scriptChoice.Bind(wx.EVT_CHOICE, self._on_script)
		self.driverChoice.Bind(wx.EVT_CHOICE, self._on_driver)
		self.voiceChoice.Bind(wx.EVT_CHOICE, self._on_voice)
		self.languageChoice.Bind(wx.EVT_CHOICE, self._on_language)
		self.scriptChoice.SetSelection(0)
		self._show_script(self._order[0])

	# What the controls show

	def _chosen_script(self):
		index = self.scriptChoice.GetSelection()
		if 0 <= index < len(self._order):
			return self._order[index]
		return self._order[0]

	def _show_script(self, script):
		self._current = script
		route = self._scripts.get(script) or {}
		names = [name for name, label in self._drivers]
		self.driverChoice.Set([label for name, label in self._drivers])
		driver = route.get("driver") or engines.ESPEAK
		index = names.index(driver) if driver in names else 0
		self.driverChoice.SetSelection(index if names else -1)
		self._show_voices(names[index] if names else None, route.get("voice"))
		choices = list(langs.choices(script))
		self.languageChoice.Set([langs.choice_name(code) for code in choices])
		language = route.get("language") or choices[0]
		self.languageChoice.SetSelection(choices.index(language) if language in choices else 0)

	def _show_voices(self, driver, voice):
		if driver in self._voiceCache:
			voices = self._voiceCache[driver]
		else:
			voices = engines.driver_voices(driver) if driver else {}
			self._voiceCache[driver] = voices
		ids = [None] + list(voices)
		labels = [DEFAULT_VOICE_LABEL] + [voices[key] for key in voices]
		if voice and voice not in voices:
			ids.append(voice)
			labels.append("%s, no longer installed" % voice)
		self._voiceIds = ids
		self.voiceChoice.Set(labels)
		self.voiceChoice.SetSelection(ids.index(voice) if voice in ids else 0)

	def _collect(self, script):
		names = [name for name, label in self._drivers]
		index = self.driverChoice.GetSelection()
		driver = names[index] if 0 <= index < len(names) else engines.ESPEAK
		index = self.voiceChoice.GetSelection()
		voice = self._voiceIds[index] if 0 <= index < len(self._voiceIds) else None
		choices = list(langs.choices(script))
		index = self.languageChoice.GetSelection()
		language = choices[index] if 0 <= index < len(choices) else choices[0]
		self._scripts[script] = {"driver": driver, "voice": voice, "language": language}
		return self._scripts[script]

	# What happens when something is changed

	def _on_script(self, evt=None):
		self._collect(self._current)
		self._show_script(self._chosen_script())

	def _on_voice(self, evt=None):
		self._collect(self._current)

	def _on_driver(self, evt=None):
		script = self._chosen_script()
		names = [name for name, label in self._drivers]
		index = self.driverChoice.GetSelection()
		driver = names[index] if 0 <= index < len(names) else engines.ESPEAK
		# Another synthesizer's voices are different ones, so its own voice is used.
		self._show_voices(driver, None)
		route = self._scripts.get(script) or {}
		self._scripts[script] = {
			"driver": driver,
			"voice": None,
			"language": route.get("language") or langs.choices(script)[0],
		}

	def _on_language(self, evt=None):
		script = self._current
		before = dict(self._scripts.get(script) or {})
		route = self._collect(script)
		if route.get("voice") == routes.default_voice(before.get("driver"), before.get("language")):
			# The voice was still the language's own, so it follows the language.
			route["voice"] = routes.default_voice(route.get("driver"), route.get("language"))
			self._show_voices(route.get("driver"), route.get("voice"))

	def onSave(self):
		self._collect(self._chosen_script())
		synth = _active_lingua()
		try:
			if synth is not None:
				saved = synth.apply_scripts(self._scripts)
			else:
				saved = routes.save(self._scripts)
		except Exception:
			log.error("Lingua: could not save the settings", exc_info=True)
			saved = False
		if not saved:
			log.warning("Lingua: the settings were changed but not written to disk")


class GlobalPlugin(globalPluginHandler.GlobalPlugin):
	scriptCategory = _("Lingua")

	def __init__(self):
		super().__init__()
		self._menu = None
		self._script_menu = None
		self._script_items = {}
		self._register_panel()
		self._build_menu()

	def _register_panel(self):
		try:
			classes = gui.settingsDialogs.NVDASettingsDialog.categoryClasses
			if LinguaSettingsPanel not in classes:
				classes.append(LinguaSettingsPanel)
		except Exception:
			log.error("Lingua: could not add the settings panel", exc_info=True)

	def _build_menu(self):
		try:
			tools_menu = gui.mainFrame.sysTrayIcon.toolsMenu
		except Exception:
			log.error("Lingua: no Tools menu to add to", exc_info=True)
			return
		menu = wx.Menu()
		menu.Bind(wx.EVT_MENU, self._on_test, menu.Append(wx.ID_ANY, _("Test every language")))
		menu.Bind(
			wx.EVT_MENU,
			self._on_test_all,
			menu.Append(wx.ID_ANY, _("Test every language eSpeak has")),
		)
		menu.Bind(wx.EVT_MENU, self._on_status, menu.Append(wx.ID_ANY, _("What Lingua is using")))
		menu.AppendSeparator()
		script_menu = wx.Menu()
		for script in langs.multi_choice_scripts():
			item = script_menu.Append(wx.ID_ANY, self._script_label(script))
			self._script_items[item.GetId()] = (script, item)
		script_menu.Bind(wx.EVT_MENU, self._on_script_choice)
		menu.AppendSubMenu(script_menu, _("Language for a script"))
		menu.AppendSeparator()
		menu.Bind(wx.EVT_MENU, self._on_settings, menu.Append(wx.ID_ANY, _("Lingua settings...")))
		menu.Bind(wx.EVT_MENU, self._on_help, menu.Append(wx.ID_ANY, _("How to use Lingua")))
		tools_menu.AppendSubMenu(menu, _("Lingua"))
		self._menu = menu
		self._script_menu = script_menu

	def terminate(self):
		try:
			if self._menu is not None:
				gui.mainFrame.sysTrayIcon.toolsMenu.Remove(self._menu)
		except Exception:
			pass
		try:
			classes = gui.settingsDialogs.NVDASettingsDialog.categoryClasses
			if LinguaSettingsPanel in classes:
				classes.remove(LinguaSettingsPanel)
		except Exception:
			pass
		super().terminate()

	@scriptHandler.script(
		description=_("Tests every language Lingua is set to read, one sentence each"),
		gesture="kb:NVDA+control+alt+l",
	)
	def script_testVoices(self, gesture):
		self._test()

	@scriptHandler.script(
		description=_("Says which voice Lingua is using for each language"),
		gesture="kb:NVDA+control+alt+s",
	)
	def script_status(self, gesture):
		self._status()

	def _on_test(self, evt=None):
		self._test()

	def _on_test_all(self, evt=None):
		self._test(every=True)

	def _on_status(self, evt=None):
		self._status()

	def _on_help(self, evt=None):
		ui.message(HELP)

	def _on_settings(self, evt=None):
		"""Open the settings dialog on Lingua's own page."""
		try:
			gui.mainFrame.popupSettingsDialog(gui.settingsDialogs.NVDASettingsDialog, LinguaSettingsPanel)
			return
		except Exception:
			log.error("Lingua: could not open the settings dialog", exc_info=True)
		try:
			gui.mainFrame.onSettingsCommand(None)
			return
		except Exception:
			log.error("Lingua: could not open the settings at all", exc_info=True)
		ui.message(_("Open the NVDA menu, Preferences, Settings, and choose Lingua."))

	def _test(self, every=False):
		log.info("Lingua: the test command was called")
		try:
			synth = _active_lingua()
			if synth is None:
				ui.message(NOT_ACTIVE)
				wx.CallAfter(gui.mainFrame.onSelectSynthesizerCommand, None)
				return
			_clear_the_queue()
			ui.message(synth.all_test_text() if every else synth.test_text())
		except Exception:
			log.error("Lingua: the test command failed", exc_info=True)
			ui.message(_("Lingua could not run the test."))

	def _status(self):
		synth = _active_lingua()
		if synth is None:
			ui.message(NOT_ACTIVE)
			return
		ui.message(synth.status_text())

	# Which language a script is read in

	def _script_label(self, script):
		return _("%s script") % langs.script_name(script)

	def _on_script_choice(self, evt=None):
		entry = self._script_items.get(evt.GetId() if evt is not None else None)
		if entry is None:
			return
		script, item = entry
		try:
			self._cycle(script, item)
		except Exception:
			log.error("Lingua: could not change the language for %s" % script, exc_info=True)
			ui.message(_("Lingua could not change the language for that script."))

	def _cycle(self, script, item):
		"""Move to the next language for a script, and say where we landed."""
		choices = langs.choices(script)
		synth = _active_lingua()
		if synth is not None:
			current = synth.script_language(script)
		else:
			scripts = routes.load(engines.previous_synth())
			current = (scripts.get(script) or {}).get("language") or choices[0]
		index = choices.index(current) if current in choices else 0
		chosen = choices[(index + 1) % len(choices)]
		if synth is not None:
			synth.set_script_language(script, chosen)
		else:
			scripts = routes.load(engines.previous_synth())
			route = scripts.get(script) or {}
			route["language"] = chosen
			if route.get("voice") == routes.default_voice(route.get("driver"), current):
				route["voice"] = routes.default_voice(route.get("driver"), chosen)
			scripts[script] = route
			routes.save(scripts)
		try:
			item.SetLabel(_("%s script: %s") % (langs.script_name(script), langs.choice_name(chosen)))
		except Exception:
			log.warning("Lingua: could not relabel the menu item", exc_info=True)
		following = choices[(index + 2) % len(choices)]
		ui.message(
			"%s script: %s, %d of %d. Press again for %s."
			% (
				langs.script_name(script),
				langs.choice_name(chosen),
				(index + 1) % len(choices) + 1,
				len(choices),
				langs.choice_name(following),
			),
		)

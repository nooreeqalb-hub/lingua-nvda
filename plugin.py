# Lingua: menu commands, the one-press voice test, and the language for a script.
# Copyright (C) 2026 The Lingua project. GPL-2.0-or-later, the same licence as NVDA.
"""Lingua's commands: test every language, hear what Lingua is using, and say
which language a shared script should be read in."""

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
	"When Eloquence is installed it reads English; otherwise eSpeak NG reads English too. "
	"Every other language is read with eSpeak NG. "
	"Where one script is used by several languages, the menu item Language for a script "
	"names the languages in turn: press it until you hear the one you want. "
	"If a voice cannot start, Lingua says so out loud and reads that language with eSpeak NG. "
	"To go back to your old voice, press NVDA control S and choose it."
)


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


class GlobalPlugin(globalPluginHandler.GlobalPlugin):
	scriptCategory = _("Lingua")

	def __init__(self):
		super().__init__()
		self._menu = None
		self._script_menu = None
		self._script_items = {}
		self._build_menu()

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
			_routes, scripts = routes.load(bool(engines.find_eloquence()))
			current = scripts.get(script) or choices[0]
		index = choices.index(current) if current in choices else 0
		chosen = choices[(index + 1) % len(choices)]
		if synth is not None:
			synth.set_script_language(script, chosen)
		else:
			saved_routes, saved_scripts = routes.load(bool(engines.find_eloquence()))
			saved_scripts[script] = chosen
			routes.save(saved_routes, saved_scripts)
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

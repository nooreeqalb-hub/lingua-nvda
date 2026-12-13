# Lingua: menu commands and the one-press voice test.
# Copyright (C) 2026 The Lingua project. GPL-2.0-or-later, the same licence as NVDA.
"""Lingua's commands: test every language, and hear what Lingua is using."""

import globalPluginHandler
import gui
import logHandler
import scriptHandler
import speech
import synthDriverHandler
import ui
import wx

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
	"Hindi, Urdu and Arabic are read with eSpeak NG. "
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
		self._build_menu()

	def _build_menu(self):
		try:
			tools_menu = gui.mainFrame.sysTrayIcon.toolsMenu
		except Exception:
			log.error("Lingua: no Tools menu to add to", exc_info=True)
			return
		menu = wx.Menu()
		menu.Bind(wx.EVT_MENU, self._on_test, menu.Append(wx.ID_ANY, _("Test every language")))
		menu.Bind(wx.EVT_MENU, self._on_status, menu.Append(wx.ID_ANY, _("What Lingua is using")))
		menu.Bind(wx.EVT_MENU, self._on_help, menu.Append(wx.ID_ANY, _("How to use Lingua")))
		tools_menu.AppendSubMenu(menu, _("Lingua"))
		self._menu = menu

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

	def _on_status(self, evt=None):
		self._status()

	def _on_help(self, evt=None):
		ui.message(HELP)

	def _test(self):
		log.info("Lingua: the test command was called")
		try:
			synth = _active_lingua()
			if synth is None:
				ui.message(NOT_ACTIVE)
				wx.CallAfter(gui.mainFrame.onSelectSynthesizerCommand, None)
				return
			_clear_the_queue()
			ui.message(synth.test_text())
		except Exception:
			log.error("Lingua: the test command failed", exc_info=True)
			ui.message(_("Lingua could not run the test."))

	def _status(self):
		synth = _active_lingua()
		if synth is None:
			ui.message(NOT_ACTIVE)
			return
		ui.message(synth.status_text())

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
						excep

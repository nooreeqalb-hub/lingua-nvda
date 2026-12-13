# Lingua for NVDA

One voice that reads each language with the voice that suits it. No other add-on needed.

Built for Rosh Rehman, who reads in Hindi, Urdu, Arabic and English, and wanted one synthesizer that followed her across all of them instead of asking her to switch voices by hand.

## What it does

Lingua is a synthesizer for NVDA. It looks at each run of text, works out the language from its script, and speaks it with the engine chosen for that language:

- English: Eloquence when its driver is installed, eSpeak NG otherwise.
- Hindi, Urdu and Arabic: eSpeak NG.

Lingua starts those engines itself, inside its own synthesizer. Nothing else has to be installed, and no other add-on is used or required.

Everything is spoken. There is no unspoken state, and no step that can leave NVDA without speech.

## Install

Download `lingua-<version>.nvda-addon` from the releases page and open it. NVDA installs it and asks you to restart.

## Choosing Lingua

1. Press NVDA control S to open the list of synthesizers.
2. Choose Lingua and press Enter.
3. Lingua says one short line: which voice each language got, and where the test is.

## Testing every language

Open the NVDA menu, Tools, Lingua, Test every language. The shortcut is NVDA control alt L.

Lingua says one line per language, and names the voice before the sentence:

- English, eSpeak NG. Hello. This is the English voice.
- Hindi, eSpeak NG. A sentence in Hindi.
- Urdu, eSpeak NG. A sentence in Urdu.
- Arabic, eSpeak NG. A sentence in Arabic.

Every line names its voice first, so a language that stays silent still tells you which one it was. The same menu has "What Lingua is using", which says which voices are working, and "How to use Lingua".

## When a voice cannot start

Lingua never changes a voice silently. If Eloquence is installed but cannot start, Lingua says so out loud, names the language affected, and reads that language with eSpeak NG instead. If a voice stops answering in the middle of a sentence, Lingua moves on rather than leaving NVDA waiting.

If Lingua cannot start any voice at all, it refuses to load, and NVDA goes back to the synthesizer you were using.

## Going back

Press NVDA control S and choose your old synthesizer. Lingua never changes the synthesizer by itself, at startup or at any other time. Nothing is installed outside NVDA.

## What it does not do yet

- No settings dialog. English goes to Eloquence when Eloquence is installed, everything else to eSpeak NG.
- Rate, pitch and volume are the engines' own settings, so they do not appear in Lingua's settings.
- Languages other than English, Hindi, Urdu and Arabic are read with the English voice.

## Source layout

Every source file sits at the root of this repository, so the whole add-on can be read in one place.

- `lingua.py` is the synthesizer. It splits each utterance into runs of one language, hands each run to its engine, and reports back to NVDA when the last run finished.
- `langs.py` decides the language of a run from its script.
- `engines.py` starts and stops the engines, and finds the Eloquence driver under whichever name the machine gives it.
- `routes.py` says which engine and voice read each language.
- `plugin.py` is the NVDA menu and the commands.
- `manifest.ini` and `readme.html` are the add-on's details and its help page.

`build.py` puts those files into the layout NVDA requires (`manifest.ini`, `synthDrivers/lingua/`, `globalPlugins/lingua/`, `doc/en/`) and zips them into an `.nvda-addon`.

## Building

```sh
python3 build.py
```

Produces `dist/lingua-<version>.nvda-addon`. It is a plain zip, so no build tools beyond Python are needed.

## Credits

- [NVDA](https://www.nvaccess.org/), the screen reader this is written for.
- [eSpeak NG](https://github.com/espeak-ng/espeak-ng), which reads Hindi, Urdu and Arabic here, and English when Eloquence is not installed.
- Eloquence, when it is installed, for English.
- Built for Rosh Rehman.

Nothing in Lingua is copied from Auto TTS, AutoLang, MultiLang or WorldVoice. Those were read to learn how a router starts another synthesizer; the code here is its own.

## Contact

- Email: nooreeqalb@gmail.com
- YouTube: https://www.youtube.com/@noor-ehidaayat97
- WhatsApp: https://wa.me/919354729460
- GitHub: https://github.com/nooreeqalb-hub

## License

GNU General Public License, version 2 or later. See `LICENSE`.

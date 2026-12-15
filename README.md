# Lingua for NVDA

One voice that reads each language with the voice that suits it. No other add-on needed.

Built for Rosh Rehman, who reads in Hindi, Urdu, Arabic and English, and wanted one synthesizer that followed her across all of them instead of asking her to switch voices by hand.

## What it does

Lingua is a synthesizer for NVDA. It looks at each run of text, works out the language from its script, and speaks it with the synthesizer, voice and language chosen for that script:

- Every script, English included, is read with what you choose in Lingua's settings: any synthesizer NVDA has installed, any of its voices, and any language of that script.
- Until you choose, nothing changes from what you had. English keeps the synthesizer and the voice NVDA was already using before Lingua, and every other language is read with eSpeak NG in that language's own voice. That is 128 languages, from Hindi, Urdu and Arabic to Bengali, Tamil, Telugu, Malayalam, Kannada, Gujarati, Punjabi, Nepali, Odia, Assamese, Persian, Turkish, Russian, Chinese, Japanese and Korean.

Lingua starts those engines itself, inside its own synthesizer. Nothing else has to be installed, and no other add-on is used or required.

Lingua never looks for a particular synthesizer and never prefers one. The settings list what NVDA actually has, and what you choose there is what Lingua uses.

Everything is spoken. There is no unspoken state, and no step that can leave NVDA without speech.

## Install

Download `lingua-<version>.nvda-addon` from the releases page and open it. NVDA installs it and asks you to restart.

## Choosing Lingua

1. Press NVDA control S to open the list of synthesizers.
2. Choose Lingua and press Enter.
3. Lingua says one short line: which synthesizers the scripts got, and where the test is.

## Choosing the synthesizer, voice and language for a script

Open the NVDA menu, Tools, Lingua, Lingua settings. The same page is in NVDA's own settings dialog, NVDA menu, Preferences, Settings, category Lingua.

The page has four lists, in this order:

- Script. Latin (English), Devanagari and Arabic come first, then every other script Lingua knows, by name.
- Synthesizer. Every synthesizer NVDA has installed. Routers such as Lingua itself are not listed, because a router cannot be used inside another one.
- Voice. The voices of the synthesizer you picked, each with its language in brackets. The first entry, "The synthesizer's own voice", means the voice that synthesizer is already set to.
- Language. The languages that script can be read in, from the same list the menu offers.

Change the script and the other three lists follow it. Change the synthesizer and its voices are listed; its own voice is used until you pick another. Change the language and, if the voice was still the language's own, the voice follows the language.

Press OK and the choice is used at once and remembered. Press Cancel and nothing is saved. The rest of the scripts are left exactly as they were.

Two things follow from this. English can be read with the voice you already use elsewhere, because Latin's default is the synthesizer NVDA was using before Lingua, in the voice you had set there. And a language can be read with a voice from a different synthesizer than the rest, one script at a time.

## Scripts, and saying which language a text is

Lingua chooses by script. Devanagari is read with a Devanagari language, Tamil with the Tamil voice, Cyrillic with a Cyrillic language, and so on. Where one script is used by several languages, the choice is yours:

Open the NVDA menu, Tools, Lingua, Language for a script. Each item names a script that has more than one language. Press it and Lingua moves to the next language for that script and says where it landed, how many choices there are, and what comes next. Press it again until you hear the one you want. The choice is saved and used from then on, and the menu item then shows the language you chose.

The scripts with more than one language:

- Arabic: Automatic, Arabic, Urdu, Persian, Pashto, Sindhi, Uyghur.
- Armenian: Armenian, Western Armenian.
- Bengali: Bengali, Assamese, Bishnupriya Manipuri.
- Cyrillic: Russian, Ukrainian, Belarusian, Bulgarian, Serbian, Macedonian, Kazakh, Kyrgyz, Mongolian, Tatar, Bashkir, Chuvash, Abkhaz, Nogai.
- Devanagari: Hindi, Marathi, Nepali, Sanskrit, Konkani.
- Ethiopic: Amharic, Tigrinya.
- Greek: Greek, Ancient Greek.
- Han: Mandarin Chinese, Cantonese, Hakka.
- Latin: English, French, German, Spanish, Portuguese, Italian, Dutch, Swedish, Norwegian, Danish, Finnish, Polish, Czech, Slovak, Slovenian, Croatian, Bosnian, Romanian, Hungarian, Turkish, Indonesian, Malay, Swahili, Vietnamese, Welsh, Irish, Scottish Gaelic, Catalan, Galician, Basque, Esperanto, Icelandic, Latvian, Lithuanian, Estonian, Albanian, Afrikaans, Latin, Luxembourgish, Maltese, Haitian Creole, Aragonese, Azerbaijani, Uzbek, Turkmen, Setswana, Zulu, Faroese, Greenlandic, Guarani, Hawaiian, Maori, Quechua, Kiche, Nahuatl, Papiamento, Crimean Tatar, Karakalpak, Oromo, Interlingua, Ido, Lojban, Quenya, Sindarin, Klingon, Pyash, Lang Belta, Xextan, Lingua Franca Nova, Ligurian, Latgalian, Aromanian, Totontepec Mixe, Kurdish, Lule Saami.
- Myanmar: Burmese, Shan.

Every other script has one language, and needs no choosing: Cherokee, Georgian, Gujarati, Gurmukhi, Hebrew, Kana (Japanese), Kannada, Malayalam, Odia, Sinhala, Tamil, Telugu, Thai.

Arabic script's first choice is Automatic. Automatic reads Urdu when the text carries Urdu's own letters and Arabic when it does not. Persian is a choice of its own: Persian text usually carries the letters Urdu and Persian share, so in Automatic it is read as Urdu. Choose Persian once from the menu and Persian text is read with the Persian voice.

Sanskrit has no voice of its own in eSpeak NG. Lingua reads it with the Hindi voice, and the test says so.

## Testing every language

Open the NVDA menu, Tools, Lingua, Test every language. The shortcut is NVDA control alt L.

Lingua says one line for every language it is set to read, and names the synthesizer and voice before the sentence:

- English, eSpeak NG. Hello. This is the English voice.
- Hindi, eSpeak NG. A sentence in Hindi.
- Urdu, eSpeak NG. A sentence in Urdu.
- Arabic, eSpeak NG. A sentence in Arabic.
- Sanskrit, eSpeak NG with the Hindi voice. A sentence in Sanskrit.

Every line names its voice first, so a language that stays silent still tells you which one it was. A language whose voice this eSpeak NG does not have is named as having no voice, rather than read in the wrong one. A language you have pointed at another synthesizer is named with that synthesizer, and with the voice you chose for it.

The same menu has "Test every language eSpeak has", which goes through all 128 and can be stopped with the control key, and "What Lingua is using", which says which synthesizers are working, which scripts each one reads, and which language each shared script is set to.

## When a voice cannot start

Lingua never changes a voice silently. If a synthesizer you chose cannot start, Lingua says so out loud, names the scripts affected, and reads those scripts with eSpeak NG instead. If an engine has no voice at all for a language, Lingua says so once, in that language's line, and reads it with the English voice rather than leaving it silent. If a voice stops answering in the middle of a sentence, Lingua moves on rather than leaving NVDA waiting.

If Lingua cannot start eSpeak NG at all, it refuses to load, and NVDA goes back to the synthesizer you were using.

## Going back

Press NVDA control S and choose your old synthesizer. Lingua never changes the synthesizer by itself, at startup or at any other time. Nothing is installed outside NVDA.

## What it does not do yet

- Rate, pitch and volume are the engines' own settings, so they do not appear in Lingua's settings.
- The settings page changes one script at a time. There is no single list of every language and every voice at once.
- Text in a script eSpeak NG has no voice for, such as Khmer or Tibetan, is read with the English voice.

## Source layout

Every source file sits at the root of this repository, so the whole add-on can be read in one place.

- `lingua.py` is the synthesizer. It splits each utterance into runs of one language, hands each run to the synthesizer chosen for its script, and reports back to NVDA when the last run finished.
- `langs.py` holds every language eSpeak NG can speak, the script each is written in, and decides the language of a run of text.
- `engines.py` starts and stops the engines, lists the synthesizers NVDA has installed, and lists a synthesizer's voices. It knows nothing about any particular synthesizer.
- `routes.py` says which synthesizer, voice and language each script is read with, and remembers it in one small file.
- `plugin.py` is the NVDA menu, the settings page, and the commands.
- `manifest.ini` and `readme.html` are the add-on's details and its help page.

`build.py` puts those files into the layout NVDA requires (`manifest.ini`, `synthDrivers/lingua/`, `globalPlugins/lingua/`, `doc/en/`) and zips them into an `.nvda-addon`.

## Building

```sh
python3 build.py
```

Produces `dist/lingua-<version>.nvda-addon`. It is a plain zip, so no build tools beyond Python are needed.

## Credits

- [NVDA](https://www.nvaccess.org/), the screen reader this is written for.
- [eSpeak NG](https://github.com/espeak-ng/espeak-ng), which reads every language here by default, English included.
- Built for Rosh Rehman.

Nothing in Lingua is copied from Auto TTS, AutoLang, MultiLang or WorldVoice. Those were read to learn how a router starts another synthesizer; the code here is its own.

## Contact

- Email: nooreeqalb@gmail.com
- YouTube: https://www.youtube.com/@noor-ehidaayat97
- WhatsApp: https://wa.me/919354729460
- GitHub: https://github.com/nooreeqalb-hub

## License

GNU General Public License, version 2 or later. See `LICENSE`.

"""Which language a piece of text is written in, and how to split speech into runs."""

DEVANAGARI = (0x0900, 0x097F)
ARABIC_BLOCKS = (
	(0x0600, 0x06FF),
	(0x0750, 0x077F),
	(0x08A0, 0x08FF),
	(0xFB50, 0xFDFF),
	(0xFE70, 0xFEFF),
)
# Letters Urdu uses that Arabic does not.
URDU_LETTERS = "\u0679\u0688\u0691\u0698\u06ba\u06be\u06c1\u06c2\u06c3\u06cc\u06d2\u06d3\u06d4\u06af\u06a9"

LANGUAGES = ("en", "hi", "ur", "ar")

ENGLISH_NAMES = {
	"en": "English",
	"hi": "Hindi",
	"ur": "Urdu",
	"ar": "Arabic",
}

SAMPLES = {
	"en": "Hello. This is the English voice.",
	"hi": "\u0928\u092e\u0938\u094d\u0924\u0947\u0964 \u092f\u0939 \u0939\u093f\u0928\u094d\u0926\u0940 \u0915\u0940 \u0906\u0935\u093e\u091c\u093c \u0939\u0948\u0964",
	"ur": "\u0627\u0644\u0633\u0644\u0627\u0645 \u0639\u0644\u06cc\u06a9\u0645\u06d4 \u06cc\u06c1 \u0627\u0631\u062f\u0648 \u06a9\u06cc \u0622\u0648\u0627\u0632 \u06c1\u06d2\u06d4",
	"ar": "\u0645\u0631\u062d\u0628\u0627. \u0647\u0630\u0627 \u0635\u0648\u062a \u0627\u0644\u0644\u063a\u0629 \u0627\u0644\u0639\u0631\u0628\u064a\u0629.",
}


def english_name(lang):
	return ENGLISH_NAMES.get(lang, lang)


def sample(lang):
	return SAMPLES.get(lang, "")


def _in_block(code, blocks):
	for low, high in blocks:
		if low <= code <= high:
			return True
	return False


def _class_of(char):
	"""The script of one character, or None for spaces, digits and punctuation."""
	code = ord(char)
	if DEVANAGARI[0] <= code <= DEVANAGARI[1]:
		return "devanagari"
	if _in_block(code, ARABIC_BLOCKS):
		return "arabic"
	if char.isalpha():
		return "latin"
	return None


def _spans(text):
	"""Split text into runs of one script.

	Spaces and punctuation stay with the run before them, so an Urdu sentence is
	one span and can be judged as a whole rather than letter by letter.
	"""
	spans = []
	prefix = []
	for char in text:
		kind = _class_of(char)
		if kind is None:
			if spans:
				spans[-1][1].append(char)
			else:
				prefix.append(char)
			continue
		if spans and spans[-1][0] == kind:
			spans[-1][1].append(char)
		else:
			spans.append([kind, prefix + [char]])
			prefix = []
	if prefix:
		if spans:
			spans[-1][1].extend(prefix)
		else:
			spans.append([None, prefix])
	return [(kind, "".join(chars)) for kind, chars in spans]


def _language(kind, text, default="en"):
	if kind == "devanagari":
		return "hi"
	if kind == "arabic":
		# Arabic script without any letter Urdu adds is Arabic.
		return "ur" if any(char in URDU_LETTERS for char in text) else "ar"
	return default


def script_of(text):
	"""The language of the first stretch of letters in a piece of text, or None."""
	for kind, span in _spans(text):
		if kind is not None:
			return _language(kind, span)
	return None


def split(speechSequence, default="en"):
	"""Split a speech sequence into (language, items) runs, one engine's worth at a time.

	Each string is split by script, so one string holding English and Hindi comes
	out as two runs. Commands stay where they were found, which keeps a trailing
	index command in the last run, where it fires once all the audio has finished.
	"""
	runs = []
	current = None
	items = []

	def add(lang, text):
		nonlocal current
		if not text:
			return
		if current is None:
			current = lang
		elif lang != current:
			runs.append((current, list(items)))
			del items[:]
			current = lang
		items.append(text)

	for item in speechSequence:
		if not isinstance(item, str):
			items.append(item)
			continue
		for kind, span in _spans(item):
			add(_language(kind, span, default), span)
	if items:
		runs.append((current or default, list(items)))
	return runs


def text_of(items):
	return "".join(item for item in items if isinstance(item, str))

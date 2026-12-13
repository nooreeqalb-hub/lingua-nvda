"""Which language a piece of text is written in, how to split speech into runs,
and which language each script uses.

Every language eSpeak NG can speak is listed here once. A language is reached by
its script: text in Devanagari is read with whichever Devanagari language is
chosen, and the choice for each script is remembered. Where one script serves
several languages, the script has an order of choices and the first one is the
default. Arabic script also has an automatic choice, which reads Urdu when the
text carries Urdu's own letters and Persian when it carries Persian's, and
Arabic otherwise.
"""

# code: (English name, script, eSpeak NG voice)
# The voice is the name eSpeak NG gives that language. A language with no voice
# of its own borrows the voice of the script's default language; the test says
# so out loud rather than pretending.
LANGUAGES = {
	"en": ("English", "latin", "en"),
	"ab": ("Abkhaz", "cyrillic", "ab"),
	"af": ("Afrikaans", "latin", "af"),
	"am": ("Amharic", "ethiopic", "am"),
	"an": ("Aragonese", "latin", "an"),
	"ar": ("Arabic", "arabic", "ar"),
	"as": ("Assamese", "bengali", "as"),
	"az": ("Azerbaijani", "latin", "az"),
	"ba": ("Bashkir", "cyrillic", "ba"),
	"be": ("Belarusian", "cyrillic", "be"),
	"bg": ("Bulgarian", "cyrillic", "bg"),
	"bn": ("Bengali", "bengali", "bn"),
	"bpy": ("Bishnupriya Manipuri", "bengali", "bpy"),
	"bs": ("Bosnian", "latin", "bs"),
	"ca": ("Catalan", "latin", "ca"),
	"chr": ("Cherokee", "cherokee", "chr"),
	"cmn": ("Mandarin Chinese", "han", "cmn"),
	"crh": ("Crimean Tatar", "latin", "crh"),
	"cs": ("Czech", "latin", "cs"),
	"cv": ("Chuvash", "cyrillic", "cv"),
	"cy": ("Welsh", "latin", "cy"),
	"da": ("Danish", "latin", "da"),
	"de": ("German", "latin", "de"),
	"el": ("Greek", "greek", "el"),
	"eo": ("Esperanto", "latin", "eo"),
	"es": ("Spanish", "latin", "es"),
	"et": ("Estonian", "latin", "et"),
	"eu": ("Basque", "latin", "eu"),
	"fa": ("Persian", "arabic", "fa"),
	"fi": ("Finnish", "latin", "fi"),
	"fo": ("Faroese", "latin", "fo"),
	"fr": ("French", "latin", "fr"),
	"ga": ("Irish", "latin", "ga"),
	"gd": ("Scottish Gaelic", "latin", "gd"),
	"gl": ("Galician", "latin", "gl"),
	"gn": ("Guarani", "latin", "gn"),
	"grc": ("Ancient Greek", "greek", "grc"),
	"gu": ("Gujarati", "gujarati", "gu"),
	"hak": ("Hakka Chinese", "han", "hak"),
	"haw": ("Hawaiian", "latin", "haw"),
	"he": ("Hebrew", "hebrew", "he"),
	"hi": ("Hindi", "devanagari", "hi"),
	"hr": ("Croatian", "latin", "hr"),
	"ht": ("Haitian Creole", "latin", "ht"),
	"hu": ("Hungarian", "latin", "hu"),
	"hy": ("Armenian", "armenian", "hy"),
	"hyw": ("Western Armenian", "armenian", "hyw"),
	"ia": ("Interlingua", "latin", "ia"),
	"id": ("Indonesian", "latin", "id"),
	"io": ("Ido", "latin", "io"),
	"is": ("Icelandic", "latin", "is"),
	"it": ("Italian", "latin", "it"),
	"ja": ("Japanese", "kana", "ja"),
	"jbo": ("Lojban", "latin", "jbo"),
	"ka": ("Georgian", "georgian", "ka"),
	"kaa": ("Karakalpak", "latin", "kaa"),
	"kk": ("Kazakh", "cyrillic", "kk"),
	"kl": ("Greenlandic", "latin", "kl"),
	"kn": ("Kannada", "kannada", "kn"),
	"ko": ("Korean", "hangul", "ko"),
	"kok": ("Konkani", "devanagari", "kok"),
	"ku": ("Kurdish", "latin", "ku"),
	"ky": ("Kyrgyz", "cyrillic", "ky"),
	"la": ("Latin", "latin", "la"),
	"lb": ("Luxembourgish", "latin", "lb"),
	"lfn": ("Lingua Franca Nova", "latin", "lfn"),
	"lij": ("Ligurian", "latin", "lij"),
	"lt": ("Lithuanian", "latin", "lt"),
	"ltg": ("Latgalian", "latin", "ltg"),
	"lv": ("Latvian", "latin", "lv"),
	"mi": ("Maori", "latin", "mi"),
	"mk": ("Macedonian", "cyrillic", "mk"),
	"ml": ("Malayalam", "malayalam", "ml"),
	"mn": ("Mongolian", "cyrillic", "mn"),
	"mr": ("Marathi", "devanagari", "mr"),
	"ms": ("Malay", "latin", "ms"),
	"mt": ("Maltese", "latin", "mt"),
	"mto": ("Totontepec Mixe", "latin", "mto"),
	"my": ("Burmese", "myanmar", "my"),
	"nb": ("Norwegian", "latin", "nb"),
	"nci": ("Nahuatl", "latin", "nci"),
	"ne": ("Nepali", "devanagari", "ne"),
	"nl": ("Dutch", "latin", "nl"),
	"nog": ("Nogai", "cyrillic", "nog"),
	"om": ("Oromo", "latin", "om"),
	"or": ("Odia", "odia", "or"),
	"pa": ("Punjabi", "gurmukhi", "pa"),
	"pap": ("Papiamento", "latin", "pap"),
	"piqd": ("Klingon", "latin", "piqd"),
	"pl": ("Polish", "latin", "pl"),
	"ps": ("Pashto", "arabic", "ps"),
	"pt": ("Portuguese", "latin", "pt"),
	"py": ("Pyash", "latin", "py"),
	"qdb": ("Lang Belta", "latin", "qdb"),
	"qu": ("Quechua", "latin", "qu"),
	"quc": ("Kiche", "latin", "quc"),
	"qya": ("Quenya", "latin", "qya"),
	"ro": ("Romanian", "latin", "ro"),
	"ru": ("Russian", "cyrillic", "ru"),
	"rup": ("Aromanian", "latin", "rup"),
	"sa": ("Sanskrit", "devanagari", "hi"),
	"sd": ("Sindhi", "arabic", "sd"),
	"shn": ("Shan", "myanmar", "shn"),
	"si": ("Sinhala", "sinhala", "si"),
	"sjn": ("Sindarin", "latin", "sjn"),
	"sk": ("Slovak", "latin", "sk"),
	"sl": ("Slovenian", "latin", "sl"),
	"smj": ("Lule Saami", "latin", "smj"),
	"sq": ("Albanian", "latin", "sq"),
	"sr": ("Serbian", "cyrillic", "sr"),
	"sv": ("Swedish", "latin", "sv"),
	"sw": ("Swahili", "latin", "sw"),
	"ta": ("Tamil", "tamil", "ta"),
	"te": ("Telugu", "telugu", "te"),
	"th": ("Thai", "thai", "th"),
	"ti": ("Tigrinya", "ethiopic", "ti"),
	"tk": ("Turkmen", "latin", "tk"),
	"tn": ("Setswana", "latin", "tn"),
	"tr": ("Turkish", "latin", "tr"),
	"tt": ("Tatar", "cyrillic", "tt"),
	"ug": ("Uyghur", "arabic", "ug"),
	"uk": ("Ukrainian", "cyrillic", "uk"),
	"ur": ("Urdu", "arabic", "ur"),
	"uz": ("Uzbek", "latin", "uz"),
	"vi": ("Vietnamese", "latin", "vi"),
	"xex": ("Xextan", "latin", "xex"),
	"yue": ("Cantonese", "han", "yue"),
	"zu": ("Zulu", "latin", "zu"),
}

# Script: (the name spoken for it, the languages it can be read in, best first).
# The first language is the default for that script. Arabic script's first
# choice is "auto", which picks Urdu, Persian or Arabic from the letters used.
SCRIPTS = {
	"arabic": ("Arabic", ("auto", "ar", "ur", "fa", "ps", "sd", "ug")),
	"armenian": ("Armenian", ("hy", "hyw")),
	"bengali": ("Bengali", ("bn", "as", "bpy")),
	"cherokee": ("Cherokee", ("chr",)),
	"cyrillic": ("Cyrillic", ("ru", "uk", "be", "bg", "sr", "mk", "kk", "ky", "mn", "tt", "ba", "cv", "ab", "nog")),
	"devanagari": ("Devanagari", ("hi", "mr", "ne", "sa", "kok")),
	"ethiopic": ("Ethiopic", ("am", "ti")),
	"georgian": ("Georgian", ("ka",)),
	"greek": ("Greek", ("el", "grc")),
	"gujarati": ("Gujarati", ("gu",)),
	"gurmukhi": ("Gurmukhi", ("pa",)),
	"han": ("Han", ("cmn", "yue", "hak")),
	"hebrew": ("Hebrew", ("he",)),
	"kana": ("Kana", ("ja",)),
	"kannada": ("Kannada", ("kn",)),
	"latin": ("Latin", (
		"en", "fr", "de", "es", "pt", "it", "nl", "sv", "nb", "da", "fi", "pl",
		"cs", "sk", "sl", "hr", "bs", "ro", "hu", "tr", "id", "ms", "sw", "vi",
		"cy", "ga", "gd", "ca", "gl", "eu", "eo", "is", "lv", "lt", "et", "sq",
		"af", "la", "lb", "mt", "ht", "an", "az", "uz", "tk", "tn", "zu", "fo",
		"kl", "gn", "haw", "mi", "qu", "quc", "nci", "pap", "crh", "kaa", "om",
		"ia", "io", "jbo", "qya", "sjn", "piqd", "py", "qdb", "xex", "lfn", "lij",
		"ltg", "rup", "mto", "ku", "smj",
	)),
	"malayalam": ("Malayalam", ("ml",)),
	"myanmar": ("Myanmar", ("my", "shn")),
	"odia": ("Odia", ("or",)),
	"sinhala": ("Sinhala", ("si",)),
	"tamil": ("Tamil", ("ta",)),
	"telugu": ("Telugu", ("te",)),
	"thai": ("Thai", ("th",)),
}

AUTO = "auto"
# What Automatic can produce, per script. The other choices of that script are
# there to be picked by hand, so they are not part of what Lingua is set to read.
AUTO_LANGUAGES = {"arabic": ("ar", "ur", "fa")}

# Letters Urdu has and Arabic does not. Text carrying one of these is Urdu.
URDU_LETTERS = "\u0679\u0688\u0691\u0698\u06ba\u06be\u06c1\u06c2\u06c3\u06cc\u06d2\u06d3\u06d4\u06af\u06a9"
# Persian letters Arabic does not use. Only consulted when the text has no Urdu
# letter at all, so Urdu and Arabic keep the reading they had before.
PERSIAN_LETTERS = "\u067e\u0686"

SAMPLES = {
	"en": "Hello. This is the English voice.",
	"hi": "\u0928\u092e\u0938\u094d\u0924\u0947\u0964 \u092f\u0939 \u0939\u093f\u0928\u094d\u0926\u0940 \u0915\u0940 \u0906\u0935\u093e\u091c\u093c \u0939\u0948\u0964",
	"ur": "\u0627\u0644\u0633\u0644\u0627\u0645 \u0639\u0644\u06cc\u06a9\u0645\u06d4 \u06cc\u06c1 \u0627\u0631\u062f\u0648 \u06a9\u06cc \u0622\u0648\u0627\u0632 \u06c1\u06d2\u06d4",
	"ar": "\u0645\u0631\u062d\u0628\u0627. \u0647\u0630\u0627 \u0635\u0648\u062a \u0627\u0644\u0644\u063a\u0629 \u0627\u0644\u0639\u0631\u0628\u064a\u0629.",
	"fa": "\u0633\u0644\u0627\u0645. \u0627\u06cc\u0646 \u0635\u062f\u0627\u06cc \u0632\u0628\u0627\u0646 \u0641\u0627\u0631\u0633\u06cc \u0627\u0633\u062a.",
	"mr": "\u0928\u092e\u0938\u094d\u0915\u093e\u0930. \u0939\u093e \u092e\u0930\u093e\u0920\u0940 \u0906\u0935\u093e\u091c \u0906\u0939\u0947.",
	"ne": "\u0928\u092e\u0938\u094d\u0924\u0947. \u092f\u094b \u0928\u0947\u092a\u093e\u0932\u0940 \u0906\u0935\u093e\u091c \u0939\u094b.",
	"bn": "\u09a8\u09ae\u09b8\u09cd\u0995\u09be\u09b0\u0964 \u098f\u099f\u09bf \u09ac\u09be\u0982\u09b2\u09be \u0995\u09a3\u09cd\u09a0\u09b8\u09cd\u09ac\u09b0\u0964",
	"pa": "\u0a38\u0a24 \u0a38\u0a4d\u0a30\u0a40 \u0a05\u0a15\u0a3e\u0a32\u0964 \u0a07\u0a39 \u0a2a\u0a70\u0a1c\u0a3e\u0a2c\u0a40 \u0a06\u0a35\u0a3e\u0a1c\u0a3c \u0a39\u0a48\u0964",
	"gu": "\u0aa8\u0aae\u0ab8\u0acd\u0aa4\u0ac7. \u0a86 \u0a97\u0ac1\u0a9c\u0ab0\u0abe\u0aa4\u0ac0 \u0a85\u0aad\u0abf\u0aa8\u0aaf \u0a9b\u0ac7.",
	"ta": "\u0bb5\u0ba3\u0b95\u0bcd\u0b95\u0bae\u0bcd. \u0b87\u0ba4\u0bc1 \u0ba4\u0bae\u0bbf\u0bb4\u0bcd \u0b95\u0bc1\u0bb0\u0bb2\u0bcd.",
	"te": "\u0c28\u0c2e\u0c38\u0c4d\u0c15\u0c3e\u0c30\u0c02. \u0c07\u0c26\u0c3f \u0c24\u0c46\u0c32\u0c41\u0c17\u0c41 \u0c38\u0c4d\u0c35\u0c30\u0c02.",
	"kn": "\u0ca8\u0cae\u0cb8\u0ccd\u0c95\u0cbe\u0cb0. \u0c87\u0ca6\u0cc1 \u0c95\u0ca8\u0ccd\u0ca8\u0ca1 \u0ca7\u0ccd\u0cb5\u0ca8\u0cbf.",
	"ml": "\u0d28\u0d2e\u0d38\u0d4d\u0d15\u0d3e\u0d30\u0d02. \u0d07\u0d24\u0d4d \u0d2e\u0d32\u0d2f\u0d3e\u0d33 \u0d36\u0d2c\u0d4d\u0d26\u0d02.",
	"or": "\u0b28\u0b2e\u0b38\u0b4d\u0b15\u0b3e\u0b30\u0964 \u0b0f\u0b39\u0b3e \u0b13\u0b21\u0b3c\u0b3f\u0b06 \u0b27\u0b4d\u0b71\u0b28\u0b3f\u0964",
	"si": "\u0d86\u0dba\u0dd4\u0db6\u0ddd\u0dc0\u0db1\u0dca. \u0db8\u0dd9\u0dba \u0dc3\u0dd2\u0d82\u0dc4\u0dbd \u0dc4\u0da9\u0dd2\u0db1\u0dca\u0db1\u0dba\u0dba\u0dd2.",
	"sa": "\u0928\u092e\u0938\u094d\u0924\u0947. \u0907\u0926\u092e\u094d \u0938\u0902\u0938\u094d\u0915\u0943\u0924\u092e\u094d \u0935\u091a\u0928\u092e\u094d\u0964",
	"fr": "Bonjour. Voici la voix fran\u00e7aise.",
	"de": "Guten Tag. Das ist die deutsche Stimme.",
	"es": "Hola. Esta es la voz espa\u00f1ola.",
	"pt": "Ol\u00e1. Esta \u00e9 a voz portuguesa.",
	"it": "Ciao. Questa \u00e8 la voce italiana.",
	"nl": "Hallo. Dit is de Nederlandse stem.",
	"sv": "Hej. Det h\u00e4r \u00e4r den svenska r\u00f6sten.",
	"da": "Hej. Dette er den danske stemme.",
	"nb": "Hei. Dette er den norske stemmen.",
	"fi": "Hei. T\u00e4m\u00e4 on suomen \u00e4\u00e4ni.",
	"pl": "Dzie\u0144 dobry. To jest polski g\u0142os.",
	"cs": "Dobr\u00fd den. Toto je \u010desk\u00fd hlas.",
	"sk": "Dobr\u00fd de\u0148. Toto je slovensk\u00fd hlas.",
	"sl": "Dober dan. To je slovenski glas.",
	"hr": "Dobar dan. Ovo je hrvatski glas.",
	"bs": "Dobar dan. Ovo je bosanski glas.",
	"ro": "Bun\u0103 ziua. Aceasta este vocea rom\u00e2n\u0103.",
	"hu": "J\u00f3 napot. Ez a magyar hang.",
	"tr": "Merhaba. Bu T\u00fcrk\u00e7e ses.",
	"id": "Halo. Ini suara bahasa Indonesia.",
	"ms": "Helo. Ini suara bahasa Melayu.",
	"sw": "Habari. Hii ni sauti ya Kiswahili.",
	"vi": "Xin ch\u00e0o. \u0110\u00e2y l\u00e0 gi\u1ecdng ti\u1ebfng Vi\u1ec7t.",
	"af": "Hallo. Dit is die Afrikaanse stem.",
	"sq": "P\u00ebrsh\u00ebndetje. Ky \u00ebsht\u00eb z\u00ebri shqip.",
	"cy": "Helo. Dyma lais Cymraeg.",
	"ga": "Dia duit. Seo guth na Gaeilge.",
	"gd": "Hal\u00f2. Seo guth na G\u00e0idhlig.",
	"ca": "Hola. Aquesta \u00e9s la veu catalana.",
	"gl": "Ola. Esta \u00e9 a voz galega.",
	"eu": "Kaixo. Hau euskal ahotsa da.",
	"eo": "Saluton. \u0108i tio estas la esperanta vo\u0109o.",
	"is": "Hall\u00f3. \u00deetta er \u00edslensk r\u00f6dd.",
	"lv": "Labdien. \u0160\u012b ir latvie\u0161u balss.",
	"lt": "Laba diena. Tai lietuvi\u0173 balsas.",
	"et": "Tere. See on eesti h\u00e4\u00e4l.",
	"la": "Salve. Haec est vox Latina.",
	"lb": "Moien. D\u00ebst ass d\u00ebi L\u00ebtzebuerger St\u00ebmm.",
	"mt": "Bon\u0121u. Din hija l-vu\u0109i Maltija.",
	"ht": "Bonjou. Sa a se vwa krey\u00f2l la.",
	"ru": "\u0417\u0434\u0440\u0430\u0432\u0441\u0442\u0432\u0443\u0439\u0442\u0435. \u042d\u0442\u043e \u0440\u0443\u0441\u0441\u043a\u0438\u0439 \u0433\u043e\u043b\u043e\u0441.",
	"uk": "\u0412\u0456\u0442\u0430\u044e. \u0426\u0435 \u0443\u043a\u0440\u0430\u0457\u043d\u0441\u044c\u043a\u0438\u0439 \u0433\u043e\u043b\u043e\u0441.",
	"be": "\u0414\u043e\u0431\u0440\u044b \u0434\u0437\u0435\u043d\u044c. \u0413\u044d\u0442\u0430 \u0431\u0435\u043b\u0430\u0440\u0443\u0441\u043a\u0456 \u0433\u043e\u043b\u0430\u0441.",
	"bg": "\u0417\u0434\u0440\u0430\u0432\u0435\u0439\u0442\u0435. \u0422\u043e\u0432\u0430 \u0435 \u0431\u044a\u043b\u0433\u0430\u0440\u0441\u043a\u0438 \u0433\u043b\u0430\u0441.",
	"sr": "\u0417\u0434\u0440\u0430\u0432\u043e. \u041e\u0432\u043e \u0458\u0435 \u0441\u0440\u043f\u0441\u043a\u0438 \u0433\u043b\u0430\u0441.",
	"mk": "\u0417\u0434\u0440\u0430\u0432\u043e. \u041e\u0432\u0430 \u0435 \u043c\u0430\u043a\u0435\u0434\u043e\u043d\u0441\u043a\u0438 \u0433\u043b\u0430\u0441.",
	"el": "\u0393\u03b5\u03b9\u03b1 \u03c3\u03bf\u03c5. \u0391\u03c5\u03c4\u03ae \u03b5\u03af\u03bd\u03b1\u03b9 \u03b7 \u03b5\u03bb\u03bb\u03b7\u03bd\u03b9\u03ba\u03ae \u03c6\u03c9\u03bd\u03ae.",
	"he": "\u05e9\u05dc\u05d5\u05dd. \u05d6\u05d4 \u05d4\u05e7\u05d5\u05dc \u05d1\u05e2\u05d1\u05e8\u05d9\u05ea.",
	"ka": "\u10d2\u10d0\u10db\u10d0\u10e0\u10ef\u10dd\u10d1\u10d0. \u10d4\u10e1 \u10e5\u10d0\u10e0\u10d7\u10e3\u10da\u10d8 \u10ee\u10db\u10d0.",
	"hy": "\u0532\u0561\u0580\u0587 \u0541\u0565\u0566. \u054d\u0561 \u0570\u0561\u0575\u0565\u0580\u0565\u0576 \u0571\u0561\u0575\u0576\u0576 \u0567.",
	"th": "\u0e2a\u0e27\u0e31\u0e2a\u0e14\u0e35 \u0e19\u0e35\u0e48\u0e04\u0e37\u0e2d\u0e40\u0e2a\u0e35\u0e22\u0e07\u0e20\u0e32\u0e29\u0e32\u0e44\u0e17\u0e22",
	"my": "\u1019\u1004\u103a\u1039\u1002\u101c\u102c\u1015\u102b\u104b \u1012\u102e\u1000\u103c\u102c\u1038 \u1019\u103c\u1014\u103a\u1019\u102c\u1021\u101e\u1036\u1016\u103c\u1005\u103a\u1016\u101a\u103a\u1016\u103c\u1005\u103a\u101e\u100a\u103a\u104b",
	"am": "\u1230\u120b\u121d. \u12ed\u1205 \u12e8\u12a0\u121d\u1200\u122d\u129b \u12f5\u121d\u133d \u1290\u12cd\u1362",
	"cmn": "\u4f60\u597d\u3002\u8fd9\u662f\u666e\u901a\u8bdd\u7684\u58f0\u97f3\u3002",
	"yue": "\u4f60\u597d\u3002\u5462\u500b\u4fc2\u7cb5\u8a9e\u5605\u8072\u3002",
	"ja": "\u3053\u3093\u306b\u3061\u306f\u3002\u3053\u308c\u306f\u65e5\u672c\u8a9e\u306e\u58f0\u3067\u3059\u3002",
	"ko": "\uc548\ub155\ud558\uc138\uc694. \uc774\uac83\uc740 \ud55c\uad6d\uc5b4 \ubaa9\uc18c\ub9ac\uc785\ub2c8\ub2e4.",
	"chr": "\u13b3\u13a9. \u13a0\u13d5 \u13b5\u13cd\u13d4 \u13a2\u13ef\u13a6\u13d7.",
	"zu": "Sawubona. Leli yizwi lesiZulu.",
	"ku": "Silav. Ev deng\u00ea kurd\u00ee ye.",
	"tk": "Salam. Bu t\u00fcrkmen sesi.",
	"uz": "Salom. Bu o\u02bbzbek ovozi.",
	"kk": "\u0421\u04d9\u043b\u0435\u043c. \u0411\u04b1\u043b \u049b\u0430\u0437\u0430\u049b \u0434\u0430\u0443\u044b\u0441\u044b.",
	"ky": "\u0421\u0430\u043b\u0430\u043c. \u0411\u0443\u043b \u043a\u044b\u0440\u0433\u044b\u0437 \u04af\u043d\u04af.",
	"mn": "\u0421\u0430\u0439\u043d \u0431\u0430\u0439\u043d\u0430. \u042d\u043d\u044d \u043c\u043e\u043d\u0433\u043e\u043b \u0434\u0443\u0443.",
	"tt": "\u0421\u04d9\u043b\u0430\u043c. \u0411\u0443 \u0442\u0430\u0442\u0430\u0440 \u0430\u0432\u0430\u0437\u044b.",
	"hyw": "\u0532\u0561\u0580\u0587 \u0541\u0565\u0566. \u0531\u0575\u057d \u0570\u0561\u0575\u0565\u0580\u0567\u0576 \u0571\u0561\u0575\u0576\u0576 \u0567.",
	"grc": "\u03a7\u03b1\u1fd6\u03c1\u03b5. \u03a4\u03bf\u1fe6\u03c4\u03bf \u1f21 \u1f19\u03bb\u03bb\u03b7\u03bd\u03b9\u03ba\u1f74 \u03c6\u03c9\u03bd\u03ae.",
	"haw": "Aloha. \u02bbO k\u0113ia ka leo Hawai\u02bbi.",
	"mi": "Kia ora. Ko te reo M\u0101ori t\u0113nei.",
	"kl": "Aluu. Tassa inuit oqarnera.",
	"gn": "Mba'\u00e9ichapa. \u00c1\u00f1e ha'e Guarani \u00f1e'\u1ebd.",
	"qu": "Allillanchu. Kayqa runasimi\u00f1a.",
	"pap": "Bon dia. Esaki e bos di Papiamentu.",
	"fo": "Hey. Hetta er f\u00f8royska r\u00f8ddin.",
	"ia": "Salute. Isto es le voce interlingua.",
	"io": "Saluto. Ico esas la voco Ido.",
	"lfn": "Alo. Esta es la vose de lingua franca nova.",
	"om": "Akkam. Kun sagalee Afaan Oromoo.",
	"ti": "\u1230\u120b\u121d. \u12ed\u1201 \u12f5\u121d\u133d \u1275\u130d\u122d\u129b \u1290\u12cd\u1362",
	"tn": "Dumela. Lentswe leno ke la Setswana.",
	"crh": "Sel\u00e2m. Bu q\u0131r\u0131mtatarca ses.",
	"kaa": "Salem. Bul qaraqalpaq dawisi.",
	"smj": "Buoris. Datte lij Lule s\u00e1megiella.",
}

# Letters that are the script itself, so a run of them keeps its own script.
_SCRIPT_RANGES = (
	("devanagari", ((0x0900, 0x097F), (0xA8E0, 0xA8FF))),
	("bengali", ((0x0980, 0x09FF),)),
	("gurmukhi", ((0x0A00, 0x0A7F),)),
	("gujarati", ((0x0A80, 0x0AFF),)),
	("odia", ((0x0B00, 0x0B7F),)),
	("tamil", ((0x0B80, 0x0BFF),)),
	("telugu", ((0x0C00, 0x0C7F),)),
	("kannada", ((0x0C80, 0x0CFF),)),
	("malayalam", ((0x0D00, 0x0D7F),)),
	("sinhala", ((0x0D80, 0x0DFF),)),
	("thai", ((0x0E00, 0x0E7F),)),
	("myanmar", ((0x1000, 0x109F), (0xA9E0, 0xA9FF), (0xAA60, 0xAA7F))),
	("georgian", ((0x10A0, 0x10FF), (0x1C90, 0x1CBF))),
	("hangul", ((0x1100, 0x11FF), (0x3130, 0x318F), (0xA960, 0xA97F), (0xAC00, 0xD7FF))),
	("ethiopic", ((0x1200, 0x137F), (0x1380, 0x139F), (0x2D80, 0x2DDF), (0xAB00, 0xAB2F))),
	("cherokee", ((0x13A0, 0x13FF), (0xAB70, 0xABBF))),
	("greek", ((0x0370, 0x03FF), (0x1F00, 0x1FFF))),
	("cyrillic", ((0x0400, 0x052F), (0x2DE0, 0x2DFF), (0xA640, 0xA69F), (0x1C80, 0x1C8F))),
	("armenian", ((0x0530, 0x058F), (0xFB13, 0xFB17))),
	("hebrew", ((0x0590, 0x05FF), (0xFB1D, 0xFB4F))),
	("arabic", ((0x0600, 0x06FF), (0x0750, 0x077F), (0x08A0, 0x08FF), (0xFB50, 0xFDFF), (0xFE70, 0xFEFF))),
	("han", ((0x2E80, 0x2FDF), (0x3400, 0x4DBF), (0x4E00, 0x9FFF), (0xF900, 0xFAFF), (0x20000, 0x2FA1F))),
	("kana", ((0x3040, 0x30FF), (0x31F0, 0x31FF), (0xFF66, 0xFF9F))),
	("latin", ((0x0041, 0x005A), (0x0061, 0x007A), (0x00C0, 0x024F), (0x1E00, 0x1EFF), (0x2C60, 0x2C7F), (0xA720, 0xA7FF))),
)

# A script nobody can read. Kept apart from the spaces so it is not swallowed
# into a sentence of another language.
OTHER = "other"


def english_name(lang):
	"""The English name of a language, for speaking."""
	entry = LANGUAGES.get(lang)
	return entry[0] if entry else lang


def script_of_language(lang):
	entry = LANGUAGES.get(lang)
	return entry[1] if entry else None


def voice_of(lang):
	"""The eSpeak NG voice for a language, its own where it has one."""
	entry = LANGUAGES.get(lang)
	return entry[2] if entry else lang


def has_own_voice(lang):
	return voice_of(lang) == lang


def borrowed_voice_name(lang):
	"""The language whose voice a borrowed language is read with."""
	for code, entry in LANGUAGES.items():
		if entry[2] == voice_of(lang):
			return entry[0]
	return None


def languages():
	"""Every language, in a stable order."""
	return tuple(LANGUAGES)


def choices(script):
	"""The languages a script can be read in, best first."""
	entry = SCRIPTS.get(script)
	return entry[1] if entry else ()


def script_name(script):
	entry = SCRIPTS.get(script)
	return entry[0] if entry else script


def default_scripts():
	"""The language each script uses until it is told otherwise."""
	return {script: entry[1][0] for script, entry in SCRIPTS.items()}


def multi_choice_scripts():
	"""The scripts that serve more than one language, in the order of the menu."""
	return [script for script in sorted(SCRIPTS) if len(SCRIPTS[script][1]) > 1]


def choice_name(lang):
	"""How a choice is spoken: the language's name, or Automatic."""
	if lang == AUTO:
		return "Automatic"
	return english_name(lang)


def configured(scripts):
	"""The languages Lingua would actually use, in the order it would use them."""
	found = []

	def add(lang):
		if lang and lang != AUTO and lang not in found:
			found.append(lang)

	add("en")
	for script in sorted(SCRIPTS):
		lang = scripts.get(script) or SCRIPTS[script][1][0]
		if lang == AUTO:
			# Automatic can produce any of the languages it chooses between.
			for code in AUTO_LANGUAGES.get(script) or SCRIPTS[script][1]:
				if code != AUTO:
					add(code)
		elif lang in SCRIPTS[script][1]:
			add(lang)
	return found


def sample(lang):
	"""A short sentence in a language, or in the same script when there is none."""
	text = SAMPLES.get(lang)
	if text:
		return text
	for code in choices(script_of_language(lang)):
		text = SAMPLES.get(code)
		if text:
			return text
	return SAMPLES["en"]


def _in_range(code, ranges):
	for low, high in ranges:
		if low <= code <= high:
			return True
	return False


def _class_of(char):
	"""The script of one character, or None for spaces, digits and punctuation."""
	code = ord(char)
	for script, ranges in _SCRIPT_RANGES:
		if _in_range(code, ranges):
			return script
	if char.isalpha():
		# A script eSpeak NG has no voice for. It gets its own run, read with the
		# default voice, rather than being glued onto a sentence it does not belong to.
		return OTHER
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


def _language(kind, text, scripts, default="en"):
	"""The language to read one run of text in."""
	if kind is None:
		return default
	if kind == OTHER:
		return default
	available = choices(kind)
	if not available:
		return default
	wanted = scripts.get(kind) or available[0]
	if wanted != AUTO and wanted not in available:
		wanted = available[0]
	if wanted != AUTO:
		return wanted
	# Arabic script, automatic: Urdu's own letters mean Urdu, then Persian's,
	# and anything else is Arabic.
	if kind == "arabic":
		if any(char in URDU_LETTERS for char in text):
			return "ur"
		if any(char in PERSIAN_LETTERS for char in text):
			return "fa"
		return "ar"
	return available[0]


def script_of(text):
	"""The language of the first stretch of letters in a piece of text, or None."""
	for kind, span in _spans(text):
		if kind is not None:
			return _language(kind, span, {})
	return None


def split(speechSequence, scripts=None, default="en"):
	"""Split a speech sequence into (language, items) runs, one engine's worth at a time.

	Each string is split by script, so one string holding English and Hindi comes
	out as two runs. Commands stay where they were found, which keeps a trailing
	index command in the last run, where it fires once all the audio has finished.
	"""
	scripts = scripts or {}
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
			add(_language(kind, span, scripts, default), span)
	if items:
		runs.append((current or default, list(items)))
	return runs


def text_of(items):
	return "".join(item for item in items if isinstance(item, str))

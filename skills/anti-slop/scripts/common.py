"""Text helpers shared by validate_brief, route, compile and detect_slop."""
import re
import unicodedata

LINE_BREAK = re.compile(r"[\n\r\x0b\x0c\x1c-\x1e\x85\u2028\u2029]")
NEGATION = re.compile(
    r"\b(?:no|non|not|don t|do not|never|without|avoid|senza|niente|nessun\w*|"
    r"mai|evita\w*|vietat\w*)\b(?!\s+(?:only|solo)\b)")
CLAUSE = re.compile(r"[,;:.!?()\n]|\b(?:but|ma|pero|with|con|only|solo)\b")
GLOBAL_SCOPE = re.compile(
    r"\b(?:ovunque|dappertutto|everywhere|globally|globalmente|global|"
    r"everything|su tutto|on all|all over|(?:every|ogni) \w+|"
    r"tutt[eio] (?:le|i|gli|la|il) \w+)\b")

# Italian and English names of the same visual idea, so that a user's
# "viola-rosa" is recognised as the bank's "purple-pink".
_CONCEPTS = {
    "purple": "viola violet porpora",
    "pink": "rosa",
    "gradient": "gradients gradiente gradienti sfumatura sfumature",
    "emoji": "emojis emoticon emoticons faccine",
    "motion": "animation animations animated animate animazione animazioni "
              "animato animata animati animate",
    "glass": "glassmorphism glassy vetro frosted backdrop",
    "shadow": "shadows ombra ombre",
    "parallax": "parallasse",
    "turn": "turns turno turni",
}
CANON = dict((word, key) for key, words in _CONCEPTS.items()
             for word in words.split() + [key])


def fold(text):
    """Lowercase, no accents; apostrophes and dashes become spaces."""
    text = unicodedata.normalize("NFKD", text or "")
    text = "".join(c for c in text if not unicodedata.combining(c)).lower()
    return re.sub(r"['`\u2018\u2019\u2010-\u2015-]", " ", text)


def words(text):
    return re.findall(r"[^\W_]+", fold(text))


def concepts(text):
    return set(CANON.get(w, w) for w in words(text))


def negated(text):
    return bool(NEGATION.search(fold(text)))

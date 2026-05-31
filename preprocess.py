"""
Text preprocessing: lowercase, remove stop words, punctuation, tokenize.
"""
import re

try:
    import nltk
    from nltk.corpus import stopwords
    NLTK_AVAILABLE = True
except ImportError:
    NLTK_AVAILABLE = False

# Default English stop words if NLTK not used
DEFAULT_STOP = {
    'a', 'an', 'the', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of',
    'with', 'by', 'from', 'as', 'is', 'was', 'are', 'were', 'been', 'be',
    'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would', 'could',
    'should', 'may', 'might', 'must', 'shall', 'can', 'need', 'dare', 'ought',
    'used', 'this', 'that', 'these', 'those', 'i', 'you', 'he', 'she', 'it',
    'we', 'they', 'what', 'which', 'who', 'when', 'where', 'why', 'how',
}


def _ensure_nltk_stopwords():
    try:
        stopwords.words('english')
    except LookupError:
        nltk.download('stopwords', quiet=True)


def get_stop_words():
    if NLTK_AVAILABLE:
        _ensure_nltk_stopwords()
        return set(stopwords.words('english'))
    return DEFAULT_STOP


def preprocess_text(text: str) -> str:
    """
    Clean text: lowercase, remove punctuation, remove stop words, tokenize and rejoin.
    """
    if not text or not text.strip():
        return ""
    text = text.lower().strip()
    # Remove punctuation (keep letters, numbers, spaces)
    text = re.sub(r'[^\w\s]', ' ', text)
    text = re.sub(r'\s+', ' ', text)
    tokens = text.split()
    stop = get_stop_words()
    tokens = [t for t in tokens if t not in stop and len(t) > 1]
    return " ".join(tokens)

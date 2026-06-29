from collections import Counter
from typing import Dict, Tuple

from .utils import tokenize

# Small built-in sentiment lexicon (word -> polarity score)
SENT_LEX = {
    "good": 1,
    "great": 2,
    "excellent": 3,
    "bad": -1,
    "terrible": -2,
    "awful": -3,
    "love": 2,
    "hate": -2,
    "happy": 2,
    "sad": -2,
}

# Small emotion lexicon mapping to basic emotions
EMO_LEX = {
    "happy": "joy",
    "joyful": "joy",
    "sad": "sadness",
    "angry": "anger",
    "hate": "anger",
    "love": "joy",
    "fear": "fear",
    "fearful": "fear",
    "terrible": "anger",
    # map 'excited' to joy for the simple lexicon
    "excited": "joy",
}


def analyze_sentiment(text: str) -> Tuple[float, Counter]:
    """Return (polarity_score, Counter of matched words).

    Polarity is the sum of SENT_LEX scores for tokens found. Counter maps token->count.
    """
    tokens = tokenize(text)
    c = Counter(tokens)
    score = 0.0
    matches = Counter()
    for t, cnt in c.items():
        if t in SENT_LEX:
            score += SENT_LEX[t] * cnt
            matches[t] = cnt
    return score, matches


def analyze_emotion(text: str) -> Dict[str, int]:
    """Return a mapping emotion -> count based on EMO_LEX matches.

    Simple lexicon lookup; not contextual.
    """
    tokens = tokenize(text)
    emotions: Dict[str, int] = {}
    for t in tokens:
        emo = EMO_LEX.get(t)
        if emo:
            emotions[emo] = emotions.get(emo, 0) + 1
    return emotions

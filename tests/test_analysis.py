from src.analysis import analyze_sentiment, analyze_emotion


def test_analyze_sentiment_positive():
    score, matches = analyze_sentiment("I love this great product")
    assert score > 0
    assert matches["love"] == 1
    assert matches["great"] == 1


def test_analyze_sentiment_negative():
    score, matches = analyze_sentiment("This is terrible and awful")
    assert score < 0
    assert matches["terrible"] == 1
    assert matches["awful"] == 1


def test_analyze_emotion_basic():
    emo = analyze_emotion("I am happy and excited but also a bit fearful")
    # joy from happy and excited, fear from fearful
    assert emo.get("joy", 0) >= 2
    assert emo.get("fear", 0) >= 1

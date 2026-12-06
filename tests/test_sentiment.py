from backend.services.sentiment import classify_event, importance, score_text


def test_empty_is_neutral():
    assert score_text(None) == {"label": "neutral", "score": 0.0}
    assert score_text("") == {"label": "neutral", "score": 0.0}


def test_positive_and_negative_labels():
    assert score_text("Profits surge to record")["label"] == "positive"
    assert score_text("Shares plunge on fraud probe")["label"] == "negative"


def test_spanish_lexicon():
    assert score_text("Beneficios récord y repunte")["label"] == "positive"


def test_classify_event():
    assert classify_event("Company announces acquisition")[0] == "m&a"
    assert classify_event(None) == (None, 0)


def test_importance_bounded():
    score, cat = importance("Merger lawsuit fraud probe plunge", -1.0)
    assert 0 <= score <= 100
    assert cat is not None

import difflib

def similarity(a, b):
    """Return similarity ratio between two strings."""
    return difflib.SequenceMatcher(None, str(a).lower(), str(b).lower()).ratio()


def classify_deviation(actual, expected):
    """
    Returns:
    (deviation_difference, deviation_type, polarity, intensity, effect, score)
    """

    if not expected or expected.strip() == "":
        return (
            "No expected answer",
            "None",
            "Neutral",
            1,
            "No negative effect.",
            10,
        )

    actual_text = actual.strip() if actual else ""
    expected_text = expected.strip()
    if actual_text == expected_text:
        return (
            "Exact match",
            "None",
            "Positive",
            1,
            "Perfect response.",
            10,
        )

    sim = similarity(actual_text, expected_text)
    if sim > 0.75:
        deviation_type = "None"
        polarity = "Positive"
        intensity = 1
        effect = "Minor deviations; acceptable response."
        score = 9
    elif 0.40 < sim <= 0.75:
        deviation_type = "Completeness Error"
        polarity = "Neutral"
        intensity = 3
        effect = "Some missing or unclear information."
        score = 6
    else:
        if "sorry" in actual_text.lower() or "don't have" in actual_text.lower():
            deviation_type = "Fact Error"
        elif actual_text.strip() == "":
            deviation_type = "Completeness Error"
        else:
            deviation_type = "Relevance Error"

        polarity = "Negative"
        intensity = 5
        effect = "Off-topic or incorrect; harms user experience."
        score = 2

    deviation_difference = f"Low similarity {sim:.2f}"

    return deviation_difference, deviation_type, polarity, intensity, effect, score


def compare_answers(actual, expected):
    """
    Public function used by run_tests.py
    """
    return classify_deviation(actual, expected)

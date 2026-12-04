"""Flesch-Kincaid grade level, computed here so no new package is needed. Syllables are estimated."""
import re

PERCENT_SYLLABLES = 5  # "sixty-three percent" read aloud
NUMBER_SYLLABLES = 3


# Splits text into sentences at a period, question mark or exclamation mark followed by space or the end.
def split_sentences(text: str) -> list[str]:
    return [part for part in re.split(r"[.!?]+(?:\s+|$)", text.strip()) if part]


# Words and numbers, keeping a percent sign attached to its number.
def split_words(text: str) -> list[str]:
    return re.findall(r"[A-Za-z0-9']+%?", text)


# Estimated syllables: groups of vowels, minus a silent final "e", with numbers counted as spoken aloud.
def count_syllables(word: str) -> int:
    if word.endswith("%"):
        return PERCENT_SYLLABLES
    if any(character.isdigit() for character in word):
        return NUMBER_SYLLABLES
    lowered = word.lower()
    groups = len(re.findall(r"[aeiouy]+", lowered))
    silent_e = lowered.endswith("e") and not lowered.endswith(("le", "ee"))
    if silent_e:
        groups -= 1
    return max(groups, 1)


# The standard Flesch-Kincaid grade formula.
def flesch_kincaid_grade(text: str) -> float:
    sentences, words = split_sentences(text), split_words(text)
    if not sentences or not words:
        raise ValueError("Cannot grade empty text")
    syllables = sum(count_syllables(word) for word in words)
    return 0.39 * len(words) / len(sentences) + 11.8 * syllables / len(words) - 15.59

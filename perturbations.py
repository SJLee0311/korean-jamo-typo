"""Korean typographical perturbations (T1-T5)."""

import random

import hgtk

CHOSEONG_ADJACENT = {
    "ㄱ": ["ㄷ", "ㅅ"], "ㄴ": ["ㄷ", "ㅇ"], "ㄷ": ["ㅇ", "ㅈ"], "ㄹ": ["ㅇ", "ㅎ"],
    "ㅁ": ["ㄴ", "ㅂ"], "ㅂ": ["ㅈ", "ㅁ"], "ㅅ": ["ㄱ", "ㅎ"], "ㅇ": ["ㄴ", "ㄹ"],
    "ㅈ": ["ㅂ", "ㄷ"], "ㅊ": ["ㅌ", "ㅍ"], "ㅋ": ["ㅌ", "ㅁ"], "ㅌ": ["ㅋ", "ㅊ"],
    "ㅍ": ["ㅊ", "ㄹ"], "ㅎ": ["ㄹ", "ㅊ"],
}

JUNGSEONG_ADJACENT = {
    "ㅏ": ["ㅑ", "ㅓ"], "ㅑ": ["ㅕ", "ㅐ"], "ㅓ": ["ㅗ", "ㅏ"], "ㅕ": ["ㅛ", "ㅑ"],
    "ㅗ": ["ㅓ", "ㅜ"], "ㅛ": ["ㅗ", "ㅕ"], "ㅜ": ["ㅗ", "ㅡ"], "ㅠ": ["ㅗ", "ㅜ"],
    "ㅡ": ["ㅜ", "ㅏ"], "ㅣ": ["ㅏ", "ㅐ"], "ㅐ": ["ㅑ", "ㅔ"], "ㅔ": ["ㅐ", "ㅣ"],
}

JONGSEONG_ADJACENT = {
    "ㄱ": ["ㄴ", "ㅅ", "ㄹ"], "ㄲ": ["ㄱ", "ㅅ"], "ㄳ": ["ㄱ", "ㅅ"], "ㄴ": ["ㅇ", "ㄵ"],
    "ㄵ": ["ㄴ", "ㅈ"], "ㄶ": ["ㄴ", "ㅎ"], "ㄷ": ["ㅌ", "ㅅ"], "ㄹ": ["ㄱ", "ㅁ", "ㅂ"],
    "ㄺ": ["ㄹ", "ㄱ"], "ㄻ": ["ㄹ", "ㅁ"], "ㄼ": ["ㄹ", "ㅂ"], "ㄽ": ["ㄹ", "ㅅ"],
    "ㄾ": ["ㄹ", "ㅌ"], "ㄿ": ["ㄹ", "ㅍ"], "ㅀ": ["ㄹ", "ㅎ"], "ㅁ": ["ㄴ", "ㅇ"],
    "ㅂ": ["ㅁ", "ㅄ"], "ㅄ": ["ㅂ", "ㅅ"], "ㅅ": ["ㄱ", "ㅈ"], "ㅆ": ["ㅅ"],
    "ㅇ": ["ㅁ", "ㄴ"], "ㅈ": ["ㅅ", "ㅊ"], "ㅊ": ["ㅈ", "ㅋ"], "ㅋ": ["ㅊ", "ㅌ"],
    "ㅌ": ["ㅋ", "ㅍ"], "ㅍ": ["ㅌ", "ㅎ"], "ㅎ": ["ㅍ", "ㅀ"],
}

_SLOTS = ["cho", "jung", "jong"]
_ADJACENCY = {
    "cho": CHOSEONG_ADJACENT,
    "jung": JUNGSEONG_ADJACENT,
    "jong": JONGSEONG_ADJACENT,
}


def _decompose(char):
    try:
        return hgtk.letter.decompose(char)
    except Exception:
        return None


def _is_syllable(char):
    return hgtk.checker.is_hangul(char) and not hgtk.checker.is_jamo(char)


def _has_jongseong(char):
    parts = _decompose(char)
    return parts is not None and bool(parts[2])


def _select_sites(text, count, predicate):
    """Sample up to `count` positions whose character satisfies `predicate`."""
    valid = [i for i, char in enumerate(text) if predicate(char)]
    if not valid:
        return []
    return random.sample(valid, min(count, len(valid)))


def jamo_substitution(text, count):
    """T1: replace one jamo of a syllable with a keyboard-adjacent one."""
    chars = list(text)
    for i in _select_sites(text, count, hgtk.checker.is_hangul):
        parts = _decompose(chars[i])
        if parts is None:
            continue
        jamo = dict(zip(_SLOTS, parts))
        for slot in random.sample(_SLOTS, len(_SLOTS)):
            candidates = _ADJACENCY[slot].get(jamo[slot])
            if candidates:
                jamo[slot] = random.choice(candidates)
                break
        chars[i] = hgtk.letter.compose(jamo["cho"], jamo["jung"], jamo["jong"])
    return "".join(chars)


def jongseong_deletion(text, count):
    """T2: drop the coda of a syllable that carries one."""
    chars = list(text)
    for i in _select_sites(text, count, _has_jongseong):
        cho, jung, _ = _decompose(chars[i])
        chars[i] = hgtk.letter.compose(cho, jung, "")
    return "".join(chars)


def jamo_repetition(text, count):
    """T3: type one jamo of a syllable twice, breaking the syllable block."""
    chars = list(text)
    sites = set(_select_sites(text, count, _is_syllable))
    out = []
    for i, char in enumerate(chars):
        if i not in sites:
            out.append(char)
            continue
        cho, jung, jong = _decompose(char)
        slot = random.choice(_SLOTS)
        if slot == "cho":
            out.append(cho + char)
        elif slot == "jung":
            out.append(hgtk.letter.compose(cho, jung, "") + jung + jong)
        elif jong:
            out.append(char + jong)
        else:
            out.append(char)
    return "".join(out)


def space_deletion(text, count):
    """T4: merge two eojeol by deleting the space between them."""
    sites = set(_select_sites(text, count, lambda c: c == " "))
    return "".join(c for i, c in enumerate(text) if i not in sites)


def jamo_transposition(text, count):
    """T5: swap two jamo of a syllable, decomposing it into a jamo sequence."""
    chars = list(text)
    applied = 0
    for i in _select_sites(text, count * 2, hgtk.checker.is_hangul):
        parts = _decompose(chars[i])
        if parts is None:
            continue
        cho, jung, jong = parts
        swapped = cho + jong + jung if jong else jung + cho
        if swapped != chars[i]:
            chars[i] = swapped
            applied += 1
            if applied >= count:
                break
    return "".join(chars)


PERTURBATIONS = {
    1: jamo_substitution,
    2: jongseong_deletion,
    3: jamo_repetition,
    4: space_deletion,
    5: jamo_transposition,
}

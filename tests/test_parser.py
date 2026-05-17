from utils.parser import looks_like_combo_attempt, parse_combo


def test_parse_plus():
    assert parse_combo("огонь + вода") == ("огонь", "вода")


def test_parse_plus_no_spaces():
    assert parse_combo("огонь+вода") == ("огонь", "вода")


def test_parse_and():
    assert parse_combo("огонь и вода") == ("огонь", "вода")


def test_parse_comma():
    assert parse_combo("огонь, вода") == ("огонь", "вода")


def test_parse_smesat_prefix():
    assert parse_combo("смешать огонь вода") == ("огонь", "вода")


def test_parse_two_words():
    assert parse_combo("огонь вода") == ("огонь", "вода")


def test_parse_empty():
    assert parse_combo("") is None
    assert parse_combo("   ") is None


def test_parse_single_word():
    assert parse_combo("огонь") is None


def test_parse_too_many_words_no_sep():
    assert parse_combo("огонь вода земля") is None


def test_parse_case_insensitive():
    assert parse_combo("ОГОНЬ + ВОДА") == ("огонь", "вода")


def test_looks_like_attempt_plus():
    assert looks_like_combo_attempt("огонь + вода")


def test_looks_like_attempt_two_words():
    assert looks_like_combo_attempt("огонь вода")


def test_looks_like_attempt_prefix():
    assert looks_like_combo_attempt("смешать огонь вода")


def test_not_attempt_greeting():
    assert not looks_like_combo_attempt("привет")

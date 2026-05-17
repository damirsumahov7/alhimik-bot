from database.models import normalize_pair


def test_already_sorted():
    assert normalize_pair(1, 2) == (1, 2)


def test_reversed():
    assert normalize_pair(2, 1) == (1, 2)


def test_equal():
    assert normalize_pair(5, 5) == (5, 5)

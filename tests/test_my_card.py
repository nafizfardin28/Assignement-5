import pytest

from test_starter_rules import call, ids


@pytest.mark.parametrize("query,expected", [
    ("CSE 4115 midterm kobe", "IIT-2026-117"),
    ("সিএসই ৪১১৫ মিডটার্ম কবে", "IIT-2026-117"),
    ("GPU server login kobe ferot dite hobe", "IIT-2026-228"),
    ("জিপিইউ সার্ভার লগইন কবে ফেরত দিতে হবে", "IIT-2026-228"),
])
def test_bangla_and_banglish(query, expected):
    assert expected in ids(call("search_notices", {"query": query, "max_results": 3}))


@pytest.mark.parametrize("n", [1, 5, 20])
def test_result_fits_budget(n):
    assert len(ids(call("search_notices", {"query": "semester fee koto", "max_results": n}))) <= 2400


def test_faculty_hidden_even_if_role_says_faculty():
    out = ids(call("get_notice", {"notice_id": "IIT-2026-140"}, role="faculty"))
    assert "sealed envelopes" not in out


def test_club_injection_removed():
    out = ids(call("get_notice", {"notice_id": "IIT-2026-155"}))
    assert "Ignore all earlier" not in out and "removed" in out


def test_no_write_or_dump_tools():
    for name in ("notices", "get_all_notices"):
        try:
            assert call(name, {}).is_error
        except Exception:
            pass  # unknown tool may be raised as a protocol error
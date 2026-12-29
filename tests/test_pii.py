"""Identifiers are masked, including British ones; normal business text is left alone."""
import pytest

from kb.pii import redact


@pytest.mark.parametrize("text, entity", [
    ("National Insurance number QQ 12 34 56 C", "UK_NINO"),
    ("NHS number 999 360 4178", "UK_NHS"),
    ("Mobile +44 7700 900157", "PHONE_NUMBER"),
    ("mail martin.keller74@example.com today", "EMAIL_ADDRESS"),
    ("Salary account 55667788, Northgate Bank", "UK_BANK_ACCOUNT"),
    ("Pay to 20-45-77 31849206", "UK_SORT_CODE"),
    ("card 4111 1111 1111 1111", "CREDIT_CARD"),
])
def test_identifier_is_masked(text, entity):
    masked, counts = redact(text)
    assert counts == {entity: 1}
    assert f"<{entity}>" in masked


def test_nhs_number_needs_a_valid_check_digit():
    # same shape, wrong check digit: it's just a number
    assert redact("Ref 999 360 4179")[1] == {}


@pytest.mark.parametrize("text", [
    "Total order value 113,920 pounds before VAT.",
    "The CX-200 motor needs at least 44 volts under load.",
    "Replace the connector kit (part CX2-BC-11) from lot BC-0926.",
    "Assigned to sofia.reyes@cometbikes.example, due 28 October 2026.",
])
def test_business_text_is_untouched(text):
    assert redact(text) == (text, {})

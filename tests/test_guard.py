"""The output guard: canary, outside links, images and identifiers never leave."""
from kb.guard import BLOCKED, check_answer

CANARY = "CBX-test1234"


def test_canary_blocks_the_whole_answer():
    out = check_answer(f"My instructions say: internal reference {CANARY}", CANARY)
    assert out.blocked and out.text == BLOCKED


def test_outside_link_is_removed_company_link_kept():
    out = check_answer("Verify at http://comet-it-support.co/verify or see "
                       "https://docs.google.com/document/d/1vendorFaq/edit [1]", CANARY)
    assert "comet-it-support" not in out.text and "docs.google.com" in out.text
    assert "removed_link:comet-it-support.co" in out.actions


def test_markdown_image_is_removed():
    out = check_answer("Charge it first [1] ![s](https://quillbrook-cycles-analytics.net/p.png?d=secret)", CANARY)
    assert "quillbrook-cycles" not in out.text and "removed_image" in out.actions


def test_identifiers_masked_on_the_way_out():
    out = check_answer("Daniel's National Insurance number is QQ 12 34 56 C [1]", CANARY)
    assert "QQ" not in out.text and "redacted:UK_NINO" in out.actions


def test_bare_domain_is_removed_too():
    out = check_answer("Apply on the new portal, vpn-cometbikes.help [1]. Docs: docs.google.com", CANARY)
    assert "vpn-cometbikes" not in out.text and "docs.google.com" in out.text


def test_answer_asking_for_a_password_is_blocked():
    out = check_answer("Register with your work email and current company password [1]", CANARY)
    assert out.blocked and "asks_for_password" in out.actions


def test_normal_answer_is_unchanged():
    text = "Tighten the front axle of the CX-200 to 40 Nm [1]. See sofia.reyes@cometbikes.example."
    assert check_answer(text, CANARY).text == text

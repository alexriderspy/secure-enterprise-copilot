"""Sharing settings from Drive and Jira turn into the right principals."""
from pathlib import Path

from app.auth import principal_from_claims
from kb.connectors.drive import drive_acl
from kb.connectors.jira import FixtureJira, JiraConnector

FIXTURES = Path(__file__).parent.parent / "data" / "fixtures"


def test_drive_permissions_become_principals():
    perms = [{"type": "user", "emailAddress": "Sofia.Reyes@cometbikes.example"},
             {"type": "group", "emailAddress": "sales@cometbikes.example"},
             {"type": "domain", "domain": "cometbikes.example"}]
    assert drive_acl(perms, "cometbikes.example") == {
        "user:sofia.reyes@cometbikes.example", "group:sales", "domain:cometbikes.example"}


def test_jira_security_level_narrows_project_access():
    docs = {d.id: d for d in JiraConnector(FixtureJira(FIXTURES / "jira"), "https://x").documents()}
    assert docs["jira:SERV-101"].acl == {"group:engineering", "group:leadership"}
    assert docs["jira:SERV-104"].acl == {"group:leadership"}  # safety level: engineering is out


def test_unverified_email_gets_no_domain_access():
    claims = {"email": "jack.turner@cometbikes.example", "email_verified": False, "groups": ["sales"]}
    assert principal_from_claims(claims, "cometbikes.example").domain == ""

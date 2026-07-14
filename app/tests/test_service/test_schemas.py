"""Pure unit tests for schemas and helpers.

No external services are required; these only exercise pydantic models
and pure helper functions.
"""
import asyncio

import pytest
from pydantic import ValidationError

from app.auth.schemas import ValidateUserSchema, LoginSchema
from app.document_templates.schemas import Requisites
from app.utils.role_from_uid import site_role_from_uid


def test_validate_user_schema_roundtrip() -> None:
    schema = ValidateUserSchema(user_id="c123", site_role="customer")
    assert schema.user_id == "c123"
    assert schema.site_role == "customer"


def test_validate_user_schema_requires_fields() -> None:
    with pytest.raises(ValidationError):
        ValidateUserSchema(user_id="c123")  # missing site_role


def test_login_schema_accepts_plain_string_login() -> None:
    schema = LoginSchema(login="admin", password="secret")
    assert schema.login == "admin"
    assert schema.password == "secret"


def test_requisites_defaults_are_none() -> None:
    req = Requisites()
    assert req.org_type is None
    assert req.bank_name is None
    assert req.user_email is None


def test_requisites_accepts_values() -> None:
    req = Requisites(org_type="ООО", org_name="Delegat", bank_bic="044525225")
    assert req.org_type == "ООО"
    assert req.org_name == "Delegat"
    assert req.bank_bic == "044525225"


@pytest.mark.parametrize(
    "user_id,expected",
    [
        ("c123", "customer"),
        ("p456", "provider"),
        ("x789", None),
        ("", None),
    ],
)
def test_site_role_from_uid(user_id: str, expected) -> None:
    assert asyncio.get_event_loop().run_until_complete(site_role_from_uid(user_id)) == expected

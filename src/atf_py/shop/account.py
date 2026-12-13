"""Registration and sign-in for authenticated Shop scenarios."""

from urllib.parse import urljoin, urlsplit

from ..core import compare
from . import contracts as rules
from .controls import CONTROLS as BY
from .evidence import ShopEvidence
from .settings import Account, ShopSettings


def register_account(
    evidence: ShopEvidence, base: str, settings: ShopSettings, account: Account
) -> None:
    evidence.ui.open(urljoin(base, "/auth/register"))
    evidence.ready("REGISTER_FIRST")
    evidence.fill("REGISTER_FIRST", account.first_name)
    evidence.fill("REGISTER_LAST", account.last_name)
    evidence.fill("REGISTER_DOB", "1990-01-15")
    a = settings.billing
    evidence.ui.select(
        "Select registration country", BY["REGISTER_COUNTRY"], a["country"]
    )
    evidence.fill("REGISTER_POSTAL", a["postalCode"])
    evidence.fill("REGISTER_HOUSE", a["houseNumber"])
    evidence.settle_address(("REGISTER_STREET", "REGISTER_CITY", "REGISTER_STATE"))
    for name in ("street", "city", "state"):
        evidence.fill("REGISTER_" + name.upper(), a[name])
    evidence.fill("REGISTER_PHONE", "2025550108")
    evidence.fill("REGISTER_EMAIL", account.email)
    evidence.fill("REGISTER_PASSWORD", account.password)
    marker = evidence.marker()
    evidence.click("REGISTER_SUBMIT", "Submit registration once")
    registered = evidence.network(
        marker,
        "new account registration",
        lambda row: row.method == "POST" and row.path == "/users/register",
        unique=True,
    )
    controls = ("LOGIN_EMAIL", "LOGIN_PASSWORD", "LOGIN_SUBMIT")
    if 200 <= registered.status < 300:
        sign_in_path = "/auth/login"
        path = evidence.ui.wait(
            "Registration returns to sign in",
            lambda: urlsplit(evidence.ui.browser.current_url()).path,
            lambda current: current.startswith(sign_in_path),
        )
        evidence.checkpoint(
            "Registration returns to sign in",
            [
                rules.match(
                    "Registration returns to sign in",
                    f"path starts with {sign_in_path}",
                    path,
                    path.startswith(sign_in_path),
                )
            ],
        )
        for control in controls:
            evidence.ready(control)
    evidence.checkpoint(
        "A new synthetic account is registered",
        evidence.controls(controls, controls),
        (rules.registration(registered),),
    )


def sign_in(evidence: ShopEvidence, base: str, account: Account) -> None:
    evidence.ui.open(urljoin(base, "/auth/login"))
    evidence.ready("LOGIN_EMAIL")
    controls = ("LOGIN_EMAIL", "LOGIN_PASSWORD", "LOGIN_SUBMIT")
    evidence.checkpoint(
        "Customer sign-in controls are ready", evidence.controls(controls, controls)
    )
    evidence.fill("LOGIN_EMAIL", account.email)
    evidence.fill("LOGIN_PASSWORD", account.password)
    marker = evidence.marker()
    evidence.click("LOGIN_SUBMIT", "Submit credentials once")
    login = evidence.network(
        marker,
        "account login",
        lambda row: row.method == "POST" and row.path == "/users/login",
        unique=True,
    )
    heading = evidence.observe("ACCOUNT")
    if login.status == 200:
        heading = evidence.ui.wait(
            "Account page is displayed",
            lambda: evidence.observe("ACCOUNT"),
            lambda state: state.visible and state.text == "My account",
        )
    evidence.checkpoint(
        "Customer session is confirmed",
        [compare("Account heading", "My account", heading.text)],
        (rules.login(login),),
    )

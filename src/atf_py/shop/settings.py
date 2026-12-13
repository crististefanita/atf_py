"""Synthetic Shop data and explicit provisioning of the existing-customer fixture."""

import asyncio
import os
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import urljoin, urlsplit
from uuid import uuid4

from ..api import exchange
from ..core import http_url, local_path, project_root, properties


@dataclass(frozen=True, slots=True)
class Account:
    email: str
    password: str
    first_name: str
    last_name: str

    def fields(self) -> dict[str, str]:
        return {
            "email": self.email,
            "password": self.password,
            "firstName": self.first_name,
            "lastName": self.last_name,
        }


@dataclass(frozen=True, slots=True)
class ShopSettings:
    api: str
    product: str
    quantity: int
    payment: str
    guest: dict[str, str]
    billing: dict[str, str]
    account: Path

    @classmethod
    def load(cls, root: Path) -> "ShopSettings":
        values = properties(root / "config/practice-shop.properties")

        def needed(key: str) -> str:
            value = values.get(f"shop.{key}", "")
            if not value:
                raise ValueError(f"Set shop.{key} in config/practice-shop.properties.")
            return value

        quantity = int(needed("quantity"))
        if not 1 <= quantity <= 99:
            raise ValueError("shop.quantity must be between 1 and 99.")
        account = local_path(
            root,
            os.environ.get("ATF_SHOP_ACCOUNT_FILE", needed("account.file")),
            "shop.account.file",
        )
        if account.parent != root / "config" or not account.name.endswith(
            ".local.properties"
        ):
            raise ValueError(
                "Put the existing-account fixture under config/*.local.properties."
            )
        guest = {
            key: needed(f"guest.{key}") for key in ("email", "firstName", "lastName")
        }
        billing = {
            key: needed(f"billing.{key}")
            for key in (
                "country",
                "postalCode",
                "houseNumber",
                "street",
                "city",
                "state",
            )
        }
        api = http_url(
            os.environ.get("ATF_SHOP_API_URL", needed("api.url")), "shop.api.url"
        )
        url = urlsplit(api)
        if url.scheme != "https" or url.path not in {"", "/"} or url.query:
            raise ValueError("shop.api.url must be a credential-free HTTPS origin.")
        return cls(
            api,
            needed("product.name"),
            quantity,
            needed("payment.method"),
            guest,
            billing,
            account,
        )


def synthetic_account() -> Account:
    token = uuid4().hex
    return Account(
        f"atf-python-{token}@example.test", f"P7a!{uuid4().hex}", "ATF", "PracticeShop"
    )


def existing_account(path: Path) -> Account:
    if not path.is_file():
        raise ValueError(
            "Provision the existing-account fixture with python -m atf_py.shop_settings."
        )
    fields = properties(path)
    if not all(
        fields.get(key) for key in ("email", "password", "firstName", "lastName")
    ):
        raise ValueError(
            "The local Shop account requires email, password, firstName and lastName."
        )
    return Account(
        fields["email"], fields["password"], fields["firstName"], fields["lastName"]
    )


async def provision(settings: ShopSettings) -> str:
    present = settings.account.is_file()
    account = existing_account(settings.account) if present else synthetic_account()

    async def post(path: str, data: dict):
        return await exchange("POST", urljoin(settings.api, path), 30, data)

    if not present:
        billing = settings.billing
        status, _ = await post(
            "/users/register",
            {
                "email": account.email,
                "password": account.password,
                "first_name": account.first_name,
                "last_name": account.last_name,
                "dob": "1990-01-15",
                "phone": "2025550108",
                "address": {
                    "street": billing["street"],
                    "city": billing["city"],
                    "state": billing["state"],
                    "country": "US",
                    "postal_code": billing["postalCode"],
                },
            },
        )
        if not 200 <= status < 300:
            raise ValueError(
                f"The demo rejected fixture registration with HTTP {status}."
            )
        descriptor = os.open(
            settings.account, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600
        )
        with os.fdopen(descriptor, "w", encoding="utf-8") as file:
            file.writelines(
                f"{key}={value}\n" for key, value in account.fields().items()
            )
    status, payload = await post(
        "/users/login", {"email": account.email, "password": account.password}
    )
    if (
        status != 200
        or not isinstance(payload, dict)
        or not payload.get("access_token")
    ):
        raise ValueError(
            f"The demo did not verify the local Shop account (HTTP {status})."
        )
    return "verified" if present else "created and verified"


def main() -> None:
    print(
        "The local Shop account was "
        + asyncio.run(provision(ShopSettings.load(project_root())))
        + "."
    )

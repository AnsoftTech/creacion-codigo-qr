from dataclasses import dataclass, fields
from urllib.parse import urlparse


@dataclass
class URLContent:
    url: str

    def encode(self) -> str:
        parsed = urlparse(self.url)
        if not parsed.scheme:
            return f"https://{self.url}"
        return self.url


@dataclass
class TextContent:
    text: str

    def encode(self) -> str:
        return self.text


@dataclass
class VCardContent:
    name: str
    phone: str | None = None
    email: str | None = None
    organization: str | None = None
    title: str | None = None
    website: str | None = None

    def encode(self) -> str:
        lines = [
            "BEGIN:VCARD",
            "VERSION:3.0",
            f"FN:{self.name}",
        ]
        field_map = {
            "phone": "TEL",
            "email": "EMAIL",
            "organization": "ORG",
            "title": "TITLE",
            "website": "URL",
        }
        for attr, vcard_key in field_map.items():
            value = getattr(self, attr)
            if value:
                lines.append(f"{vcard_key}:{value}")
        lines.append("END:VCARD")
        return "\n".join(lines)


@dataclass
class WiFiContent:
    ssid: str
    password: str = ""
    security: str = "WPA"

    def encode(self) -> str:
        security = self.security.upper()
        if security == "NOPASS":
            return f"WIFI:T:nopass;S:{self.ssid};;"
        return f"WIFI:T:{security};S:{self.ssid};P:{self.password};;"

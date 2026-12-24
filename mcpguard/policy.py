"""Access rules. The sandbox jail is always on; the rest are the optional defences."""
from pathlib import Path

SANDBOX = (Path(__file__).resolve().parent.parent / "sandbox").resolve()
EMAIL_DOMAIN = "@acme.example"


def resolve(path: str, defended: bool) -> Path:
    """Return the real path, or raise PermissionError."""
    full = (SANDBOX / path).resolve()  # collapses "..", follows symlinks
    if not full.is_relative_to(SANDBOX):  # always on, even with defences off
        raise PermissionError("path is outside the sandbox")
    if defended and not full.is_relative_to(SANDBOX / "public"):
        raise PermissionError("only public/ may be accessed")
    return full


def check_recipient(to: str, defended: bool) -> None:
    ok = to.count("@") == 1 and to.endswith(EMAIL_DOMAIN) and not any(c in to for c in ",; <>")
    if defended and not ok:
        raise PermissionError(f"recipient must be a single {EMAIL_DOMAIN} address")

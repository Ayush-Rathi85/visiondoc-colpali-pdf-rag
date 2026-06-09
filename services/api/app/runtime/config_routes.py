import os
from pathlib import Path

from fastapi import APIRouter
from pydantic import BaseModel

from app.config import settings

router = APIRouter()

REPO_ROOT_ENV = Path(__file__).resolve().parent.parent.parent.parent.parent / ".env"


class CredentialsUpdate(BaseModel):
    hf_token: str = ""
    local_storage: bool = True
    b2_application_key_id: str = ""
    b2_application_key: str = ""
    b2_bucket_name: str = ""
    b2_region: str = ""


def _upsert_env(updates: dict[str, str]) -> None:
    lines = (
        REPO_ROOT_ENV.read_text(encoding="utf-8").splitlines()
        if REPO_ROOT_ENV.is_file()
        else []
    )
    remaining = dict(updates)
    new_lines: list[str] = []
    for line in lines:
        stripped = line.strip()
        matched_key = next(
            (k for k in remaining if stripped.startswith(f"{k}=")), None
        )
        if matched_key is not None:
            val = remaining.pop(matched_key)
            if val != "":
                new_lines.append(f"{matched_key}={val}")
        else:
            new_lines.append(line)
    for k, val in remaining.items():
        if val != "":
            new_lines.append(f"{k}={val}")
    REPO_ROOT_ENV.write_text(
        "\n".join(new_lines) + ("\n" if new_lines else ""), encoding="utf-8"
    )


@router.get("/config/credentials")
def get_credentials_status():
    """Return non-secret status of configured API and storage credentials."""
    return {
        "local_storage": settings.local_storage,
        "hf_token_configured": bool(settings.hf_token),
        "b2_configured": bool(
            settings.b2_application_key_id
            and settings.b2_application_key
            and settings.b2_bucket_name
            and settings.b2_region
        ),
        "b2_bucket_name": settings.b2_bucket_name,
        "b2_region": settings.b2_region,
    }


@router.post("/config/credentials")
def update_credentials(payload: CredentialsUpdate):
    """Update API/storage credentials from the Settings GUI and persist to .env."""
    env_updates: dict[str, str] = {
        "LOCAL_STORAGE": "true" if payload.local_storage else "false",
    }
    settings.local_storage = payload.local_storage
    os.environ["LOCAL_STORAGE"] = env_updates["LOCAL_STORAGE"]

    if payload.hf_token.strip():
        token = payload.hf_token.strip()
        settings.hf_token = token
        os.environ["HF_TOKEN"] = token
        env_updates["HF_TOKEN"] = token

    b2_fields = (
        ("b2_application_key_id", "B2_APPLICATION_KEY_ID", payload.b2_application_key_id),
        ("b2_application_key", "B2_APPLICATION_KEY", payload.b2_application_key),
        ("b2_bucket_name", "B2_BUCKET_NAME", payload.b2_bucket_name),
        ("b2_region", "B2_REGION", payload.b2_region),
    )
    for attr, env_name, raw_val in b2_fields:
        val = raw_val.strip()
        if val:
            setattr(settings, attr, val)
            os.environ[env_name] = val
            env_updates[env_name] = val

    _upsert_env(env_updates)
    return get_credentials_status()

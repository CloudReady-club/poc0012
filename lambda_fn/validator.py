import json
import importlib.resources as pkg_resources
import jsonschema
from jsonschema import Draft7Validator
from typing import List


class ValidationError(Exception):
    def __init__(self, errors: List[str]):
        self.errors = errors
        super().__init__("; ".join(errors))


# Load schema from package resource
try:
    _schema_text = pkg_resources.read_text("lambda_fn", "schema.json")
    SCHEMA = json.loads(_schema_text)
except Exception:
    # Fallback to empty schema so validator raises clear errors later
    SCHEMA = {}


def validate_config(cfg: dict) -> dict:
    """Validate `cfg` using JSON Schema loaded from `lambda_fn/schema.json`.

    Raises `ValidationError` with a list of messages if invalid.
    Returns `cfg` on success.
    """
    validator = Draft7Validator(SCHEMA)
    errors = []
    for e in sorted(validator.iter_errors(cfg), key=lambda x: (list(x.path), x.schema_path)):
        path = ".".join(str(p) for p in e.path) if e.path else ""
        msg = f"{path}: {e.message}" if path else e.message
        errors.append(msg)

    if errors:
        raise ValidationError(errors)

    return cfg

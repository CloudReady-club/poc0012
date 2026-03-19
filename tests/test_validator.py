import pytest

from lambda_fn.validator import validate_config, ValidationError


def base_valid_config():
    return {
        "bucket_name": "my-bucket",
        "source": {"file_path": "path/to/source/file"},
        "destination": {"file_path": "path/to/destination/file"},
        "tags": [{"key": "k", "new_value": "v"}],
    }


def test_validate_ok():
    cfg = base_valid_config()
    assert validate_config(cfg) == cfg


def test_missing_top_level():
    cfg = {}
    with pytest.raises(ValidationError):
        validate_config(cfg)


def test_tags_empty():
    cfg = base_valid_config()
    cfg["tags"] = []
    with pytest.raises(ValidationError):
        validate_config(cfg)


def test_source_destination_mismatch():
    cfg = base_valid_config()
    cfg["destination"] = {"folder_path": "path/to/folder"}
    with pytest.raises(ValidationError):
        validate_config(cfg)


def test_both_paths_in_source():
    cfg = base_valid_config()
    cfg["source"] = {"file_path": "a", "folder_path": "b"}
    with pytest.raises(ValidationError):
        validate_config(cfg)

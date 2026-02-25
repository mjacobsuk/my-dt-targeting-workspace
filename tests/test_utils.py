"""Tests for the utils module."""

import json
import tempfile
from pathlib import Path

import pytest

from src.utils import flatten_dict, load_json, merge_dicts, save_json


class TestLoadJson:
    """Tests for load_json function."""

    def test_load_json_success(self):
        """Test loading a valid JSON file."""
        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".json", delete=False
        ) as f:
            json.dump({"key": "value"}, f)
            temp_path = f.name

        try:
            result = load_json(temp_path)
            assert result == {"key": "value"}
        finally:
            Path(temp_path).unlink()

    def test_load_json_file_not_found(self):
        """Test loading a non-existent file raises error."""
        with pytest.raises(FileNotFoundError, match="File not found"):
            load_json("/nonexistent/path/file.json")

    def test_load_json_with_path_object(self):
        """Test loading JSON with Path object."""
        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".json", delete=False
        ) as f:
            json.dump({"data": [1, 2, 3]}, f)
            temp_path = Path(f.name)

        try:
            result = load_json(temp_path)
            assert result == {"data": [1, 2, 3]}
        finally:
            temp_path.unlink()


class TestSaveJson:
    """Tests for save_json function."""

    def test_save_json_success(self):
        """Test saving data to JSON file."""
        with tempfile.TemporaryDirectory() as temp_dir:
            file_path = Path(temp_dir) / "output.json"

            save_json({"key": "value"}, file_path)

            assert file_path.exists()
            with file_path.open() as f:
                data = json.load(f)
            assert data == {"key": "value"}

    def test_save_json_creates_directories(self):
        """Test save_json creates parent directories."""
        with tempfile.TemporaryDirectory() as temp_dir:
            file_path = Path(temp_dir) / "nested" / "dir" / "output.json"

            save_json({"nested": True}, file_path)

            assert file_path.exists()

    def test_save_json_custom_indent(self):
        """Test save_json with custom indent."""
        with tempfile.TemporaryDirectory() as temp_dir:
            file_path = Path(temp_dir) / "output.json"

            save_json({"key": "value"}, file_path, indent=4)

            content = file_path.read_text()
            assert "    " in content  # 4-space indent


class TestMergeDicts:
    """Tests for merge_dicts function."""

    def test_merge_simple_dicts(self):
        """Test merging simple dictionaries."""
        base = {"a": 1, "b": 2}
        override = {"b": 3, "c": 4}

        result = merge_dicts(base, override)

        assert result == {"a": 1, "b": 3, "c": 4}

    def test_merge_nested_dicts(self):
        """Test deep merging nested dictionaries."""
        base = {"a": {"x": 1, "y": 2}}
        override = {"a": {"y": 3, "z": 4}}

        result = merge_dicts(base, override)

        assert result == {"a": {"x": 1, "y": 3, "z": 4}}

    def test_merge_does_not_modify_original(self):
        """Test merge doesn't modify original dicts."""
        base = {"a": 1}
        override = {"b": 2}

        merge_dicts(base, override)

        assert base == {"a": 1}
        assert override == {"b": 2}

    def test_merge_override_replaces_non_dict(self):
        """Test override replaces non-dict values."""
        base = {"a": {"nested": True}}
        override = {"a": "replaced"}

        result = merge_dicts(base, override)

        assert result == {"a": "replaced"}

    def test_merge_empty_dicts(self):
        """Test merging with empty dictionaries."""
        assert merge_dicts({}, {"a": 1}) == {"a": 1}
        assert merge_dicts({"a": 1}, {}) == {"a": 1}
        assert merge_dicts({}, {}) == {}


class TestFlattenDict:
    """Tests for flatten_dict function."""

    def test_flatten_simple_nested(self):
        """Test flattening simple nested dict."""
        data = {"a": {"b": 1}}

        result = flatten_dict(data)

        assert result == {"a.b": 1}

    def test_flatten_deeply_nested(self):
        """Test flattening deeply nested dict."""
        data = {"a": {"b": {"c": {"d": 1}}}}

        result = flatten_dict(data)

        assert result == {"a.b.c.d": 1}

    def test_flatten_multiple_keys(self):
        """Test flattening dict with multiple keys."""
        data = {"a": {"x": 1, "y": 2}, "b": {"z": 3}}

        result = flatten_dict(data)

        assert result == {"a.x": 1, "a.y": 2, "b.z": 3}

    def test_flatten_custom_separator(self):
        """Test flattening with custom separator."""
        data = {"a": {"b": 1}}

        result = flatten_dict(data, separator="/")

        assert result == {"a/b": 1}

    def test_flatten_already_flat(self):
        """Test flattening already flat dict."""
        data = {"a": 1, "b": 2}

        result = flatten_dict(data)

        assert result == {"a": 1, "b": 2}

    def test_flatten_empty_dict(self):
        """Test flattening empty dict."""
        result = flatten_dict({})

        assert result == {}

    def test_flatten_with_list_values(self):
        """Test flattening dict with list values."""
        data = {"a": {"b": [1, 2, 3]}}

        result = flatten_dict(data)

        assert result == {"a.b": [1, 2, 3]}

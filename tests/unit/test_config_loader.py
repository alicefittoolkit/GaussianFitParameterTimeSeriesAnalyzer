"""Unit tests for the ConfigLoader module."""

import json
import os
import tempfile
from pathlib import Path

import pytest

from gaussian_fit_parameter_tsa.config_loader import ConfigLoader


class TestConfigLoader:
    """Test cases for ConfigLoader class."""

    def test_init_default_base_dir(self):
        """Test ConfigLoader initialization with default base directory."""
        loader = ConfigLoader()
        assert loader.base_dir == os.getcwd()

    def test_init_custom_base_dir(self):
        """Test ConfigLoader initialization with custom base directory."""
        base_dir = "/custom/path"
        loader = ConfigLoader(base_dir=base_dir)
        assert loader.base_dir == base_dir

    def test_save_config_absolute_paths(self):
        """Test saving configuration with absolute paths."""
        with tempfile.TemporaryDirectory() as temp_dir:
            config_path = os.path.join(temp_dir, "config.json")
            file_paths = [
                os.path.join(temp_dir, "file1.csv"),
                os.path.join(temp_dir, "file2.csv"),
            ]

            loader = ConfigLoader()
            success = loader.save_config(
                config_path, file_paths, use_relative_paths=False
            )

            assert success
            assert os.path.exists(config_path)

            # Verify content
            with open(config_path, "r") as f:
                config = json.load(f)

            assert "files" in config
            assert len(config["files"]) == 2
            # Check that paths are absolute
            assert os.path.isabs(config["files"][0])
            assert os.path.isabs(config["files"][1])

    def test_save_config_relative_paths(self):
        """Test saving configuration with relative paths."""
        with tempfile.TemporaryDirectory() as temp_dir:
            config_path = os.path.join(temp_dir, "config.json")
            file_paths = [
                os.path.join(temp_dir, "file1.csv"),
                os.path.join(temp_dir, "subdir", "file2.csv"),
            ]

            loader = ConfigLoader()
            success = loader.save_config(
                config_path, file_paths, use_relative_paths=True
            )

            assert success

            # Verify content
            with open(config_path, "r") as f:
                config = json.load(f)

            assert "files" in config
            assert len(config["files"]) == 2
            # Relative paths should be shorter or start with ./
            assert not os.path.isabs(config["files"][0]) or config["files"][
                0
            ].startswith(".")

    def test_load_config_absolute_paths(self):
        """Test loading configuration with absolute paths."""
        with tempfile.TemporaryDirectory() as temp_dir:
            # Create test files
            file1 = os.path.join(temp_dir, "test1.csv")
            file2 = os.path.join(temp_dir, "test2.csv")
            Path(file1).touch()
            Path(file2).touch()

            # Create config file
            config_path = os.path.join(temp_dir, "config.json")
            config_data = {"files": [file1, file2]}

            with open(config_path, "w") as f:
                json.dump(config_data, f)

            # Load config
            loader = ConfigLoader()
            loaded_files = loader.load_config(config_path)

            assert loaded_files is not None
            assert len(loaded_files) == 2
            assert file1 in loaded_files
            assert file2 in loaded_files

    def test_load_config_relative_paths(self):
        """Test loading configuration with relative paths."""
        with tempfile.TemporaryDirectory() as temp_dir:
            # Create test files
            file1 = os.path.join(temp_dir, "test1.csv")
            file2 = os.path.join(temp_dir, "subdir", "test2.csv")
            os.makedirs(os.path.dirname(file2), exist_ok=True)
            Path(file1).touch()
            Path(file2).touch()

            # Create config file with relative paths
            config_path = os.path.join(temp_dir, "config.json")
            config_data = {"files": ["test1.csv", "subdir/test2.csv"]}

            with open(config_path, "w") as f:
                json.dump(config_data, f)

            # Load config
            loader = ConfigLoader()
            loaded_files = loader.load_config(config_path)

            assert loaded_files is not None
            assert len(loaded_files) == 2
            # Should resolve to absolute paths
            assert all(os.path.isabs(f) for f in loaded_files)

    def test_load_config_missing_file(self):
        """Test loading configuration with non-existent files."""
        with tempfile.TemporaryDirectory() as temp_dir:
            config_path = os.path.join(temp_dir, "config.json")
            config_data = {
                "files": [
                    os.path.join(temp_dir, "nonexistent1.csv"),
                    os.path.join(temp_dir, "nonexistent2.csv"),
                ]
            }

            with open(config_path, "w") as f:
                json.dump(config_data, f)

            loader = ConfigLoader()
            loaded_files = loader.load_config(config_path)

            # Should return empty list since files don't exist
            assert loaded_files is not None
            assert len(loaded_files) == 0

    def test_load_config_some_files_missing(self):
        """Test loading configuration with some missing files."""
        with tempfile.TemporaryDirectory() as temp_dir:
            # Create only one file
            file1 = os.path.join(temp_dir, "test1.csv")
            Path(file1).touch()

            config_path = os.path.join(temp_dir, "config.json")
            config_data = {"files": [file1, os.path.join(temp_dir, "nonexistent.csv")]}

            with open(config_path, "w") as f:
                json.dump(config_data, f)

            loader = ConfigLoader()
            loaded_files = loader.load_config(config_path)

            # Should return only the existing file
            assert loaded_files is not None
            assert len(loaded_files) == 1
            assert file1 in loaded_files

    def test_load_config_invalid_json(self):
        """Test loading configuration with invalid JSON."""
        with tempfile.TemporaryDirectory() as temp_dir:
            config_path = os.path.join(temp_dir, "config.json")

            with open(config_path, "w") as f:
                f.write("invalid json content {")

            loader = ConfigLoader()
            loaded_files = loader.load_config(config_path)

            assert loaded_files is None

    def test_load_config_missing_files_key(self):
        """Test loading configuration without 'files' key."""
        with tempfile.TemporaryDirectory() as temp_dir:
            config_path = os.path.join(temp_dir, "config.json")
            config_data = {"other_key": ["value1", "value2"]}

            with open(config_path, "w") as f:
                json.dump(config_data, f)

            loader = ConfigLoader()
            loaded_files = loader.load_config(config_path)

            assert loaded_files is None

    def test_load_config_files_not_list(self):
        """Test loading configuration where 'files' is not a list."""
        with tempfile.TemporaryDirectory() as temp_dir:
            config_path = os.path.join(temp_dir, "config.json")
            config_data = {"files": "not_a_list"}

            with open(config_path, "w") as f:
                json.dump(config_data, f)

            loader = ConfigLoader()
            loaded_files = loader.load_config(config_path)

            assert loaded_files is None

    def test_load_config_nonexistent_config_file(self):
        """Test loading a non-existent configuration file."""
        loader = ConfigLoader()
        loaded_files = loader.load_config("/nonexistent/path/config.json")

        assert loaded_files is None

    def test_validate_config_valid(self):
        """Test validating a valid configuration file."""
        with tempfile.TemporaryDirectory() as temp_dir:
            config_path = os.path.join(temp_dir, "config.json")
            config_data = {"files": ["file1.csv", "file2.csv"]}

            with open(config_path, "w") as f:
                json.dump(config_data, f)

            loader = ConfigLoader()
            is_valid = loader.validate_config(config_path)

            assert is_valid

    def test_validate_config_invalid(self):
        """Test validating an invalid configuration file."""
        with tempfile.TemporaryDirectory() as temp_dir:
            config_path = os.path.join(temp_dir, "config.json")
            config_data = {"files": "not_a_list"}  # Invalid: files should be a list

            with open(config_path, "w") as f:
                json.dump(config_data, f)

            loader = ConfigLoader()
            is_valid = loader.validate_config(config_path)

            assert not is_valid

    def test_validate_config_nonexistent(self):
        """Test validating a non-existent configuration file."""
        loader = ConfigLoader()
        is_valid = loader.validate_config("/nonexistent/config.json")

        assert not is_valid

    def test_save_and_load_roundtrip(self):
        """Test saving and loading configuration in a roundtrip."""
        with tempfile.TemporaryDirectory() as temp_dir:
            # Create test files
            file1 = os.path.join(temp_dir, "test1.csv")
            file2 = os.path.join(temp_dir, "test2.csv")
            Path(file1).touch()
            Path(file2).touch()

            file_paths = [file1, file2]
            config_path = os.path.join(temp_dir, "config.json")

            # Save config
            loader = ConfigLoader()
            save_success = loader.save_config(
                config_path, file_paths, use_relative_paths=False
            )
            assert save_success

            # Load config
            loaded_files = loader.load_config(config_path)
            assert loaded_files is not None
            assert len(loaded_files) == 2

            # Paths should match (both absolute)
            assert set(loaded_files) == set(file_paths)

    def test_load_config_with_non_string_paths(self):
        """Test loading configuration with non-string file paths."""
        with tempfile.TemporaryDirectory() as temp_dir:
            config_path = os.path.join(temp_dir, "config.json")
            config_data = {"files": [123, "valid_path.csv", None]}  # Mixed types

            with open(config_path, "w") as f:
                json.dump(config_data, f)

            loader = ConfigLoader()
            loaded_files = loader.load_config(config_path)

            # Should skip non-string entries and return empty list
            # (since valid_path.csv doesn't exist)
            assert loaded_files is not None
            assert len(loaded_files) == 0

    def test_save_config_creates_directory(self):
        """Test that save_config creates necessary directories."""
        with tempfile.TemporaryDirectory() as temp_dir:
            # Config in a non-existent subdirectory
            config_path = os.path.join(temp_dir, "configs", "subdir", "config.json")
            file_paths = [os.path.join(temp_dir, "test.csv")]

            loader = ConfigLoader()
            success = loader.save_config(
                config_path, file_paths, use_relative_paths=False
            )

            assert success
            assert os.path.exists(config_path)
            assert os.path.exists(os.path.dirname(config_path))

    def test_empty_file_list(self):
        """Test saving and loading an empty file list."""
        with tempfile.TemporaryDirectory() as temp_dir:
            config_path = os.path.join(temp_dir, "config.json")
            file_paths = []

            loader = ConfigLoader()
            success = loader.save_config(
                config_path, file_paths, use_relative_paths=False
            )

            assert success

            # Load it back
            loaded_files = loader.load_config(config_path)
            assert loaded_files is not None
            assert len(loaded_files) == 0

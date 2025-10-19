"""Configuration loader module for managing JSON-based file configurations."""

import json
import os
from typing import Dict, List, Optional


class ConfigLoader:
    """Service for loading and saving JSON configuration files."""

    def __init__(self, base_dir: Optional[str] = None) -> None:
        """Initialize the configuration loader.

        Args:
            base_dir: Base directory for resolving relative paths.
                     If None, uses current working directory.
        """
        self.base_dir = base_dir or os.getcwd()

    def load_config(self, config_path: str) -> Optional[List[str]]:
        """Load file paths from a JSON configuration file.

        Args:
            config_path: Path to the JSON configuration file

        Returns:
            List of absolute file paths or None if loading failed
        """
        try:
            with open(config_path, "r") as f:
                config_data = json.load(f)

            # Validate configuration structure
            if not isinstance(config_data, dict):
                print(f"Error: Configuration file must contain a JSON object")
                return None

            if "files" not in config_data:
                print(f"Error: Configuration file must contain a 'files' key")
                return None

            files = config_data.get("files", [])

            if not isinstance(files, list):
                print(f"Error: 'files' must be a list")
                return None

            # Resolve paths (convert relative to absolute)
            resolved_paths = []
            config_dir = os.path.dirname(os.path.abspath(config_path))

            for file_path in files:
                if not isinstance(file_path, str):
                    print(f"Warning: Skipping non-string file path: {file_path}")
                    continue

                # Check if path is absolute
                if os.path.isabs(file_path):
                    resolved_path = file_path
                else:
                    # Resolve relative path relative to config file directory
                    resolved_path = os.path.abspath(os.path.join(config_dir, file_path))

                # Check if file exists
                if os.path.exists(resolved_path):
                    resolved_paths.append(resolved_path)
                else:
                    print(f"Warning: File not found: {resolved_path}")

            return resolved_paths

        except json.JSONDecodeError as e:
            print(f"Error parsing JSON configuration: {e}")
            return None
        except FileNotFoundError:
            print(f"Error: Configuration file not found: {config_path}")
            return None
        except Exception as e:
            print(f"Error loading configuration: {e}")
            return None

    def save_config(
        self, config_path: str, file_paths: List[str], use_relative_paths: bool = False
    ) -> bool:
        """Save file paths to a JSON configuration file.

        Args:
            config_path: Path where to save the JSON configuration file
            file_paths: List of file paths to save
            use_relative_paths: If True, save paths relative to config file location.
                              If False, save as absolute paths.

        Returns:
            True if saved successfully, False otherwise
        """
        try:
            config_dir = os.path.dirname(os.path.abspath(config_path))

            # Prepare paths for saving
            paths_to_save = []
            for file_path in file_paths:
                if use_relative_paths:
                    # Convert to relative path (relative to config file directory)
                    try:
                        rel_path = os.path.relpath(file_path, config_dir)
                        paths_to_save.append(rel_path)
                    except ValueError:
                        # On Windows, relpath fails if paths are on different drives
                        # Fall back to absolute path
                        paths_to_save.append(os.path.abspath(file_path))
                else:
                    # Use absolute path
                    paths_to_save.append(os.path.abspath(file_path))

            # Create configuration structure
            config_data = {"files": paths_to_save}

            # Ensure directory exists
            os.makedirs(config_dir, exist_ok=True)

            # Write to file
            with open(config_path, "w") as f:
                json.dump(config_data, f, indent=2)

            return True

        except Exception as e:
            print(f"Error saving configuration: {e}")
            return False

    def validate_config(self, config_path: str) -> bool:
        """Validate a configuration file without loading it.

        Args:
            config_path: Path to the JSON configuration file

        Returns:
            True if configuration is valid, False otherwise
        """
        try:
            with open(config_path, "r") as f:
                config_data = json.load(f)

            # Check structure
            if not isinstance(config_data, dict):
                return False

            if "files" not in config_data:
                return False

            files = config_data.get("files", [])
            if not isinstance(files, list):
                return False

            # Check that all items are strings
            for file_path in files:
                if not isinstance(file_path, str):
                    return False

            return True

        except Exception:
            return False

"""Tests for the main module."""

from gaussian_fit_parameter_tsa.main import main


def test_main_function_exists() -> None:
    """Test that the main function exists and is callable."""
    assert callable(main)

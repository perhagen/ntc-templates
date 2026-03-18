# Coding Conventions

**Analysis Date:** 2026-03-17

## Naming Patterns

**Files:**
- Snake_case for all Python module files: `parse.py`, `cli.py`, `tasks.py`
- Test files use `test_` prefix: `test_tasks.py`, `test_capture_group.py`
- All files should use lowercase with underscores separating words

**Functions:**
- Snake_case for all function names: `parse_output()`, `_get_template_dir()`, `strtobool()`, `ensure_space_after_octothorpe()`
- Private functions use single leading underscore: `_get_template_dir()`, `_clitable_to_dict()`
- Test functions always prefixed with `test_`: `test_strtobool()`, `test_uppercase_capture_group()`

**Variables:**
- Snake_case for local and global variables: `cli_table`, `structured_data`, `template_dir`, `parsed_file`
- Constants in UPPERCASE with underscores: `OPTION_KEYWORDS`, `RE_CAPGRP`, `OS_CHOICES`, `YAML_OBJECT`, `FILE_PATH`
- Configuration variables in UPPERCASE: `PYPROJECT_CONFIG`, `TOOL_CONFIG`, `PYTHON_VER`, `IMAGE_NAME`, `IMAGE_VER`, `INVOKE_LOCAL`

**Types:**
- Exception classes use PascalCase and inherit from `Exception`: `ParsingException`
- Private helper functions use leading underscore convention: `_get_template_dir()`, `_clitable_to_dict()`

## Code Style

**Formatting:**
- Black with line-length of 120 characters (`pyproject.toml`: `line-length = 120`)
- Target Python 3.10: `target-version = ['py310']`
- Auto-formatted on save; conflicts resolved in favor of Black

**Linting:**
- Flake8 for style checking
- Pylint for code quality with project-specific configuration
- Line length enforced by Black, not by flake8 (E501 ignored)
- Line break style W503 ignored (Black disagrees with this rule)

**Code Quality Standards:**
- Pylint ignores: `line-too-long`, `redefined-outer-name`
- Pylint TODO/FIXME/XXX comments allowed (not flagged as failures)
- Private methods and test functions don't require docstrings: `no-docstring-rgx = "^(_|test_|Meta$)"`
- Bandit security scanning enabled but excludes tests and venv: `.bandit.yml` excludes `./tests/` and `./.venv/`

## Import Organization

**Order:**
1. Standard library imports (os, sys, glob, etc.)
2. Third-party imports (textfsm, click, invoke, yaml, pytest, ruamel.yaml)
3. Local/package imports (from ntc_templates, from tests)

**Example from `tests/test_structured_data_against_parsed_reference_files.py`:**
```python
import glob
import os

import pytest
import yaml

from ntc_templates.parse import parse_output
```

**Path Aliases:**
- No path aliases configured
- Imports use direct module paths: `from ntc_templates.parse import parse_output`
- Relative imports used within test package: `from tests import load_index_data`

## Error Handling

**Patterns:**
- Use try/except blocks for anticipated failures (e.g., ImportError for Windows compatibility)
- Raise custom exceptions for business logic failures
- Include context from original exception using `from err` when re-raising: `raise ParsingException(...) from err`
- Provide informative error messages with details: `f'Unable to parse command "{command}" on platform {platform} - {str(err)}'`

**Example from `ntc_templates/parse.py`:**
```python
try:
    from textfsm import clitable
    HAS_CLITABLE = True
except ImportError:
    HAS_CLITABLE = False

# At runtime, raise with context:
try:
    cli_table.ParseCmd(data, attrs)
    structured_data = _clitable_to_dict(cli_table)
except clitable.CliTableError as err:
    if try_fallback and template_dir != _get_template_dir():
        return parse_output(platform, command, data)
    raise ParsingException(f'Unable to parse command "{command}" on platform {platform} - {str(err)}') from err
```

## Logging

**Framework:** `print()` for console output; no structured logging framework configured

**Patterns:**
- Use `print()` for diagnostic output in development scripts: `print(f"Error on line: {row}")`
- No logging module imports in current codebase
- YAML transformation script provides verbose file output: `print(file)` when processing

## Comments

**When to Comment:**
- Inline comments explain non-obvious logic and regex patterns
- Comments clarify workarounds for known issues (e.g., Windows compatibility)
- Comments explain complex regex patterns: `# https://github.com/google/textfsm/wiki/TextFSM#value-definitions`

**Example patterns:**
```python
# Due to TextFSM library issues on Windows, it is better to not fail on import
# Instead fail at runtime (i.e. if method is actually used).

# The bogus file intentionally has lowercase/titlecase capture groups
#   (for that file it should always evaluate to false)
```

**Docstrings:** Google-style docstrings required (configured in `pydocstyle`)
- Convention: `google`
- Match pattern excludes `__init__` files: `match = "(?!__init__).*\\.py"`
- Match directories exclude tests: `match-dir = "(?!tests|migrations|development)[^\\.].*"`
- D212 ignored: docstring can start on line after opening quotes

## Docstring Format

**Standard structure for functions with Google-style:**
```python
def parse_output(
    platform=None,
    command=None,
    data=None,
    template_dir=None,
    try_fallback=False,
):
    """Return the structured data based on the output from a network device.

    Args:
        platform: The platform the command was run on (e.g., `cisco_ios`).
        command: The command run on the platform (e.g., `show int status`).
        data: The output from running the command.
        template_dir: The directory to look for TextFSM templates.
            Defaults to setting of environment variable or default ntc-templates dir.
        try_fallback: Whether to fallback to using the default template directory upon failure.

    Returns:
        list: The TextFSM table entries as dictionaries.
    """
```

## Function Design

**Size:** Functions should be concise and focused on a single responsibility
- `_get_template_dir()`: 9 lines - handles template directory resolution
- `_clitable_to_dict()`: 8 lines - converts TextFSM table to dictionaries
- `parse_output()`: 22 lines - main parsing orchestration

**Parameters:**
- Use keyword arguments for optional parameters
- Provide sensible defaults: `template_dir=None`, `try_fallback=False`
- Document parameter types and expected values in docstrings

**Return Values:**
- Functions return appropriate types (lists, booleans, strings, None)
- Implicit None return acceptable for void functions: `update_yaml_comments()`
- Exception-based error signaling instead of returning error codes

## Module Design

**Exports:**
- Main public API in `ntc_templates/parse.py`: `ParsingException`, `parse_output()`
- Version exported from `ntc_templates/__init__.py` using importlib.metadata
- Private utilities prefixed with underscore: not exposed in public API

**Barrel Files:**
- `ntc_templates/__init__.py` imports version metadata only
- No barrel exports of multiple functions
- Each module handles its own responsibility

---

*Convention analysis: 2026-03-17*

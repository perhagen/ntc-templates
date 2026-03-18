# Codebase Structure

**Analysis Date:** 2026-03-17

## Directory Layout

```
casablanca/
├── ntc_templates/              # Main package directory
│   ├── __init__.py             # Package metadata (version)
│   ├── parse.py                # Core parsing API (parse_output function)
│   └── templates/              # TextFSM template files and index
│       ├── index               # CSV index mapping platform/command to templates
│       ├── *.textfsm           # 900+ TextFSM template files (flat structure)
│       └── (no subdirectories) # All templates in single directory
├── tests/                      # Test suite and reference data
│   ├── __init__.py             # Test utilities (load_index_data)
│   ├── test_*.py               # Test modules (7 files)
│   ├── mocks/                  # Mock data for test fixtures
│   └── {platform}/             # Test data organized by platform (141 directories)
│       └── {command}/          # Test data organized by command
│           ├── *.raw           # Raw CLI output samples
│           └── *.yml           # Expected parsed YAML output
├── cli.py                      # Click CLI for development utilities
├── tasks.py                    # Invoke task definitions
├── pyproject.toml              # Poetry configuration
├── poetry.lock                 # Locked dependency versions
├── docs/                       # Documentation source (Sphinx/MkDocs)
├── .github/                    # GitHub Actions workflows
├── Dockerfile                  # Container image definition
├── .flake8                     # Flake8 linting config
├── .bandit.yml                 # Bandit security scanning config
├── .pydocstyle.ini             # Docstring convention config
├── .yamllint.yml               # YAML linting config
└── mkdocs.yml                  # MkDocs documentation config
```

## Directory Purposes

**ntc_templates/:**
- Purpose: Main Python package containing parsing API and templates
- Contains: Package code, templates, index
- Key files: `parse.py`, `__init__.py`

**ntc_templates/templates/:**
- Purpose: Storage for all TextFSM template files and index
- Contains: 900+ `.textfsm` files, single `index` CSV file
- Note: Flat structure - no subdirectories despite 65+ platform types
- Key files: `index`, all `*.textfsm` files

**tests/:**
- Purpose: Test suite and test data
- Contains: Test modules, reference YAML data, mocks
- Structure: Platform-based organization mirrors device types in index

**tests/{platform}/{command}/:**
- Purpose: Test data for specific platform-command combination
- Contains: `.raw` files (sample CLI output), `.yml` files (expected structured data)
- Example: `tests/cisco_ios/show_version/cisco_ios_show_version.raw` and `.yml`

**tests/mocks/:**
- Purpose: Test fixtures and mock data for test infrastructure tests
- Contains: YAML comment examples, expected output samples
- Used by: Tests for YAML transformation and formatting utilities

**docs/:**
- Purpose: Documentation source files
- Contains: Sphinx/MkDocs configuration, markdown guides, API documentation
- Builds to: External docs hosted on readthedocs.io

**.github/:**
- Purpose: GitHub Actions CI/CD pipeline definitions
- Contains: Workflow YAML files for testing, linting, releases

## Key File Locations

**Entry Points:**
- `ntc_templates/parse.py`: Main parsing API - `parse_output()` function
- `cli.py`: CLI entry point for development utilities
- `tasks.py`: Invoke task definitions for build/test/docs

**Configuration:**
- `pyproject.toml`: Project metadata, dependencies, tool config (Black, Pylint, pytest, etc.)
- `poetry.lock`: Locked dependency versions
- `.flake8`: Flake8 linting rules
- `.pydocstyle.ini`: Google-style docstring convention
- `.yamllint.yml`: YAML formatting standards
- `.bandit.yml`: Security scanning rules
- `mkdocs.yml`: Documentation build config

**Core Logic:**
- `ntc_templates/parse.py`: Parse API, TextFSM integration, error handling
- `ntc_templates/templates/index`: Platform/command to template mapping
- `ntc_templates/templates/*.textfsm`: 900+ TextFSM template definitions

**Testing:**
- `tests/test_development_scripts.py`: YAML utilities tests, test data generation
- `tests/test_capture_group.py`: TextFSM capture group validation
- `tests/test_structured_data_against_parsed_reference_files.py`: Output validation
- `tests/test_testcases_exists.py`: Ensures test coverage for all templates
- `tests/test_index_order.py`: Validates index ordering rules
- `tests/test_tasks.py`: Invoke task tests

## Naming Conventions

**Files:**
- Template files: `{platform}_{command_with_underscores}.textfsm` (e.g., `cisco_ios_show_version.textfsm`)
- Test raw files: `{platform}_{command_with_underscores}.raw` (e.g., `cisco_ios_show_version.raw`)
- Test YAML files: `{platform}_{command_with_underscores}.yml` (optional variants: `.raw1.raw2`, etc.)
- Python modules: `parse.py`, `test_*.py`, `cli.py`, `tasks.py`
- CLI commands: snake_case with hyphens in command names (e.g., `clean-yaml-file`)

**Directories:**
- Platform directories: lowercase with underscores (e.g., `cisco_ios`, `arista_eos`)
- Command directories: lowercase with underscores (e.g., `show_version`, `show_ip_bgp_neighbors`)

**Functions:**
- Public API: `parse_output()` (primary entry point)
- Internal utilities: `_get_template_dir()`, `_clitable_to_dict()`, `_teardown_*` (test fixtures)
- YAML utilities: `transform_file()`, `ensure_yaml_standards()`, `update_yaml_comments()`

**Variables:**
- Constants: `UPPERCASE_WITH_UNDERSCORES` (e.g., `PYPROJECT_CONFIG`, `IMAGE_VER`)
- Parameters: lowercase with underscores (e.g., `platform`, `command`, `template_dir`)
- Capture groups in templates: `UPPERCASE_WITH_UNDERSCORES` (enforced by test `test_uppercase_capture_group`)

## Where to Add New Code

**New Template:**
1. Create `ntc_templates/templates/{platform}_{command}.textfsm` with TextFSM pattern syntax
2. Add entry to `ntc_templates/templates/index` following ordering rules (platform alphabetical, then command length, then alphabetical)
3. Create test directory: `tests/{platform}/{command}/`
4. Add sample output: `tests/{platform}/{command}/{platform}_{command}.raw`
5. Generate expected output: `python cli.py gen-yaml-file -f tests/{platform}/{command}/{platform}_{command}.raw`
6. Verify YAML formatting: `python cli.py clean-yaml-file -f tests/{platform}/{command}/{platform}_{command}.yml`

**New Test Data:**
1. Create `.raw` file in `tests/{platform}/{command}/` with sample CLI output
2. Run: `python cli.py gen-yaml-file -f path/to/file.raw` to generate `.yml` reference file
3. Run: `python cli.py clean-yaml-file -f path/to/file.yml` to normalize formatting
4. Run: `pytest tests/` to validate

**Parsing Utilities:**
- New parsing-related utilities: Add to `ntc_templates/parse.py`
- New YAML transformation: Add to `tests/test_development_scripts.py` and wire through `cli.py`

**CLI Commands:**
- New development tools: Add Click command to `cli.py`, optional task in `tasks.py`
- Wire through `cli.py` main group with `base.add_command()`

## Special Directories

**ntc_templates/templates/:**
- Purpose: Template storage
- Generated: No - manually created and maintained
- Committed: Yes - all `.textfsm` files and `index` committed to git

**tests/{platform}/{command}/:**
- Purpose: Test reference data
- Generated: Partially - `.yml` files generated via CLI from `.raw` files
- Committed: Yes - both `.raw` and `.yml` committed to git

**tests/mocks/:**
- Purpose: Fixtures for test infrastructure
- Generated: No
- Committed: Yes

**.github/:**
- Purpose: CI/CD workflows
- Generated: No
- Committed: Yes

**build/, dist/, *.egg-info/:**
- Purpose: Build artifacts
- Generated: Yes - created by Poetry/setuptools
- Committed: No - in `.gitignore`

**docs/_build/:**
- Purpose: Generated documentation
- Generated: Yes
- Committed: No

**.venv/, venv/:**
- Purpose: Virtual environment
- Generated: Yes
- Committed: No - in `.gitignore`

---

*Structure analysis: 2026-03-17*

# Technology Stack

**Analysis Date:** 2026-03-17

## Languages

**Primary:**
- Python 3.10+ - Main language for the package and utilities

**Secondary:**
- YAML - Configuration files (mkdocs, CI/CD, linting rules)
- TextFSM - Template language for network device output parsing (provided by Google's textfsm library)

## Runtime

**Environment:**
- Python 3.10, 3.11, 3.12, 3.13, 3.14 (all supported for production usage)
- Docker container support with Alpine-based Python slim images
- Linux/Ubuntu 22.04 for CI/CD environment

**Package Manager:**
- Poetry 1.8.2+ - Manages all Python dependencies
- Lockfile: `poetry.lock` - Present and committed

## Frameworks

**Core:**
- TextFSM >= 1.1.0 - Primary dependency for parsing network CLI output into structured data
  - Core module: `textfsm.clitable` for CLI table parsing
  - Used by: `ntc_templates/parse.py`

**Development/Testing:**
- pytest - Test framework and test runner
  - Config: `pyproject.toml` - test section
  - Version: Latest in dev dependencies (via poetry.lock)
  - Added options: `-vv --doctest-modules`

**Code Quality & Linting:**
- black - Code formatter
  - Config: `pyproject.toml` [tool.black]
  - Line length: 120
  - Target Python: 3.10+
  - Runs in CI: Yes

- flake8 - Linting and style checking
  - Config: `.flake8` file
  - Runs in CI: Yes

- pylint - Advanced static analysis
  - Config: `pyproject.toml` [tool.pylint.*]
  - Rules: Customized to ignore line-too-long (enforced by black) and redefined-outer-name
  - Runs in CI: Yes

- pydocstyle - Docstring format validation
  - Config: `.pydocstyle.ini`
  - Convention: Google-style docstrings (D212 disabled)
  - Runs in CI: Yes

- bandit - Security vulnerability scanner
  - Config: `.bandit.yml`
  - Runs in CI: Yes

**YAML Linting:**
- yamllint - YAML format validation
  - Config: `.yamllint.yml`
  - Runs in CI: Yes

**Documentation:**
- mkdocs - Static documentation site generator
  - Config: `mkdocs.yml`
  - Theme: Material for MkDocs
  - Extensions:
    - admonition, toc, attr_list, md_in_html
    - pymdownx.highlight, pymdownx.inlinehilite, pymdownx.snippets, pymdownx.superfences
    - mkdocstrings (python handler)
    - mkdocs-version-annotations
  - Deployed to: Read the Docs
  - Build on RTD using docs/requirements.txt

- Sphinx RTD Theme - Alternative theme option in poetry.lock

**Build & Task Automation:**
- Invoke - Task automation framework
  - Config: `tasks.py` - Contains all invoke task definitions
  - Used for: building Docker, running tests, linting, docs, utilities
  - Local or Docker execution mode

- Docker - Container orchestration
  - Base image: `python:${PYTHON_VER}-slim` from Docker Hub
  - Used in: CI/CD pipeline and local development
  - Builds with poetry (no virtualenvs in container)

## Key Dependencies

**Critical:**
- textfsm >= 1.1.0 - The core library for parsing network device CLI output
  - Imported conditionally in `ntc_templates/parse.py` with HAS_CLITABLE flag
  - Note: Requires patch on Windows (PR #82 referenced in code)

**Development/Test:**
- pytest - Test execution and fixtures
- black >= latest - Code formatting
- flake8 >= latest - Linting
- pylint >= latest - Advanced analysis
- pydocstyle >= latest - Docstring validation
- bandit >= latest - Security analysis
- yamllint >= latest - YAML validation
- invoke >= latest - Task automation
- coverage >= latest - Test coverage reporting

**Documentation:**
- mkdocs >= latest
- mkdocs-material >= latest
- mkdocstrings >= latest with Python handler
- mkdocs-python-classy >= latest
- mkdocs-version-annotations >= latest
- griffe >= 1.1.1, < 2.0 - API documentation extraction
- sphinx-rtd-theme >= latest

**Build/Metadata:**
- importlib-metadata (for Python < 3.8 compatibility)
- toml >= latest (for parsing pyproject.toml)
- ruamel.yaml >= latest (for YAML processing utilities)
- pyyaml >= latest (YAML serialization)

## Configuration

**Environment:**
- Template directory location: Configurable via `NTC_TEMPLATES_DIR` environment variable
  - Default: `ntc_templates/templates/` within installed package
  - Fallback: Project root `templates/` directory
  - Used by: `ntc_templates/parse.py:_get_template_dir()`

**Build:**
- `Dockerfile` - Docker build configuration
  - ARG: `PYTHON_VER` - Python version to use (default 3.12)
  - Installs: git, curl, libxml2, libmariadb3, openssl, build-essential, pkg-config
  - Installs Poetry and runs poetry install

- `pyproject.toml` - Poetry configuration
  - Package name: `ntc_templates`
  - Version: 9.0.0
  - License: Apache-2.0
  - Includes: LICENSE, README.md, templates/*.textfsm, templates/index

- `tasks.py` - Invoke task definitions
  - Environment variables:
    - PYTHON_VER - Python version for Docker build
    - IMAGE_NAME - Docker image name
    - IMAGE_VER - Docker image version tag
    - INVOKE_LOCAL - Execute locally vs in Docker

## Testing Configuration

**Test Discovery:**
- `pyproject.toml` [tool.pytest.ini_options]
- Test path: `tests/` directory
- Options: `-vv --doctest-modules`

**Test Files:**
- `tests/test_capture_group.py` - Template capture group validation
- `tests/test_development_scripts.py` - Development utilities
- `tests/test_index_order.py` - Template index ordering
- `tests/test_structured_data_against_parsed_reference_files.py` - Output validation
- `tests/test_tasks.py` - Task automation validation
- `tests/test_testcases_exists.py` - Template test case existence

## Platform Requirements

**Development:**
- Python 3.10 or higher
- Docker (for containerized development)
- Poetry package manager
- Make/Invoke (for task automation)

**Production:**
- Python 3.10, 3.11, 3.12, 3.13, or 3.14
- TextFSM library (installed via pip/poetry)
- Template files included with package or accessible via `NTC_TEMPLATES_DIR`
- Note: TextFSM has known issues on Windows (workaround available)

**CI/CD:**
- Ubuntu 22.04 (GitHub Actions runner)
- Docker for building and testing
- GitHub Actions (free tier)
- PyPI for package publishing
- Read the Docs for documentation hosting

---

*Stack analysis: 2026-03-17*

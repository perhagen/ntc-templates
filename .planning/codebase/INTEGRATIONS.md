# External Integrations

**Analysis Date:** 2026-03-17

## APIs & External Services

**None identified:** This package does not integrate with external APIs or third-party services.

The codebase is designed as a standalone library that parses network device CLI output locally. There are no HTTP client libraries, API SDKs, or service integrations in the dependencies.

## Data Storage

**Databases:**
- None - The library does not use databases
- All operations are in-memory parsing of provided CLI output
- No persistent data storage required

**File Storage:**
- Local filesystem only
  - Template files: Included with package in `ntc_templates/templates/` directory
  - Template index: `ntc_templates/templates/index` file
  - Configurable via `NTC_TEMPLATES_DIR` environment variable in `ntc_templates/parse.py:_get_template_dir()`
  - Test data files: `tests/` directory contains YAML reference files and raw CLI output samples

**Caching:**
- None - No caching layer is implemented
- All parsing is stateless and immediate

## Authentication & Identity

**Auth Provider:**
- None - This library does not require or implement authentication
- No user management, tokens, or identity services
- Designed for local/offline use or integration into systems that handle their own auth

## Monitoring & Observability

**Error Tracking:**
- None - No external error tracking service integrated

**Logs:**
- Console output via Python's standard logging or print statements
- No structured logging framework detected
- Error messages returned via exceptions:
  - `ParsingException` defined in `ntc_templates/parse.py` - Raised when TextFSM encounters parsing errors

**Application Health:**
- No health checks or monitoring endpoints
- Library-only design (no server/service endpoints)

## CI/CD & Deployment

**Hosting:**
- PyPI - Python Package Index (public package repository)
- Read the Docs - Documentation hosting
- GitHub - Source code repository

**CI Pipeline:**
- GitHub Actions (`.github/workflows/ci.yml`)
  - Runs on: Ubuntu 22.04
  - Triggers: Push to master, pull requests, tags matching `v*`
  - Jobs:
    - black - Code formatting check
    - bandit - Security analysis
    - pydocstyle - Docstring validation
    - flake8 - Linting
    - yamllint - YAML validation
    - build - Docker image build (Python 3.12)
    - pylint - Advanced static analysis (runs in Docker)
    - pytest - Test suite (Python 3.10, 3.11, 3.12, 3.13, 3.14 matrix)
    - publish_gh - Publish release artifacts to GitHub Releases (on version tags)
    - publish_pypi - Publish package to PyPI (on version tags)

**Secrets Used:**
- `NTC_GITHUB_TOKEN` - GitHub token for uploading release artifacts
- `PYPI_API_TOKEN` - PyPI token for publishing package

**Build Artifacts:**
- Docker images built and cached using GitHub Actions cache
- Python wheel and sdist created via Poetry for PyPI distribution

## Documentation Deployment

**Platform:**
- Read the Docs (RTD)
  - Config: `.readthedocs.yml`
  - Build OS: Ubuntu 22.04
  - Python: 3.10
  - Build system: mkdocs
  - Requirements: `docs/requirements.txt`
  - Site URL: https://ntc-templates.readthedocs.io/en/latest/

**Documentation Content:**
- Built from `mkdocs.yml` configuration
- Source: `docs/` directory (Markdown files)
- Theme: Material for MkDocs
- Published to: GitHub Pages via RTD

## Environment Configuration

**Required environment variables:**
- `NTC_TEMPLATES_DIR` - Optional path to custom template directory
  - Used by: `ntc_templates/parse.py:_get_template_dir()`
  - Default: Built-in `ntc_templates/templates/` directory
  - Optional: Falls back to project root `templates/` if not found

**CI-specific environment variables:**
- `PYTHON_VER` - Python version for Docker builds
- `IMAGE_NAME` - Docker image name
- `IMAGE_VER` - Docker image version tag
- `INVOKE_LOCAL` - Toggle between local and Docker execution (set to "True" in CI)

**Secrets location:**
- GitHub Secrets (configured in GitHub repository settings)
  - `NTC_GITHUB_TOKEN` - For GitHub releases
  - `PYPI_API_TOKEN` - For PyPI publishing

## Webhooks & Callbacks

**Incoming:**
- None identified - This is a library, not a service

**Outgoing:**
- None - No outgoing webhooks

## Third-Party Service Dependencies Summary

| Service | Purpose | Critical | Notes |
|---------|---------|----------|-------|
| PyPI | Package distribution | Yes | Required for public availability |
| GitHub | Source repository & CI | Yes | Required for development workflow |
| Read the Docs | Documentation hosting | No | Documentation hosting, can self-host |
| Docker Hub | Base images | Yes | `python:${PYTHON_VER}-slim` images |
| GitHub Actions | CI/CD automation | Yes | Runs tests and builds |

## Integration Points for Users

Users of this library integrate it into their applications via:
1. Direct import: `from ntc_templates import parse_output`
2. Function signature: `parse_output(platform=None, command=None, data=None, template_dir=None, try_fallback=False)`
3. Returns: List of dictionaries with parsed structured data
4. Exceptions: `ParsingException` on failure

Example:
```python
from ntc_templates import parse_output

result = parse_output(
    platform="cisco_ios",
    command="show int status",
    data=raw_cli_output
)
```

---

*Integration audit: 2026-03-17*

# Testing Patterns

**Analysis Date:** 2026-03-17

## Test Framework

**Runner:**
- pytest (version specified in `pyproject.toml`)
- Config: `pyproject.toml` under `[tool.pytest.ini_options]`
- Test paths: `["tests"]`
- Options: `-vv --doctest-modules` (verbose output, include doctest doctests)

**Assertion Library:**
- Built-in `assert` statements (Python standard)
- pytest assertions with optional message strings

**Run Commands:**
```bash
pytest                    # Run all tests with -vv --doctest-modules
pytest tests/             # Run specific test directory
pytest -xvs              # Stop on first failure, verbose, no capture
pytest --doctest-modules # Include doctests in modules
```

## Test File Organization

**Location:**
- Co-located in `tests/` directory at project root
- Mirror structure: template files in `ntc_templates/templates/`, tests in `tests/`
- Directory structure for test data: `tests/{platform}/{command}/`

**Naming:**
- Test files use `test_` prefix: `test_tasks.py`, `test_capture_group.py`, `test_structured_data_against_parsed_reference_files.py`
- Raw data files use `.raw` extension: `cisco_ios_show_version.raw`
- Parsed reference files use `.yml` extension: `cisco_ios_show_version.yml`

**Structure:**
```
tests/
├── __init__.py                              # Shared utilities (load_index_data)
├── test_development_scripts.py              # YAML transformation, parsing tests
├── test_capture_group.py                    # Template validation tests
├── test_structured_data_against_parsed_reference_files.py  # Parsing accuracy tests
├── test_tasks.py                            # CLI task tests
├── test_testcases_exists.py                 # Coverage verification
├── test_index_order.py                      # Index file ordering validation
├── {platform}/
│   ├── {command}/
│   │   ├── {template_name}.raw              # Raw device output
│   │   └── {template_name}.yml              # Expected parsed output
```

## Test Structure

**Suite Organization - Parametrized Tests:**
Test data is provided dynamically through pytest fixtures and parametrization:

```python
def return_test_files():
    """Return a list of all the *.raw files to run tests against."""
    platform_dirs = glob.glob("tests/*")
    platforms = (glob.glob(f"{platform}/*") for platform in platform_dirs)
    template_dirs = (item for sublist in platforms for item in sublist)
    test_commands = (glob.glob(f"{template_dir}/*.raw") for template_dir in template_dirs)
    return (item for sublist in test_commands for item in sublist)

@pytest.fixture(scope="function", params=return_test_files())
def load_template_test(request):
    """Return each *.raw file to run tests on."""
    return request.param

def test_raw_data_against_mock(load_template_test):
    processed, reference = raw_template_test(load_template_test)
    correct_number_of_entries_test(processed, reference)
    all_entries_have_the_same_keys_test(processed, reference)
    correct_data_in_entries_test(processed, reference)
```

**Parametrized Direct Decorators:**
```python
@pytest.mark.parametrize(
    "test_case, expected",
    [
        ("y", True),
        ("yes", True),
        ("true", True),
        ("1", True),
        ("n", False),
        ("no", False),
        ("false", False),
        ("0", False),
    ],
)
def test_strtobool(test_case, expected):
    """Test strtobool function."""
    assert strtobool(test_case) == expected
```

**Patterns:**

1. **Fixture Scope Management:**
   - `scope="function"`: Default scope, run per test function
   - `scope="module"`: Run once per test module for setup/teardown
   - Example: `@pytest.fixture(scope="module")` for expensive setup

2. **Setup/Teardown:**
   - Fixtures provide setup via return value
   - Teardown via `yield` or fixture cleanup logic
   - Example in `test_development_scripts.py`:
   ```python
   @pytest.fixture
   def teardown_delete_file(monkeypatch):
       """Delete generated files after test."""
       monkeypatch.setattr(os.path, "isfile", lambda x: True)
       yield
       # Cleanup performed by fixture
   ```

3. **Assertion Patterns:**
   - Simple equality: `assert strtobool(test_case) == expected`
   - Membership: `assert not diff` (empty list is falsy)
   - Boolean checks: `assert group.isupper()`
   - With messages: `assert len(processed) == len(reference), "Key diffs: " + ", ".join(diff)`
   - Exception testing: `with pytest.raises(ValueError) as excinfo: ...`

## Mocking

**Framework:** pytest built-in `monkeypatch` fixture (no unittest.mock)

**Patterns - Monkeypatching:**
```python
@pytest.fixture
def example_fixture(monkeypatch):
    """Example of monkeypatching in tests."""
    # Patch function behavior
    monkeypatch.setattr(os.path, "isfile", lambda x: True)
    # Patch environment variables
    monkeypatch.setenv("NTC_TEMPLATES_DIR", "/custom/path")
    yield
```

**What to Mock:**
- File system operations when testing output generation
- Environment variables for configuration override testing
- External library behavior for Windows compatibility testing

**What NOT to Mock:**
- Core parsing logic (textfsm.clitable) in accuracy tests
- YAML/data transformation logic
- The actual system under test (unless testing error paths)

## Fixtures and Factories

**Test Data:**
Raw device output stored as `.raw` files, expected output as `.yml` files:

```yaml
---
parsed_sample:
  - interface: Ethernet0/0
    ip_address: 192.168.1.1
    status: up
  - interface: Ethernet0/1
    ip_address: 192.168.1.2
    status: down
```

**Location:**
- Raw data: `tests/{platform}/{command}/{template_name}.raw`
- Reference YAML: `tests/{platform}/{command}/{template_name}.yml`
- Parsed with ruamel.yaml for comment preservation

**Data Structure Functions:**
```python
def raw_template_test(raw_file):
    """Return structured data along with reference data."""
    parsed_file = f"{raw_file[:-4]}.yml"
    parts = os.path.normpath(raw_file).split(os.sep)
    platform = parts[1]
    command = " ".join(parts[2].split("_"))
    with open(raw_file, "r", encoding="utf-8") as data:
        rawoutput = data.read()
    structured = parse_output(platform=platform, command=command, data=rawoutput)
    with open(parsed_file, "r", encoding="utf-8") as data:
        parsed_data = yaml.safe_load(data.read())
    return structured, parsed_data["parsed_sample"]
```

## Coverage

**Requirements:** No explicit coverage target enforced; coverage tools available

**Run Coverage:**
```bash
coverage run -m pytest tests/
coverage report
coverage html  # Generate HTML report
```

**Available Tools:**
- `coverage` package installed (in `pyproject.toml` dev-dependencies)
- Configured via pytest but no minimum threshold enforced

## Test Types

**Unit Tests:**
- Scope: Test individual functions in isolation
- Location: `test_tasks.py` for utility functions like `strtobool()`
- Approach: Parametrized tests with multiple input/output combinations
- Example: `test_strtobool()` tests 12 different inputs

**Integration Tests:**
- Scope: Test parsing pipeline end-to-end
- Location: `test_structured_data_against_parsed_reference_files.py`
- Approach: Compare actual parsing output against reference YAML files
- Includes: `correct_number_of_entries_test()`, `all_entries_have_the_same_keys_test()`, `correct_data_in_entries_test()`

**Validation Tests:**
- Scope: Validate template structure and conventions
- Location: `test_capture_group.py`, `test_testcases_exists.py`, `test_index_order.py`
- Approach: Static analysis of template files and index ordering
- Validates: Capture group naming, unused groups, test coverage completeness

**E2E Tests:**
- Not explicitly structured; integration tests serve this purpose
- Full pipeline tested: template → parser → structured data

## Common Patterns

**Async Testing:**
Not applicable - this is a synchronous parsing library

**Error Testing:**
```python
def test_strtobool_error():
    """Test generation of the error message."""
    with pytest.raises(ValueError) as excinfo:
        strtobool("invalid")
    assert "Invalid truth value invalid" in str(excinfo.value)
```

**Fixture-based Teardown:**
```python
@pytest.fixture
def teardown_normalize_file(monkeypatch):
    """Setup and teardown for file normalization tests."""
    # Setup code here
    yield  # Test runs here
    # Cleanup code after yield
```

**Doctest Integration:**
Pytest runs doctests from docstrings using `--doctest-modules` flag. Example from `test_development_scripts.py`:

```python
def ensure_spacing_for_multiline_comment(remark):
    r"""
    Finds all comments and ensures a single space after "#" symbol.

    Args:
        remark (str): The remark of a comment from a ruamel.yaml.token.CommentToken.

    Returns:
        str: The remark formatted with a single space after comment start, "#"

    Example:
        >>> remark = "comment 11\n#        comment 12\n#comment 13\n"
        >>> remark_formatted = ensure_spacing_for_multiline_comment(remark)
        >>> remark_formatted
        'comment 11\n# comment 12\n# comment 13'
        >>>
    """
```

Marked with `# doctest: +SKIP` for file I/O operations that require real files.

## Test Assertions by Category

**Counting/Length Tests:**
```python
assert len(processed) == len(reference)  # Verify entry count
assert capture_groups != []  # Verify capture groups found
assert len(test_list) != 0   # Verify test files exist
```

**Membership/Subset Tests:**
```python
assert not diff   # Verify no differences (empty diff list)
assert group.isupper()  # Verify naming convention
assert unused, "..."  # Verify special cases (bogus template)
assert not unused, "..."  # Verify no unused captures
```

**Value Equality Tests:**
```python
assert processed[count][key] == value[key]  # Exact value match
assert strtobool(test_case) == expected  # Boolean conversion
```

**Message Patterns:**
- Include context in assertion messages: `f"entry #{count}, key: {key}"`
- Descriptive messages for failures: `"Key diffs: " + ", ".join(diff)`
- Reference to project standards: `"Capture groups need to be uppercase per project guidelines"`

---

*Testing analysis: 2026-03-17*

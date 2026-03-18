# Architecture

**Analysis Date:** 2026-03-17

## Pattern Overview

**Overall:** Template-driven data parsing library with TextFSM integration

**Key Characteristics:**
- Single-purpose library: parses network device command output using TextFSM templates
- Template-based abstraction: decouples parsing logic from the parsing engine
- Platform and command agnostic: generic approach supporting 300+ platform-command combinations
- Structured data transformation: converts raw CLI output to dictionaries
- Test-driven with reference data: comprehensive test suite validates parser accuracy against known outputs

## Layers

**Core Parsing Layer:**
- Purpose: Main public API for parsing device output
- Location: `ntc_templates/parse.py`
- Contains: `parse_output()` function, TextFSM CliTable wrapper, error handling
- Depends on: TextFSM library, OS environment, templates directory
- Used by: External applications, CLI tools, test suite

**Template Layer:**
- Purpose: Platform and command-specific parsing definitions
- Location: `ntc_templates/templates/`
- Contains: 900+ `.textfsm` files organized by flat naming convention (`{platform}_{command}.textfsm`)
- Depends on: TextFSM pattern syntax
- Used by: CliTable index-based lookup, parse_output function

**Index Layer:**
- Purpose: Maps platform/command pairs to template files
- Location: `ntc_templates/templates/index`
- Contains: CSV-formatted index with Template, Hostname, Platform, Command columns
- Depends on: TextFSM CliTable for parsing
- Used by: CliTable initialization in parse_output()

**Test & Validation Layer:**
- Purpose: Ensures template accuracy and consistency
- Location: `tests/`
- Contains: Reference data (raw CLI output + expected YAML), validation tests
- Depends on: Template layer, parsing layer, ruamel.yaml
- Used by: pytest, CI/CD pipeline, developers for validation

**Data Transformation Layer:**
- Purpose: YAML formatting, comment standardization, data normalization
- Location: `tests/test_development_scripts.py`
- Contains: YAML processing utilities (transform_file, ensure_yaml_standards, etc.)
- Depends on: ruamel.yaml for YAML manipulation
- Used by: CLI tools and test helpers

**CLI Tools Layer:**
- Purpose: Developer utilities for YAML generation and formatting
- Location: `cli.py`
- Contains: Click-based commands for transforming and generating test data
- Depends on: Parsing layer, test utilities
- Used by: Manual test data generation and formatting

## Data Flow

**Parsing Flow (Normal Operation):**

1. User calls `parse_output(platform="cisco_ios", command="show version", data=<raw_output>)`
2. Function resolves template directory (env var `NTC_TEMPLATES_DIR` or default)
3. CliTable initializes with `index` file from template directory
4. CliTable searches index for matching Platform and Command
5. CliTable loads corresponding `.textfsm` template file
6. TextFSM engine parses raw data using template patterns
7. CliTable returns structured rows
8. `_clitable_to_dict()` converts rows to list of dictionaries
9. Dictionary list returned to caller

**Test Data Generation Flow:**

1. Developer creates `.raw` file with sample CLI output in `tests/{platform}/{command}/`
2. Developer runs `python cli.py gen-yaml-file -f path/to/file.raw`
3. CLI invokes `build_parsed_data_from_output()`
4. Function parses test filepath to extract platform and command
5. Function calls `parse_output()` with platform, command, and raw output
6. Structured data passed to `ensure_yaml_standards()`
7. YAML utilities format data and write `.yml` reference file
8. Developer manually verifies `.yml` output

**Test Validation Flow:**

1. pytest discovers test files matching `test_*.py` pattern
2. Fixture parameterization loads `.raw` files from platform/command directories
3. Test extracts platform/command from filepath
4. Test calls `parse_output()` with raw output
5. Result compared against corresponding `.yml` reference file
6. Assertion validates structured output matches expected YAML

**State Management:**
- Stateless: No mutable state maintained between parse operations
- Template caching: Handled by TextFSM CliTable internally
- Environment-driven: Template directory resolution via environment variable
- Reference-driven: Tests validate against committed YAML fixtures

## Key Abstractions

**CliTable:**
- Purpose: Wrapper around TextFSM's CliTable for template lookup and execution
- Examples: Used in `parse.py:parse_output()` to instantiate and call TextFSM
- Pattern: Factory pattern - creates CliTable with index path, executes parsing via `ParseCmd()`

**Template Index:**
- Purpose: Maps (Platform, Command) → Template filename
- Examples: `ntc_templates/templates/index` CSV file
- Pattern: Lookup table with regex support for platform matching and command expansion

**YAML Reference Data:**
- Purpose: Ground truth for test validation
- Examples: `tests/cisco_ios/show_version/cisco_ios_show_version.yml`
- Pattern: Fixture-driven - each raw output file has corresponding expected YAML output

**ParsingException:**
- Purpose: Custom exception wrapping TextFSM errors with context
- Examples: Raised in `parse.py` when template matching or parsing fails
- Pattern: Exception wrapper providing better error messages than TextFSM defaults

## Entry Points

**parse_output() Function:**
- Location: `ntc_templates/parse.py:parse_output()`
- Triggers: User code imports and calls the function with platform/command/data
- Responsibilities: Template resolution, CliTable initialization, parsing execution, error handling

**CLI Commands:**
- Location: `cli.py` - Click-based group with subcommands
- Triggers: `python cli.py {command} -f {file/folder}`
- Responsibilities: YAML transformation, test data generation

**Test Fixtures & Parametrization:**
- Location: `tests/test_*.py` with pytest parametrization
- Triggers: pytest test discovery and execution
- Responsibilities: Load test data, execute parsing, validate output

## Error Handling

**Strategy:** Exception wrapping with context

**Patterns:**
- TextFSM import failure on Windows: Deferred import allows module load, fails at runtime if actually used (see `HAS_CLITABLE` check in `parse.py`)
- Template not found: CliTable raises `CliTableError`, wrapped as `ParsingException` with platform/command context
- Parsing failure: `CliTableError` caught and re-raised as `ParsingException` with command and platform info
- Fallback mechanism: `try_fallback` parameter allows retry with default template directory if custom directory fails
- No validation error handling: Platform/command/data parameters assumed valid by caller

## Cross-Cutting Concerns

**Logging:** Not detected - project uses no structured logging

**Validation:** Minimal - inputs assumed valid by parse_output(); only TextFSM parsing validates against templates

**Authentication:** Not applicable - library operates on raw text output, no API access

**File I/O:**
- Template directory resolution checks environment variable first, falls back to package relative paths
- Supports both installed package layout and development/repository layout

**Platform Abstraction:**
- Achieved through platform parameter to `parse_output()` - enables same library for any device type
- Platform names are regex patterns in index file for flexible matching

---

*Architecture analysis: 2026-03-17*

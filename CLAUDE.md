# DT Targeting Workspace

## Overview
This is a Claude Code workspace for DT (Dynamic Targeting) projects and experiments.

## Project Structure
- `src/` - Source code (Python targeting engine)
- `tests/` - Test files (pytest)
- `notebooks/` - Jupyter notebooks for demos and exploration
- `docs/` - Documentation
- `config/` - Configuration files

## Preferences
- Language: Python 3.9+
- Testing: pytest with coverage
- Linting: flake8, black, mypy
- Style: PEP 8 compliant

## Key Files
- `src/targeting.py` - TargetingConfig and TargetingEngine classes
- `src/utils.py` - JSON and dict utility functions
- `tests/test_targeting.py` - Targeting module tests
- `tests/test_utils.py` - Utils module tests

## Common Commands
```bash
# Run the targeting module
python3 -m src.targeting

# Run tests
make test-py

# Install dependencies
make install-py

# Lint code
make lint-py
```

## Context for Claude
- This workspace focuses on user targeting logic
- TargetingEngine evaluates rules against user data
- Supports criteria matching with lists, nested dicts, and direct values
- Priority-based rule ordering (higher priority = evaluated first)

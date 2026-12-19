# Contributing to GeoMoz

Thank you for your interest in contributing to **GeoMoz**! Contributions from geoscientists, GIS specialists, researchers, and software engineers are warmly welcome.

## Ways to Contribute

1. **Report bugs or data discrepancies:** Open an issue on [GitHub Issues](https://github.com/geolithicamz-hub/geomoz/issues) describing the dataset, function call, expected behavior, actual behavior, and your Python/GeoPandas versions.
2. **Request new datasets or features:** Open a feature request issue specifying the official source, data license, and intended research use case.
3. **Improve code, tests, or documentation:** Fork the repository, create a feature branch, and open a Pull Request.
4. **Seek support:** For usage questions, open a GitHub issue with the `question` label or contact the maintainer at `heltrakinho@gmail.com`.

## Development Setup

```bash
git clone https://github.com/geolithicamz-hub/geomoz.git
cd geomoz
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
pip install -e ".[dev,viz]"
```

## Running Tests and Linting

GeoMoz separates offline unit tests (run on every pull request) from live network integration tests:

```bash
# Run the full offline unit test suite
pytest -m "not network" --cov=geomoz -v

# Run live integration tests (downloads datasets from Hugging Face)
pytest -m network -v

# Check for syntax errors and undefined names
flake8 geomoz tests/test_geomoz.py tests/test_unit_offline.py --select=E9,F63,F7,F82
```

## Pull Request Guidelines

- Branch from `main` using descriptive names (`fix/...`, `feat/...`, `docs/...`).
- Keep pull requests focused on a single bug fix, feature, or documentation improvement.
- Add or update offline unit tests in `tests/test_unit_offline.py` for any code changes.
- Ensure all datasets added or referenced include explicit provenance metadata (`source`, `source_url`, `license`, and APA/BibTeX citations).
- Follow our [Code of Conduct](CODE_OF_CONDUCT.md) in all interactions.

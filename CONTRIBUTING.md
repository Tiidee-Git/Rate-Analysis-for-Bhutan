# Contributing to Bhutan Rate Analysis System

Thank you for your interest in contributing! This document provides guidelines and instructions for contributing to the project.

## Code of Conduct

This project and everyone participating in it is governed by the [Code of Conduct](CODE_OF_CONDUCT.md). By participating, you are expected to uphold this code.

---

## How Can I Contribute?

### 1. Reporting Bugs

**Before creating a bug report**, check the issue list to ensure it hasn't been reported already.

When creating a bug report, include:

- **Title:** Clear, descriptive title
- **Description:** What you were doing when the bug occurred
- **Expected behavior:** What you expected to happen
- **Actual behavior:** What actually happened
- **Steps to reproduce:** Clear steps to reproduce the issue
- **Environment:**
  - OS (Linux, macOS, Windows)
  - Python version
  - Node.js version
  - Browser (for frontend issues)
  - Any relevant dependencies

**Example:**
```
Title: Item search fails with special characters

Description:
When searching for an item code containing a hyphen (e.g., "EW-001"), 
the search returns no results.

Expected: Should find the item "EW-001"
Actual: Returns empty results

Steps:
1. Go to Item Lookup
2. Type "EW-001" in search
3. Observe empty results

Environment: Ubuntu 22.04, Python 3.9, Node 18
```

### 2. Suggesting Enhancements

Enhancement suggestions are tracked as GitHub issues. Create one and include:

- **Title:** Concise description of the enhancement
- **Motivation:** Why is this useful? What problem does it solve?
- **Proposed solution:** How should this work?
- **Alternative approaches:** Any alternatives you've considered
- **Additional context:** Screenshots, examples, etc.

### 3. Pull Requests

We welcome pull requests! 

**Before starting work:**
1. Check existing pull requests and issues to avoid duplicates
2. Create an issue first for major changes
3. Get approval before starting work on large features

**Process:**
1. **Fork** the repository
2. **Create** a feature branch: `git checkout -b feature/your-feature-name`
3. **Make** your changes following our coding standards
4. **Test** your changes thoroughly
5. **Commit** with clear messages: `git commit -am 'Add feature: description'`
6. **Push** to your fork: `git push origin feature/your-feature-name`
7. **Open** a pull request with a clear description

---

## Development Setup

### Prerequisites
- Python 3.9+
- Node.js 16+
- PostgreSQL 12+ (or SQLite for development)
- Git

### Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
pip install pytest black flake8 isort mypy

# Copy environment template
cp .env.example .env

# Install pre-commit hooks
pip install pre-commit
pre-commit install
```

### Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Install development tools
npm install --save-dev prettier eslint

# Copy environment template
cp .env.example .env
```

---

## Coding Standards

### Python (Backend)

**Code Style:**
- Follow [PEP 8](https://pep8.org/) guidelines
- Use [Black](https://github.com/psf/black) for formatting
- Use [isort](https://pycqa.github.io/isort/) for import sorting

**Format your code:**
```bash
cd backend
black app/
isort app/
flake8 app/
```

**Type Hints:**
```python
def analyze_rate(
    item_code: str,
    location_id: int,
    rates: Dict[str, float]
) -> RateAnalysisResponse:
    """Clear docstring explaining the function."""
    pass
```

**Docstrings:**
```python
def calculate_final_rate(base_cost: float, cpoh_percentage: float) -> float:
    """
    Calculate final rate with CPOH.
    
    Args:
        base_cost: Total base cost in Ngultrum
        cpoh_percentage: CPOH percentage (default: 10%)
    
    Returns:
        Final rate including CPOH
    
    Example:
        >>> calculate_final_rate(1000, 10)
        1100.0
    """
    pass
```

### JavaScript/React (Frontend)

**Code Style:**
- Follow [Airbnb JavaScript Style Guide](https://github.com/airbnb/javascript)
- Use [Prettier](https://prettier.io/) for formatting
- Use [ESLint](https://eslint.org/) for linting

**Format your code:**
```bash
cd frontend
npm run format
npm run lint
```

**Component Style:**
```javascript
/**
 * ItemLookup Component
 * Allows users to search and select BSR items
 */
export default function ItemLookup({ onItemSelect, selectedLocation }) {
  // Implementation
}
```

---

## Git Commit Messages

Follow conventional commits format:

```
<type>(<scope>): <subject>

<body>

<footer>
```

**Types:**
- `feat:` - New feature
- `fix:` - Bug fix
- `docs:` - Documentation changes
- `style:` - Code style changes (formatting, missing semicolons, etc.)
- `refactor:` - Code refactoring without feature/fix
- `test:` - Adding or updating tests
- `chore:` - Build process, dependencies, tooling

**Examples:**
```
feat(rate-calculator): implement BSR 2026 CPOH calculation

fix(api): resolve item lookup timeout issue

docs(readme): add deployment instructions

refactor(components): consolidate rate display logic
```

---

## Testing

### Backend Tests

```bash
cd backend

# Run all tests
pytest

# Run specific test file
pytest tests/test_rate_calculator.py

# Run with coverage
pytest --cov=app tests/

# Run with verbose output
pytest -v
```

**Test File Structure:**
```python
import pytest
from app.services.rate_calculator import RateCalculator

def test_calculate_rate_valid_inputs():
    """Test rate calculation with valid inputs."""
    result = RateCalculator.calculate_rate(...)
    assert result.final_rate_per_unit > 0

def test_calculate_rate_invalid_inputs():
    """Test rate calculation with invalid inputs."""
    with pytest.raises(ValueError):
        RateCalculator.calculate_rate(...)
```

### Frontend Tests

```bash
cd frontend

# Run tests
npm test

# Run with coverage
npm test -- --coverage

# Update snapshots
npm test -- -u
```

---

## Documentation

### Updating Documentation

- Update [README.md](README.md) for user-facing changes
- Update [ARCHITECTURE.md](ARCHITECTURE.md) for architectural changes
- Update [docs/DATABASE_SCHEMA.md](docs/DATABASE_SCHEMA.md) for database changes
- Add docstrings to new functions/classes
- Update [DEPLOYMENT.md](DEPLOYMENT.md) for deployment changes

### Documentation Style

```markdown
# Clear Headings

## Subheadings

Use **bold** for emphasis and `code` for inline code.

Code blocks:
\`\`\`python
# Python code
\`\`\`

- Bullet points
- Are easy to read
- And scan

1. Numbered lists
2. For procedures
3. And step-by-step guides
```

---

## Review Process

1. **Automated Checks:** GitHub Actions runs tests and linting
2. **Code Review:** At least one maintainer reviews the code
3. **Feedback:** Address any requested changes
4. **Approval:** Once approved, your PR will be merged

### What We Look For

- ✅ Code follows project standards
- ✅ Tests included and passing
- ✅ Documentation updated
- ✅ Commits are clear and focused
- ✅ No breaking changes (or documented)

---

## Release Process

Releases follow [Semantic Versioning](https://semver.org/):
- **MAJOR** (1.0.0): Breaking changes
- **MINOR** (1.1.0): New features
- **PATCH** (1.1.1): Bug fixes

Releases are tagged as `v{VERSION}` and have release notes.

---

## Questions?

- 📚 Check the [documentation](ARCHITECTURE.md)
- 💬 Ask in [Discussions](https://github.com/Tiidee-Git/Rate-Analysis-for-Bhutan/discussions)
- 🐛 Open an [issue](https://github.com/Tiidee-Git/Rate-Analysis-for-Bhutan/issues)

---

## Recognition

Contributors will be recognized in:
- Project README
- Release notes
- GitHub contributors page

Thank you for contributing to Bhutan Rate Analysis System! 🙏

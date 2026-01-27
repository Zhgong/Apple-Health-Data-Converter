# Publishing to PyPI Guide

This guide explains how to publish the `apple-health-converter` package to PyPI, allowing users to install it with `pip install apple-health-converter`.

## Prerequisites

### 1. Create PyPI Account

**Production PyPI:**
- Register at https://pypi.org/account/register/
- Verify your email address
- Enable 2FA (recommended for security)

**Test PyPI (for testing first):**
- Register at https://test.pypi.org/account/register/
- Verify your email address

### 2. Create API Tokens

For secure uploads, create API tokens instead of using passwords.

**For PyPI:**
1. Go to https://pypi.org/manage/account/token/
2. Click "Add API token"
3. Give it a name (e.g., "apple-health-converter-upload")
4. Scope: "Entire account" (or specific project after first upload)
5. Copy the token (starts with `pypi-...`)
6. Save it securely - you won't see it again!

**For Test PyPI:**
1. Go to https://test.pypi.org/manage/account/token/
2. Follow the same steps as above

### 3. Install Build Tools

```bash
# Activate your virtual environment
source venv/bin/activate

# Install build tools
pip install --upgrade pip
pip install --upgrade build twine
```

## Pre-Publication Checklist

Before publishing, ensure:

- [ ] **Version number updated** in `pyproject.toml`
- [ ] **Author email updated** in `pyproject.toml` (replace `your.email@example.com`)
- [ ] **GitHub URLs updated** in `pyproject.toml` (replace `YOUR_GITHUB_USERNAME`)
- [ ] **All tests passing**: `pytest`
- [ ] **Type checking passing**: `mypy parsers/ writers/ utils/`
- [ ] **README.md is complete** and renders correctly on GitHub
- [ ] **LICENSE file exists** (already present - MIT)
- [ ] **Git repository is clean**: `git status`
- [ ] **Latest changes committed and pushed**
- [ ] **Git tag created** for the release (recommended)

### Update Configuration

Edit `pyproject.toml`:

```toml
[project]
name = "apple-health-converter"
version = "0.3.1"  # Update version for each release
authors = [
    {name = "Zhou", email = "zhou@example.com"}  # Your real email
]

[project.urls]
Homepage = "https://github.com/yourusername/apple-health-converter"
Repository = "https://github.com/yourusername/apple-health-converter"
Issues = "https://github.com/yourusername/apple-health-converter/issues"
```

### Create Git Tag (Recommended)

```bash
# Tag the release
git tag -a v0.3.1 -m "Release v0.3.1: Add tests and type annotations"

# Push the tag
git push origin v0.3.1
```

## Building the Package

### 1. Clean Previous Builds

```bash
# Remove old build artifacts
rm -rf dist/ build/ *.egg-info/
```

### 2. Build Distribution Packages

```bash
# Build both wheel and source distribution
python -m build
```

This creates:
- `dist/apple_health_converter-0.3.1-py3-none-any.whl` (wheel - preferred)
- `dist/apple-health-converter-0.3.1.tar.gz` (source distribution)

### 3. Verify Build Contents

```bash
# Check wheel contents
unzip -l dist/apple_health_converter-0.3.1-py3-none-any.whl

# Check tarball contents
tar -tzf dist/apple-health-converter-0.3.1.tar.gz
```

Ensure all necessary files are included:
- All Python modules (parsers/, writers/, processors/, utils/)
- README.md
- LICENSE
- pyproject.toml
- Example scripts (examples/)

## Testing on Test PyPI (Recommended First Step)

### 1. Upload to Test PyPI

```bash
# Upload using your Test PyPI token
python -m twine upload --repository testpypi dist/*

# You'll be prompted:
# username: __token__
# password: pypi-... (your Test PyPI token)
```

### 2. Verify Upload

Visit: https://test.pypi.org/project/apple-health-converter/

Check that:
- Version number is correct
- README renders correctly
- All metadata is accurate
- Links work

### 3. Test Installation

```bash
# Create a fresh virtual environment for testing
python3 -m venv test_env
source test_env/bin/activate

# Install from Test PyPI
pip install --index-url https://test.pypi.org/simple/ \
    --extra-index-url https://pypi.org/simple/ \
    apple-health-converter

# Test the installation
apple-health-converter --help
python -c "from parsers.record_parser import RecordParser; print('Import successful!')"

# Deactivate and remove test environment
deactivate
rm -rf test_env
```

## Publishing to Production PyPI

### 1. Upload to PyPI

Once you've verified everything works on Test PyPI:

```bash
# Upload to production PyPI
python -m twine upload dist/*

# You'll be prompted:
# username: __token__
# password: pypi-... (your PyPI token)
```

### 2. Verify Publication

Visit: https://pypi.org/project/apple-health-converter/

### 3. Test Installation

```bash
# Create fresh test environment
python3 -m venv test_install
source test_install/bin/activate

# Install from PyPI
pip install apple-health-converter

# Test it works
apple-health-converter --help

# Clean up
deactivate
rm -rf test_install
```

### 4. Update README Installation Instructions

Once published, users can install with:

```bash
pip install apple-health-converter
```

## Alternative: Using .pypirc Configuration

To avoid entering credentials each time, create `~/.pypirc`:

```ini
[pypi]
username = __token__
password = pypi-YOUR_TOKEN_HERE

[testpypi]
username = __token__
password = pypi-YOUR_TESTPYPI_TOKEN_HERE
```

**Security Note:** Protect this file:
```bash
chmod 600 ~/.pypirc
```

Then upload without prompts:
```bash
twine upload dist/*
twine upload --repository testpypi dist/*
```

## Version Management

### Semantic Versioning

Follow semantic versioning (MAJOR.MINOR.PATCH):

- **MAJOR** (1.0.0): Breaking changes
- **MINOR** (0.4.0): New features, backwards compatible
- **PATCH** (0.3.2): Bug fixes, backwards compatible

### Version Workflow

```bash
# 1. Update version in pyproject.toml
version = "0.3.2"

# 2. Commit the version change
git add pyproject.toml
git commit -m "Bump version to 0.3.2"

# 3. Create git tag
git tag -a v0.3.2 -m "Release v0.3.2: Bug fixes"

# 4. Push changes and tags
git push origin master
git push origin v0.3.2

# 5. Build and publish
rm -rf dist/
python -m build
twine upload dist/*
```

## Publishing Checklist

Use this checklist for each release:

- [ ] Update version in `pyproject.toml`
- [ ] Update version in `README.md` if mentioned
- [ ] Update `CHANGELOG.md` or version history section
- [ ] Run all tests: `pytest`
- [ ] Run type checking: `mypy .`
- [ ] Update documentation if needed
- [ ] Commit all changes
- [ ] Create git tag: `git tag -a v0.3.1 -m "Release message"`
- [ ] Push commits: `git push origin master`
- [ ] Push tags: `git push origin v0.3.1`
- [ ] Clean build artifacts: `rm -rf dist/ build/ *.egg-info/`
- [ ] Build package: `python -m build`
- [ ] Check package contents
- [ ] Upload to Test PyPI first: `twine upload --repository testpypi dist/*`
- [ ] Test installation from Test PyPI
- [ ] Upload to PyPI: `twine upload dist/*`
- [ ] Test installation from PyPI
- [ ] Create GitHub release (optional but recommended)
- [ ] Announce the release (optional)

## Troubleshooting

### Common Issues

**"File already exists" error:**
- You can't re-upload the same version
- Increment the version number and rebuild
- Delete local `dist/` folder before rebuilding

**"Invalid or non-existent authentication information":**
- Check your API token is correct
- Ensure you're using `__token__` as username
- Token should start with `pypi-`

**"Package name already taken":**
- Choose a different package name
- Update `name` in `pyproject.toml`

**"README doesn't render correctly":**
- Ensure README.md is valid Markdown
- Check that `readme = {file = "README.md", content-type = "text/markdown"}`
- Test locally: `python -m readme_renderer README.md`

**"Missing files in distribution":**
- Check `MANIFEST.in` includes necessary files
- Verify `include-package-data = true` in `pyproject.toml`
- List wheel contents: `unzip -l dist/*.whl`

### Testing README Rendering

```bash
# Install readme renderer
pip install readme-renderer[md]

# Test README rendering
python -m readme_renderer README.md -o test.html
open test.html  # macOS
xdg-open test.html  # Linux
```

## GitHub Release (Optional)

After publishing to PyPI, create a GitHub release:

1. Go to your repository on GitHub
2. Click "Releases" → "Create a new release"
3. Choose the tag you created (v0.3.1)
4. Title: "v0.3.1 - Add tests and type annotations"
5. Description: Copy relevant section from changelog
6. Attach the distribution files from `dist/` (optional)
7. Click "Publish release"

## Continuous Integration (Future Enhancement)

Consider setting up GitHub Actions to automate publishing:

`.github/workflows/publish.yml`:
```yaml
name: Publish to PyPI

on:
  release:
    types: [published]

jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
    - uses: actions/checkout@v3
    - uses: actions/setup-python@v4
      with:
        python-version: '3.11'
    - name: Install dependencies
      run: |
        python -m pip install --upgrade pip
        pip install build twine
    - name: Build package
      run: python -m build
    - name: Publish to PyPI
      env:
        TWINE_USERNAME: __token__
        TWINE_PASSWORD: ${{ secrets.PYPI_API_TOKEN }}
      run: twine upload dist/*
```

Store your PyPI token in GitHub Secrets as `PYPI_API_TOKEN`.

## Resources

- [PyPI Official Guide](https://packaging.python.org/tutorials/packaging-projects/)
- [Twine Documentation](https://twine.readthedocs.io/)
- [Python Packaging User Guide](https://packaging.python.org/)
- [PEP 517 - Build System](https://www.python.org/dev/peps/pep-0517/)
- [PEP 518 - pyproject.toml](https://www.python.org/dev/peps/pep-0518/)

## Quick Reference

```bash
# Complete release workflow
git tag -a v0.3.1 -m "Release v0.3.1"
git push origin master && git push origin v0.3.1
rm -rf dist/ build/ *.egg-info/
python -m build
twine upload --repository testpypi dist/*  # Test first
twine upload dist/*  # Then production
```

---

**First-time publish?** Start with Test PyPI to practice the workflow safely!

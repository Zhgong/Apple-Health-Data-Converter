#!/bin/bash
set -e

# Apple Health Converter Publishing Script
# This script automates the process of building and publishing to PyPI

# Color codes for output
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

echo -e "${BLUE}╔════════════════════════════════════════════════════╗${NC}"
echo -e "${BLUE}║  Apple Health Converter Publishing Script         ║${NC}"
echo -e "${BLUE}╚════════════════════════════════════════════════════╝${NC}"
echo ""

# Function to print status
print_status() {
    echo -e "${BLUE}==>${NC} $1"
}

print_success() {
    echo -e "${GREEN}✓${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}⚠${NC} $1"
}

print_error() {
    echo -e "${RED}✗${NC} $1"
}

# 1. Check if working directory is clean
print_status "Checking git status..."
if [[ -n $(git status -s) ]]; then
    print_error "Working directory is not clean. Please commit your changes first."
    git status -s
    exit 1
fi
print_success "Working directory is clean"

# 2. Check if we're on master branch
BRANCH=$(git branch --show-current)
if [[ "$BRANCH" != "master" ]] && [[ "$BRANCH" != "main" ]]; then
    print_warning "You are on branch '$BRANCH', not master/main"
    read -p "Continue anyway? (y/n) " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        exit 1
    fi
fi

# 3. Get current version
VERSION=$(grep -Po '(?<=version = ")[^"]*' pyproject.toml)
print_status "Current version: ${YELLOW}${VERSION}${NC}"

# 4. Check if tag already exists
if git rev-parse "v${VERSION}" >/dev/null 2>&1; then
    print_warning "Tag v${VERSION} already exists"
    read -p "Continue anyway? This will fail if you try to upload. (y/n) " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        exit 1
    fi
fi

# 5. Run tests
print_status "Running tests..."
if pytest -q; then
    print_success "All tests passed"
else
    print_error "Tests failed! Fix errors before publishing."
    exit 1
fi

# 6. Check if build tools are installed
print_status "Checking build tools..."
if ! python -c "import build" 2>/dev/null; then
    print_error "Build package not installed. Installing..."
    pip install build
fi
if ! command -v twine &> /dev/null; then
    print_error "Twine not installed. Installing..."
    pip install twine
fi
print_success "Build tools ready"

# 7. Clean old builds
print_status "Cleaning old builds..."
rm -rf dist/ build/ *.egg-info/
print_success "Cleaned"

# 8. Build package
print_status "Building package..."
if python -m build; then
    print_success "Package built successfully"
else
    print_error "Build failed!"
    exit 1
fi

# 9. Check package
print_status "Checking package integrity..."
if twine check dist/*; then
    print_success "Package check passed"
else
    print_error "Package check failed!"
    exit 1
fi

# 10. Show package contents
print_status "Package contents:"
echo ""
ls -lh dist/
echo ""

# 11. Ask for upload target
echo -e "${BLUE}Where would you like to upload?${NC}"
echo "  1) TestPyPI (recommended for first-time)"
echo "  2) PyPI (production)"
echo "  3) Both (TestPyPI first, then PyPI)"
echo "  4) Cancel"
read -p "Choice (1-4): " choice

case $choice in
    1)
        print_status "Uploading to TestPyPI..."
        twine upload --repository testpypi dist/*
        print_success "Uploaded to TestPyPI!"
        echo ""
        echo -e "${GREEN}Test installation:${NC}"
        echo "  pip install --index-url https://test.pypi.org/simple/ \\"
        echo "      --extra-index-url https://pypi.org/simple/ \\"
        echo "      apple-health-converter"
        ;;
    2)
        print_warning "This will publish to production PyPI!"
        read -p "Are you sure? (yes/no) " confirm
        if [[ "$confirm" == "yes" ]]; then
            print_status "Uploading to PyPI..."
            twine upload dist/*
            print_success "Published to PyPI!"
            echo ""
            echo -e "${GREEN}Users can now install with:${NC}"
            echo "  pip install apple-health-converter"
        else
            print_warning "Upload cancelled"
        fi
        ;;
    3)
        print_status "Uploading to TestPyPI first..."
        twine upload --repository testpypi dist/*
        print_success "Uploaded to TestPyPI!"
        echo ""
        read -p "Test successful? Upload to production PyPI? (yes/no) " confirm
        if [[ "$confirm" == "yes" ]]; then
            print_status "Uploading to PyPI..."
            twine upload dist/*
            print_success "Published to PyPI!"
            echo ""
            echo -e "${GREEN}Users can now install with:${NC}"
            echo "  pip install apple-health-converter"
        else
            print_warning "Production upload cancelled"
        fi
        ;;
    4)
        print_warning "Upload cancelled"
        echo -e "${BLUE}To upload manually:${NC}"
        echo "  twine upload --repository testpypi dist/*  # TestPyPI"
        echo "  twine upload dist/*                        # PyPI"
        exit 0
        ;;
    *)
        print_error "Invalid choice"
        exit 1
        ;;
esac

# 12. Suggest creating git tag
echo ""
print_status "Don't forget to:"
echo "  1. Create git tag: git tag -a v${VERSION} -m 'Release v${VERSION}'"
echo "  2. Push tag: git push origin v${VERSION}"
echo "  3. Create GitHub release (optional)"
echo ""
print_success "Done!"

# CometVisu Website Makefile
# ===========================

# Variables
HUGO ?= hugo
PYTHON ?= python3

.DEFAULT_GOAL := build

# Full build (demo + docs + website)
.PHONY: all
all: versions
	$(HUGO) --gc --minify


# Help
.PHONY: help
help:
	@echo "CometVisu Website - Available targets:"
	@echo ""
	@echo "  make all        - Build all versions and the website"
	@echo "  make build      - Build the Hugo website"
	@echo "  make versions   - Build manuals, demos and APIs for all configured branches"
	@echo "  make demo/docs/api - Alias for make versions"
	@echo "  make serve      - Start Hugo development server"
	@echo "  make clean      - Remove generated files"
	@echo "  make clean-demo - Remove demo build only"
	@echo "  make clean-docs - Remove docs build only"
	@echo "  make clean-api  - Remove API build only"
	@echo "  make clean-cache - Remove cached checkouts and builds"
	@echo "  make check      - Check dependencies"
	@echo ""

# Check dependencies
.PHONY: check
check:
	@echo "Checking dependencies..."
	@command -v $(HUGO) >/dev/null 2>&1 || { echo "❌ Hugo is not installed"; exit 1; }
	@echo "✓ Hugo: $$($(HUGO) version | head -c 50)..."
	@command -v node >/dev/null 2>&1 || { echo "❌ Node.js is not installed"; exit 1; }
	@echo "✓ Node.js: $$(node --version)"
	@command -v npm >/dev/null 2>&1 || { echo "❌ npm is not installed"; exit 1; }
	@command -v git >/dev/null 2>&1 || { echo "❌ Git is not installed"; exit 1; }
	@command -v $(PYTHON) >/dev/null 2>&1 || { echo "❌ Python is not installed"; exit 1; }
	@echo ""
	@echo "All dependencies OK!"

# Build all resources from the same branch revisions as CI.
.PHONY: versions docs demo api
versions:
	$(PYTHON) scripts/build_local.py

docs demo api: versions

# Build the Hugo website
.PHONY: build
build:
	@echo "Building Hugo website..."
	$(HUGO) --gc --minify
	@echo "✓ Website built successfully"

# Start development server
.PHONY: serve
serve:
	@echo "Starting Hugo development server..."
	$(HUGO) server --port 1313 --bind 0.0.0.0

# Start development server with drafts
.PHONY: serve-drafts
serve-drafts:
	@echo "Starting Hugo development server (with drafts)..."
	$(HUGO) server --port 1313 --bind 0.0.0.0 --buildDrafts

# Clean all generated files
.PHONY: clean
clean: clean-demo clean-docs clean-api
	@echo "Cleaning website build..."
	rm -rf public/
	@echo "✓ Clean complete"

# Clean demo only
.PHONY: clean-demo
clean-demo:
	@echo "Cleaning demo build..."
	rm -rf static/demo/
	@echo "✓ Demo cleaned"

# Clean docs only
.PHONY: clean-docs
clean-docs:
	@echo "Cleaning docs build..."
	rm -rf static/docs/
	@echo "✓ Docs cleaned"

.PHONY: clean-api clean-cache
clean-api:
	rm -rf static/api/

clean-cache:
	rm -rf .build/

# Production build (clean + all)
.PHONY: production
production:
	$(MAKE) clean
	$(MAKE) all
	@echo ""
	@echo "✓ Production build complete!"
	@echo "  Output: public/"

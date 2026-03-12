.PHONY: build install install-sudo clean test test-cov help docs

# Extension name
EXTENSION = pantangle
EXTENSION_DIR = _extensions/$(EXTENSION)
QUARTO_EXTENSIONS_DIR = /opt/quarto/share/extensions

# Build the extension (validate syntax)
build:
	@echo "Building $(EXTENSION) extension..."
	@if [ -f $(EXTENSION_DIR)/pantangle.lua ]; then \
		echo "  ✓ pantangle.lua found"; \
	else \
		echo "  ✗ pantangle.lua not found"; \
		exit 1; \
	fi
	@echo "Build complete."

# Install the extension to Quarto globally
install: build
	@echo "Installing $(EXTENSION) to global Quarto extensions..."
	sudo install -d $(QUARTO_EXTENSIONS_DIR)/$(EXTENSION)
	sudo install -m 644 $(EXTENSION_DIR)/*.yml $(QUARTO_EXTENSIONS_DIR)/$(EXTENSION)/
	sudo install -m 644 $(EXTENSION_DIR)/*.lua $(QUARTO_EXTENSIONS_DIR)/$(EXTENSION)/
	@echo "Installed to: $(QUARTO_EXTENSIONS_DIR)/$(EXTENSION)/"

# Alternative: Install using sudo cp
install-sudo: build
	sudo cp -r $(EXTENSION_DIR) $(QUARTO_EXTENSIONS_DIR)/

# Clean generated files
clean:
	@echo "Cleaning generated files..."
	rm -rf .quarto/
	rm -rf *_files/
	rm -rf example_files/
	rm -rf artifacts/
	rm -rf tests/__pycache__/
	rm -rf .pytest_cache/
	find . -name "*.pyc" -delete
	find . -name "*.pyo" -delete
	@echo "Clean complete."

# Run tests
test:
	@echo "Running tests..."
	pytest tests/ -v

# Run tests with coverage
test-cov:
	@echo "Running tests with coverage..."
	pytest tests/ --cov=$(EXTENSION_DIR) --cov-report=html --cov-report=term

# Run specific test file
test-%:
	@echo "Running tests/$*.py..."
	pytest tests/$*.py -v

# Build documentation
docs:
	@echo "Building documentation..."
	quarto render docs/

# Show help
help:
	@echo "Available targets:"
	@echo "  build       - Validate extension files"
	@echo "  install     - Install to Quarto global directory"
	@echo "  install-sudo - Install using sudo cp"
	@echo "  clean       - Remove generated files"
	@echo "  test        - Run pytest tests"
	@echo "  test-cov    - Run tests with coverage report"
	@echo "  test-<file> - Run specific test file (e.g., test-simple)"
	@echo "  docs        - Build documentation"
	@echo "  help        - Show this help message"

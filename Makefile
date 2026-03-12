.PHONY: build install install-global install-sudo clean test test-cov help docs manual readme devops

# Extension name
EXTENSION = pantangle
EXTENSION_DIR = _extensions/$(EXTENSION)
USER_EXTENSIONS_DIR = $(HOME)/.quarto/extensions
GLOBAL_EXTENSIONS_DIR = /opt/quarto/share/extensions/quarto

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

# Install the extension to user Quarto extensions (no sudo required)
install: build
	@echo "Installing $(EXTENSION) to user Quarto extensions..."
	install -d $(USER_EXTENSIONS_DIR)/$(EXTENSION)
	install -m 644 $(EXTENSION_DIR)/*.yml $(USER_EXTENSIONS_DIR)/$(EXTENSION)/
	install -m 644 $(EXTENSION_DIR)/*.lua $(USER_EXTENSIONS_DIR)/$(EXTENSION)/
	@echo "Installed to: $(USER_EXTENSIONS_DIR)/$(EXTENSION)/"

# Install to global Quarto extensions (requires sudo)
install-global: build
	@echo "Installing $(EXTENSION) to global Quarto extensions..."
	sudo install -d $(GLOBAL_EXTENSIONS_DIR)/$(EXTENSION)
	sudo install -m 644 $(EXTENSION_DIR)/*.yml $(GLOBAL_EXTENSIONS_DIR)/$(EXTENSION)/
	sudo install -m 644 $(EXTENSION_DIR)/*.lua $(GLOBAL_EXTENSIONS_DIR)/$(EXTENSION)/
	@echo "Installed to: $(GLOBAL_EXTENSIONS_DIR)/$(EXTENSION)/"

# Alternative: Install using sudo cp
install-sudo: build
	sudo cp -r $(EXTENSION_DIR) $(GLOBAL_EXTENSIONS_DIR)/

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
	find . -name "*.lol" -delete
	find . -name "*.aux" -delete
	find . -name "*.log" -delete
	find . -name "*.out" -delete
	find . -name "*.toc" -delete
	find . -name "*.fls" -delete
	find . -name "*.fdb_latexmk" -delete
	find . -name "*.synctex.gz" -delete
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

# Build all documentation
docs:
	@echo "Building all documentation..."
	quarto render docs/

# Build user manual
manual:
	@echo "Building user manual..."
	quarto render docs/manual/index.qmd

# Build DEVOPS documentation
devops:
	@echo "Building DEVOPS documentation..."
	quarto render docs/DEVOPS.qmd

# Build DEVOPS PDF
devops-pdf:
	@echo "Building DEVOPS PDF..."
	quarto render docs/DEVOPS.qmd --to nwa-cea-pdf

# Build README PDF
readme-pdf:
	@echo "Building README PDF..."
	quarto render README.qmd --to nwa-cea-pdf

# Show help
help:
	@echo "Available targets:"
	@echo "  build         - Validate extension files"
	@echo "  install       - Install to user Quarto extensions (~/.quarto/extensions/)"
	@echo "  install-global- Install to global Quarto extensions (/opt/quarto/share/extensions/quarto/)"
	@echo "  install-sudo  - Install using sudo cp"
	@echo "  clean         - Remove generated files"
	@echo "  test          - Run pytest tests"
	@echo "  test-cov      - Run tests with coverage report"
	@echo "  test-<file>   - Run specific test file (e.g., test-simple)"
	@echo "  docs          - Build all documentation"
	@echo "  manual        - Build user manual (docs/manual/index.qmd)"
	@echo "  devops        - Build DEVOPS documentation"
	@echo "  devops-pdf    - Build DEVOPS PDF"
	@echo "  readme-pdf    - Build README PDF"
	@echo "  help          - Show this help message"

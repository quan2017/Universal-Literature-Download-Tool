# Project Structure

This document provides an overview of the Universal Literature Download Tool project structure.

## Directory Layout

```
Universal-Literature-Download-Tool/
│
├── .github/                    # GitHub-specific files (optional, for future)
│   ├── ISSUE_TEMPLATE/        # Issue templates
│   ├── PULL_REQUEST_TEMPLATE.md
│   └── workflows/             # CI/CD workflows
│
├── data/                       # Data directory
│   └── .gitkeep               # Ensures directory is tracked by git
│
├── logs/                       # Log files (auto-generated)
│   ├── debug_*.log           # Debug logs
│   └── error_*.log           # Error logs
│
├── output/                     # Output files (auto-generated)
│   └── Download_*.xlsx       # Generated Excel files
│
├── main.py                     # Main application entry point
├── config.py                   # Configuration settings
├── logger_config.py            # Logging system configuration
├── pubmed_search.py            # PubMed search functionality
├── excel_processor.py          # Excel data processing
├── user_interface.py           # Command-line user interface
├── performance.py              # Performance monitoring utilities
│
├── build_exe.py                # PyInstaller build script
├── requirements.txt            # Python dependencies
├── run.bat                     # Windows quick launch script
│
├── Journal IF_Rank_Fixed.xlsx  # Journal Impact Factor data
│
├── README.md                   # Main project documentation
├── LICENSE                     # MIT License
├── CONTRIBUTING.md             # Contribution guidelines
├── CHANGELOG.md                # Version history
├── CODE_OF_CONDUCT.md          # Community code of conduct
├── SECURITY.md                 # Security policy
│
├── .gitignore                  # Git ignore rules
├── .gitattributes              # Git attributes configuration
│
└── docs/                       # Additional documentation (optional)
    └── ...
```

## Core Modules

### Application Layer
- **main.py**: Application entry point and workflow orchestration
- **user_interface.py**: User interaction and CLI interface

### Business Logic Layer
- **pubmed_search.py**: PubMed API integration and search logic
- **excel_processor.py**: Data export and IF/Rank matching
- **performance.py**: Performance monitoring and optimization

### Infrastructure Layer
- **config.py**: Centralized configuration management
- **logger_config.py**: Logging system setup

## File Descriptions

### Source Code Files

| File | Purpose | Lines |
|------|---------|-------|
| `main.py` | Main program entry and workflow control | ~283 |
| `pubmed_search.py` | PubMed search and data retrieval | ~600+ |
| `excel_processor.py` | Excel file generation and IF matching | ~400+ |
| `user_interface.py` | CLI with colored output | ~300+ |
| `config.py` | Configuration constants and settings | ~70 |
| `logger_config.py` | Logging setup and configuration | ~60 |
| `performance.py` | Performance decorators and utilities | ~70 |

### Documentation Files

| File | Purpose |
|------|---------|
| `README.md` | Main project documentation with badges |
| `LICENSE` | MIT License text |
| `CONTRIBUTING.md` | Guidelines for contributors |
| `CHANGELOG.md` | Version history and changes |
| `CODE_OF_CONDUCT.md` | Community behavior standards |
| `SECURITY.md` | Security policy and reporting |

### Configuration Files

| File | Purpose |
|------|---------|
| `.gitignore` | Files and directories to exclude from git |
| `.gitattributes` | Line ending and binary file handling |
| `requirements.txt` | Python package dependencies |
| `config.py` | Application configuration |

### Build & Deployment

| File | Purpose |
|------|---------|
| `build_exe.py` | PyInstaller script for creating executable |
| `run.bat` | Windows batch file for quick launch |

### Data Files

| File | Purpose |
|------|---------|
| `Journal IF_Rank_Fixed.xlsx` | Journal Impact Factor and ranking data |

## Auto-Generated Directories

These directories are created automatically during runtime:

- **logs/**: Contains debug and error log files
- **output/**: Contains generated Excel files with search results
- **data/**: Reserved for future data storage needs

## Dependencies

Core dependencies listed in `requirements.txt`:
- `requests`: HTTP client for API calls
- `beautifulsoup4`: HTML/XML parsing
- `pandas`: Data manipulation and Excel I/O
- `openpyxl`: Excel file handling
- `lxml`: XML processing acceleration
- `tqdm`: Progress bars (optional)
- `colorama`: Cross-platform colored terminal text

## Build Process

To create a standalone executable:

```bash
python build_exe.py
```

This uses PyInstaller to bundle the application into a single executable file in the `dist/` directory.

## Testing

Currently, the project uses manual testing. Future improvements could include:
- Unit tests with pytest
- Integration tests for API calls
- End-to-end testing workflows

## Development Workflow

1. Clone the repository
2. Create a virtual environment
3. Install dependencies: `pip install -r requirements.txt`
4. Make changes following the contribution guidelines
5. Test thoroughly
6. Submit a pull request

## Best Practices

- All configuration is centralized in `config.py`
- Logging is implemented throughout the application
- Error handling is comprehensive with proper exception management
- Code follows PEP 8 style guidelines
- Functions include docstrings with type hints
- Modular design allows for easy extension and maintenance

---

**Last Updated**: April 29, 2026  
**Version**: 1.0.0

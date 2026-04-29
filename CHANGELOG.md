# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added
- Initial release of Universal Literature Download Tool
- PubMed search functionality with advanced filtering
- Excel export with automatic IF and Rank matching
- Batch abstract retrieval
- Comprehensive logging system
- Performance optimizations (session reuse, batch processing)
- User-friendly command-line interface with colored output
- PyInstaller build script for creating standalone executables

### Features
- Support for all PubMed search rules
- Article type filtering (Research Article/Review)
- Year range filtering
- Automatic journal name resolution
- Impact Factor and ranking matching
- Progress tracking and status updates
- Error handling and recovery
- Configurable settings

### Technical
- Modular architecture with separated concerns
- Rate limiting to respect PubMed API constraints
- Memory-efficient data processing with pandas
- Detailed debug and error logging
- Cross-platform compatibility (Windows/Linux/macOS)

---

## Version History

### [1.0.0] - 2026-04-29

#### Initial Release
- Complete implementation of core features
- Full documentation
- Build system setup
- Testing and validation

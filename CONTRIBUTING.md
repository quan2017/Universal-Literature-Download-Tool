# Contributing to Universal Literature Download Tool

Thank you for your interest in contributing to the Universal Literature Download Tool! This document provides guidelines and information for contributors.

## 🤝 How to Contribute

### Reporting Bugs

Before creating bug reports, please check existing issues to avoid duplicates. When creating a bug report, include:

- **Clear title and description**
- **Steps to reproduce** the behavior
- **Expected behavior** vs actual behavior
- **Screenshots** if applicable
- **Environment details** (OS, Python version, etc.)
- **Additional context** such as log files

**Example:**
```markdown
**Describe the bug**
The program crashes when searching for articles with special characters in the keyword.

**To Reproduce**
1. Run `python main.py`
2. Enter keyword: "cancer & therapy"
3. Select article type: Research Article
4. See error

**Expected behavior**
The search should handle special characters properly.

**Environment:**
- OS: Windows 11
- Python: 3.9.7
```

### Suggesting Enhancements

Enhancement suggestions are welcome! Please provide:

- **Use case**: Why is this enhancement needed?
- **Proposed solution**: How should it work?
- **Alternatives considered**: Other approaches you've thought about
- **Additional context**: Any relevant information

### Pull Requests

1. **Fork** the repository
2. **Create a branch** (`git checkout -b feature/AmazingFeature`)
3. **Make your changes**
4. **Test thoroughly**
5. **Commit** with clear messages (`git commit -m 'Add AmazingFeature'`)
6. **Push** to your branch (`git push origin feature/AmazingFeature`)
7. **Open a Pull Request**

## 📋 Development Guidelines

### Code Style

- Follow [PEP 8](https://pep8.org/) for Python code style
- Use meaningful variable and function names
- Add docstrings to all functions and classes
- Keep functions focused and single-purpose
- Comment complex logic

### Example Docstring

```python
def search_articles(keyword: str, year_start: int = None) -> list:
    """
    Search for articles on PubMed with given keyword.
    
    Args:
        keyword: Search query string
        year_start: Optional start year filter
        
    Returns:
        List of article dictionaries
        
    Raises:
        ConnectionError: If PubMed API is unreachable
    """
    pass
```

### Testing

- Test your changes thoroughly before submitting
- Include edge cases and error scenarios
- Verify compatibility with Python 3.7+
- Check that logging works correctly

### Commit Messages

Use clear and descriptive commit messages:

```
✅ Good: Add journal name resolution from PMID
❌ Bad: Fixed stuff
```

Format:
```
<type>: <subject>

<body>

<footer>
```

Types:
- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation changes
- `style`: Code style changes (formatting, etc.)
- `refactor`: Code refactoring
- `test`: Adding or updating tests
- `chore`: Maintenance tasks

## 🚀 Getting Started

1. **Set up development environment:**
   ```bash
   git clone https://github.com/YOUR_USERNAME/Universal-Literature-Download-Tool.git
   cd Universal-Literature-Download-Tool
   python -m venv .venv
   source .venv/bin/activate  # On Windows: .venv\Scripts\activate
   pip install -r requirements.txt
   ```

2. **Make your changes**

3. **Test your changes:**
   ```bash
   python main.py
   ```

4. **Check logs** in the `logs/` directory for any errors

## 📊 Project Structure

Refer to [README.md](README.md) for detailed project structure information.

## 🎯 Areas Needing Contribution

- [ ] Support for additional literature databases (Web of Science, Scopus)
- [ ] Graphical user interface (GUI)
- [ ] Citation analysis features
- [ ] Advanced filtering options
- [ ] Multi-language support
- [ ] Performance improvements
- [ ] Additional export formats (CSV, JSON, BibTeX)
- [ ] Unit tests with pytest
- [ ] CI/CD pipeline setup

## 💬 Communication

- Open an issue for questions or discussions
- Be respectful and constructive in all interactions
- Help others when you can

## 📜 License

By contributing, you agree that your contributions will be licensed under the MIT License.

## 🙏 Thank You!

Your contributions help make this tool better for everyone. We appreciate your time and effort!

---

**Note**: This project is for educational and research purposes. Please ensure your contributions align with this goal.

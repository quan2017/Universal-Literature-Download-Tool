# Security Policy

## Supported Versions

| Version | Supported          |
| ------- | ------------------ |
| 1.0.x   | :white_check_mark: |

## Reporting a Vulnerability

We take the security of Universal Literature Download Tool seriously. If you believe you have found a security vulnerability, please report it to us as described below.

### Reporting Process

**Please do NOT report security vulnerabilities through public GitHub issues.**

Instead, please report them via email to [YOUR_EMAIL@example.com]. You should receive a response within 48 hours. If for some reason you do not, please follow up via email to ensure we received your original message.

Please include the requested information listed below (as much as you can provide) to help us better understand the nature and scope of the possible issue:

- Type of issue (e.g. buffer overflow, SQL injection, cross-site scripting, etc.)
- Full paths of source file(s) related to the manifestation of the issue
- The location of the affected source code (tag/branch/commit or direct URL)
- Any special configuration required to reproduce the issue
- Step-by-step instructions to reproduce the issue
- Proof-of-concept or exploit code (if possible)
- Impact of the issue, including how an attacker might exploit the issue

This information will help us triage your report more quickly.

### Preferred Languages

We prefer all communications to be in English.

### Policy

We follow the principle of [Coordinated Vulnerability Disclosure](https://insights.sei.cmu.edu/documents/1945/2017_003_001_503340.pdf).

## Security Best Practices for Users

1. **Keep Python Updated**: Ensure you're using a recent, supported version of Python
2. **Review Dependencies**: Regularly update dependencies to their latest secure versions
3. **Network Security**: The tool makes API calls to PubMed - ensure your network connection is secure
4. **File Permissions**: Be cautious with the generated Excel files containing literature data
5. **API Usage**: Respect PubMed's API terms of service and rate limits

## Security Features

- All external API requests use HTTPS
- Input validation on user-provided search queries
- Rate limiting to prevent API abuse
- Secure handling of temporary files
- No sensitive data stored in logs

## Known Limitations

- The tool requires internet access to function
- Journal IF data file must be manually maintained
- No encryption of output files (Excel format limitation)

## Updates and Patches

Security updates will be released as soon as possible after a vulnerability is confirmed. Updates will be published:
- On GitHub Releases page
- In the CHANGELOG.md file
- With appropriate version bumping following semantic versioning

---

**Note**: This project is primarily for educational and research purposes. Always exercise caution when downloading and processing data from external sources.

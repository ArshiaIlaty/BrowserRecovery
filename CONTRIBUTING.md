# Contributing to BrowserRecovery

Thank you for your interest in contributing to BrowserRecovery! This document provides guidelines for contributing to the project.

## Getting Started

1. Fork the repository on GitHub
2. Clone your fork locally
3. Create a new branch for your feature or bugfix
4. Make your changes
5. Test your changes thoroughly
6. Submit a pull request

## Development Guidelines

### Code Style
- Follow PEP 8 style guidelines
- Use meaningful variable and function names
- Add docstrings to functions and classes
- Keep functions focused and single-purpose

### Testing
- Test your changes on macOS (primary target platform)
- Ensure scripts work with different Brave Browser versions
- Test with various CSV file formats
- Verify that sensitive data is properly excluded from outputs

### Security Considerations
- Never commit personal browsing data or session files
- Ensure the `.gitignore` file excludes all sensitive data
- Be mindful of privacy implications in any new features
- Test that exported data doesn't contain sensitive information

## Pull Request Process

1. **Create a descriptive title** that explains what your PR does
2. **Provide a detailed description** of your changes
3. **Include testing information** - how you tested your changes
4. **Update documentation** if you've added new features or changed existing behavior
5. **Ensure all checks pass** before requesting review

## Types of Contributions

### Bug Reports
- Use the GitHub issue template
- Include steps to reproduce the issue
- Specify your macOS version and Brave Browser version
- Include relevant error messages

### Feature Requests
- Describe the feature and its use case
- Explain how it would benefit users
- Consider the privacy implications

### Code Contributions
- Bug fixes
- New features
- Performance improvements
- Documentation improvements

## Code of Conduct

- Be respectful and inclusive
- Focus on constructive feedback
- Help others learn and grow
- Respect privacy and security concerns

## Questions?

If you have questions about contributing, please:
1. Check existing issues and discussions
2. Create a new issue with the "question" label
3. Be specific about what you need help with

## License

By contributing to BrowserRecovery, you agree that your contributions will be licensed under the MIT License.

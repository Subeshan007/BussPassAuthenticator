# Contributing to BussPassAuthenticator

Thank you for your interest in contributing to BussPassAuthenticator! We welcome contributions from the community.

## How to Contribute

### Reporting Bugs

If you find a bug, please create an issue on GitHub with the following information:

- **Description**: Clear description of the bug
- **Steps to Reproduce**: Detailed steps to reproduce the issue
- **Expected Behavior**: What you expected to happen
- **Actual Behavior**: What actually happened
- **Environment**: OS, Python version, browser (if applicable)
- **Screenshots**: If applicable

### Suggesting Features

We welcome feature suggestions! Please create an issue with:

- **Feature Description**: Clear description of the proposed feature
- **Use Case**: Why this feature would be useful
- **Possible Implementation**: Any ideas on how to implement it

### Pull Requests

1. **Fork the repository** and create your branch from `main`
   ```bash
   git checkout -b feature/your-feature-name
   ```

2. **Make your changes**
   - Follow the existing code style
   - Write clear, concise commit messages
   - Add comments where necessary
   - Update documentation if needed

3. **Test your changes**
   - Ensure the application runs without errors
   - Test all affected features
   - Check for any breaking changes

4. **Commit your changes**
   ```bash
   git add .
   git commit -m "Add: Brief description of your changes"
   ```

5. **Push to your fork**
   ```bash
   git push origin feature/your-feature-name
   ```

6. **Create a Pull Request**
   - Provide a clear description of the changes
   - Reference any related issues
   - Include screenshots if applicable

## Code Style Guidelines

### Python
- Follow PEP 8 style guide
- Use meaningful variable and function names
- Add docstrings to functions and classes
- Keep functions focused and small

### HTML/CSS
- Use semantic HTML5 elements
- Keep styles organized and modular
- Use consistent indentation (4 spaces)

### JavaScript
- Use modern ES6+ syntax
- Add comments for complex logic
- Follow consistent naming conventions

## Development Setup

1. Clone your fork
   ```bash
   git clone https://github.com/your-username/BussPassAuthenticator.git
   cd BussPassAuthenticator
   ```

2. Install dependencies
   ```bash
   uv sync
   ```

3. Run the development server
   ```bash
   uv run python main.py
   ```

## Commit Message Guidelines

Use clear and descriptive commit messages:

- **Add**: When adding new features
- **Fix**: When fixing bugs
- **Update**: When updating existing features
- **Refactor**: When refactoring code
- **Docs**: When updating documentation
- **Style**: When changing code style/formatting

Examples:
- `Add: Student dashboard statistics`
- `Fix: QR code generation error`
- `Update: Admin login validation`
- `Docs: Update installation instructions`

## Questions?

If you have any questions, feel free to create an issue or reach out to the maintainers.

Thank you for contributing to BussPassAuthenticator! 🚀

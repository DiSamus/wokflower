# CLAUDE.md - AI Assistant Guide for Wokflower

This document serves as a comprehensive guide for AI assistants (like Claude) working with the Wokflower codebase. It outlines the project structure, development workflows, coding conventions, and best practices.

## 📋 Document Status

**Last Updated:** 2025-12-02
**Repository Status:** New/Empty Repository
**Project Stage:** Initial Setup

> ⚠️ **Note:** This is a new repository with no commits yet. This document will be updated as the project structure and codebase evolve. AI assistants should update this file whenever significant changes are made to the project structure or workflows.

---

## 🎯 Project Overview

### Purpose
[To be documented: Describe the main purpose and goals of the Wokflower project]

### Technology Stack
[To be documented as technologies are chosen]

**Anticipated Areas:**
- **Frontend:** [e.g., React, Vue, Angular, etc.]
- **Backend:** [e.g., Node.js, Python, Go, etc.]
- **Database:** [e.g., PostgreSQL, MongoDB, etc.]
- **Infrastructure:** [e.g., Docker, Kubernetes, etc.]
- **Testing:** [e.g., Jest, Pytest, etc.]

---

## 📁 Repository Structure

```
wokflower/
├── .git/                    # Git repository data
├── CLAUDE.md               # This file - AI assistant guide
└── [More to be added]      # Project files will be organized here
```

### Expected Structure (To Be Implemented)

```
wokflower/
├── src/                    # Source code
├── tests/                  # Test files
├── docs/                   # Documentation
├── config/                 # Configuration files
├── scripts/                # Build and utility scripts
├── .github/                # GitHub workflows and templates
├── README.md               # Project readme
├── CLAUDE.md              # This file
└── [package.json|requirements.txt|go.mod|etc.]  # Dependency management
```

---

## 🚀 Development Workflows

### Branch Strategy

**Current Branch:** `claude/claude-md-mio89is3ugqp4uhx-01A9cjjHbPCj9dN6Dv18UQUr`

#### Branching Convention
- `main` or `master`: Production-ready code
- `develop`: Integration branch for features
- `feature/*`: New features
- `bugfix/*`: Bug fixes
- `hotfix/*`: Urgent production fixes
- `claude/*`: AI assistant working branches (like the current one)

#### Workflow for AI Assistants
1. **Always work on designated branch** - Do not switch branches without explicit permission
2. **Make atomic commits** - Each commit should represent a logical unit of work
3. **Write clear commit messages** - Follow conventional commit format
4. **Push regularly** - Push completed work to remote to ensure it's backed up

### Git Operations

#### Committing Changes
```bash
# Stage specific files
git add <file1> <file2>

# Commit with descriptive message
git commit -m "type(scope): description"

# Commit types: feat, fix, docs, style, refactor, test, chore
```

#### Pushing Changes
```bash
# Always use -u flag for new branches
git push -u origin <branch-name>

# For subsequent pushes
git push origin <branch-name>
```

#### Network Retry Policy
- If push/fetch/pull fails due to network errors, retry up to 4 times
- Use exponential backoff: 2s, 4s, 8s, 16s between retries

---

## 💻 Coding Conventions

### General Principles

1. **Keep It Simple** - Avoid over-engineering; implement only what's needed
2. **No Premature Abstraction** - Don't create utilities for one-time operations
3. **Self-Documenting Code** - Use clear variable and function names
4. **Comments for Complexity** - Add comments only where logic isn't self-evident
5. **Security First** - Always consider OWASP Top 10 vulnerabilities

### Code Style

[To be documented based on language choice]

**Key Points:**
- Use consistent indentation (spaces vs tabs)
- Follow language-specific style guides (e.g., PEP 8 for Python, Airbnb for JavaScript)
- Use linters and formatters (e.g., ESLint, Prettier, Black, gofmt)
- Maximum line length: [to be decided]

### File Naming

[To be documented]
- Use descriptive names: `userAuthentication.js` not `ua.js`
- Follow language conventions: `snake_case` for Python, `camelCase` for JavaScript
- Test files: `[filename].test.js` or `test_[filename].py`

### Function and Variable Naming

- **Functions:** Use verbs (e.g., `getUserData`, `calculateTotal`, `isValid`)
- **Variables:** Use nouns (e.g., `userData`, `totalPrice`, `isActive`)
- **Constants:** Use UPPER_SNAKE_CASE (e.g., `MAX_RETRIES`, `API_URL`)
- **Boolean variables:** Start with `is`, `has`, `can`, etc. (e.g., `isLoading`, `hasPermission`)

---

## 🧪 Testing Strategy

### Test Structure
[To be documented]

**Expected:**
- Unit tests for individual functions/components
- Integration tests for component interactions
- End-to-end tests for critical user flows
- Test coverage target: [e.g., 80%+]

### Running Tests
```bash
[To be documented with specific commands]
# npm test
# pytest
# go test ./...
```

---

## 🔧 Configuration Management

### Environment Variables
[To be documented]

**Guidelines:**
- Never commit secrets or API keys to the repository
- Use `.env` files for local development (add to `.gitignore`)
- Document all required environment variables
- Use environment-specific configs: `.env.development`, `.env.production`

### Configuration Files
[To be documented as they're added]

Common files to expect:
- Package manager config (package.json, requirements.txt, etc.)
- Build tool config (webpack.config.js, vite.config.js, etc.)
- Linter/formatter config (.eslintrc, .prettierrc, etc.)
- CI/CD config (.github/workflows/, .gitlab-ci.yml, etc.)

---

## 📦 Dependencies

### Adding Dependencies

**Guidelines for AI Assistants:**
1. Only add dependencies when necessary
2. Prefer well-maintained, popular packages
3. Check for security vulnerabilities
4. Document why each dependency is needed
5. Keep dependencies up to date

### Current Dependencies
[To be documented]

---

## 🔐 Security Considerations

### Critical Security Practices

1. **Input Validation**
   - Validate all user input on both client and server
   - Use parameterized queries to prevent SQL injection
   - Sanitize input to prevent XSS attacks

2. **Authentication & Authorization**
   - Use secure password hashing (e.g., bcrypt, Argon2)
   - Implement proper session management
   - Use HTTPS for all communications
   - Follow principle of least privilege

3. **Error Handling**
   - Don't expose sensitive information in error messages
   - Log errors securely
   - Handle errors gracefully

4. **Dependencies**
   - Regularly update dependencies
   - Use tools to scan for vulnerabilities (e.g., npm audit, Snyk)
   - Review security advisories

---

## 🤖 AI Assistant Guidelines

### When Working with This Codebase

#### Always Do:
1. ✅ Read files before modifying them
2. ✅ Use TodoWrite tool for complex, multi-step tasks
3. ✅ Make atomic commits with clear messages
4. ✅ Update CLAUDE.md when making structural changes
5. ✅ Write secure code (check for OWASP vulnerabilities)
6. ✅ Keep solutions simple and focused
7. ✅ Test changes when possible
8. ✅ Ask for clarification when requirements are ambiguous

#### Never Do:
1. ❌ Modify code without reading it first
2. ❌ Push to main/master without explicit permission
3. ❌ Add features beyond what was requested
4. ❌ Commit secrets or sensitive data
5. ❌ Create premature abstractions
6. ❌ Add unnecessary comments or docstrings
7. ❌ Switch branches without permission
8. ❌ Skip hooks or use --no-verify

### Task Workflow

1. **Understand** - Read relevant code and context
2. **Plan** - Use TodoWrite for multi-step tasks
3. **Implement** - Make focused, minimal changes
4. **Test** - Verify changes work as expected
5. **Document** - Update docs if needed
6. **Commit** - Create clear, descriptive commits
7. **Push** - Push to the designated branch

### Code References

When referencing code, use the format: `file_path:line_number`

Example: "The authentication logic is in `src/auth/login.js:45`"

---

## 📚 Documentation Standards

### Inline Documentation

- Add comments for complex algorithms or business logic
- Use JSDoc, Python docstrings, or equivalent for public APIs
- Keep comments up-to-date with code changes

### README Updates

When adding features or making significant changes:
1. Update README.md with new setup instructions
2. Document new environment variables
3. Add usage examples for new features
4. Update the feature list

### Updating This File (CLAUDE.md)

**When to Update:**
- Project structure changes (new directories, major refactoring)
- New development tools or workflows are added
- Coding conventions are established or changed
- New security practices are implemented
- Dependencies or technology stack changes

**How to Update:**
1. Find the relevant section
2. Remove "[To be documented]" placeholders
3. Add specific, actionable information
4. Update the "Last Updated" date at the top
5. Commit with message: `docs: update CLAUDE.md with [description]`

---

## 🔄 Continuous Integration / Deployment

[To be documented when CI/CD is set up]

**Expected:**
- Automated testing on pull requests
- Code quality checks (linting, formatting)
- Security scanning
- Automated deployment to staging/production

---

## 📞 Getting Help

### For AI Assistants

If you encounter issues or need clarification:
1. Check this CLAUDE.md file first
2. Review existing code for patterns and conventions
3. Look for README.md or other documentation
4. Check configuration files for setup details
5. Ask the user for clarification on ambiguous requirements

### Resources
- **Repository:** https://github.com/DiSamus/wokflower (or similar)
- **Issues:** [To be documented]
- **Documentation:** [To be documented]

---

## 📝 Changelog

### 2025-12-02
- Initial CLAUDE.md creation
- Repository initialized
- Set up structure for future documentation

---

## 🎓 Project-Specific Notes

[This section should be updated with project-specific information as it becomes available]

### Common Patterns
[Document common code patterns used in the project]

### Gotchas and Known Issues
[Document any quirks, workarounds, or known issues]

### Performance Considerations
[Document any performance-critical areas or optimization strategies]

### Third-Party Integrations
[Document external services, APIs, or integrations]

---

## 📄 License

[To be documented]

---

**Remember:** This is a living document. Keep it updated as the project evolves. Future AI assistants working on this codebase will rely on this information to work effectively and follow established patterns.

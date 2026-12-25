# Contributing Guide

Thank you for contributing to **Python S5**!

This document describes the contribution workflow, branch conventions, commit messages, code quality requirements, and Pull Request process.

## 1. Branch Strategy

We use a simple Git workflow to keep development organized and protect the production branch.

| Branch | Purpose | Protection |
|---|---|---|
| `main` | Stable and production-ready code | Protected |
| `dev` | Integration and active development | Shared |
| `feature/*` | New features | No |
| `fix/*` | Bug fixes | No |
| `refactor/*` | Code improvements | No |
| `docs/*` | Documentation updates | No |
| `chore/*` | Maintenance and configuration | No |

**Important:**
- Never push directly to `main`.
- All changes must be submitted through Pull Requests.
- Feature branches must be created from `dev`.
- `main` only receives reviewed and tested changes from `dev`.

## 2. Getting Started

Clone the repository:

```bash
git clone https://github.com/Brahim-M-bareck/python-s5.git
cd python-s5
```

Fetch the latest changes:

```bash
git fetch origin
git switch dev
git pull origin dev
```

## 3. Creating a Branch

Create a separate branch for each task.

Examples:

```bash
git switch -c feature/user-authentication
git switch -c fix/database-connection
git switch -c refactor/api-structure
git switch -c docs/update-readme
git switch -c chore/update-dependencies
```

Do not work directly on `main` or use `dev` for isolated feature development.

## 4. Commit Convention

We follow the **Conventional Commits** specification.

Format:

```text
<type>(<scope>): <description>
```

Common types:

| Type | Description |
|---|---|
| `feat` | Add a new feature |
| `fix` | Fix a bug |
| `docs` | Documentation changes |
| `style` | Formatting changes |
| `refactor` | Code restructuring |
| `test` | Add or update tests |
| `chore` | Maintenance tasks |
| `perf` | Performance improvements |

Examples:

```bash
git commit -m "feat(auth): add user authentication"
git commit -m "fix(api): handle invalid requests"
git commit -m "docs(readme): update installation guide"
git commit -m "test(backend): add API tests"
```

Write commit messages in English and keep descriptions clear and concise.

## 5. Development Workflow

Before starting a task:

```bash
git switch dev
git pull origin dev
git switch -c feature/your-feature
```

After completing your work:

```bash
git add .
git commit -m "feat(scope): describe your changes"
git push -u origin feature/your-feature
```

Open a Pull Request on GitHub:

```text
feature/your-feature → dev
```

## 6. Pull Request Guidelines

Every Pull Request should:

- Have a clear and descriptive title.
- Explain what was changed and why.
- Reference related issues when applicable.
- Include relevant tests.
- Pass the required checks.
- Avoid unrelated changes.

Before merging:

- Review the code.
- Resolve all review conversations.
- Ensure the project builds successfully.
- Ensure relevant tests pass.

At least one approval from another developer is required before merging into `main`, according to the repository's branch protection settings.

## 7. Code Quality

Contributors are expected to:

- Follow the existing project structure.
- Write readable and maintainable code.
- Use meaningful variable and function names.
- Avoid unnecessary dependencies.
- Handle errors appropriately.
- Add tests for new functionality and bug fixes.
- Never commit passwords, API keys, tokens, or other secrets.

Follow the existing conventions of the respective project components:

- `backend/`
- `frontend/`
- `docs/`

## 8. Synchronizing Your Branch

Before submitting a Pull Request, synchronize your branch with the latest `dev`:

```bash
git fetch origin
git switch dev
git pull origin dev
git switch feature/your-feature
git merge dev
```

Resolve any conflicts, run the relevant tests, and push your updated branch.

## 9. Release Workflow

When the development version is ready for release:

1. Ensure `dev` is stable.
2. Run the complete test suite.
3. Create a Pull Request from `dev` to `main`.
4. Request a review.
5. Merge only after approval and successful checks.

## 10. Questions and Issues

If you encounter a problem, discover a bug, or need clarification:

- Open a GitHub Issue.
- Provide clear reproduction steps when reporting a bug.
- Include relevant error messages and logs.
- Avoid sharing sensitive information.

---

Thank you for helping improve **Python S5**!
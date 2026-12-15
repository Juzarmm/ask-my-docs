# Python Environments and Packages

Each Python project should have its own environment. An environment is a separate folder with a specific Python version and its own set of installed packages. This keeps one project from breaking another when their package versions differ.

## Virtual environments

The standard tool is `venv`. It lives in the Python standard library. Run the `venv` module in your project folder to create an isolated folder, usually called `.venv`, with its own Python and packages. To turn the environment on, start the small activate script inside that folder. When the environment is on, `python` and `pip` point to the copy inside `.venv`.

Do not commit the `.venv` folder to Git. Add it to `.gitignore`.

## Installing packages

Pip installs packages from PyPI, the Python package index. `pip install requests` installs the latest version. Pin versions in a requirements file, for example `requests==2.32.3`, so every machine gets the same versions.

`pip freeze > requirements.txt` writes the current packages to a file. Other people then run `pip install -r requirements.txt` to get the same set.

## Project layout and packaging

A simple layout puts the source code in a folder named after the project, tests in a `tests` folder, and metadata in `pyproject.toml`. The `pyproject.toml` file declares the project name, version, required Python version, and dependencies. With it, other people can install your project with `pip install .`.

Keep secrets such as API keys out of the code. Read them from environment variables or a `.env` file that is not committed. A `.env.example` file shows which variable names the project needs, without real values.

## Choosing a Python version

Use a supported version of Python, such as 3.11 or 3.12, in development and in continuous integration. Newer syntax, such as the `match` statement, needs Python 3.10 or later. Record the minimum version in `pyproject.toml` under `requires-python`.

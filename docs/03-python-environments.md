# Python Environments and Packages

Each Python project should have its own environment. An environment is a separate folder with a specific Python version and its own set of installed packages. This keeps one project from breaking another when their package versions differ.

## Virtual environments

The standard tool is `venv`. It lives in the Python standard library and creates an isolated folder with its own Python and packages.

## Installing packages

Pip installs packages from PyPI, the Python package index. `pip install requests` installs the latest version. Pin versions in a requirements file, for example `requests==2.32.3`, so every machine gets the same versions.

`pip freeze > requirements.txt` writes the current packages to a file. Other people then run `pip install -r requirements.txt` to get the same set.

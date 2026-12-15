# Python Environments and Packages

Each Python project should have its own environment.

## Installing packages

Pip installs packages from PyPI, the Python package index. `pip install requests` installs the latest version. Pin versions in a requirements file, for example `requests==2.32.3`, so every machine gets the same versions.

`pip freeze > requirements.txt` writes the current packages to a file. Other people then run `pip install -r requirements.txt` to get the same set.

# Software Testing

Tests are code that checks whether other code behaves as expected. They let you change code without fear, because a broken behavior shows up right away.

## Test types

A unit test checks one small piece of code, such as one function, in isolation. It runs in milliseconds and does not touch the network or the database. Most of your tests should be unit tests.

An integration test checks several pieces together, for example a function that reads and writes a real test database. An end-to-end test drives the whole application the way a user would, often through a browser. End-to-end tests are slow and fragile, so keep them few.

## Test structure

A good test has three parts, often called arrange, act, and assert. Arrange sets up the data and objects. Act calls the code under test. Assert checks the result. Each test should check one behavior, and its name should describe the expected result, such as `test_search_returns_empty_list_for_unknown_word`.

## Mocks and test data

A mock is a fake object that stands in for a real dependency, such as an email service or a payment API. Mocks keep tests fast and predictable, and they let you check that the code called the dependency. Do not mock everything: a test full of mocks can pass while the real system is broken.

Use small, fixed test data that you create inside the test. Do not depend on production data or on the current date.

## Test-driven development and continuous integration

Test-driven development, or TDD, is a loop: write a failing test for the next small behavior, write just enough code to make it pass, then improve the code. The test fails first, which proves that it really checks something.

Continuous integration, or CI, runs the test suite automatically on every push to the repository. A CI service such as GitHub Actions starts a fresh machine, installs the project, and runs the tests. If a test fails, the team sees it before the change reaches users. Run tests in CI with the same Python version you use in development.

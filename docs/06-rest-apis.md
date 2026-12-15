# Building REST APIs

A REST API lets programs talk to each other over HTTP. It exposes resources, such as users or orders, at URLs called endpoints. Clients act on resources with the standard HTTP methods.

## Resources and endpoints

Use nouns in paths, not verbs. `GET /users` lists users, `GET /users/42` returns one user, `POST /users` creates a user, `PATCH /users/42` updates fields, and `DELETE /users/42` removes the user.

Return JSON in request and response bodies, and set the header `Content-Type: application/json`. Use plural nouns for collections and keep nesting shallow. `/users/42/orders` is fine, but very deep paths are hard to read and hard to maintain.

## Input validation and errors

Validate input before you use it. Check that required fields exist, that types are right, and that values are in range. Reject bad input with status code 422 and a clear error body. A good error body names the field that is wrong and why.

Do not leak internal errors to clients. If the database fails, log the details on the server and return a generic 500 response. Unexpected fields in a request should be ignored or rejected, not silently saved.

## Versioning and pagination

APIs change over time. Put a version in the URL, such as `/v1/users`, so old clients keep working when you release `/v2`. Never break the contract of an existing version without a new version.

Collections can be large, so list endpoints should be paginated. Cursor pagination returns a small page and a cursor that points to the next page. Offset pagination uses `limit` and `offset` parameters. Cursor pagination stays fast and stable even when rows are added while a client reads.

## Authentication and rate limits

Most APIs protect endpoints with tokens. The client sends an access token in the `Authorization` header as a bearer token. Tokens expire, and refresh tokens let the client get a new access token without asking for the password again.

Rate limits stop one client from overloading the server. A common limit is 100 requests per minute per key. When a client goes over the limit, return status code 429 and a `Retry-After` header that says how long to wait.

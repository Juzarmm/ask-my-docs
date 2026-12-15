# HTTP Basics

HTTP is the protocol that browsers and servers use to talk on the web. A client sends a request, and a server sends back a response. Every request has a method, a URL, headers, and sometimes a body.

## Methods

GET asks for a resource and should not change anything on the server. POST sends data, for example to create a new item. PUT replaces a resource with the data you send. PATCH changes only the fields you send. DELETE removes a resource.

GET, PUT, and DELETE are idempotent. This means that sending the same request twice has the same effect as sending it once. POST is not idempotent: two POST requests can create two items.

## Status codes

The status code in the response tells you what happened. Codes are grouped by their first digit:

- 1xx: information, rarely used by apps.
- 2xx: success. 200 OK and 201 Created are the common ones.
- 3xx: redirection. 301 means the resource moved permanently.
- 4xx: client error. 400 is a bad request, 401 means you are not logged in, 403 means you are logged in but not allowed, and 404 means not found.
- 5xx: server error. 500 means the server failed, and 503 means it is busy or down.

## Headers, cookies, and caching

Headers are key-value pairs with extra information. `Content-Type` says the format of the body, such as `application/json`. `Authorization` carries a login token.

A cookie is a small piece of data that a server asks the browser to store and send back with later requests to the same site. Cookies are often used to keep a user logged in between requests. HTTP itself does not remember earlier requests; this property is called stateless.

Servers can tell clients to cache a response with the `Cache-Control` header. A cache keeps a copy so that the next request is faster. An ETag is a version tag for a resource, and clients can send it back in `If-None-Match` to ask whether their copy is still current.

## HTTPS

HTTPS is HTTP carried over TLS. TLS encrypts the traffic between client and server, so other people on the network cannot read or change it. It also proves that the client is talking to the real server through a certificate.

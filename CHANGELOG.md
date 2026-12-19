# Changelog

## 0.0.2

- `requests-toolbelt` and `pydantic` are installed with the package. Before, importing it failed without them.
- `client_get_admin_blog` takes the slug of the article, which the server needs.
- Every article category of the server can be read, not only `ANNOUNCEMENT`.
- `from letit import *` works.
- Added the job statuses `PENDING_REVIEW` and `REJECTED`.
- The tests use a local mock instead of the live API.

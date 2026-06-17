# B12 Application Submission

This repository contains the technical challenge component of my application to [B12](https://b12.io). It automates submitting an application payload via a signed HTTP request, triggered by a GitHub Actions workflow.

## Files

### `submit.py`

The main Python script that POSTs an application payload to `https://b12.io/apply/submission`. It:

- Builds a JSON payload with applicant details (name, email, resume link, repository link, action run link, and a UTC ISO 8601 timestamp), pulling values from environment variables
- Canonicalizes the payload with alphabetically sorted keys and compact separators (no extra whitespace), encoded as UTF-8
- Signs the request body using HMAC-SHA256 and attaches the signature as the `X-Signature-256` header
- Prints the submission receipt returned in the response

### `.github/workflows/apply-b12.yml`

A GitHub Actions workflow that runs `submit.py` in a controlled CI environment. It is triggered manually (`workflow_dispatch`) so the application is only submitted once — intentionally, from the Actions tab. The workflow:

- Checks out the repo and sets up Python 3.13
- Installs dependencies from `requirements.txt`
- Injects applicant details and secrets as environment variables, then runs `submit.py`

The `SIGNING_SECRET` is stored as a GitHub Actions secret (`B12_SIGNING_SECRET`). The repository and action run links are automatically populated from GitHub context variables.

### `requirements.txt`

Lists the single Python dependency: `requests`, used to make the HTTP POST in `submit.py`.

### Hope to hear from you soon!

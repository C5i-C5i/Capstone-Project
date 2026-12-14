# Browser form submission fix

The user's current-dashboard screenshot reproduced a real deployment bug, not stale browser content. The published Docker port was 8765 while the internal application listened on 8000. The server's exact-origin allowlist contained only internal-port origins, so real browser form requests were rejected with HTTP 403. Earlier loopback tests omitted the browser Origin header and missed this case.

The new real HTTP test first failed with `AssertionError: 403 != 503`. The expected 503 identifies a correctly accepted request reaching the deliberately unconfigured model path, rather than a form-origin rejection. After the fix, both published loopback hostnames reach that path, while a foreign origin is still rejected.

Deployment now explicitly supplies `SURVEY_PUBLIC_ORIGINS` for the published port. The server validates that configured origins are exact loopback HTTP addresses/ports; it does not trust arbitrary Host/Origin values or permit wildcard origins. Default local development ports remain supported. Missing GPT configuration now produces a specific UI message instead of a generic operational error.

Actual checks:

```text
python -B -m unittest discover -s tests -p test_http_integration.py -v
Ran 2 tests in 4.316s
OK
Exit status: 0

python -B -m unittest discover -s tests
Ran 309 tests in 43.348s
OK
Exit status: 0
```

The Docker demo was rebuilt/redeployed with the public-origin configuration. [Current rollback evidence](rollback.json) retains its actual release identities and smoke results. [Browser-origin HTTP evidence](browser-origin.json) records the served form's acceptance for both published local hostnames and rejection of the foreign origin. No live GPT requests were made by this check; the accepted form reports that the environment key/model configuration is missing.

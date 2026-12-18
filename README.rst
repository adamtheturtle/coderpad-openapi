coderpad-openapi
================

Shared, community-maintained OpenAPI specifications for CoderPad Interview and Screen.
This is not an official CoderPad publication.

``openapi.json`` is the Interview specification for tooling such as
``coderpad-py`` and ``coderpad-cli``.
API contract changes belong here rather than in independently maintained
consumer fixtures.

Consumers
---------

Pin an immutable release tag or full commit SHA when consuming the
specification.
Resolve that dependency during installation or build preparation, not while
running tests.
Keep client-specific behavior and test assertions in the consuming
repositories.

The Python SDK and CLI consume immutable commits through their ``spec`` Git
submodules.
Each consumer updates its pin independently.

Environment catalogue
---------------------

``GET /api/languages`` lists available environments.
``GET /api/languages/{language}`` supplies starter code and environment context,
including project templates such as ``multifile_python``.
The response schema preserves arbitrary catalogue JSON rather than imposing an
unverified field layout.

Request contracts
-----------------

The Interview contract covers form, multipart, and JSON question writes,
pad access controls, take-home creation settings, and project-template pads.
Project pads accept starter-file overlays or a multipart ZIP archive.
Their response language and contents can be null; retrieve files through the
pad environment IDs.
Instruction steps have names, and project starter-file overlays preserve
their wire representations.
JSON requests wrap attributes in ``pad`` or ``question``.

Pad lists support opaque cursor continuations alongside numeric pages.
Question lists support text search, pad-type filters, and title/usage sorting.
Filter an organization's questions by language and pad type.
``GET /api/user`` describes the API key owner's name, anonymous identifier,
and pad-creation capability.


Response contracts
------------------

Individual pad responses can include analytics.
The optional fields are ``interview_highlights``, ``interview_outline``,
``transcript``, ``transcript_source_unavailable``, and ``review_reports``.
These fields are optional and depend on permissions and account features, while list responses do not require analytics.

Question starter files describe project overlays separately from uploaded
attachments.
Variant summaries identify a language or project template without requiring
variant code.
Instruction steps can include a name.


Screen contract
---------------

``screen.openapi.json`` describes Screen v1.1 independently of Interview.
It uses ``API-Key`` authentication with US and EU origins.
Campaign and test IDs are integers; question bank and detailed test-question
IDs are UUIDs.
The lightweight test list retains its integer question IDs.

The contract covers campaign creation, definition reads and manual invitations, question-bank
operations, detailed evaluations, AI Assist conversations, and account details.
Temporary uploads use raw gzip bytes with a 52428800-byte limit.
Report exports return PDF bytes.
Candidate projects return tar.gz bytes.
An empty ``enabled_coding_agents`` string disables coding agents.

Pin both documents to an immutable release tag or full commit SHA.
The Interview filename and base URL conventions remain stable.


Validation
----------

.. code-block:: shell

   uvx --python 3.12 --from openapi-spec-validator==0.9.0 openapi-spec-validator openapi.json
   uvx --python 3.12 --from openapi-spec-validator==0.9.0 openapi-spec-validator screen.openapi.json

The validation workflow runs this check on pushes and pull requests.
It also checks documentation with Vale:

.. code-block:: shell

   uvx --with docutils --from vale==3.26.0.1 vale sync
   uvx --with docutils --from vale==3.26.0.1 vale .

Provenance
----------

The initial specification and MIT license were extracted unchanged from
`adamtheturtle/coderpad <https://github.com/adamtheturtle/coderpad>`_ at commit
``114c1a57626f39e5950a58d6598e58952b487517``.
The specification was last changed there in commit
``7bfa1ac9d09651bdf22d178e9fd002acee6f6eb4``.

The relevant Git history for ``openapi.json`` and ``LICENSE`` is retained.
Extracted commit IDs differ because unrelated SDK files were removed from that
history.

Initial specification SHA-256:
``7e0533867d8ad85b0725e2c45b84f0085ec907e4930eea94a8c34f51440baf2b``.

See ``LICENSE`` for the original license and attribution.

Interview and Screen review workflows
-------------------------------------

Interview includes the content catalogue and vocabulary, organization pad
feedback, external question insertion, pad artifacts and final file text.
Clients should handle pending artifacts and file bodies separately from
successful downloads. Artifact links expire and may contain private data.

Screen includes campaign insights, automation reads and replacements, and
question playback with optional verbose events. Saving automation replaces
the entire configuration. Setting ``enabled`` to false removes it.

Checking for upstream changes
-----------------------------

Run ``python3 scripts/check_reference.py`` with Python 3.10 or newer.
The weekly GitHub Actions check reads the public documentation index and
compares the published methods and paths with both local specifications.
It also checks each operation and its referenced schemas against the last
reviewed signatures in ``scripts/reference.json``.
Changes to examples and descriptions alone do not trigger a report.

Review changed reference links, update the specifications and affected
clients, then run ``python3 scripts/check_reference.py --update`` to record
the new signatures.
Review that diff before merging.
This check detects upstream changes.
It cannot establish field parity or verify live account permissions.

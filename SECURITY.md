# Security policy

Please report vulnerabilities privately through GitHub: **Security -> Report a vulnerability** on this repository. Do not open a public issue for them.

Running this project:

- Agent state is checkpointed to a local SQLite file; treat that file as sensitive if prompts or tool results contain private data.
- Secrets (API keys, DSNs, tokens) belong in environment variables, never in the repository. CodeQL and Dependabot are enabled on this repository.

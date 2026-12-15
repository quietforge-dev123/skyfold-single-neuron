# Security

Please report suspected vulnerabilities in the current main branch through [GitHub private vulnerability reporting](https://github.com/quietforge-dev123/skyfold-single-neuron/security/advisories/new). Include the affected commit, Python and pygame-ce versions, a minimal reproduction and the potential impact. Remove secrets and identifying details. Keep exploit details out of public issues.

## Local use

- Install dependencies in an isolated environment and keep them updated.
- Skyfold loads the model from a local JSON file. Use a trusted copy of the release.
- Providing `--scope` executes Python code from the directory you specify. Only use a trusted installation. The optional viewer uses a local server. Its URL can grant access to live session data. Keep it out of screenshots, logs and reports, and avoid exposing the server to a network.

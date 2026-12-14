# NEO CI/CD security pilot

Branch-scoped GitHub-hosted scan candidate only. No local service or deployment. HIGH/CRITICAL findings block this pilot; the existing release pipeline is unchanged. No scan has been executed yet. Review report and approved exceptions before adopting as a release gate. Disposable Docker image built on runner, scanned without registry push. Future production gate must scan the exact promoted digest.

Trivy action v0.36.0 pinned to full commit SHA; review transitive dependencies and current security advisories before execution. Source: https://github.com/aquasecurity/trivy-action/releases/tag/v0.36.0

Hosted pilot triggers on the dedicated upgrade branch. No main deployment; manual dispatch remains available once workflow is registered on the default branch. Findings must be reviewed before enabling release gating.

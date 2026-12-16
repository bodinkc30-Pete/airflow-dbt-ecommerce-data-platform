# P08 Linux userspace header patch candidate (not release authorized)

Baseline cd39783: runtime PASS; Trivy 122 HIGH / 3 CRITICAL. Debian Security Tracker lists CVE-2026-145924 fixed for Trixie at linux source version 6.12.122-1 (DSA-6716-1); CVE-2026-143060 remains vulnerable at that version and CVE-2026-6653 remains vulnerable in Trixie. Availability of compatible DHI linux-libc-dev binary is not established. Try existing configured repository candidate only, require 6.12.122-1 or later within 6.12, exact single-package upgrade simulation, no removals, no forced or held package changes. Stop if unavailable. This updates userspace headers, not the host kernel; source tracker status is not proof of binary remediation. Require actual fresh Trivy results and unchanged runtime CI. SBOM audit 49843248735 locates inherited pip vendored SBOM references; no suppression or editing. Third-party coverage remains open. No change to application, dependency pins, main/PR #1 or release workflow. No production deployment or release authorization.

Sources:
- https://security-tracker.debian.org/tracker/CVE-2026-145924
- https://security-tracker.debian.org/tracker/CVE-2026-143060
- https://security-tracker.debian.org/tracker/CVE-2026-6653

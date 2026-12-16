# Official base identity probe (diagnostic only)

Candidate ab82174 failed the OS assertion before dependency installation in both runtime and security builds. Logs did not print the OS values, so the exact mismatch is unknown. Probe two official pinned slim images in a disposable hosted runner using no network inside the containers. Do not weaken the failed migration guard. No source, Dockerfile, application dependencies, release or existing CI changes. No registry publishing, cloud credentials, main changes or release authorization. This is a diagnostic, not security acceptance.

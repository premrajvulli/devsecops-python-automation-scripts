from shared import rows, run, words


def check(data):
    """Review high, critical and unclassified vulnerabilities in a Trivy report."""
    for i, result in enumerate(rows(data["Results"]), 1):
        findings = result.get("Vulnerabilities")
        for j, finding in enumerate(
            rows([] if findings is None else findings, empty=True), 1
        ):
            severity = words(finding.get("Severity", "UNKNOWN")).upper()
            if severity not in ("LOW", "MEDIUM"):
                yield f"Target {i} vulnerability {j} needs triage before release"


if __name__ == "__main__":
    run(check)

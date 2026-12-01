"""MK separation check from the third-party MegaVerify package (``thirdparty/MegaVerify``)."""

from __future__ import annotations

import json
from typing import TYPE_CHECKING, Any

from ._report import Finding, VerdictMixin, stable_finding_id

if TYPE_CHECKING:
    from tvm_tirx.tirx import Function


class MkCheckReport(VerdictMixin):
    """Public report for one MK check: MegaVerify's report under the shared verdict model.

    Errors and incomplete items of the separation check (kind ``separation``) and of the numerical
    check (kind ``numerical``) are findings; MK warnings are accepted and listed apart.
    """

    checker_name = "mkcheck"

    def __init__(self, native: Any) -> None:
        self.native = native

    def _collect_findings(self) -> list[Finding]:
        findings = [Finding(**finding) for finding in self.native.findings]
        if not findings and self.native.verdict != "clean":
            message = f"MK verdict {self.native.verdict} without a finding"
            findings.append(
                Finding(
                    stable_finding_id("mkcheck", "separation", message),
                    "incomplete",
                    "separation",
                    message,
                )
            )
        return findings

    @property
    def warnings(self) -> tuple[str, ...]:
        return tuple(self.native.warnings)

    def to_dict(self) -> dict[str, Any]:
        return {
            "checker": self.checker_name,
            "verdict": self.verdict,
            "findings": [finding.to_dict() for finding in self.findings],
            "warnings": list(self.warnings),
            "native": self.native.to_dict(),
        }

    def format(self) -> str:
        findings = self.findings
        lines = [f"=== mkcheck {self.verdict.upper()} - {len(findings)} finding(s) ==="]
        lines.extend(self._finding_lines(findings))
        if self.warnings:
            lines.append(f"=== Warnings ({len(self.warnings)}) ===")
            lines.extend(f"  {warning}" for warning in self.warnings)
        stats = self.native.to_dict().get("timing_seconds")
        if stats:
            lines.append(
                f"timing_seconds: {json.dumps({k: round(v, 3) for k, v in stats.items()})}"
            )
        return "\n".join(lines)

    def print(self) -> None:
        print(self.format())


def mkcheck(kernel: Function, inputs: dict | None = None, **options: Any) -> MkCheckReport:
    """Run MegaVerify's MK check for one concrete invocation.

    ``options`` pass through to ``mk.check.check`` (for example ``max_workers``).
    """
    try:
        from mk.check import check
    except ImportError as error:
        raise ImportError(
            "mkcheck needs the MegaVerify package: "
            "python -m pip install --no-build-isolation ./thirdparty/MegaVerify"
        ) from error
    return MkCheckReport(check(kernel, inputs, **options))


__all__ = ["MkCheckReport", "mkcheck"]

"""Installable tooling for TIRx kernel development."""

from __future__ import annotations

from importlib.metadata import version
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from tvm_tirx.tirx import Function

__version__ = version("tirx-harness")

__all__ = ["mkcheck", "racecheck", "synccheck"]


def synccheck(kernel: Function, inputs: dict | None = None):
    """Run native synchronization analysis for one concrete TIRx invocation."""
    from .numsim.checkers import synccheck as _synccheck

    return _synccheck(kernel, inputs)


def racecheck(kernel: Function, inputs: dict | None = None):
    """Run native data-race analysis for one concrete TIRx invocation."""
    from .numsim.checkers import racecheck as _racecheck

    return _racecheck(kernel, inputs)


def mkcheck(kernel: Function, inputs: dict | None = None, **options):
    """Run the third-party MK separation check (MegaVerify) for one concrete invocation."""
    from .megaverify import mkcheck as _mkcheck

    return _mkcheck(kernel, inputs, **options)

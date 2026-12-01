"""tirx_harness.mkcheck: MegaVerify's MK check under the shared verdict model.

Needs the MegaVerify package (``python -m pip install --no-build-isolation ./thirdparty/MegaVerify``).
"""

import numpy as np
import pytest

mk = pytest.importorskip("mk")

import tirx_kernels.tirx_lite as txl  # noqa: E402
from mk.permission import W  # noqa: E402

from tirx_harness import mkcheck  # noqa: E402
from tirx_harness._report import CheckFailed, Finding  # noqa: E402


def _kernel(*, take: bool):
    @txl.kernel()
    def kernel(out: txl.Tensor((32,), txl.u32)):
        txl.device_entry(launch=txl.cuda.LaunchConfig(grid=1, block=32))
        launch = mk.link()
        lane = txl.lane_id()
        with mk.task("write", lane):
            if take:
                mk.take(launch, 0, owns=W(out[lane : lane + 1]))
            txl.ptx.st.global_.u32(out.ptr_to([lane]), txl.uint32(7))
            mk.give(launch, 0, owns=W(out[lane : lane + 1]) if take else ())

    return kernel.func, {"out": np.zeros(32, np.uint32)}


def test_a_permitted_write_is_clean():
    report = mkcheck(*_kernel(take=True), max_workers=2)
    assert report.verdict == "clean", report.format()
    assert report.findings == []
    report.require_clean()


def test_a_write_without_permission_is_an_error_finding():
    report = mkcheck(*_kernel(take=False), max_workers=2)
    assert report.verdict == "error"
    assert all(isinstance(finding, Finding) for finding in report.findings)
    assert {(f.status, f.kind) for f in report.findings} == {("error", "separation")}
    assert report.to_dict()["verdict"] == "error"
    with pytest.raises(CheckFailed, match="mkcheck error"):
        report.require_clean()

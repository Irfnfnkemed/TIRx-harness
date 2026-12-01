# Checkers and reports

Import the synchronization checker (`synccheck`), the memory-race checker
(`racecheck`) and the third-party MK check (`mkcheck`) from `tirx_harness`. All execute on the CPU for a concrete kernel
invocation. Their guarantees and limitations are described in
[Compiler analysis](../components/tools.md).

## Entry points

Pass a specialized TIRx function as `kernel`; for a TIRx-lite kernel, use
`kernel.func`. Bind all runtime parameters by name in `inputs`, including
output buffers. Buffer bindings are CPU NumPy arrays; scalar parameters take
concrete scalar values. Only parameterless kernels may omit the bindings.
Tensor-map parameters use {py:meth}`tirx_harness.numsim.TensorMap.numpy`.

```{eval-rst}
.. autoapifunction:: tirx_harness.synccheck
```

Returns a {py:class}`~tirx_harness.numsim.checker_report.SyncCheckReport`.

```{eval-rst}
.. autoapifunction:: tirx_harness.racecheck
```

Returns a {py:class}`~tirx_harness.numsim.checker_report.RaceReport`.

```{eval-rst}
.. autoapifunction:: tirx_harness.mkcheck
```

Returns a {py:class}`~tirx_harness.megaverify.MkCheckReport`. It needs the third-party MegaVerify package;
see [MK check](../components/tools.md#mk-check-third-party).

## Reports

Inspect `report.verdict` and `report.findings`, save `report.to_dict()`, or call
`report.print()` for readable evidence. `report.require_clean()` raises a
`RuntimeError` subclass unless the verdict is `clean`.

| Verdict | Meaning |
| --- | --- |
| `clean` | The invocation passed within the checker's supported model and coverage. |
| `review` | An advisory needs investigation. |
| `incomplete` | Missing bindings, unsupported behavior, or a coverage limit prevented a complete check. |
| `error` | The checker detected a violation. |

Each finding has `id`, `status`, `kind`, `message`, and `details` fields, plus
`to_dict()` for serialization. Details carry available source and witness
evidence. A clean report applies to the supplied specialization, launch, and
inputs; see the [checker scope](../components/tools.md#checker-api).

The following classes are return types; obtain them from the entry points above.

```{eval-rst}
.. autoapiclass:: tirx_harness.numsim.checker_report.SyncCheckReport
   :members: verdict, findings, to_dict, format, print, require_clean
   :undoc-members:
```

```{eval-rst}
.. autoapiclass:: tirx_harness.numsim.checker_report.RaceReport
   :members: verdict, findings, to_dict, format, print, require_clean
   :undoc-members:
```

```{eval-rst}
.. autoapiclass:: tirx_harness.megaverify.MkCheckReport
   :members: verdict, findings, warnings, to_dict, format, print, require_clean
   :undoc-members:
```

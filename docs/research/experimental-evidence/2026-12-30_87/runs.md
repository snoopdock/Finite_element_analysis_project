# S1.87 evidence index

The [manifest](manifest.json) binds archive IDs, sizes, digests and workflow commits. Original checkout 99677ffe1a36608a932f4155f3c8b884905c118b recorded the historical structural failures. The measured candidate is [7bc0961f](https://github.com/snoopdock/Finite_element_analysis_project/commit/7bc0961fbb92ae975de4c3acca74195460813baa). The main workflow commit differs from the measured checkout.

| Offline name | GitHub run | Measurement |
|---|---|---|
| original.zip | [52364800049](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/52364800049) | Original structure shard 2, artifact 18079226932 |
| trace.zip | [52774154792](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/52774154792) | [Observer](../s187/observe.py), e46 at 0ecdc677975285aa7f032a6603ffc9ae60316fb1 and e54 at 1a169dfbd543458676b499a22d96b5e1cbeccfa2, current wrappers and direct probes |
| residual.zip | [52775101610](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/52775101610) | [Adapted probes](../s187/supplement.py) on [95 entries](../s187/residual.json) |
| alias.zip | [52775647340](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/52775647340) | [Receiver attribution](../s187/alias.py) |
| exact.zip | [52776238501](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/52776238501) | [Original queries and admission](../s187/exact.py) |
| fault.zip | [52776975794](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/52776975794) | [Production fault frames](../s187/fault.py) for 18 discrepancies |
| Original G3 artifact | [52774154792](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/52774154792/job/163346245404) | G3.0.115 validation artifact inside the separate validation bundle |
| Derived G3 artifact | [52779021886](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/52779021886) | Split copy, verified content-addressed bundle and catalog |

For exact script versions, open each workflow commit from the manifest and use the same path under docs/research/experimental-evidence/s187. Research jobs preserve failed observations by design. Inspect the row outcomes before using any result.

[First recovery attempt](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/52778926024) stopped before verification because PyYAML was missing. The successful attempt installed the checkout requirements.

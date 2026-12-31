# S1.89 evidence index

| Run | Evidence | Result |
|---|---|---|
| [52887352124](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/52887352124) | 18298027370.zip | 153 frozen and 153 candidate positives, 16 intended rejections |
| [52888067043](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/52888067043) | [Reconstruction workflow](https://github.com/snoopdock/Finite_element_analysis_project/blob/7794ed8d1d023313160497cf497f2aba7bb17460/.github/workflows/s189-reconstruct.yml) | Four tests passed and both reports reproduced byte for byte |
| [52887733918](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/52887733918) | 18299012867.zip | G3.0.115 on 0698279b7a6f0a48ed1e9c6157f95c4238d536f9, all 16 steps passed |

[Research archive](https://github.com/snoopdock/Finite_element_analysis_project/releases/tag/research-2026-12-31_89) holds observations.zip and validation.zip. Use 18298027370.zip inside observations.zip as probe89.zip for offline reproduction. Validation contains the targeted JUnit and split property shards. The inventory property s89_review pins report89.json and the S1.88 tree. The G3 suite checks inventory and history. The separate reconstruction job verifies the experimental comparison.

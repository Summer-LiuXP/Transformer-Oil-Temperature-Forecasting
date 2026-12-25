# 实验数据与复现说明

**配电变压器油温预测中的云边协同模型更新评估**  
Evaluation of Cloud–Edge Model Updates for Distribution Transformer Oil Temperature Forecasting

## 1. 运行方法 / Reproduction

打开仓库中的 `Supplementary/`，或解压 `Supplementary.zip` 后进入包含 `reproduce.py` 的目录。在副本中执行以下命令。完整复现会重新写入结果和图形，处理器计时也会随硬件和环境变化。

```bash
python -m pip install -r requirements.txt
python reproduce.py
python summarize_nrmse.py
```

Use Python 3.12 and the [pinned dependencies](requirements.txt). Run the commands in a working copy. [reproduce.py](reproduce.py) runs the forecasting and diagnostic scripts in order and limits numerical libraries to one thread. To rebuild only the dataset-level NRMSE table from the supplied CSVs, run [summarize_nrmse.py](summarize_nrmse.py) on its own after installing the dependencies. The [SHA-256 manifest](SHA256SUMS.txt) covers the supplied files except the manifest itself. Verify the original copy before rerunning any scripts.

## 2. 数据与时间划分

原始数据来自 [ETDataset](https://github.com/zhouhaoyi/ETDataset)。复用时请引用原数据及 [Informer 论文](https://doi.org/10.1609/aaai.v35i12.17325)。

- `ETTh1`、`ETTh2` 为小时序列。`ETTm1` 从第二条记录开始每隔四条取一条，得到小时级子序列。
- `ETTSwitch` 对应论文中的 ETT-switch，按设定时刻拼接两个站点的实测片段。`ControlledDrift` 和 `IrregularDrift` 分别为固定周期和不规则漂移的合成试验。
- 每次使用最近 24 h 预测 24 h 后的油温。训练段和验证段各剔除末尾 24 个候选起点，确保上一段的标签在下一段首次预测前可用。参见[时间边界](results/temporal_boundaries.csv)和[时间协议](temporal_protocol.py)。
- 预测误差按目标时刻统计，检测事件按发出告警的时刻统计。每个时间步先预测，后处理已到达的历史标签。

## 3. 分数据集 NRMSE

[分数据集结果汇总表](results/nrmse_summary_by_dataset.csv)使用训练段目标值极差作为分母，按每次运行的 RMSE 除以该极差，再按数据集、实验设置和模型汇总。该表从存档结果派生，复用原实验的训练边界和单精度温度值。所有主要模型的逐次 NRMSE 均与已有记录交叉核对。

| scope | 结果范围 | 逐次数据 |
| --- | --- | --- |
| primary | 常规序列、站点切换和固定漂移的主要模型 | [逐种子结果](results/metrics_by_dataset_seed.csv) |
| matched_controls | 站点切换与固定漂移的配平对照 | [更新策略](results/adaptation_controls_by_dataset_seed.csv) |
| irregular_matched | 不规则漂移，配平梯度样本总数 | [逐次结果](results/irregular_drift_metrics.csv) |
| irregular_natural | 不规则漂移，各策略独立运行 | [逐次结果](results/followup_natural_metrics.csv) |

`train_target_range` 是训练目标极差。`NRMSE_mean` 和 `NRMSE_std` 分别为归一化误差的均值和样本标准差。确定性基线只保留一次结果，标准差记为 0。各设置中的相同模型可重复出现，请按 `scope` 筛选，不跨设置合并。未开展的对照不补值。

## 4. 论文图表与结果文件

| 论文位置 | 可核验文件 |
| --- | --- |
| 图 1、表 1　更新流程及设置 | [主要实验](run_experiment.py) · [时间划分](temporal_protocol.py) |
| 表 2　常规序列与站点切换 | [主要模型](results/metrics_summary_by_dataset.csv) · [更新对照](results/adaptation_control_summary.csv) · [学习率及门控](results/baseline_selection_hyperparameters.csv) · [门控复核](results/residual_gate_selection_by_seed.csv) |
| 表 3　固定周期漂移 | [八种方法的误差](results/controlled_drift_model_comparison_source.csv) |
| 图 2、图 3　滚动误差与预测片段 | [种子 42 的预测值](results/predictions_seed42_by_dataset.csv) |
| 表 4、表 5　通信量与回放批量 | [通信汇总](results/communication_summary_by_dataset.csv) · [逐种子事件记录](results/communication_by_dataset_seed.csv) |
| 表 6　配对检验 | [主比较](results/primary_paired_statistical_tests.csv) · [策略对照](results/control_paired_statistical_tests.csv) |
| 表 7　切换前后 | [窗口汇总](results/switch_boundary_summary.csv) · [窗口比较](results/switch_boundary_comparisons.csv) |
| 表 8　漂移检测 | [PH 匹配](results/ph_detection_summary.csv) · [定时触发](results/blind168_detection_summary.csv) · [可观测切换](results/blind168_observable_switch_sensitivity.csv) |
| 第 4.8 节　敏感性与资源 | [敏感性](results/hyperparameter_sensitivity_summary.csv) · [处理器计时](results/cpu_runtime_benchmark.csv) · [存储分项](results/edge_resource_budget.csv) |
| 表 9　不规则漂移 | [配平汇总](results/irregular_drift_summary.csv) · [告警记录](results/irregular_drift_detection_by_run.csv) · [独立运行](results/followup_natural_summary.csv) · [梯度样本用量](results/followup_natural_cost_summary.csv) |

图 2 按 168 h 滚动窗口计算 ETTh2 的 RMSE，至少需要 24 个样本。图 3 使用小时级 ETTm1 测试段中间连续 480 个小时。仓库保留扩展分析图，论文采用中文图题和单独排版。

## 5. 统计口径与对照解释

**表 2 的相同显示值。** 在 ETTh1、ETTh2 和小时级 ETTm1 上，两种在线基线均选中零学习率。在 ETT-switch 上，Ridge-ARX 和延迟 SGD 的 RMSE 分别为 4.68299 ℃ 和 4.68328 ℃，保留三位小数均显示为 4.683 ℃。此时延迟 SGD 的学习率为 0.00005，快慢模型的快速支路权重为 1。见[验证回放核对](results/validation_replay_verification.csv)。

**不规则漂移。** 每组时序先对 20 个模型种子取平均，再用 5 对时序均值进行推断。五组时序共享基础噪声。第 4.9 节的区间和检验概率取自下表。差值方向均为组合策略减周期回放。

| 设置 | 时序均值 | 配对差值与区间 | RMSE 差值（℃） |
| --- | --- | --- | ---: |
| 梯度样本总数配平 | [5 组均值](results/followup_original_budget_schedule_means.csv) | [时序级比较](results/followup_original_budget_schedule_contrasts.csv) | +0.000997 |
| 各策略独立运行 | [5 组均值](results/followup_natural_schedule_means.csv) | [时序级比较](results/followup_natural_schedule_contrasts.csv) | −0.000415 |

[逐次运行比较](results/irregular_drift_comparisons.csv)按 100 对运行汇总，保留供追溯。正文采用上表 5 组时序的分析，两种设置的双侧精确 Wilcoxon 检验均为 0.0625。各策略独立运行时，组合策略的梯度样本用量约为周期回放的 3.36 倍。

**检测与预测。** [检测脚本](run_validation_and_detection_checks.py)考察 168 h 定时触发的全部 168 个起始相位。在 20 次设定切换中，有 19 次落入可观测的预测发出时段。定时对照只用于检测时机比较，预测实验的周期回放间隔为 504 h。常规序列没有真实漂移标注，[PH 触发次数](results/primary_ph_trigger_counts.csv)不能直接解释为误报次数。

**硬件。** 文稿计时来自 Intel Core i5-13400F 上的单线程软件测试。一次完整云端回放包含两次全批量更新。未记录处理器型号的[早期计时](results/cpu_runtime_benchmark_original_hardware_unrecorded.csv)另存，不能将其归于上述处理器。

## Interpretation

For irregular drift, use the five schedule-level contrasts linked above. Each schedule averages 20 model seeds with shared background noise. The 100 run pairs are descriptive replicates. The blind 168-hour control measures trigger timing only. Forecasting experiments use a 504-hour periodic replay interval. The communication and runtime measurements describe a software simulation.

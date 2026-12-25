# 配电变压器油温预测中的云边协同模型更新评估

**Evaluation of Cloud–Edge Model Updates for Distribution Transformer Oil Temperature Forecasting**

本仓库提供数据、实验脚本和逐次运行结果，用于评估在油温实测值延迟到达时，云端回放能否在边缘端本地学习的基础上进一步降低预测误差。

## 结果与复现入口

| 内容 | 文件 |
| --- | --- |
| 各模型的归一化均方根误差（NRMSE） | [分数据集结果汇总表](Supplementary/results/nrmse_summary_by_dataset.csv) |
| 主要模型的 RMSE、MAE、MASE 和 NRMSE | [主要结果](Supplementary/results/metrics_summary_by_dataset.csv) |
| 不规则漂移下的配对比较 | [样本总数配平](Supplementary/results/followup_original_budget_schedule_contrasts.csv) · [各策略独立运行](Supplementary/results/followup_natural_schedule_contrasts.csv) |
| 各数据集的门控系数、学习率与支路权重 | [RPA 门控](Supplementary/results/residual_gate_selection_summary.csv) · [基线参数](Supplementary/results/baseline_selection_hyperparameters.csv) |
| 告警时机与通信开销 | [检测分析](Supplementary/results/validation_detection_summary.json) · [上行数据量](Supplementary/results/communication_summary_by_dataset.csv) |
| 复现方法和论文图表索引 | [实验说明](Supplementary/README.md) · [复现入口](Supplementary/reproduce.py) · [文件校验清单](Supplementary/SHA256SUMS.txt) |
| 完整数据和代码 | [下载 Supplementary.zip](Supplementary.zip) |

## 如何解读结果

- 三条常规序列上，组合策略均未显著优于静态模型，在 ETTh2 上误差显著增大。
- 站点切换与固定周期漂移下，组合策略优于静态模型，持续性预测的 RMSE 更低。
- 不规则漂移下，以组合策略减去周期回放计算 RMSE 差。配平梯度样本总数时差值为 +0.000997 ℃，各策略独立运行时为 −0.000415 ℃。后一设置中，组合策略的样本用量约为周期回放的 3.36 倍。

不规则漂移的推断以 5 组时序为单位，每组先汇总 20 个模型种子。168 h 定时触发对照只评价告警时机。预测实验中的周期回放间隔为 504 h。

## Reproduction

The study uses a 24-hour observation window and a 24-hour forecast horizon. See the [reproduction guide](Supplementary/README.md) for the analysis units, file map, and commands. The [NRMSE summary](Supplementary/results/nrmse_summary_by_dataset.csv) groups results by dataset, experimental setting and model.

The original ETTh1, ETTh2 and ETTm1 data are from [ETDataset](https://github.com/zhouhaoyi/ETDataset). Please cite the dataset and the [Informer paper](https://doi.org/10.1609/aaai.v35i12.17325) when reusing the data.

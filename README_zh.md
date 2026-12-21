# 使用说明

将本文件夹内的内容作为GitHub仓库根目录上传。文件完整性可通过python verify_manifest.py检查，组件列表可通过python run_component.py --list查看。具体命令见README.md及各组件说明。输出目录应使用仓库外的新目录。

本包对应论文《Report volume, damage-extent coding and comparison basis shape case-mix profiles of airport bird-strike damage》的 v1.2 投稿版，包含当前分析代码、主图绘图代码（main_figure_code）、汇总证据及40份逐条报告预测表。论文正文、审稿意见、个人工作路径和大体量原始数据不随包提供；完整事件队列、部分保存拟合与原始GIS数据需按组件模板另行配置，现有汇总复算不等同于全部模型重新训练。

Zenodo 概念DOI为 10.5281/zenodo.24150764，始终指向最新归档版本；v1.1 的版本DOI为 10.5281/zenodo.24150765。代码采用 MIT 许可（LICENSE），派生数据表与图件采用 CC BY 4.0（DATA_LICENSE.md）。数值计算与绘图环境分别记录，已验证范围见 verification_summary.json。
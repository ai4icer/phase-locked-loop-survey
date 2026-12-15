# 复核报告（41 条可疑/仿真 + venue 抽查，2026-12-15）

## 可疑 FoM 12 条：根因是抖动单位混填，已修正
- 抽查原文确认：TVLSI 2016 ADPLL 论文 rms jitter 为 **26.8 ps**，
  表中填 26.8 被按 fs 解析 → FoM 虚低 60 dB（−285.8）。
- 修正规则：无积分带且 FoM < −265 dB 者，判定原值单位为 ps，×1000 转 fs
  并打标 `jitter_unit_corrected_ps_to_fs`（共 11 条）；另 1 条功耗为负值已剔除。
- 修正后全库最优 FoM 回到物理合理区：−263.3 dB（2014 RFIC 60 GHz 亚采样）、
  −263.1 dB（2021 VLSI 19 GHz，20.3 fs，标题自证）、−262.7 dB（2019 VLSI 注入锁定）。
- 顺带发现 9 条纯 DLL/ADDLL（非 PLL）打标 `dll_not_pll`，排除出性能图。

## 仿真 29 条：维持排除
全部来自 ISCAS 页 AD 列 Simulated 标记，两个来源是同一张表的两个文件副本，
无实测版佐证。保留在库中（simulated=Y），不进性能图与帕累托。

## Venue 归属抽查
- 新增 `venues_all` 字段：162 篇在多个 venue 出现。抽查典型：
  Stochastic TDC DPLL 为 VLSI 2006 会议 + TCAS-I 2009 期刊扩展版，
  两处都合法，主 venue 取 TCAS-I、年份 2009 与原文一致。
- CICC 2014 0.4V PLL、TVLSI 2016 ADPLL 抽查 venue/年份/功耗均与原文一致。
- 结论：venue 归属总体可信；会议→期刊扩展是多 venue 的主因而非误标，
  统计时按主 venue 计数、venues_all 保留全貌。个别简版表混入条目
  （如 RFIC 页前两行 ISSCC 论文）已在合并时被正确主 venue 吸收。

## 状态
复核队列清零（可疑已修正/剔除、仿真已定性、DLL 已打标）；
数据库与 3 张图已按修正后数据重跑（图1 n=370）。可进入 PDF + GitHub 阶段。

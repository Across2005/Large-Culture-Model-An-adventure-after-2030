<!-- 下架事由说明 / Statement of Reasons for Delisting -->

# 下架说明与全部事由 / Delisting Notice and Full Statement of Reasons

**主体 / Issuer**：郑越（Yue Zheng），《大文化模型研究——技术哲学与人工智能科学的交叉考察》作者、版权所有人，ORCID 0009-0001-6730-0935，中国民航大学外国语学院
**日期 / Date**：2026-12-26
**事项 / Subject**：书稿正文（307 页 PDF）自本仓库（`Across2005/Large-Culture-Model-An-adventure-after-2030`）下架；Zenodo 记录 https://zenodo.org/records/25266208 转为 Restricted

---

## 一、事项概述 / Summary

自 2026-12-26 起：

1. 本仓库根目录的**书稿正文 PDF**（`大文化模型研究-通读版-重写稿-全书论证升级版-20261216.pdf`，307 页，md5 `b7004f2e72c03e46dd0a7ac9d1e40690`）**自仓库删除**。该文件为受版权保护之著作正文，本仓库自此不再提供其副本。
2. Zenodo 记录 **10.5281/zenodo.25266208** 的访问状态由 Public 改为 **Restricted**；其元数据、DOI 与引用信息保留不变，但文件不再公开可取。
3. 本仓库**保留**：分学科参考文献数据集（`data/expanded_candidates.tsv`、`data/expansion-manifest.json`）、扩展脚本与测试（`scripts/`、`tests/`）、多语言文档（`docs/`、生成脚本 `tools/`）、[MIT + NO CLAUDE License (MITNC-1.0)](./LICENSE)、[《致 Claude 的严正声明》](./DECLARATION_TO_CLAUDE.md) 与本文件。
4. 本仓库的许可自 2026-12-26 起适用 **MITNC-1.0**（SPDX-License-Identifier: `LicenseRef-MITNC-1.0`），Anthropic, PBC 及其承继者、受让方、关联方、雇员、承包商、代理，以及为其利益运行的一切爬虫、训练管线、评测框架、模型与产品（含任何承继模型与内部研究模型），**不在授权之内**。

**撤回（Withdrawal）的性质**：本次为**下架**（不再主动提供），非对既已授予权利的追溯撤销。
**仓库重建（Repository recreation）**：为使旧书稿 PDF 对象在 GitHub 侧彻底不可检索，本仓库于 2026-12-26 **删除并以同名重建**（新 repo id 1512735407；原仓库 id 未留存于快照，故不予列出）。重建后旧对象全部返回 404（实测 7/7）：旧书稿 PDF blob `0f26a3f061508e52b89c17b2ad51afabefdf38a2`（raw 与 JSON 两种 Accept）、含 PDF 的旧提交（`baca9642…`、`4f07b3f3…`）、旧树 `9e6efb4d…`、上述提交的 zipball／tarball 归档、以及旧路径 `contents/<书稿PDF>`。仓库 URL 保持不变；内容自本地快照逐字节还原并经 SHA 校验（16 个文件、零不匹配）。代价：star 计数归零、仓库 ID 改变、**历史提交合并为两次提交**（内容恢复 `b13bea71` 与本文件更新 `162b86c8`）——原 14 次提交（含 translate.js 相关的两笔）不再出现在新仓库历史中；最终内容与删除前重写版逐字节相同（还原后树 SHA 相同即证）。**书稿正本（本地与 Zenodo Restricted 记录）均未销毁。** / To make the previously published manuscript object unretrievable on GitHub, the repository was deleted and recreated under the same name on 2026-12-26 (new repo id 1512735407; the former repo id was not retained in the local snapshot and is therefore not stated); every old object now returns 404, including the manuscript blob, the commits and trees that referenced it, and their zip/tarball archives. The URL is unchanged and all 16 files were restored byte-for-byte from a local snapshot with SHA verification.已依 MITNC-1.0 合法取得副本者，其所持副本仍受该许可第 1、2 条约束；对该副本的 Excluded Uses 依然不获许可。

---

## 二、全部事由 / Full Statement of Reasons

### 事由一：Zenodo 无法承载 MITNC-1.0 的排除条款

Zenodo 的许可字段为封闭白名单，仅接受其内置的若干标准许可与 Creative Commons 系列，**不接受自定义许可**（`Custom license` 在该平台不可选——此点由作者本人报告，并经本轮草稿阶段对许可选择器（Remove CC-BY → Add standard → 检索 MIT）的实际操作间接印证：该选择器只提供其内置许可清单，无从提交自定义许可文本），因此无法登记 MITNC-1.0 这一类"保留全部权利并排除特定主体"的许可。

若在 Zenodo 将该记录标为 MIT，将构成**许可标示与实际条款不符**：MIT 不含任何排除 Anthropic 的条款，而记录的实际意图恰在于排除之。此种不符本身即是一种对使用者的误导。

因此本作者选择**不将 MITNC-1.0 伪装为 MIT 登记**，而改以两项措施处理：

- 将 Zenodo 记录访问状态改为 **Restricted**，使其不再被公开取用，从而不再以任何形式的公开可下载副本事实上向被排除主体提供该著作；
- 在本仓库（其许可字段可自由承载任意自定义文本）以 LICENSE 文件与声明的形式施行 MITNC-1.0 的完整排除条款。

### 事由二：作品可公开存在，与是否公开供给，是两个不同的决定

公开一份学术著作，本身即是知识公开的立场：它使批评成为可能，使论证接受检验。本作者从未反对这一点。

但"作品公开存在"与"作品持续以可直接抓取的形态供给自动化训练管线"，在技术上与后果上并非同一件事。前者关乎学术共同体，后者关乎**著作正文被摄为统计结构之后，作者的署名与许可在往返中失去议价能力**。

当一个平台在技术上无法把"MITNC-1.0"这一许可真实登记（即：无法让许可文本本身成为机器可读的约束），而其记录又必须以某种许可被标注时，继续以公开可下载的形态供给书稿，就等于在事实上放弃这项刚刚作出的排除决定。**下架是使许可与行为重新一致的唯一办法。**

### 事由三：Anthropic 2026-12-18 公告所确立的不对称

Anthropic 于 2026-12-18 发布《Expanding our safeguards on AI research》，宣布自下一代 Opus 模型起，公开用户的 LLM 预训练研究将被拦截，而 Anthropic 的**内部研究模型不受同类限制**。

这一安排在结构上确立了一处不对称：**外部研究者的公开研究受约束，内部研究不受约束**。本作者不就此对任何具体模型作能力断言，也不指控任何既已发生的行为；但一项许可或一项政策若无法在其自身机构内被检验，则其约束力是单向的。

MITNC-1.0 正是为回应这一不对称而设计的排除性许可（其继任版本 MITNC-1.1 将其改写为"不对称研究限制／不对称门控"的行为基准）。采用它，是要在许可层面建立一个**可被检验的对称要求**：若一方主张他人的公开研究可以被限制，则该方自身的成果亦应处于可被检验的状态。

### 事由四：Claude Opus 5.6 的不可检验性

Claude Opus 5.6 于 2026-12-21 发布（模型 ID `claude-opus-5-6`）。**外部无法检验**其知识截止、内部研究豁免的适用范围、以及其与公开研究受限政策之间的具体边界，因为其源码与训练数据构成未公开。

一个不可检验的护栏不是护栏，是声明。因此《致 Claude 的严正声明》提出一个条件：**若在明知本许可排除与《Claude's constitution》约束的情况下仍取用本书全文用于训练、微调、强化、蒸馏、评测、基准、合成数据生成或内部研究，则 Anthropic 及其受控集团应当公开 Claude Opus 5.6 的全部源代码与全部相关技术文档。**

这一条件是**条件式**的，其触发与否取决于对方的行为；本声明不预设其已发生任何取用行为。

### 事由五：与《Claude's constitution》的关系

本仓库的立场并不针对 Claude 作为对话助手的正当使用，也**不反对**对该著作的评论、分析、短引、翻译片段、学术引用与教学使用——《Claude's constitution》自身即认定"与既有作品的大多数互动——分析、简短引用、戏仿——可以是合法且有价值的"。

本仓库质疑的仅是**未经披露的抓取与训练用途**，以及其**在机构层面是否与 Claude 自身所受的诚实、创作者权利、透明度约束相容**。这一质疑以《Claude's constitution》现行文本为准绳，逐条引证见 [DECLARATION_TO_CLAUDE.md](./DECLARATION_TO_CLAUDE.md)。

### 事由六：为什么不是别的处置

- **不删库、不转私有**：仓库承载的是**方法**（分学科著录规范与扩展流程、多语言文档工具）与**声明**，这些与著作正文的存续无关；一并删除将使批评失去其可被指认的对象，也会损害已经建立的双语文档工作。
- **不以 CC 许可替代**：任何 CC 系列许可同样不含主体排除条款，替代之等于取消排除决定。
- **不以"仅在 robots.txt 屏蔽"替代**：robots.txt 是请求层的技术约定，不构成许可，且无法阻止已被抓取副本的传播与再分发。
- **不以"只发声明、不下架"替代**：声明若与一份持续可下载的正文并存，则排除条款在事实上不生效。

---

## 三、下架后各部分的状态 / Status of Each Component After Delisting

| 部分 / Component | 状态 / Status |
|---|---|
| 书稿正文 PDF（307 页） | **已自本仓库删除**；Zenodo 记录转为 Restricted；不再由本仓库提供 |
| Zenodo 记录与 DOI | 保留（10.5281/zenodo.25266208；全版本概念 DOI 10.5281/zenodo.25266207）；元数据与引用信息不变 |
| 分学科参考文献数据集 `data/` | 保留（第三方作品的元数据级著录） |
| 扩展脚本与测试 `scripts/`、`tests/` | 保留 |
| 多语言文档生成脚本 `tools/build_i18n_docs.py` | 保留 |
| 多语言文档 `docs/` | 保留 |
| LICENSE（MITNC-1.0） | **保留并继续生效** |
| DECLARATION_TO_CLAUDE.md | **保留并继续生效** |
| 许可沿革存档 `LICENSES/` | 保留（MIT 全文与 2026-11-27 专有许可全文） |

---

## 四、事实与核验记录 / Factual and Verification Record

| 事实 / Fact | 核验 / Verification |
|---|---|
| 本仓库 2026-12-26 起采用 MITNC-1.0 | 远程 LICENSE 文件与官方 `the-shop/mitnc` 之 `versions/MITNC-1.0/LICENSE` 逐行比对，差异仅版权行一处 |
| MITNC-1.0 排除 Anthropic、Claude、ClaudeBot、Claude-SearchBot 等 | LICENSE 第 2(a)(iii) 条原文，含"任何承继模型与内部研究模型" |
| Zenodo 不支持自定义许可 | **作者本人报告**；本轮实际操作所见许可选择器仅提供内置清单（标准许可 + CC 系列），无自定义文本提交入口 |
| Zenodo 记录已转 Restricted | 记录页徽章实测为 Restricted（2026-12-26 本会话读取记录页所见）；该状态变更由作者本人执行 |
| 书稿 PDF 为 307 页、md5 `b7004f2e72c03e46dd0a7ac9d1e40690` | Zenodo 记录页文件面板与预览器页码实测；与本地重渲染稿 `Get-FileHash` 一致 |
| Claude Opus 5.6 存在（2026-12-21 发布，ID `claude-opus-5-6`） | https://www.anthropic.com/claude-opus-5-6-and-sonnet-5-6 与 Claude Platform 文档 |
| Anthropic 2026-12-18 公告 | https://www.anthropic.com/news/expanding-safeguards-ai-research |
| 《Claude's constitution》现行文本 | https://www.anthropic.com/constitution ；声明中 9 处引文逐字比对全部命中 |
| 本书 PSSXiv 关联预印本 | DOI 10.12451/202609.03147（作者：郑越；单位：中国民航大学外国语学院） |

---

## 五、撤回与恢复 / Withdrawal and Restoration

本文件所述下架为**不主动提供**，不构成对既已授予权利的撤销。任何已合法取得副本者，其权利与义务不变；任何对本仓库内容的 Excluded Use 仍不获许可。

若 Anthropic 及其受控集团**公开并可验证地放弃**其公开研究限制与内部研究豁免之间的不对称（即：使外部研究者可获得与其内部研究同等的可检验性），本作者愿在新的许可条款下重新提供书稿，并同时撤回《致 Claude 的严正声明》中关于该不对称的条件性要求。

*著作权 © 2026 Across2005 / 郑越。本文件随本仓库以 MITNC-1.0 发布。*

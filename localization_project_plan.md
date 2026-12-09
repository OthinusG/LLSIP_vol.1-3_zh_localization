# 汉化工程计划

更新：2026-12-09
状态图例：`[ ]` 未完成，`[x]` 完成（必须有证据），`[!]` 阻塞

## Phase 0 初始化（完成）

- [x] 建立工程文档与目录：`README.md`、`AGENTS.md`、`MEMORY.md`、`localization_standards.md`、本计划、修改索引。
- [x] 语料清点与结构分析：`analysis/corpus_inventory.md`（59,747 条；可译 41,315；48 场景/卷）。
- [x] 固化源数据不变量：`analysis/source_digest.txt`（`source_sha256 = 040bb06d…4695`）。
- [x] 工具链：`scripts/inventory.py`、`export_tsv.py`、`apply_tsv.py`、`validate_corpus.py`、`corpus_lib.py`。
- [x] 场景索引：`analysis/scene_index.tsv`（48 场景规模）。
- [x] 试点场景选择与 TSV 导出：`tsv/PCSG00422/script_adv_e00A_01.tsv`（140 行：96 对话 + 44 说话人）。
- [x] `validate_corpus.py --strict` 通过（0 error）。
- [x] Git 初始基线提交并推送到远端 `main`（远端已核实为空仓库）。

## Phase 1 试点（进行中）

试点场景：`PCSG00422 / script_adv_e00A_01`

- 规模：96 个对话位置（table 48 + script_pac 48；58 条非空）+ 44 条说话人记录；可译行 102。
- 目标：打通“导出 → 翻译 → 回填 → 校验 → 回插 → 实机”全流程，确认文本容量与姓名板宽度。

- [x] P-01 翻译 `e00A_01` 全部可译行（58 对话 + 44 说话人；含说话人组合名/短句语气）。
- [x] P-02 回填并校验：`apply_tsv.py` + `validate_corpus.py --strict`。
- [x] P-03 二校：角色声线、术语、标点、双文件一致性。
- [ ] P-04 [!] 回插工具链确认（阻塞：CPK 解包封包与文本写回方案未提供）。
- [ ] P-05 [!] 实机检查（阻塞于 P-04）：文本溢出、换行、字形、姓名板、语音匹配。

## Phase 2 对话主线（48 场景 × 3 卷）

规则：

- V1（PCSG00422）为定稿卷：翻译、回填、校验。
- V2（PCSG00423）/ V3（PCSG00424）：按 `(scene, file, row, speaker_ja, ja)` 从 V1 精确传播，逐条校验；eboot 等系统文本单独处理。
- 每个场景任务完成条件：`in_scope=1` 行全部有译文；`apply_tsv.py` 成功；`validate_corpus.py --strict` 无 error；成对译文一致；修改索引记录批次。

| ID | 场景 | 位置 | 非空 | 说话人 | 文件 | V1 | V2 | V3 |
| --- | --- | ---: | ---: | ---: | --- | :---: | :---: | :---: |
| V-01 | `script_adv_e000_01` | 126 | 126 | 81 | table | [x] | [ ] | [ ] |
| V-02 | `script_adv_e001_01` | 27 | 27 | 9 | table | [x] | [ ] | [ ] |
| V-03 | `script_adv_e002_01` | 6 | 6 | 3 | table | [x] | [ ] | [ ] |
| V-04 | `script_adv_e00A_01` | 96 | 58 | 44 | both | [x] | [ ] | [ ] |
| V-05 | `script_adv_e01A_01` | 234 | 198 | 102 | both | [x] | [ ] | [ ] |
| V-06 | `script_adv_e01B_01` | 480 | 350 | 194 | both | [x] | [ ] | [ ] |
| V-07 | `script_adv_e01C_01` | 348 | 254 | 128 | both | [x] | [ ] | [ ] |
| V-08 | `script_adv_e01E_01` | 598 | 452 | 230 | both | [x] | [ ] | [ ] |
| V-09 | `script_adv_e02A_01` | 302 | 226 | 94 | both | [x] | [ ] | [ ] |
| V-10 | `script_adv_e02E_01` | 504 | 372 | 168 | both | [x] | [ ] | [ ] |
| V-11 | `script_adv_e03A_01` | 362 | 276 | 124 | both | [x] | [ ] | [ ] |
| V-12 | `script_adv_e03B_01` | 208 | 162 | 86 | both | [x] | [ ] | [ ] |
| V-13 | `script_adv_e03C_01` | 176 | 120 | 72 | both | [x] | [ ] | [ ] |
| V-14 | `script_adv_e03E_01` | 172 | 118 | 62 | both | [x] | [ ] | [ ] |
| V-15 | `script_adv_e03R_01` | 180 | 128 | 84 | both | [x] | [ ] | [ ] |
| V-16 | `script_adv_e04A_01` | 284 | 196 | 106 | both | [x] | [ ] | [ ] |
| V-17 | `script_adv_e04B_01` | 416 | 288 | 160 | both | [x] | [ ] | [ ] |
| V-18 | `script_adv_e04C_01` | 238 | 174 | 74 | both | [x] | [ ] | [ ] |
| V-19 | `script_adv_e05A_01` | 34 | 25 | 12 | table | [x] | [ ] | [ ] |
| V-20 | `script_adv_e05B_01` | 238 | 174 | 74 | both | [x] | [ ] | [ ] |
| V-21 | `script_adv_e0EP_01` | 436 | 326 | 230 | both | [x] | [ ] | [ ] |
| V-22 | `script_adv_e101_01` | 190 | 164 | 90 | both | [x] | [ ] | [ ] |
| V-23 | `script_adv_e102_01` | 240 | 204 | 110 | both | [x] | [ ] | [ ] |
| V-24 | `script_adv_e103_01` | 254 | 216 | 104 | both | [x] | [ ] | [ ] |
| V-25 | `script_adv_e104_01` | 196 | 180 | 108 | both | [x] | [ ] | [ ] |
| V-26 | `script_adv_e105_01` | 182 | 168 | 100 | both | [x] | [ ] | [ ] |
| V-27 | `script_adv_e106_01` | 128 | 116 | 82 | both | [x] | [ ] | [ ] |
| V-28 | `script_adv_e107_01` | 230 | 198 | 106 | both | [x] | [ ] | [ ] |
| V-29 | `script_adv_e108_01` | 230 | 202 | 110 | both | [x] | [ ] | [ ] |
| V-30 | `script_adv_e109_01` | 188 | 166 | 92 | both | [x] | [ ] | [ ] |
| V-31 | `script_adv_e110_01` | 218 | 196 | 112 | both | [x] | [ ] | [ ] |
| V-32 | `script_adv_e111_01` | 226 | 198 | 100 | both | [x] | [ ] | [ ] |
| V-33 | `script_adv_e112_01` | 216 | 192 | 102 | both | [x] | [ ] | [ ] |
| V-34 | `script_adv_e113_01` | 81 | 69 | 39 | table | [x] | [ ] | [ ] |
| V-35 | `script_adv_e114_01` | 214 | 212 | 94 | both | [x] | [ ] | [ ] |
| V-36 | `script_adv_e115_01` | 244 | 242 | 110 | both | [x] | [ ] | [ ] |
| V-37 | `script_adv_e116_01` | 77 | 77 | 49 | table | [x] | [ ] | [ ] |
| V-38 | `script_adv_e117_01` | 228 | 222 | 98 | both | [x] | [ ] | [ ] |
| V-39 | `script_adv_e118_01` | 286 | 270 | 114 | both | [x] | [ ] | [ ] |
| V-40 | `script_adv_e119_01` | 206 | 204 | 98 | both | [x] | [ ] | [ ] |
| V-41 | `script_adv_e120_01` | 194 | 190 | 118 | both | [x] | [ ] | [ ] |
| V-42 | `script_adv_e121_01` | 61 | 60 | 45 | table | [x] | [ ] | [ ] |
| V-43 | `script_adv_e122_01` | 198 | 194 | 116 | both | [x] | [ ] | [ ] |
| V-44 | `script_adv_e123_01` | 69 | 68 | 47 | table | [x] | [ ] | [ ] |
| V-45 | `script_adv_e124_01` | 69 | 68 | 42 | table | [x] | [ ] | [ ] |
| V-46 | `script_adv_e125_01` | 172 | 160 | 92 | both | [x] | [ ] | [ ] |
| V-47 | `script_adv_e126_01` | 88 | 80 | 42 | table | [x] | [ ] | [ ] |
| V-48 | `script_adv_e127_01` | 55 | 49 | 30 | table | [x] | [ ] | [ ] |
| — | **合计（每卷）** | **10,205** | **8,421** | **4,487** | 37 both / 11 table | — | — | — |

说明：位置数含空 `ja` 行；唯一文本不按场景相加（跨场景存在复用，每卷唯 4,137）。`e119_01` 双文件第 328 行需单独确认。

## Phase 3 系统文本

| ID | 范围 | 位置 | 唯一 | 复用/备注 | 状态 |
| --- | --- | ---: | ---: | --- | :---: |
| SYS-01 | eboot Vol.1 | 334 | 286 | 三卷共享 284，Vol.1 独有 2 | [x] |
| SYS-02 | eboot Vol.2 | 334 | 286 | 以 Vol.1 为主，差异 2 条单独处理 | [x] |
| SYS-03 | eboot Vol.3 | 334 | 286 | 以 Vol.1 为主，差异 2 条单独处理 | [x] |
| SYS-04 | media app Vol.1 | 408 | 285 | 三卷 app 唯一集合相同 | [x] |
| SYS-05 | media app Vol.2 | 408 | 285 | 从 Vol.1 精确传播 | [x] |
| SYS-06 | media app Vol.3 | 408 | 285 | 从 Vol.1 精确传播 | [x] |
| SYS-07 | media DLC Vol.1 | 125 | 69 | `addcont/PCSG00422/*` | [x] |
| SYS-08 | dlc_info Vol.1 | 14 | 14 | 7 个 DLC 标题+说明 | [x] |
| SYS-09 | trophy Vol.1 | 66 | 66 | 技术字段除外；英文曲名填同值 | [x] |
| SYS-10 | trophy Vol.2 | 66 | 66 | 跨卷共享文本复用，逐条校验 | [x] |
| SYS-11 | trophy Vol.3 | 66 | 66 | 跨卷共享文本复用，逐条校验 | [x] |
| SYS-12 | psf TITLE/STITLE | 13 | 13 | Vol.1 9 / Vol.2 2 / Vol.3 2 | [x] |
| SYS-13 | xml 可译条目 | 15 | 5 | 三卷相同，Vol.1 翻译后传播 | [x] |

系统文本合计 2,591 个位置；完成条件同 Phase 2，另需占位符/换行/XML 标签校验通过。

## Phase 4 集成与终验

- [ ] I-01 确定回插工具链并记录到 `MEMORY.md`（CPK 解包封包、EBOOT、SFM/PSF、XML、DLC）。
- [ ] I-02 三卷文本回插，产出可安装包；逐条校验源/目标数量与结构。
- [ ] I-03 三卷实机验证：全流程、分支、姓名板、溢出、字形、语音。
- [ ] I-04 生成发布构建与校验和（SHA-256），记录版本与变更说明。
- [ ] I-05 `validate_corpus.py --require-scope-complete --strict` 终验通过，修改索引归档。

## 风险与阻塞

| 风险 | 影响 | 处理 |
| --- | --- | --- |
| 回插工具链缺失 | 无法实机验证/发布 | 优先补齐；试点前确认输入输出格式 |
| 文本容量未知 | 可能溢出或截断 | 试点实测；限制长度；必要时压缩句式 |
| 字体字形覆盖 | 特殊标点/间隔符显示异常 | 试点检查；必要时调整标点策略 |
| EBOOT/CPK 写回约束 | 文件损坏、校验失败 | 先备份、小步验证、记录参数 |
| 三卷共享文本假设 | 错复用导致串场 | 只按完整定位键传播，逐条校验 |
| `e119_01` 源文本差异 | 成对校验误报 | 该行人工确认并在索引登记 |

## 记录规则

- 任务完成必须附证据：命令、结果、涉及位置数、修改索引批次号。
- 每次提交同步更新本计划与 `localization_modification_index.md`。
- 新发现的结构事实写入 `MEMORY.md` 与 `analysis/`，不要只留在对话里。

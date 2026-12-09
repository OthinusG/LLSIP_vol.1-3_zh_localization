# 语料清点与结构分析

日期：2026-12-09
输入：`all_text_ja_zh.json`（27,463,742 字节）
文件 SHA-256：`2df1117884c849d15c7c86517f913736043ce9fa44054a2c0bf414144c68d879`
源数据摘要（id/kind/source/ja 规范化后）：`040bb06d726a25c4739416181ae9eab4884410710d315ae344ca539ffd4f4695`
复现命令：`python3 scripts/inventory.py --scene-index analysis/scene_index.tsv`

## 1. 基本信息

- JSON `version = 1`，`count = 59,747`，实际条目 59,747，`counts` 与实际分类计数一致。
- 326 个来源路径，103 个不同 `source.sha256`。
- 条目字段：`id`、`kind`、`source{path, ...locator, sha256}`、`ja`、`zh`；对话额外有 `speaker_ja`、`voice`、`flag`。
- 所有 `zh` 当前为空字符串，译文尚未开始。
- `json.dumps(ensure_ascii=False, indent=2)` 可字节级往返复现原文件（含末尾换行），`scripts/apply_tsv.py` 依赖该格式契约。

## 2. 卷与版本对应

证据来自 `app/*/sce_sys/param.sfo` 的 `TITLE` / `STITLE` 条目：

| 卷 | 内容 ID | 标题 | 游戏版本 | 奖杯组 |
| --- | --- | --- | --- | --- |
| Vol.1 Printemps | PCSG00422 | ラブライブ！ School idol paradise Vol.1 Printemps | 01.01（APP_VER 01.04） | NPWR06977_00 |
| Vol.2 BiBi | PCSG00423 | ラブライブ！ School idol paradise Vol.2 BiBi | 01.01（APP_VER 01.04） | NPWR06978_00 |
| Vol.3 lily white | PCSG00424 | ラブライブ！ School idol paradise Vol.3 lily white | 01.02（APP_VER 01.04） | NPWR06979_00 |

## 3. 条目类型

| kind | 总数 | 可译范围内 | 空 ja | 含日文/CJK | 唯一 ja（范围内） |
| --- | ---: | ---: | ---: | ---: | ---: |
| dialogue | 30,615 | 25,263 | 5,352 | 24,993 | 4,137 |
| speaker | 13,461 | 13,461 | 0 | 13,455 | 25 |
| eboot_japanese_candidate | 1,002 | 1,002 | 0 | 969 | 290 |
| eboot_other_candidate | 9,865 | 0 | 0 | 0 | — |
| media_table | 1,349 | 1,349 | 0 | 1,123 | 342 |
| psf | 78 | 13 | 0 | 13 | 13 |
| name_table | 3,117 | 0 | 0 | 0 | — |
| xml | 30 | 15 | 0 | 15 | 5 |
| trophy | 216 | 198 | 0 | 166 | 102 |
| dlc_info | 14 | 14 | 0 | 14 | 14 |

可译范围定义见 `scripts/corpus_lib.py` 的 `in_translation_scope()`；技术字段（例如奖杯 `npcommid`、`trophyset-version`、`parental-level`，以及 `name_table`、`eboot_other_candidate`、空对话）不要求译文。

## 4. 对话结构

- 每卷对话位置 10,205 条（8,421 非空 + 1,784 空字符串），三卷数量完全一致。
- 三卷对话逐场景序列完全一致：按 `(scene, file, row, speaker_ja, ja)` 对比，跨卷差异 0 处；说话人条目逐场景序列跨卷差异同样为 0 处。
- 全局非空对话唯一文本 4,137 条；按 `(speaker_ja, ja)` 计 4,231 个唯一单元（94 条文本由多名角色使用）。
- 说话人共 25 个值（含 `みんな`、`全員`、`？？？`、组合名等）；对话中有 12 行 `speaker_ja` 为空。
- 每卷 48 个场景（`script_adv_e***_**`）：37 个场景同时存在 `_table.cpk` 与 `_script_pac.cpk`，11 个只有 `_table.cpk`。
- 场景规模（含双文件全部位置）最小 6 条（`e002_01`），最大 598 条（`e01E_01`），中位数 208 条；单场景均不超过 1,000 条，适合作为最小任务单元。
- `_table.cpk` 与 `_script_pac.cpk` 的关系：111 个“卷×场景”双文件中，108 个对话序列完全一致；3 个不一致均来自各卷的 `script_adv_e119_01`，且只差 1 行——第 328 行表格版为 `ライブ専用曲を作るってこと？　」`（末尾全角空格 U+3000），脚本版为 `ライブ専用曲を作るってこと？」`。这是源文本差异，不得修正 `ja`。
- 对话 `ja` 不含控制符/占位符（`%s`、`\n`、`@`、`$`、`[]` 等计数均为 0）；最长 29 字符，p99 为 21 字符。

## 5. 系统文本

### eboot_japanese_candidate
- 每卷 334 条，每卷唯一 286 条，全局唯一 290 条；三卷两两仅相差 2 条文本（共享 284 条）。
- 969/1,002 条含 CJK；其余为全角拉丁/符号 UI（如 `＞＞＞SKIP`、`ＤＬＣ`、`「%s」`）。
- 3 条含 `%s` 类占位符，9 条含 `＜`/`＞`，438 条含换行符。

### media_table
- 位置分两类：`app/PCSG*/media/*.bin` 每卷 408 条，三卷唯一文本集合相同（各 285 条）；`addcont/PCSG00422/*`（Vol.1 DLC）125 条、唯一 69 条。
- 全局 1,349 条位置、342 条唯一文本；423 条含真实换行（多为 `名称\n副标题` 结构）。

### trophy
- 每卷 72 条（`TROP.SFM` 69 + `TROPCONF.SFM` 3），奖杯组 ID 见上表。
- 可译字段为 `name`、`detail`、`title-name`、`title-detail`，每卷 66 条、全局 198 条、唯一 102 条；其中 32 条为英文曲名（如 `START:DASH!!`），按“保留原文，zh 填同值”处理。
- 技术字段 `npcommid`、`trophyset-version`、`parental-level` 每卷 6 条，不翻译。

### psf
- 78 条，可译为 `TITLE`/`STITLE` 共 13 条：Vol.1 9 条（含 7 个 DLC 标题）、Vol.2/Vol.3 各 2 条。
- 其余为 `CATEGORY`、`CONTENT_ID`、`TITLE_ID`、`VERSION`、`APP_VER`、`NP_COMMUNICATION_ID`、`PSP2_DISP_VER`、`PUBTOOLINFO`、`INSTALL_DIR_*` 等技术字段。

### xml
- 每卷 10 条、三卷完全相同；可译为 5 条/卷（`changeinfo.xml` 的 4 条更新说明 + `template.xml` 的 1 条宣传文案），全局 15 个位置、5 条唯一文本。
- 其余为图片/资源引用字段（`image`、`startup-image`、`background`、`target`），不翻译；译文必须保留 XML 标签结构。

### dlc_info
- 14 条（7 个 DLC 的 `title` + `description`），全部位于 `addcont/PCSG00422/`。

### 不译内容
- `name_table` 3,117 条：sprite/animation/texture 内部资源名，全部 ASCII。
- `eboot_other_candidate` 9,865 条：无 CJK 的二进制片段/噪声，无翻译价值。
- 空对话 5,352 条：`ja` 为空字符串，保持 `zh` 为空。

## 6. 可译范围汇总

| 口径 | 数值 |
| --- | ---: |
| 可译位置 | 41,315 |
| 唯一翻译单元（对话按说话人+文本计） | 5,022 |
| Vol.1 可译位置 / 唯一单元 | 13,869 / 4,978 |
| Vol.2 可译位置 / 唯一单元 | 13,723 / 4,900 |
| Vol.3 可译位置 / 唯一单元 | 13,723 / 4,900 |
| 不在范围位置 | 18,432 |

Vol.1 比 Vol.2/3 多 146 个位置：DLC 媒体表 125 + DLC 信息 14 + 额外 psf 标题 7。

## 7. 风险与未决事项

- 回插/封包工具链不在本仓库：CPK 解包封包、EBOOT 补丁、SFM/PSF 写回、XML 写回、DLC 打包方式均未验证。
- 对话文本框宽度与字节上限未实测；当前只能以日文最大 29 字符作为参考，需试点实机确认。
- 字体字形覆盖（中文标点、组合名间隔符）未验证；标准暂定保留 `「」『』` 以降低字形风险。
- 三卷对话完全相同是抓取语料的观测事实，可能源于三卷共享 ADV 脚本数据；Vol.2/3 复用译文仍须逐条按 `(scene, file, row, speaker_ja, ja)` 校验。
- `script_adv_e119_01` 的表格版/脚本版第 328 行源文本不同，成对译文一致性检查会跳过该行，需人工确认。

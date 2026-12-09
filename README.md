# PSV《ラブライブ！ School idol paradise》Vol.1–3 简体中文汉化工程

PSV《Love Live! School Idol Paradise》三部曲的文本汉化工程。仓库同时承载语料基线、数据契约、分卷分场景任务、校验工具与修改索引，目标是产出可回插、可复现、可多人协作的简体中文文本。

## 当前状态（2026-12-09）

- 工程初始化完成：语料清点、工具链、试点 TSV、Git 基线均已就绪。
- 译文进度：**0 / 41,315** 可译位置（0%），`all_text_ja_zh.json` 中 `zh` 全部为空。
- 下一步：完成试点场景 `script_adv_e00A_01` 的翻译与回填。回插/封包工具链尚未提供，实机验证暂不可执行。

## 目标作品

| 卷 | 游戏 ID | 标题 | 版本 | 奖杯组 |
| --- | --- | --- | --- | --- |
| Vol.1 Printemps | PCSG00422 | ラブライブ！ School idol paradise Vol.1 Printemps | 01.01（APP_VER 01.04） | NPWR06977_00 |
| Vol.2 BiBi | PCSG00423 | ラブライブ！ School idol paradise Vol.2 BiBi | 01.01（APP_VER 01.04） | NPWR06978_00 |
| Vol.3 lily white | PCSG00424 | ラブライブ！ School idol paradise Vol.3 lily white | 01.02（APP_VER 01.04） | NPWR06979_00 |

卷对应关系取自语料内 `app/*/sce_sys/param.sfo` 的 `TITLE`/`STITLE` 条目。

## 基线语料

- 文件：`all_text_ja_zh.json`（27,463,742 字节；JSON `version = 1`）。
- 规模：59,747 条记录、326 个来源路径、103 个来源文件 SHA-256。
- 源数据摘要：`040bb06d726a25c4739416181ae9eab4884410710d315ae344ca539ffd4f4695`（`analysis/source_digest.txt`）。
- 条目结构：`id` 全局唯一；`source` 保留来源路径与定位（entry/row/offset/key）及文件哈希；`ja` 与 `source` 只读；**只有 `zh` 可编辑**。

| kind | 总数 | 可译 | 说明 |
| --- | ---: | ---: | --- |
| dialogue | 30,615 | 25,263 | 1,784 条空 ja；4,137 条唯一文本 |
| speaker | 13,461 | 13,461 | 25 个唯一说话人 |
| eboot_japanese_candidate | 1,002 | 1,002 | UI 字符串，全局唯一 290 |
| eboot_other_candidate | 9,865 | 0 | 无 CJK 的二进制噪声 |
| media_table | 1,349 | 1,349 | 含 Vol.1 DLC 125 条 |
| psf | 78 | 13 | 仅 TITLE/STITLE |
| name_table | 3,117 | 0 | 全 ASCII 内部资源名 |
| xml | 30 | 15 | changeinfo + 1 条宣传文案 |
| trophy | 216 | 198 | 技术字段除外 |
| dlc_info | 14 | 14 | 7 个 DLC 的标题与说明 |

三项影响工作量的结构事实（证据见 `analysis/corpus_inventory.md`）：

1. 三卷对话逐场景完全一致：每卷 48 场景、10,205 个对话位置、8,421 条非空，跨卷序列差异 0 处。Vol.2/Vol.3 可按 `(scene, file, row, speaker_ja, ja)` 从 Vol.1 传播译文，但仍须逐条校验。
2. `_table.cpk` 与 `_script_pac.cpk` 双存储：37/48 场景同时存在两份；111 个“卷×场景”双文件中 108 个序列完全一致，唯一差异是各卷 `script_adv_e119_01` 第 328 行的尾部全角空格。
3. 全局唯一对话文本仅 4,137 条（按说话人计 4,231 个单元），其余为跨卷/双文件/场景内复用位置。

## 汉化范围

- 可译位置合计 **41,315**，唯一翻译单元约 **5,022**；不在范围 18,432。
- 范围定义与逐类数量见 `analysis/corpus_inventory.md` 与 `scripts/corpus_lib.py`。
- 英文曲名、`μ's`、编号类字符串按“保留原文，`zh` 填写同值”处理，保证回插时总有目标文本。

## 目录结构

```
.
├── all_text_ja_zh.json              # 单一事实来源（只读源字段，仅 zh 可写）
├── README.md
├── AGENTS.md                        # 工程规则与协作边界
├── MEMORY.md                        # 长期决策与技术记忆
├── localization_standards.md        # 翻译标准、术语、数据契约、验收
├── localization_project_plan.md     # 分阶段任务清单（勾选式）
├── localization_modification_index.md
├── analysis/
│   ├── corpus_inventory.md          # 语料清点与结构证据
│   ├── source_digest.txt            # 源数据不变量
│   └── scene_index.tsv              # 48 场景规模索引（自动生成）
├── scripts/
│   ├── corpus_lib.py
│   ├── inventory.py
│   ├── export_tsv.py
│   ├── apply_tsv.py
│   └── validate_corpus.py
├── tsv/                             # 场景/系统文本工作文件（跟踪）
└── tmp/                             # 临时文件（忽略）
```

## 贡献者快速开始

要求：Python 3.9+（仅标准库）。

```bash
python3 scripts/inventory.py                  # 查看语料统计
python3 scripts/validate_corpus.py            # 结构与源数据不变量校验

# 导出场景工作文件（试点：96 行，含 table/pac 双文件与说话人）
python3 scripts/export_tsv.py --volume PCSG00422 --scene script_adv_e00A_01

# 只编辑 TSV 的 zh 列，然后回填并校验
python3 scripts/apply_tsv.py tsv/PCSG00422/script_adv_e00A_01.tsv --dry-run
python3 scripts/apply_tsv.py tsv/PCSG00422/script_adv_e00A_01.tsv
python3 scripts/validate_corpus.py --strict
```

最终验收使用：

```bash
python3 scripts/validate_corpus.py --require-scope-complete --strict
```

## 工作流

1. 从计划中领取场景或系统文本任务，`export_tsv.py` 导出工作文件。
2. 只填写 `zh` 列；`id`、`ja`、`source`、`speaker_ja`、`voice`、`flag` 等列只读。
3. `apply_tsv.py` 回填（保护列逐项比对，`ja` 不一致立即中止）。
4. `validate_corpus.py` 校验结构、占位符、换行、XML 标签与 table/pac 成对一致性。
5. 更新 `localization_modification_index.md` 与计划勾选，提交并推送。

双文件场景的成对译文必须一致；Vol.2/Vol.3 传播须按完整定位键精确匹配，禁止仅按文本模糊复用。

## 已知未验证事项

- 回插/封包工具链：CPK 解包封包、EBOOT 补丁、SFM/PSF/XML 写回、DLC 打包均未提供。
- 文本容量：对话框宽度、字节上限、字体字形覆盖未实测；当前以日文最长 29 字符为参考。
- 三卷对话一致性可能源于共享脚本数据，复用策略须在试点实机后最终确认。
- `script_adv_e119_01` 双文件源文本存在 1 行差异，成对校验会跳过该行。

## 版权说明

本项目仅用于学习交流。游戏文本、素材与商标版权归原作者及发行方所有，仓库不包含游戏本体或运行镜像。

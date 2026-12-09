# 修改索引

记录已完成的翻译批次、决策与验证证据。未完成批次不得写入。

## 批次记录格式

| 字段 | 说明 |
| --- | --- |
| 批次 ID | `INIT-000` 为初始化；翻译批次用 `V1-01`、`SYS-01` 等，与计划任务 ID 对应 |
| 日期 | YYYY-MM-DD |
| 范围 | 卷 / 场景 / 系统文本类别；列出 TSV 路径 |
| 变更摘要 | 填写的位置数、唯一文本数、关键术语/声线决策、例外处理 |
| 验证证据 | `apply_tsv.py` 与 `validate_corpus.py` 的命令与结果；实机检查记录 |
| 提交 | commit hash |
| 状态 | 完成 / 部分完成 |

## 批次列表

| 批次 ID | 日期 | 范围 | 变更摘要 | 验证证据 | 提交 | 状态 |
| --- | --- | --- | --- | --- | --- | --- |
| INIT-000 | 2026-12-09 | 全库初始化 | 语料清点（59,747 条；可译 41,315；唯一单元约 5,022）；建立数据契约、工具链、48 场景计划与试点 TSV；无译文变更 | `python3 scripts/validate_corpus.py --strict`：0 error；`source_sha256 = 040bb06d…4695` | 初始化提交 | 完成 |
| P-01/V1-04 | 2026-12-09 | `PCSG00422 / script_adv_e00A_01` (`tsv/PCSG00422/script_adv_e00A_01.tsv`) | 102 个可译位置（58 对话 + 44 说话人），table/script_pac 成对一致 | `apply_tsv.py` 102 changed；`validate_corpus.py --strict`：0 error, 0 warning | 3f306b9 | 完成 |
| V1-01~48 | 2026-12-09 | `PCSG00422` 全部 48 场景 (`tsv/PCSG00422/*.tsv`) | 12,908 个可译位置（8,421 对话 + 4,487 说话人），含 `e119_01` 第 328 行双文件一致 | `apply_tsv.py` 12,806 changed；`validate_corpus.py --strict`：0 error, 0 warning | 9872221 | 完成 |
| SYS-01~13 | 2026-12-09 | Vol.1–3 全部系统文本 (`tsv/system/*.tsv`) | 2,591 个可译位置（eboot 1,002 + media_table 1,349 + trophy 198 + dlc_info 14 + xml 15 + psf 13）；共享部分从 Vol.1 精确传播，Vol.2/3 独有 44 行单独翻译 | `apply_tsv.py` 961+1,630 changed；`validate_corpus.py --strict`：0 error, 0 warning | 64723eb | 完成 |
| V2/V3-01~48 | 2026-12-09 | `PCSG00423` / `PCSG00424` 全部 48 场景 (`tsv/PCSG00423/*.tsv`, `tsv/PCSG00424/*.tsv`) | 25,816 个可译位置（每卷 8,421 对话 + 4,487 说话人），按完整键从 Vol.1 精确传播 | `apply_tsv.py` 25,816 changed；`validate_corpus.py --require-scope-complete --strict`：0 error, 0 warning（41,315/41,315） | 待提交 | 完成 |

## 决策记录

- 2026-12-09：Vol.1 Printemps 作为对话定稿卷，Vol.2/Vol.3 按完整定位键传播。
- 2026-12-09：只有 `zh` 可编辑；其余字段只读，写入必须经 `apply_tsv.py`。
- 2026-12-09：`name_table`、`eboot_other_candidate`、空对话不纳入翻译；技术字段不翻译。
- 2026-12-09：英文曲名/编号保留原文时 `zh` 填同值，避免回插空文本。
- 2026-12-09：对话标点暂保留 `「」『』`，待字体与实机验证后复核。
- 2026-12-09：说话人组合名暂用 `·` 连接，试点确认姓名板宽度后定稿。

## 例外与待确认

- `script_adv_e119_01` 第 328 行：表格版 `ja` 末尾含全角空格（U+3000），脚本版不含；成对校验跳过该行，翻译时两处均需人工确认。
- `夕の波` / `夜の波` / `昼の波`：角色/单元归属待确认，暂译“夕之波/夜之波/昼之波”。
- eboot 三卷各有 2 条独有文本，待逐条比对语义后确定译法。

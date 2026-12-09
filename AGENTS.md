# AGENTS.md - LLSIP Vol.1-3 Localization Project Guidelines

## 项目概览

本仓库是 PSV《ラブライブ！ School idol paradise》Vol.1 Printemps / Vol.2 BiBi / Vol.3 lily white（PCSG00422/423/424）的简体中文汉化工程。基线语料为 `all_text_ja_zh.json`，包含 59,747 条记录，其中可译位置 41,315 个。

先读：`README.md`（基线事实）、`analysis/corpus_inventory.md`（结构证据）、`localization_standards.md`（翻译与数据规范）、`localization_project_plan.md`（任务清单）。

## 语料是单一事实来源

- 所有译文只存在于 `all_text_ja_zh.json` 的 `zh` 字段；TSV 只是工作副本。
- 禁止手改 JSON。唯一允许的写入方式：`python3 scripts/apply_tsv.py <tsv...>`。
- 受保护字段：`id`、`kind`、`source`（含 path/entry/row/offset/key/sha256）、`ja`、`speaker_ja`、`voice`、`flag`。任何情况下不得修改、重排、补全或“修复”这些字段。
- 空 `ja` 的对话保持 `zh = ""`。
- 英文曲名、`μ's`、编号等无需翻译的文本，`zh` 填写与 `ja` 相同的值，不要留空。
- 不新增、删除或重命名字段；不改变条目顺序。

## 格式契约

- JSON：`json.dumps(ensure_ascii=False, indent=2)` + 末尾换行，可字节级复现原文件。
- 源数据不变量：`analysis/source_digest.txt` 中的 `source_sha256` 必须保持不变；`validate_corpus.py` 会校验。
- 文件编码 UTF-8；行尾 LF；禁止 BOM。

## 目录与文件管理

- `analysis/`：分析结论与证据，不存放草稿。
- `scripts/`：可复用工具，标准库 Python，保持确定性。
- `tsv/<volume>/<scene>.tsv`：对话场景工作文件；`tsv/system/<volume>_<kind>.tsv`：系统文本工作文件。两者均纳入版本控制。
- `tmp/`：临时导出、实验与草稿，全部忽略，不提交。
- 不提交游戏本体、密钥、凭据、账号信息或本机路径配置。

## 任务粒度与执行协议

1. 最小任务单元是一个场景（单卷）或一个系统文本类别（单卷）；本语料单场景最大 598 行，无需再拆。
2. 计划书维护勾选清单：`[ ]` 未完成，`[x]` 完成。只以证据打钩。
3. 完成一个任务必须同时满足：
   - TSV 中所有 `in_scope=1` 行的 `zh` 非空；
   - `apply_tsv.py` 成功；
   - `validate_corpus.py --strict` 无 error；
   - 成对（table/script_pac）译文一致（`e119_01` 第 328 行除外）；
   - 修改索引追加批次记录（范围、位置数、变更数、校验命令与结果）。
4. 完成即提交并推送（`git commit && git push`），不要积压多个批次。
5. 里程碑门禁：若用户指定“做完某阶段就停”，完成该阶段所有子任务、打钩、推送后必须停下等待指示。

## 复用规则

- Vol.1 为对话定稿卷。Vol.2/Vol.3 复用必须按完整键 `(scene, file, row, speaker_ja, ja)` 精确匹配，逐条写入并在目标位置重新校验；禁止仅按文本相似度复用。
- `_table.cpk` 与 `_script_pac.cpk` 成对位置：同 `(row, speaker_ja, ja)` 的两条记录必须使用相同译文。
- `script_adv_e119_01` 第 328 行源文本在两份文件中不同（表格版带尾部全角空格），不参与成对一致性检查，需人工确认两处译文。
- 系统文本跨卷复用（eboot、media_table、trophy、xml）同样按条目定位键校验后写入；eboot 三卷各有 2 条独有文本，不得盲拷。

## 校验命令

```bash
python3 scripts/inventory.py
python3 scripts/validate_corpus.py --strict
python3 scripts/validate_corpus.py --require-scope-complete --strict   # 终验
```

校验失败必须修复后重跑，不得跳过或放宽检查来“通过”。

## 语言与提交约定

- 文档、计划、索引、翻译讨论使用中文；代码、变量名、文件名、TSV 列名、commit message 使用英文。
- Commit message 使用英文，简洁描述批次，例如 `Translate PCSG00422 script_adv_e00A_01`.
- 每次提交前检查 `git status` 与 `git diff --stat`，确认只包含预期的 TSV、JSON、计划与索引变更。

## 安全与边界

- 不读取、不提交 `.env`、私钥、token、cookie 等敏感文件。
- 不执行破坏性 Git 操作（`reset --hard`、`clean -f`、force push）；不修改远端可见性与历史。
- 未经确认不覆盖他人未提交的工作。

## 最终汇报

汇报本次完成了哪些任务、验证命令与结果、未完成/阻塞项、是否更新 `MEMORY.md`。不要只报告“已处理若干文件”。

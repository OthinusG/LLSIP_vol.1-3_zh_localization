# MEMORY.md - LLSIP Vol.1-3 Localization Project Memory

最后更新：2026-12-09

## 工程事实（有证据）

- 作品：PSV《ラブライブ！ School idol paradise》Vol.1 Printemps (PCSG00422)、Vol.2 BiBi (PCSG00423)、Vol.3 lily white (PCSG00424)。卷映射证据来自 `app/*/sce_sys/param.sfo` 的 `TITLE`/`STITLE`。
- 版本：Vol.1 01.01 / Vol.2 01.01 / Vol.3 01.02；三卷 APP_VER 均为 01.04。奖杯组：NPWR06977_00 / NPWR06978_00 / NPWR06979_00。
- 基线语料：`all_text_ja_zh.json`，27,463,742 字节，`version = 1`，59,747 条，326 个来源路径，103 个来源文件 SHA-256。文件基线哈希 `2df1117884c849d15c7c86517f913736043ce9fa44054a2c0bf414144c68d879`。
- 源数据不变量：`source_sha256 = 040bb06d726a25c4739416181ae9eab4884410710d315ae344ca539ffd4f4695`（见 `analysis/source_digest.txt`）。该摘要覆盖 `id/kind/source/ja`，翻译写入 `zh` 后必须保持不变。
- JSON 可用 `json.dumps(ensure_ascii=False, indent=2)` + 末尾换行字节级复现；`apply_tsv.py` 依赖此格式。
- 对话：每卷 10,205 个位置（8,421 非空、1,784 空字符串）、48 场景；全局唯一文本 4,137，按 `(speaker, text)` 计 4,231；说话人 25 个。
- 三卷对话逐场景序列完全一致（跨卷差异 0 处，含说话人）；`table.cpk`/`script_pac.cpk` 双存储 108/111 个“卷×场景”完全一致。唯一例外：各卷 `script_adv_e119_01` 第 328 行，表格版比脚本版多一个尾部全角空格（U+3000）。
- 可译范围合计 41,315 个位置，唯一单元约 5,022；Vol.1/2/3 可译位置分别为 13,869 / 13,723 / 13,723。
- 系统文本：eboot_japanese_candidate 1,002（每卷 334，唯一 290，三卷两两差 2 条）；media_table 1,349（每卷 app 408，唯一集合相同 285；Vol.1 DLC 125/69）；trophy 216（每卷 72，可译 66）；psf 78（仅 TITLE/STITLE 13）；xml 30（可译 15，唯一 5）；dlc_info 14（Vol.1）。
- 排除项：`name_table` 3,117 全 ASCII；`eboot_other_candidate` 9,865 无 CJK；空对话 5,352。
- 对话 `ja` 不含 `%s`、`\n`、`@`、`$` 等控制符/占位符；最长 29 字符（p99 = 21）。系统文本中 eboot 有 3 条 `%s`、9 条 `＜＞`、438 条换行；media_table 423 条换行；xml 含 HTML 标签。

## 关键决策

- 翻译范围按 kind 与字段界定（见 `scripts/corpus_lib.py::in_translation_scope`）：英文曲名等保留文本时 `zh` 填同值，保证回插有值。
- Vol.1 Printemps 作为对话定稿卷；Vol.2/Vol.3 按 `(scene, file, row, speaker_ja, ja)` 精确传播并逐条校验。
- 数据修改只允许经 `apply_tsv.py`；`source`/`ja` 等字段绝对只读；不新增字段。
- 中文字体风险未知，标点暂定保留 `「」『』`，不强制转换为 “”；待试点实机与字体检查后复核。
- 说话人组合名（ことほのぱな 等）暂定用 `·` 连接中文名，`夕の波/夜の波/昼の波` 待确认；试点时验证姓名板宽度。
- 文档中文、代码与 commit 英文；任务以场景为单位，完成即提交推送。

## 未决问题

- 回插/封包工具链：CPK 解包封包、EBOOT 补丁、TROPHY.SFM/PSF/XML 写回、DLC 打包方式均未知。
- 文本容量：对话框宽度、字节上限、字体字形覆盖、换行规则未实测。
- 三卷共享对话的成因未证实（可能为共享脚本数据）；复用策略需实机确认。
- `e119_01` 双文件第 328 行源差异的处理（两处译文是否应完全一致）待试点确认。
- Vol.1 与 Vol.2/3 的 eboot 文本差异 2 条/卷的具体语义待逐条比对。

## 参考与基线记录

- 远端仓库：`https://github.com/OthinusG/LLSIP_vol.1-3_zh_localization`（公开）。初始化时已验证为空仓库（无 refs、无默认分支）。
- 初始提交：工程初始化（语料 + 文档 + 工具 + 试点 TSV）。
- 证据文件：`analysis/corpus_inventory.md`、`analysis/scene_index.tsv`、`analysis/source_digest.txt`。
- 参考工程：`OthinusG/grisaia_zh_localization`（目录组织、细粒度任务与完成即推的工作流）。

## 更新日志

- 2026-12-09：初始化工程；固化语料基线、源摘要、工具链、试点场景与 Git 基线。
- 2026-12-09：工具链冒烟测试通过（临时副本上 export→apply→validate，回填 6 个 zh 字段，源摘要不变，`--strict` 0 error）。

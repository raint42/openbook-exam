---
name: openbook-exam
description: "把课件/PDF 整理成开卷考试用的快速检索表和论述题答题手册，并输出可打印的 HTML/PDF。当用户需要准备开卷考试、做检索表、做答题手册、把 PDF/PPT 通读整理成大纲、或把笔记转成可打印文档时使用。适用场景：开卷考试、期末复习资料、检索表、答题手册、PDF 转大纲、PDF 转 HTML。Use for: open-book exam prep, cheat sheet, retrieval table, answer handbook, PDF-to-outline, notes-to-printable HTML."
license: MITNC-1.1
compatibility: macOS (OCR via Vision, zero install); Linux/Windows need self-provided OCR
metadata:
  version: 0.1.0
---

# OpenBook Exam Skill

把一门课的课件/PDF 变成三样东西：**快速检索表 + 论述题答题手册 + 可打印 HTML**，供开卷考试纸质查阅。

核心定位：检索表/手册是"骨架"（快速定位 + 组织回答的思路），不是"内容"（细节回原资料查）。

## 工作流（5 步，按顺序执行）

### 步骤 1：通读材料，确保无遗漏

1. 先 `ls` 列出工作目录材料，用 `pdfinfo` 查看每份 PDF 的页数/尺寸。
2. 有文字层 → `pdftotext -layout file.pdf out.txt` 提取。
3. 乱码或图片型 → 走下方「PDF 阅读与 OCR 兜底」。
4. 通读全文后，向用户汇报「内容地图」（章节/板块 + 一句话范围），确认无遗漏再进入下一步。

### 步骤 2：确认检索表标准（动笔前必做，这是关键决策点）

逐项与用户确认，得到答案后再写：

1. **粒度**：密集式（概念名+要点+关键细节）还是大纲式（线索式：概念｜人物｜演进线，只留关键词）
2. **页码**：纸质材料 → 标注页码；电子版 → 只做关键词
3. **关键词索引**：要 / 不要（按拼音，术语 → 定位）
4. **考点标记**：要 / 不要
5. **考试题型**：客观题为主 → 密集式检索表即可；**论述题为主 → 大纲式 + 关联/演进线 + 对比速查表 + 答题手册**

> 经验：步骤 2 不确认就动笔，极易返工（例如用户其实只要"估算页数"，别擅自去做完整转换）。

### 步骤 3：写检索表（一章/一节一写）

固定骨架：

```
标题 + 3 行使用说明
问题地图/总览（一页总览：主线问题 → 定位 → 关键人物）
主体（按材料原始顺序，分层：章节 → 主题 → 条目）
对比速查表（论述题高频"比较类"直接给对照表）
关键词索引（概念+人物，按拼音，术语 → 定位）
```

写作要求：
- 每章先再通读对应材料 → 出大纲（覆盖全部内容）→ 按步骤 2 确认的粒度成文。
- 大纲式条目格式：`概念：A｜B｜C`（名词竖线分隔）、`人物：康德（蓄水池）`（人名+极短标签）、`演进线：A → B → C`（箭头表逻辑）、`反例：牧羊人7只羊`（只留名字）。
- OCR 内容写入前**交叉校正术语**（防"合成菌群→合成国群"这类错），并提醒用户抽查关键人名/数字。

参考模板：`references/retrieval-template.md`；成品示例：`references/examples/` 下的检索表示例（可替换）。

### 步骤 4：写论述题答题手册（论述/应用题型才做）

- **通用答题框架**（万能链条）：定目标 → 选底盘/选立场 → 挖元件/概念 → 组装/论证 → 导入 → 优化 → 调控 → 表征 → 应用 → 拓展。题目问哪环就重点答哪环。
- **主题/技术体系速查**：每个主题写「定位 + 要点 + 案例 + 拓展角度」四行。
- **应用主线串讲**：2–3 条可直接套用的完整思路。
- **"超出课件"话术**：先点局限 → 再给改进方向（用材料已讲工具），用类比串联，强调工程化/方法论思维。

参考模板：`references/handbook-template.md`。

### 步骤 5：转可打印 HTML / PDF

- 用 `scripts/md2html.py` 出多版本：`python3 scripts/md2html.py 检索表.md [字号pt] [栏数1/2] [行距] [边距mm] -o 检索表.html`
- **减页四旋钮（按效果排序）**：双栏 > 字号 > 行距 > 边距。先出双栏 9–10pt 版给用户挑。
- 最终 PDF：浏览器打印（⌘P → 缩放/边距可实时看页数 → 存储为 PDF）。
- ⚠️ 本机无头 WebKit 直接出 PDF 分页不可靠（createPDF 只出 1 页、NSPrintOperation 空输出），不要走这条路；需要命令行稳定出 PDF 再考虑装 pandoc（须先经用户同意）。

---

## PDF 阅读与 OCR 兜底（内置，不依赖外部 skill）

- 正常：`pdfinfo`（页数）→ `pdftotext -layout`（提文本）
- 诊断乱码：`pdffonts file.pdf`——若 uni=yes 但中文仍是乱码，说明 ToUnicode 映射损坏，纯文本提取无解
- 乱码或图片型（提取文本为空）：
  ```bash
  pdftoppm -png -r 150 file.pdf _img/pg      # 渲染成图
  swift scripts/ocr_batch.swift _img/*.png > ocr.txt   # 批量中英 OCR
  ```
- OCR 仅支持 macOS（Vision 框架，`VNRecognizeTextRequest`，零安装）；Linux/Windows 无内置 OCR 兜底，需自备 OCR 工具。当前模型不支持读图时，OCR 是唯一可靠兜底。

## 关键经验（踩坑记录）

1. **先确认需求再动手**：估算/建议类问题先给结论，再问是否深入。
2. **乱码 PDF 直接 OCR**，别浪费时间研究编码还原。
3. **OCR 术语必须交叉校正**，否则会写出"合成国群"这类错。
4. **控制页数靠双栏**，给多版本 HTML 让用户自己挑，比反复调参高效。
5. 详见 `references/playbook.md`。

## 文件结构

```
openbook-exam/
├── SKILL.md
├── scripts/
│   ├── md2html.py        # md→可打印HTML（参数化字号/栏数/行距/边距）
│   └── ocr_batch.swift   # 批量中英OCR（仅 macOS，Vision）
└── references/
    ├── retrieval-template.md   # 检索表结构模板
    ├── handbook-template.md    # 答题手册模板
    ├── playbook.md             # 方法/经验/踩坑总结
    └── examples/
        └── 合成生物学检索表示例.md   # 成品示例（可替换）
```

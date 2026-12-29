# openbook-exam

把课程课件 / PDF 整理成开卷考试三件套：**检索表 + 答题手册 + 可打印 HTML**。

## 功能

- **快速检索表**：密集式（客观题）/ 大纲式（论述题）两种粒度，含问题地图、对比速查表、拼音索引
- **论述题答题手册**：通用答题框架 + 主题速查 + 应用主线串讲
- **可打印 HTML**：双栏、字号、行距、边距均可调，减页按需切换

## 用法

安装（Pi 或任何支持 Agent Skills 的工具）：

```bash
git clone git@github.com:raint42/openbook-exam.git ~/.pi/agent/skills/openbook-exam
```

重启或 `/reload` 后生效。触发词：开卷考试、检索表、答题手册、PDF 转大纲（或 `/skill:openbook-exam` 手动指定）。

工作流 5 步：通读材料 → 确认检索表标准 → 写检索表 → 写答题手册 → 转可打印 HTML。

## 依赖

- poppler：`brew install poppler` / `apt install poppler-utils`
- OCR 仅 macOS（Vision 框架，零安装）；Linux/Windows 需自备 OCR 工具

## License

[MITNC-1.1](LICENSE)（MIT + No Capture，源码可用协议）

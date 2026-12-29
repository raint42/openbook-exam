#!/usr/bin/env python3
"""极简 Markdown -> HTML 转换器（无第三方依赖）。

支持：标题(#~######)、无序列表(嵌套)、有序列表、引用块、粗体、行内代码、
    分隔线、markdown 表格、围栏代码块。

用法:
  python3 md2html.py input.md [字号pt] [栏数1/2] [行距] [边距mm] [-o out.html]
  不带 -o 时输出到 stdout。

示例:
  python3 md2html.py 检索表.md 9 2 1.25 10 -o 检索表_双栏9pt.html
"""
import sys, re, html, argparse

def inline(s):
    """转义 HTML，并把 **粗体**、`行内代码` 转为对应标签。"""
    s = html.escape(s)
    s = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', s)
    s = re.sub(r'`([^`]+)`', r'<code>\1</code>', s)
    return s

def _table(rows):
    """把连续 |...| 行转成 <table>。rows[0] 为表头，rows[1] 为分隔行。"""
    if len(rows) < 2:
        return '<p>' + inline(rows[0] if rows else '') + '</p>'
    def cells(r):
        r = r.strip()
        if r.endswith('|'):
            r = r[1:-1]
        return [inline(c.strip()) for c in r.split('|')]
    header = cells(rows[0])
    body = []
    for r in rows[2:]:
        if re.match(r'^\|[\s:\-|]+\|$', r):  # 跳过多余的分隔行
            continue
        body.append(cells(r))
    h = '<tr>' + ''.join(f'<th>{c}</th>' for c in header) + '</tr>'
    b = ''.join('<tr>' + ''.join(f'<td>{c}</td>' for c in row) + '</tr>' for row in body)
    return f'<table>{h}{b}</table>'

def _list(lines, i, ordered=False):
    """解析连续列表行，返回 (html 片段, 结束下标)。"""
    marker = r'(\d+\.|\-|\*|\+)\s+'
    out = []
    j = i
    n = len(lines)
    stack = []  # 记录当前已打开的各层 ul/ol 标签
    while j < n:
        m = re.match(r'^(\s*)' + marker + r'(.*)$', lines[j])
        if not m:
            break
        indent = len(m.group(1))
        level = indent // 2
        is_ordered = bool(re.match(r'\d+\.', m.group(2)))
        tag = 'ol' if is_ordered else 'ul'
        content = inline(m.group(3).strip())
        # 关闭多余的层级
        while len(stack) > level + 1:
            out.append(f'</{stack.pop()}>')
        # 打开新的层级
        while len(stack) < level + 1:
            out.append(f'<{tag}>')
            stack.append(tag)
        # 若当前层级标签类型变了，重开该层
        if stack and stack[-1] != tag:
            out.append(f'</{stack.pop()}>')
            out.append(f'<{tag}>')
            stack.append(tag)
        out.append(f'<li>{content}</li>')
        j += 1
    while stack:
        out.append(f'</{stack.pop()}>')
    return ''.join(out), j

def convert(text):
    lines = text.split('\n')
    out = []
    i = 0
    n = len(lines)
    in_code = False
    code_buf = []
    while i < n:
        line = lines[i]
        stripped = line.strip()
        # 围栏代码块 ``` 或 ~~~
        if stripped.startswith('```') or stripped.startswith('~~~'):
            if not in_code:
                in_code = True
                code_buf = []
            else:
                in_code = False
                out.append('<pre><code>' + html.escape('\n'.join(code_buf)) + '</code></pre>')
            i += 1
            continue
        if in_code:
            code_buf.append(line)
            i += 1
            continue
        # 标题
        m = re.match(r'^(#{1,6})\s+(.*)$', line)
        if m:
            lv = len(m.group(1))
            out.append(f'<h{lv}>{inline(m.group(2))}</h{lv}>')
            i += 1
            continue
        # 水平线
        if re.match(r'^\s*([-*_])\s*(\1\s*){2,}$', line):
            out.append('<hr/>')
            i += 1
            continue
        # 表格
        if stripped.startswith('|'):
            rows = []
            while i < n and lines[i].strip().startswith('|'):
                rows.append(lines[i].strip())
                i += 1
            out.append(_table(rows))
            continue
        # 引用块
        if line.lstrip().startswith('>'):
            buf = []
            while i < n and lines[i].lstrip().startswith('>'):
                buf.append(inline(lines[i].lstrip()[1:].strip()))
                i += 1
            out.append('<blockquote>' + '<br/>'.join(buf) + '</blockquote>')
            continue
        # 列表（无序或有序）
        m = re.match(r'^\s*(\d+\.|\-|\*|\+)\s+', line)
        if m:
            frag, j = _list(lines, i)
            out.append(frag)
            i = j
            continue
        # 空行
        if stripped == '':
            out.append('')
            i += 1
            continue
        # 普通段落
        out.append(f'<p>{inline(stripped)}</p>')
        i += 1
    if in_code:  # 未闭合代码块
        out.append('<pre><code>' + html.escape('\n'.join(code_buf)) + '</code></pre>')
    return '\n'.join(out)

def main():
    p = argparse.ArgumentParser(description='极简 Markdown -> HTML（可打印 A4）')
    p.add_argument('input', help='输入的 .md 文件')
    p.add_argument('font', nargs='?', default='10', help='正文字号(pt)，默认 10')
    p.add_argument('cols', nargs='?', default='1', help='栏数 1 或 2，默认 1')
    p.add_argument('lh', nargs='?', default='1.4', help='行距，默认 1.4')
    p.add_argument('margin', nargs='?', default='11', help='页边距(mm)，默认 11')
    p.add_argument('-o', '--output', default=None, help='输出文件（默认 stdout）')
    args = p.parse_args()

    try:
        font = float(args.font)
        cols = int(args.cols)
        lh = float(args.lh)
        mg = float(args.margin)
    except ValueError:
        sys.exit('错误：字号/栏数/行距/边距必须是数字')
    if cols not in (1, 2):
        sys.exit('错误：栏数只能是 1 或 2')
    if not (5 <= font <= 40):
        sys.exit('错误：字号应在 5–40pt 之间')

    with open(args.input, encoding='utf-8') as f:
        text = f.read()
    body = convert(text)
    col_css = "column-count: 2; column-gap: 5mm; column-fill: auto;" if cols == 2 else ""
    doc = f"""<!DOCTYPE html>
<html><head><meta charset="utf-8"><style>
@page {{ size: A4; margin: {mg}mm {mg}mm; }}
body {{ font-family: "PingFang SC", "Noto Sans CJK SC", "Source Han Sans SC", "Microsoft YaHei", "Songti SC", sans-serif; font-size: {font}pt; line-height: {lh}; margin: 0; {col_css} }}
h1 {{ font-size: {font*1.45:.1f}pt; }}
h2 {{ font-size: {font*1.2:.1f}pt; border-bottom: 1px solid #999; padding-bottom: 1px; margin: 8px 0 4px; }}
h3 {{ font-size: {font*1.08:.1f}pt; margin: 6px 0 2px; }}
h4 {{ font-size: {font:.1f}pt; margin: 5px 0 2px; }}
ul, ol {{ margin: 1px 0 3px 0; padding-left: 16px; }}
li {{ margin: 0.5px 0; }}
blockquote {{ color: #444; border-left: 3px solid #bbb; margin: 3px 0; padding-left: 7px; }}
code {{ background: #f4f4f4; padding: 0 2px; }}
pre {{ background: #f4f4f4; padding: 4px 6px; font-size: {font*0.9:.1f}pt; white-space: pre-wrap; }}
hr {{ border: none; border-top: 1px solid #ccc; margin: 4px 0; }}
table {{ border-collapse: collapse; width: 100%; margin: 3px 0; font-size: {font*0.92:.1f}pt; }}
th, td {{ border: 1px solid #aaa; padding: 2px 4px; text-align: left; vertical-align: top; }}
th {{ background: #eee; }}
</style></head><body>
{body}
</body></html>"""
    if args.output:
        with open(args.output, 'w', encoding='utf-8') as f:
            f.write(doc)
    else:
        print(doc)

if __name__ == '__main__':
    main()

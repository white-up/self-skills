#!/usr/bin/env python3
"""
将 Markdown 转换为 TAPD Cherry Editor HTML 格式

用法:
  python3 tapd_md2cherry.py input.md output.html
  python3 tapd_md2cherry.py input.md  # 输出到标准输出
  cat input.md | python3 tapd_md2cherry.py  # 从标准输入读取

输出格式符合 TAPD Cherry Editor 的 HTML 结构，可直接通过 API 提交。
"""

import sys
import re
import html


def escape_html(text):
    """转义 HTML 特殊字符"""
    return html.escape(text, quote=False)


def generate_id(title):
    """生成标题的 URL 编码 ID"""
    # URL 编码中文
    import urllib.parse
    return urllib.parse.quote(title, safe='')


def parse_table(lines):
    """解析 markdown 表格"""
    result = []
    for i, line in enumerate(lines):
        cells = [cell.strip() for cell in line.split('|')]
        # 移除首尾空元素
        if cells and cells[0] == '':
            cells = cells[1:]
        if cells and cells[-1] == '':
            cells = cells[:-1]
        
        if i == 0:
            # 表头
            th_cells = ''.join(f'<th>{escape_html(c)}</th>' for c in cells)
            result.append(f'<thead><tr>{th_cells}</tr></thead>')
        elif re.match(r'^[\s|:-]+$', line):
            # 分隔行，跳过
            continue
        else:
            # 数据行
            td_cells = ''.join(f'<td>{escape_html(c)}</td>' for c in cells)
            result.append(f'<tr>{td_cells}</tr>')
    
    return '<tbody>' + ''.join(result) + '</tbody>'


def md_to_cherry_html(md_content):
    """将 Markdown 转换为 Cherry Editor HTML 格式"""
    lines = md_content.split('\n')
    html_parts = []
    i = 0
    
    # 外层包裹 div
    html_parts.append('<div data-inline-code-theme="red" data-code-block-theme="default">')
    
    while i < len(lines):
        line = lines[i]
        
        # 空行
        if not line.strip():
            i += 1
            continue
        
        # 标题 h1-h6
        h_match = re.match(r'^^(#+)\s+(.+)$', line)
        if h_match:
            level = len(h_match.group(1))
            title = h_match.group(2).strip()
            title_id = generate_id(title)
            tag = f'h{level}'
            # 处理标题中的加粗和代码
            title_html = process_inline(title)
            html_parts.append(f'<{tag} data-lines="1" id="{title_id}"><a href="#{title_id}" class="anchor" target="_blank"></a>{title_html}</{tag}>')
            i += 1
            continue
        
        # 代码块
        if line.startswith('```'):
            lang = line[3:].strip() or 'text'
            code_lines = []
            i += 1
            while i < len(lines) and not lines[i].startswith('```'):
                code_lines.append(lines[i])
                i += 1
            i += 1  # 跳过结束的 ```
            code = escape_html('\n'.join(code_lines))
            html_parts.append(f'<pre><code class="language-{lang}">{code}</code></pre>')
            continue
        
        # 表格
        if '|' in line and i + 1 < len(lines) and re.match(r'^[\s|:-]+$', lines[i + 1]):
            table_lines = []
            while i < len(lines) and '|' in lines[i]:
                table_lines.append(lines[i])
                i += 1
            table_body = parse_table(table_lines)
            html_parts.append(f'<div class="cherry-table-container" data-lines="{len(table_lines)}"><table class="cherry-table">{table_body}</table></div>')
            continue
        
        # 无序列表
        if re.match(r'^[-*+]\s+', line):
            list_items = []
            while i < len(lines) and re.match(r'^[-*+]\s+', lines[i]):
                item_text = re.sub(r'^[-*+]\s+', '', lines[i])
                # 处理嵌套内容
                item_html = process_inline(item_text)
                list_items.append(f'<li class="cherry-list-item"><p>{item_html}</p></li>')
                i += 1
            html_parts.append(f'<ul class="cherry-list__default" data-lines="{len(list_items)}">{"".join(list_items)}</ul>')
            continue
        
        # 有序列表
        if re.match(r'^\d+\.\s+', line):
            list_items = []
            start_num = re.match(r'^(\d+)\.\s+', line).group(1)
            while i < len(lines) and re.match(r'^\d+\.\s+', lines[i]):
                item_text = re.sub(r'^\d+\.\s+', '', lines[i])
                item_html = process_inline(item_text)
                list_items.append(f'<li class="cherry-list-item"><p>{item_html}</p></li>')
                i += 1
            html_parts.append(f'<ol class="cherry-list__default" start="{start_num}" data-lines="{len(list_items)}">{"".join(list_items)}</ol>')
            continue
        
        # 引用块
        if line.startswith('>'):
            quote_lines = []
            while i < len(lines) and lines[i].startswith('>'):
                quote_text = lines[i][1:].strip()
                quote_html = process_inline(quote_text)
                quote_lines.append(quote_html)
                i += 1
            html_parts.append(f'<blockquote data-lines="{len(quote_lines)}">{"".join(quote_lines)}</blockquote>')
            continue
        
        # 分隔线
        if re.match(r'^^[-*_]{3,}$', line):
            html_parts.append('<hr>')
            i += 1
            continue
        
        # 普通段落
        para_lines = []
        while i < len(lines) and lines[i].strip() and not any([
            lines[i].startswith('#'),
            lines[i].startswith('```'),
            lines[i].startswith('>'),
            re.match(r'^[-*+]\s+', lines[i]),
            re.match(r'^\d+\.\s+', lines[i]),
            re.match(r'^[-*_]{3,}$', lines[i]),
            '|' in lines[i] and i + 1 < len(lines) and re.match(r'^[\s|:-]+$', lines[i + 1])
        ]):
            para_lines.append(lines[i])
            i += 1
        
        if para_lines:
            para_html = process_inline(' '.join(para_lines))
            html_parts.append(f'<p data-lines="{len(para_lines)}" data-type="p">{para_html}</p>')
    
    html_parts.append('</div>')
    return '\n'.join(html_parts)


def process_inline(text):
    """处理行内元素：加粗、斜体、代码、链接"""
    result = text
    
    # 行内代码 `code`
    result = re.sub(r'`([^`]+)`', r'<code>\1</code>', result)
    
    # 加粗 **text** 或 __text__
    result = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', result)
    result = re.sub(r'__(.+?)__', r'<strong>\1</strong>', result)
    
    # 斜体 *text* 或 _text_
    result = re.sub(r'\*(.+?)\*', r'<em>\1</em>', result)
    result = re.sub(r'_(.+?)_', r'<em>\1</em>', result)
    
    # 链接 [text](url)
    result = re.sub(r'\[([^\]]+)\]\(([^\)]+)\)', r'<a href="\2" target="_blank">\1</a>', result)
    
    # 转义 HTML 特殊字符（但保留已处理的标签）
    # 这里需要更精细的处理，暂时跳过全局转义
    
    return result


def main():
    if len(sys.argv) >= 2:
        input_file = sys.argv[1]
        with open(input_file, 'r', encoding='utf-8') as f:
            md_content = f.read()
    elif not sys.stdin.isatty():
        md_content = sys.stdin.read()
    else:
        print(__doc__)
        sys.exit(1)
    
    html_result = md_to_cherry_html(md_content)
    
    if len(sys.argv) >= 3:
        output_file = sys.argv[2]
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(html_result)
        print(f"已写入: {output_file}")
    else:
        print(html_result)


if __name__ == '__main__':
    main()
# 语雀 URL 解析

## 1. 常见 URL 格式

语雀文档常见格式：

```text
https://<subdomain>.yuque.com/<user>/<book>/<doc>
```

例如：

```text
https://cloudbg.yuque.com/staff-dg3mit/koqnxx/fvsulvualqie903u
```

可解析为：

- `namespace = "staff-dg3mit/koqnxx"`
- `doc_slug = "fvsulvualqie903u"`

## 2. 推荐解析结果

从 URL 至少整理出：

- `host`
- `user`
- `book`
- `namespace`
- `doc_slug`

## 3. 示例解析逻辑

```python
import re

def parse_yuque_url(url: str):
    pattern = r"https?://[^/]+\\.yuque\\.com/([^/]+)/([^/]+)/([^/?#]+)"
    match = re.match(pattern, url)
    if not match:
        return None
    user, book, doc_slug = match.groups()
    return {
        "user": user,
        "book": book,
        "namespace": f"{user}/{book}",
        "doc_slug": doc_slug,
    }
```

## 4. 解析后的下一步

URL 解析成功后，不代表文档已读取成功。

下一步仍然应调用：

- `yuque_get_doc repo_id="<namespace>" doc_id="<doc_slug>"`

## 5. 失败处理

如果 URL 无法解析：

- 明确说明链接格式不符合预期
- 不要猜测 `namespace` 或 `doc_slug`
- 返回原始 URL 供上游人工确认

# 知识库路径约定

## 默认路径

如果宿主项目没有提供统一配置，可以把 `${MING_KB_ROOT:-$HOME/Documents/Obsidian Vault/wiki}` 视为当前默认知识库根目录。

## 推荐配置方式

优先使用宿主项目自己的知识库配置，不要把路径硬编码到技能正文里。

如果你使用本单一技能目录版，优先读取技能目录自带的：

- `assets/knowledge-base.toml`

如果宿主项目需要外部配置，也可以参考：

```toml
[kb]
vault_root = "${MING_KB_ROOT:-$HOME/Documents/Obsidian Vault/wiki}"

[folders]
inbox = "0_inbox"
atomic = "1_atomic"
topic = "2_topic"
reference = "3_reference"
archive = "4_archive"
meta = "_meta"
```

如果宿主项目没有这个文件，也可以直接由用户提供知识库根目录。

在当前项目中，还应额外理解：

- Obsidian vault 名称：`${MING_OBSIDIAN_VAULT:-Obsidian Vault}`
- Obsidian vault 根路径：`${MING_KB_ROOT:-$HOME/Documents/Obsidian Vault}`
- 知识库根目录：`${MING_KB_ROOT:-$HOME/Documents/Obsidian Vault/wiki}`

因此 CLI 调用应使用：

- `vault="${MING_OBSIDIAN_VAULT:-Obsidian Vault}"`
- `path="wiki/..."`

## 目录约定

- `0_inbox/`：原始输入和待整理内容
- `1_atomic/`：最小可复用知识单元
- `2_topic/`：主题级聚合
- `3_reference/`：资料摘要和出处
- `4_archive/`：归档或旧内容
- `_meta/`：模板、索引、提案等元信息

## 读取优先级

优先读正式层：

1. `1_atomic/`
2. `2_topic/`
3. `3_reference/`
4. `0_inbox/`

## 输出建议

整理结果时，建议至少包含：

- 相关文件
- 已知结论
- 冲突点
- 缺失信息
- 后续阅读建议

## CLI 调用约束

- 如果已安装并启用 `obsidian-cli`，优先通过 CLI 读取和搜索
- 调用时优先显式指定 `vault=`
- 如果能确定精确路径，优先使用 `path=`
- 不要依赖“当前激活文件”或“当前焦点 vault”这种隐式上下文

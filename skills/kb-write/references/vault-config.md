# 知识库路径约定

## 目标

说明 `kb-write` 在创建 inbox 条目前如何确定目标知识库路径。

## 路径解析顺序

1. 优先读取宿主项目已有配置。
2. 如果配置里已定义知识库根目录，就使用该目录。
3. 如果没有配置，再使用用户明确给出的路径。
4. 如果仍然没有，再回退到 `${MING_KB_ROOT:-$HOME/Documents/Obsidian Vault/wiki}`。

## 推荐配置示例

如果你使用本单一技能目录版，优先读取技能目录自带的：

- `assets/knowledge-base.toml`

如果宿主项目需要外部配置，可参考：

```toml
[kb]
vault_root = "${MING_KB_ROOT:-$HOME/Documents/Obsidian Vault/wiki}"

[folders]
inbox = "0_inbox"
```

当前项目额外存在一层映射：

- Obsidian vault：`${MING_OBSIDIAN_VAULT:-Obsidian Vault}`
- 知识库子目录：`wiki/`

因此通过 CLI 写入 inbox 时，实际目标路径应为：

- `path="wiki/0_inbox/<文件>.md"`

## 写入规则

- 写入前先明确最终路径。
- 最终写入位置必须位于 `0_inbox/` 内。
- 该技能不得自行推导或创建正式层路径。
- 如果已安装并启用 `obsidian-cli`，优先通过 CLI 创建或追加内容。
- 如果输入是网页，优先先用 `defuddle` 清洗后再写入。

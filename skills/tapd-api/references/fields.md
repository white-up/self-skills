# URL 格式速查

| 类型 | URL 格式 |
|------|----------|
| 需求 | `{base}/{ws}/prong/stories/view/{id}` |
| 任务 | `{base}/{ws}/prong/tasks/view/{id}` |
| 缺陷 | `{base}/{ws}/bugtrace/bugs/view/{id}` |
| 迭代 | `{base}/{ws}/prong/iterations/card_view/{id}` |
| Wiki | `{base}/{ws}/markdown_wikis/show/#{id}` |
| 测试用例 | `{base}/{ws}/sparrow/tcase/view/{id}` |

生成链接：`tapd_link.sh <workspace_id> <type> <id>`

## ID 转换规则

- 9位以下短ID自动转为长ID
- 云环境前缀：`11`
- 私有化前缀：`10`
- 格式：`{前缀}{workspace_id}{补齐9位}`

## 自定义字段

格式：`custom_field_xxx`, `custom_plan_field_xxx`

查询：`tapd_fields_info.sh <workspace_id>`
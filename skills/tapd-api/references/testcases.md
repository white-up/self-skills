# 测试用例批量创建

## JSON 格式

```json
[
  {"name":"用例1","precondition":"前置","steps":"步骤","expectation":"预期","priority":"High"},
  {"name":"用例2","steps":"步骤","expectation":"预期"}
]
```

## 字段

| 字段 | 必填 | 说明 |
|------|------|------|
| name | 是 | 用例名称 |
| precondition | 否 | 前置条件 |
| steps | 否 | 测试步骤 |
| expectation | 否 | 预期结果 |
| priority | 否 | High/Middle/Low |

## 命令

```bash
tapd_create_testcases.sh <workspace_id> <json_file>
# 每次最多200条
```
# 迭代操作

## 常用命令

```bash
# 查询
tapd_iterations.sh <workspace_id> [id=... name=%...% status=open|done]

# 创建
tapd_create_iteration.sh <workspace_id> <名称> <开始日期> <结束日期> [创建人]
# 日期格式: YYYY-MM-DD

# 查询迭代下的需求
tapd_stories.sh <workspace_id> iteration_id=<迭代ID>
```

## 示例

```bash
tapd_iterations.sh 123456 status=open
tapd_create_iteration.sh 123456 "Sprint 1" 2024-01-01 2024-01-15 张三
tapd_stories.sh 123456 iteration_id=1123456789001
```
# 需求/任务/缺陷 通用操作

## 查询参数

| 参数 | 需求/任务 | 缺陷 | 说明 |
|------|----------|------|------|
| `id` | ✓ | ✓ | 指定ID，支持逗号分隔多个 |
| `name`/`title` | name | title | 标题模糊搜索，用 `%关键词%` |
| `status` | ✓ | ✓ | 状态过滤（英文枚举值） |
| `owner`/`current_owner` | owner | current_owner | 处理人 |
| `priority` | ✓ | ✓ | 优先级 |
| `iteration_id` | ✓ | ✓ | 迭代ID |
| `limit` | ✓ | ✓ | 返回数量，默认10 |
| `fields` | ✓ | - | 返回字段，逗号分隔 |

## 创建参数

| 参数 | 需求 | 缺陷 | 任务 | 说明 |
|------|------|------|------|------|
| `name`/`title` | name | title | name | 标题（必填） |
| `description` | ✓ | ✓ | ✓ | 描述（Markdown） |
| `owner`/`current_owner` | owner | current_owner | owner | 处理人 |
| `priority` | ✓ | ✓ | ✓ | 优先级 |
| `iteration_id` | ✓ | ✓ | ✓ | 关联迭代 |
| `category_id` | ✓ | - | - | 需求分类 |
| `severity` | - | ✓ | - | 严重程度（缺陷专用） |
| `reporter` | - | ✓ | - | 报告人（缺陷专用） |

## 更新参数

| 参数 | 说明 |
|------|------|
| `status` | 新状态（英文枚举） |
| `owner`/`current_owner` | 新处理人 |
| `current_user` | **必填**，操作人 |

## 示例

```bash
# 查询
tapd_stories.sh 123456 status=open owner=张三 limit=20
tapd_bugs.sh 123456 priority=high severity=serious
tapd_tasks.sh 123456 status=progressing

# 创建
tapd_create_story.sh 123456 "登录功能" owner=张三 priority=High
tapd_create_bug.sh 123456 "页面报错" priority=high severity=serious current_owner=张三

# 更新（current_user必填）
tapd_update_story.sh 123456 1123456789001 status=done current_user=张三
```
# 枚举值速查

## 需求优先级

| 值 | 中文 |
|---|------|
| High | 高 |
| Middle | 中 |
| Low | 低 |
| Nice To Have | 无关紧要 |

## 缺陷优先级

| 值 | 中文 |
|---|------|
| urgent | 紧急 |
| high | 高 |
| medium | 中 |
| low | 低 |
| insignificant | 无关紧要 |

## 缺陷严重程度

| 值 | 中文 |
|---|------|
| fatal | 致命 |
| serious | 严重 |
| normal | 一般 |
| prompt | 提示 |
| advice | 建议 |

## 任务状态

| 值 | 中文 |
|---|------|
| open | 未开始 |
| progressing | 进行中 |
| done | 已完成 |

## 迭代状态

| 值 | 中文 |
|---|------|
| open | 开启 |
| done | 已关闭 |

## 字段查询

```bash
tapd_fields_info.sh <workspace_id>  # 字段+可选值
tapd_fields_label.sh <workspace_id> # 中英文对照
tapd_workflow.sh <workspace_id> story|bug  # 状态映射
tapd_transitions.sh <workspace_id> story|bug  # 可流转状态
tapd_last_steps.sh <workspace_id> story|bug  # 结束状态
```
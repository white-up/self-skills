# 时间线剧本

## 目标

帮助 LLM 和人类一起回答两类问题：

- 最近发生了什么
- 某个主题是怎么一步步形成的

## 推荐日志文件

推荐在知识库中维护：

- `_meta/index.md`
- `_meta/log.md`

建议：

- `index.md` 负责内容索引
- `log.md` 负责时间顺序记录

## 推荐日志格式

建议每条日志使用一致前缀，便于搜索和后续自动化：

```markdown
## [2026-05-11] write | 合同临时关系方案
- type: inbox
- path: wiki/0_inbox/合同临时关系方案.md
- note: 从一次需求讨论中提取
```

或：

```markdown
## [2026-05-11] curate | 合同临时关系 topic 提案
- path: wiki/_meta/proposals/2026-05-11-contract-topic/proposal.md
- note: 从 3 条 inbox 归并
```

## 时间线来源优先级

1. `_meta/log.md`
2. `_meta/proposals/`
3. `0_inbox/`
4. frontmatter 时间字段
5. 文件系统时间

前两类是显式记录，后两类通常只是推断来源。

## 回退策略

如果没有 `_meta/log.md`：

- 明确说明“缺少显式时间线日志”
- 使用近期 proposal、inbox 和文件时间拼出近似时间线
- 给出建议补记的时间线节点

## 适合输出的视图

- 最近 7 / 30 天活动清单
- 某个主题的演化轨迹
- 最近未闭环事项
- 近期 ingest / curate / check 分布

---
name: tapd-api
description: TAPD API 技能 - 通过命令行脚本操作腾讯敏捷研发管理平台，管理需求、缺陷、任务、迭代等
---

# TAPD API 技能

## 认证配置

```bash
# 推荐: Bearer Token（脚本会自动识别这几个名字）
export TAPD_ACCESS_TOKEN="你的个人令牌"
# 或
export TAPD_TOKEN="你的个人令牌"
# 或
export TAPD_PERSONAL_ACCESS_TOKEN="你的个人令牌"

# 兼容: API 账号 + API 密钥
export TAPD_API_USER="API账号"
export TAPD_API_PASSWORD="API密钥"
```

认证策略：

- 所有脚本优先使用 `--token`
- 若未显式传入，会自动尝试 `TAPD_ACCESS_TOKEN`、`TAPD_TOKEN`、`TAPD_PERSONAL_ACCESS_TOKEN`
- 若仍未命中，会继续尝试 `TAPD_API_USER + TAPD_API_PASSWORD`
- 若当前进程没有这些变量，会再尝试从 shell 环境读取一次，包含 login shell 和 interactive shell
- 排障可执行：`scripts/tapd_auth.sh doctor`
- 若 `echo $TAPD_ACCESS_TOKEN` 在你本地终端有值，但脚本仍拿不到，说明当前工具进程没有继承该环境；此时应提示用户把变量配置到启动环境里，或写入 `~/.zshrc` / `~/.zprofile` 后重开会话

不要一上来就说“没有 tapd token”。
先执行一次 `scripts/tapd_auth.sh doctor` 或直接跑目标脚本；只有 doctor 明确显示凭据都不可用时，才能反馈“当前环境没有拿到 TAPD 凭据”。

## 脚本速查表

> 使用 `脚本名 --help` 查看详细参数。脚本位于 `scripts/` 目录。

|| 功能 | 脚本 | 用法 | 验证状态 ||
||------|------|------|----------||
|| **项目管理** | `tapd_projects.sh` | `[用户昵称]` | ✅ 已验证 ||
|| **需求查询** | `tapd_stories.sh` | `<workspace_id> [id=... name=... status=... owner=...]` | ✅ 已验证 ||
|| **创建需求** | `tapd_create_story.sh` | `<workspace_id> <标题> [owner=... priority=...]` | ✅ 已验证 ||
|| **创建子需求** | `tapd_create_substory.sh` | `<父需求短ID> <标题> [type=tec|biz owner=...]` | ✅ 已验证 ||
|| **更新需求** | `tapd_update_story.sh` | `<workspace_id> <story_id> [status=... current_user=必填]` | ✅ 已验证 ||
| **缺陷查询** | `tapd_bugs.sh` | `<workspace_id> [id=... status=... priority=...]` | ⏳ 待验证 |
| **创建缺陷** | `tapd_create_bug.sh` | `<workspace_id> <标题> [priority=... severity=...]` | ⏳ 待验证 |
| **任务查询** | `tapd_tasks.sh` | `<workspace_id> [status=open/progressing/done]` | ⏳ 待验证 |
| **迭代查询** | `tapd_iterations.sh` | `<workspace_id> [status=open/done]` | ⏳ 待验证 |
| **创建迭代** | `tapd_create_iteration.sh` | `<workspace_id> <名称> <开始日期> <结束日期> [创建人]` | ⏳ 待验证 |
| **工作流状态** | `tapd_workflow.sh` | `<workspace_id> story\|bug` | ⏳ 待验证 |
| **状态流转** | `tapd_transitions.sh` | `<workspace_id> story\|bug` | ⏳ 待验证 |
| **结束状态** | `tapd_last_steps.sh` | `<workspace_id> story\|bug` | ⏳ 待验证 |
| **字段信息** | `tapd_fields_info.sh` | `<workspace_id>` | ⏳ 待验证 |
| **字段对照** | `tapd_fields_label.sh` | `<workspace_id>` | ⏳ 待验证 |
| **需求类别** | `tapd_categories.sh` | `<workspace_id>` | ⏳ 待验证 |
| **附件列表** | `tapd_attachments.sh` | `<workspace_id> <entity_id> [story\|bug\|task]` | ⏳ 待验证 |
| **附件下载** | `tapd_attachment_download.sh` | `<workspace_id> <attachment_id>` | ⏳ 待验证 |
| **图片链接** | `tapd_image.sh` | `<workspace_id> <image_path>` | ⏳ 待验证 |
| **关联缺陷** | `tapd_related_bugs.sh` | `<workspace_id> <story_id>` | ⏳ 待验证 |
| **添加关联** | `tapd_add_relation.sh` | `<workspace_id> <type1> <id1> <type2> <id2>` | ⏳ 待验证 |
| **添加评论** | `tapd_comment.sh` | `<workspace_id> <id> <内容> <作者>` | ⏳ 待验证 |
| **待办事项** | `tapd_todo.sh` | `<workspace_id> story\|bug\|task [limit]` | ✅ 已验证 |
| **测试用例** | `tapd_create_testcases.sh` | `<workspace_id> <json_file>` | ⏳ 待验证 |
||| **生成链接** | `tapd_link.sh` | `<workspace_id> <type> <id>` | ⏳ 待验证 ||
||| **Markdown 转换** | `tapd_md2cherry.py` | `<input.md> [output.html]` - Markdown 转 Cherry HTML | ✅ 已验证 ||
||| **通用API** | `tapd_api.sh` | `GET/POST <endpoint> [参数...]` | ✅ 已验证 ||

## 重要说明

- **ID处理**: 9位以下短ID自动转为长ID（前缀`114820002300` + 短ID），支持逗号分隔多个ID
  - 示例: `id=1080409` 自动转为 `id=1148200023001080409`
  - 示例: `id=1080409,1080702` 自动转为 `id=1148200023001080409,1148200023001080702`
- **参数格式**: 使用 `key=value` 格式，**不要**使用 `--key=value` 格式（会导致参数不被识别）
- **需求类型**: 创建时指定 `workitem_type_id` 参数可以创建不同类型的需求
  - 技术需求: `workitem_type_id=1148200023001000096`
  - 业务需求: `workitem_type_id=1148200023001000094`
- **附件/图片**: 下载链接有效期 300秒
- **实体类型**: story, bug, task, tcase, wiki
- **Markdown 描述**: 使用 `tapd_md2cherry.py` 转换为 Cherry HTML 格式后提交，可直接渲染；详见高级功能章节

## 已知问题

|| 问题 | 说明 | 状态 ||
|||------|------|------|||
||| ~~parent_id 不生效~~ | ✅ **已解决**：创建子需求时需要同时指定 **4 个联动字段**，详见下方「创建子需求」说明 | ✅ 已解决 ||
||| creator 字段无法修改 | TAPD API 不允许修改需求的 `creator`（创建人）字段，该字段在创建时确定且不可变更。如需更换创建人，只能删除后重新创建 | ⚠️ 限制 ||
||| 删除权限限制 | 普通用户可能没有 `stories::delete` 权限，无法通过 API 删除需求。需要项目管理员权限或在网页端操作 | ⚠️ 限制 ||

## 高级功能

### 需求分析后批量创建子需求

当上游已经产出本地需求分析报告，并给出“子任务拆分草案”后，可按以下顺序同步 TAPD 子需求：

1. 先确认父需求短 ID，例如 `1080702`
2. 从分析报告中提取 2 到 5 个可执行子任务
3. 对每个子任务确认其对应的“子需求规范稿”
4. 将子需求规范稿转换为可渲染 HTML
5. 对每个子任务调用：

```bash
python3 scripts/tapd_md2cherry.py substory-spec.md substory-spec.html
DESCRIPTION_FILE=substory-spec.html ./tapd_create_substory.sh <父需求短ID> "<子需求标题>" type=tec
```

或：

```bash
python3 scripts/tapd_md2cherry.py substory-spec.md substory-spec.html
DESCRIPTION_FILE=substory-spec.html ./tapd_create_substory.sh <父需求短ID> "<子需求标题>" type=biz
```

6. 创建完成后，把返回的子需求编号回写到本地分析报告

注意：

- 不要把“未知项”直接创建成子需求
- 不要把父需求正文整段复制为子需求正文
- 子需求正文必须来自对应子任务的规范稿
- 如果只有子任务标题，没有子需求规范稿，禁止创建
- 审核结论为 `redo` 时，不要创建子需求
- 审核结论为 `revise` 时，应先修订分析报告，再创建子需求

### Markdown 描述渲染

**问题：** 通过 API 直接提交的纯 markdown 文本不会被 TAPD 的 Cherry Editor 解析，网页端显示为纯文本。

**解决方案：**

1. **推荐方式（API 直接可渲染）**：将 Markdown 转换为 Cherry Editor HTML 格式，通过 API 提交即可直接渲染。

2. **简易方式（需二次保存）**：用 `<textarea style='display:none'>` 包裹 markdown，网页端需手动编辑保存一次才能触发渲染。

#### 转换脚本

使用 `scripts/tapd_md2cherry.py` 将 Markdown 转换为 Cherry HTML：

```bash
# 转换文件并输出
python3 scripts/tapd_md2cherry.py input.md

# 转换文件并保存到输出文件
python3 scripts/tapd_md2cherry.py input.md output.html

# 管道输入
cat input.md | python3 scripts/tapd_md2cherry.py

# 然后使用转换后的 HTML 创建/更新需求
DESCRIPTION_FILE=output.html ./tapd_create_story.sh 48200023 "需求标题"
DESCRIPTION_FILE=output.html ./tapd_update_story.sh 48200023 1080702
```

#### 支持的 Markdown 语法

| 语法 | 状态 | 示例 |
|------|------|------|
| 标题 `#` `##` `###` | ✅ | `## 二级标题` |
| 加粗 `**text**` | ✅ | `**加粗文本**` |
| 斜体 `*text*` | ✅ | `*斜体文本*` |
| 行内代码 `` `code` `` | ✅ | `print("hello")` |
| 代码块 ` ```python` | ✅ | 多行代码块 |
| 无序列表 `-` `*` | ✅ | `- 列表项` |
| 有序列表 `1.` `2.` | ✅ | `1. 第一项` |
| 表格 | ✅ | `\| 列1 \| 列2 \|` |
| 链接 `[text](url)` | ✅ | `[百度](https://baidu.com)` |
| 引用 `>` | ✅ | `> 引用内容` |
| 分隔线 `---` | ✅ | `---` |
| 任务列表 `[ ]` `[x]` | ⏳ | `[ ] 待完成` |

### 创建子需求（推荐方式）

使用 `tapd_create_substory.sh` 脚本，**自动查询父需求信息并创建子需求**：

```bash
# 基本用法（创建技术需求子需求）
./tapd_create_substory.sh 1080702 "子需求标题"

# 创建业务需求子需求
./tapd_create_substory.sh 1080702 "子需求标题" type=biz

# 指定处理人和优先级
./tapd_create_substory.sh 1080702 "子需求标题" owner=张三 priority=High
```

**参数说明：**
- `type=tec|biz` - 需求类型，`tec`=技术需求(默认)，`biz`=业务需求
- `owner=处理人` - 处理人昵称（**必需**，对工作分配有实际影响）
- `priority=优先级` - High/Middle/Low/Nice To Have
- `creator=创建人` - 创建人昵称（默认继承父需求的创建人，创建后**无法通过 API 修改**）
- 其他参数会透传给创建接口

**特点：**
- 只需提供父需求短ID，自动查询并补全父子关系所需的4个联动字段
- 自动继承父需求的workspace_id
- 创建人默认使用父需求的创建人
- 创建后父需求的 `children_id` 自动更新

### 手动创建子需求（底层方式）

如果需要手动控制，可以直接调用 API 指定 **4 个联动字段**：

```bash
parent_id=父需求长ID      # 指向父需求的完整长ID
ancestor_id=根需求长ID  # 指向根需求（顶层祖先）的完整长ID
level=N                # N = 父需求的 level + 1
path=父需求path::NEW_ID: # TAPD 会自动替换 NEW_ID 为实际生成的ID
```

**示例：**
```bash
# 先查询父需求获取 path 和 level
./tapd_stories.sh 48200023 id=1080702 | jq '.data[0].Story | {id, level, path}'

# 创建子需求（父需求为 1080702，level 从 0 变成 1）
./tapd_api.sh POST /stories \
  "workspace_id=48200023" \
  "name=子需求名称" \
  "creator=${MING_TAPD_CREATOR:-}" \
  "parent_id=1148200023001080702" \
  "ancestor_id=1148200023001080702" \
  "level=1" \
  "path=1148200023001080702::NEW_ID:"
```

**说明：**
- 创建后父需求的 `children_id` 会自动更新
- `children_id` 格式为 `||ID1|ID2|ID3|`
- 可以创建多级子需求，只需相应增加 `level` 和拼接 `path`

详细参数和示例见 `references/` 目录：
- `stories-tasks.md` - 需求/任务
- `bugs.md` - 缺陷
- `iterations.md` - 迭代
- `testcases.md` - 测试用例
- `fields.md` - 字段说明

#!/bin/bash
# 获取 TAPD 实体链接
# 用法: tapd_link.sh <workspace_id> <type> <id>
# type: story, task, bug, iteration, wiki, tcase
# 示例: tapd_link.sh 123456 story 1123456789001

TAPD_WEB_URL="${TAPD_WEB_URL:-https://www.tapd.cn}"

if [[ $# -lt 3 ]]; then
    echo "用法: $0 <workspace_id> <type> <id>" >&2
    echo "type: story, task, bug, iteration, wiki, tcase" >&2
    exit 1
fi

WORKSPACE_ID="$1"
TYPE="$2"
ID="$3"

case "$TYPE" in
    story|stories)
        echo "${TAPD_WEB_URL}/${WORKSPACE_ID}/prong/stories/view/${ID}"
        ;;
    task|tasks)
        echo "${TAPD_WEB_URL}/${WORKSPACE_ID}/prong/tasks/view/${ID}"
        ;;
    bug)
        echo "${TAPD_WEB_URL}/${WORKSPACE_ID}/bugtrace/bugs/view/${ID}"
        ;;
    iteration)
        echo "${TAPD_WEB_URL}/${WORKSPACE_ID}/prong/iterations/card_view/${ID}"
        ;;
    wiki)
        echo "${TAPD_WEB_URL}/${WORKSPACE_ID}/markdown_wikis/show/#${ID}"
        ;;
    tcase|testcase)
        echo "${TAPD_WEB_URL}/${WORKSPACE_ID}/sparrow/tcase/view/${ID}"
        ;;
    *)
        echo "错误: 不支持的类型 '$TYPE'" >&2
        exit 1
        ;;
esac
#!/bin/bash
# 通用 TAPD API 调用脚本
# 用法: tapd_api.sh <METHOD> <ENDPOINT> [参数...] [--token TOKEN]
# GET 请求参数: key=value 格式，会拼接到 URL
# POST 请求参数: key=value 格式，会转为 JSON body
# 示例:
#   tapd_api.sh GET /stories workspace_id=123456 limit=10 --token YOUR_TOKEN
#   tapd_api.sh POST /stories workspace_id=123456 name=新需求 --token YOUR_TOKEN

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
"$SCRIPT_DIR/tapd_request.sh" "$@"
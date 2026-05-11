#!/bin/bash
# TAPD 认证辅助函数

tapd_load_auth_from_login_shell() {
    local login_shell="${SHELL:-/bin/zsh}"
    local shell_output=""
    local mode=""
    local modes=("-ilc" "-lc" "-ic")

    [[ -x "$login_shell" ]] || return 0

    for mode in "${modes[@]}"; do
        shell_output=$(
            "$login_shell" "$mode" '
                printf "__TAPD__ACCESS_TOKEN=%s\n" "${TAPD_ACCESS_TOKEN:-${TAPD_TOKEN:-${TAPD_PERSONAL_ACCESS_TOKEN:-}}}"
                printf "__TAPD__API_USER=%s\n" "${TAPD_API_USER:-}"
                printf "__TAPD__API_PASSWORD=%s\n" "${TAPD_API_PASSWORD:-}"
            ' 2>/dev/null
        ) || true

        if [[ "$shell_output" == *"__TAPD__ACCESS_TOKEN="* ]] || [[ "$shell_output" == *"__TAPD__API_USER="* ]] || [[ "$shell_output" == *"__TAPD__API_PASSWORD="* ]]; then
            break
        fi
    done

    while IFS='=' read -r key value; do
        [[ -n "$value" ]] || continue
        case "$key" in
            __TAPD__ACCESS_TOKEN)
                export "TAPD_ACCESS_TOKEN=$value"
                ;;
            __TAPD__API_USER)
                export "TAPD_API_USER=$value"
                ;;
            __TAPD__API_PASSWORD)
                export "TAPD_API_PASSWORD=$value"
                ;;
        esac
    done <<< "$shell_output"
}

tapd_resolve_token() {
    local explicit_token="${1:-}"
    local token=""

    if [[ -n "$explicit_token" ]]; then
        printf '%s\n' "$explicit_token"
        return 0
    fi

    token="${TAPD_ACCESS_TOKEN:-${TAPD_TOKEN:-${TAPD_PERSONAL_ACCESS_TOKEN:-}}}"
    if [[ -n "$token" ]]; then
        printf '%s\n' "$token"
        return 0
    fi

    tapd_load_auth_from_login_shell
    token="${TAPD_ACCESS_TOKEN:-${TAPD_TOKEN:-${TAPD_PERSONAL_ACCESS_TOKEN:-}}}"

    printf '%s\n' "$token"
}

tapd_build_auth_header() {
    local explicit_token="${1:-}"
    local token=""
    local api_user="${TAPD_API_USER:-}"
    local api_password="${TAPD_API_PASSWORD:-}"

    token="$(tapd_resolve_token "$explicit_token")"
    if [[ -n "$token" ]]; then
        printf 'Authorization: Bearer %s\n' "$token"
        return 0
    fi

    if [[ -z "$api_user" || -z "$api_password" ]]; then
        tapd_load_auth_from_login_shell
        api_user="${TAPD_API_USER:-}"
        api_password="${TAPD_API_PASSWORD:-}"
    fi

    if [[ -n "$api_user" && -n "$api_password" ]]; then
        printf 'Authorization: Basic %s\n' "$(printf '%s' "$api_user:$api_password" | base64 | tr -d '\n')"
        return 0
    fi

    echo "错误: 未提供 TAPD 认证信息" >&2
    echo "已尝试读取: --token、TAPD_ACCESS_TOKEN、TAPD_TOKEN、TAPD_PERSONAL_ACCESS_TOKEN、TAPD_API_USER+TAPD_API_PASSWORD，以及 shell 环境（login shell / interactive shell）" >&2
    echo "如果你本地执行 \`echo \$TAPD_ACCESS_TOKEN\` 有值，但这里没有，请把它配置到启动当前工具的环境里，或直接导出到 ~/.zshrc / ~/.zprofile 后重开会话。" >&2
    return 1
}

tapd_print_auth_doctor() {
    local token_present="no"
    local user_present="no"
    local password_present="no"
    local resolved_token=""

    resolved_token="$(tapd_resolve_token)"
    [[ -n "$resolved_token" ]] && token_present="yes"

    if [[ -z "${TAPD_API_USER:-}" || -z "${TAPD_API_PASSWORD:-}" ]]; then
        tapd_load_auth_from_login_shell
    fi

    [[ -n "${TAPD_API_USER:-}" ]] && user_present="yes"
    [[ -n "${TAPD_API_PASSWORD:-}" ]] && password_present="yes"

    cat <<EOF
TAPD auth doctor
- bearer token available: $token_present
- api user available: $user_present
- api password available: $password_present
- current shell: ${SHELL:-unknown}
- supported env names: TAPD_ACCESS_TOKEN, TAPD_TOKEN, TAPD_PERSONAL_ACCESS_TOKEN, TAPD_API_USER, TAPD_API_PASSWORD
EOF
}

if [[ "${BASH_SOURCE[0]}" == "$0" ]]; then
    case "${1:-doctor}" in
        doctor|--doctor)
            tapd_print_auth_doctor
            ;;
        header|--header)
            tapd_build_auth_header "${2:-}"
            ;;
        token|--token)
            tapd_resolve_token "${2:-}"
            ;;
        *)
            echo "用法: $0 [doctor|header|token] [显式token]" >&2
            exit 1
            ;;
    esac
fi

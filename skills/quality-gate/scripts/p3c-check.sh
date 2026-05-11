#!/bin/bash
# P3C 自动化检查脚本
# 功能：检测/下载 p3c-pmd jar，执行 PMD 扫描，解析 XML 输出，按严重级别过滤
# 退出码：0=无违规，1=有违规，2=工具不可用，3=参数错误
set -uo pipefail

# ── 常量 ──
P3C_VERSION="2.1.1"
P3C_ARTIFACT="com.alibaba.p3c:p3c-pmd:${P3C_VERSION}:jar:jar-with-dependencies"
P3C_JAR_NAME="p3c-pmd-${P3C_VERSION}-jar-with-dependencies.jar"
P3C_DEFAULT_DIR="$HOME/.quality-gate"
P3C_DEFAULT_JAR="$P3C_DEFAULT_DIR/$P3C_JAR_NAME"
PMD_MAIN_CLASS="net.sourceforge.pmd.PMD"
PMD_RULESET="rulesets/java/quickstart.xml"

# ── 全局临时文件 ──
TMP_XML=""

cleanup() {
  if [[ -n "$TMP_XML" ]] && [[ -f "$TMP_XML" ]]; then
    rm -f "$TMP_XML"
  fi
}
trap cleanup EXIT

# ── 参数解析 ──
SOURCE_DIR=""
JAR_PATH=""
SEVERITY_THRESHOLD="major"

while [[ $# -gt 0 ]]; do
  case "$1" in
    --source-dir)   SOURCE_DIR="$2"; shift 2 ;;
    --jar-path)     JAR_PATH="$2"; shift 2 ;;
    --severity-threshold) SEVERITY_THRESHOLD="$2"; shift 2 ;;
    -h|--help)
      echo "用法: p3c-check.sh --source-dir <dir> [--jar-path <path>] [--severity-threshold <level>]"
      echo ""
      echo "参数:"
      echo "  --source-dir <dir>             Java 源码目录（必填）"
      echo "  --jar-path <path>              p3c-pmd jar 路径（可选，默认自动查找）"
      echo "  --severity-threshold <level>   阻断级别: blocker / critical / major（默认 major）"
      echo ""
      echo "退出码: 0=无违规, 1=有违规, 2=工具不可用, 3=参数错误"
      exit 0
      ;;
    *)
      echo "[ERROR] 未知参数: $1" >&2
      exit 3
      ;;
  esac
done

if [[ -z "$SOURCE_DIR" ]]; then
  echo "[ERROR] --source-dir 为必填参数" >&2
  exit 3
fi

# 转换为绝对路径
SOURCE_DIR="$(cd "$SOURCE_DIR" 2>/dev/null && pwd)" || {
  echo "[ERROR] 源码目录不存在: $SOURCE_DIR" >&2
  exit 3
}

# ── jar 路径查找 ──
RESOLVED_JAR=""

resolve_jar() {
  # 优先级 1：--jar-path 参数
  if [[ -n "$JAR_PATH" ]]; then
    if [[ -f "$JAR_PATH" ]]; then
      RESOLVED_JAR="$JAR_PATH"
      return 0
    else
      echo "[WARN] 指定的 jar 路径不存在: $JAR_PATH，尝试其他方式" >&2
    fi
  fi

  # 优先级 2：P3C_JAR 环境变量
  if [[ -n "${P3C_JAR:-}" ]] && [[ -f "$P3C_JAR" ]]; then
    RESOLVED_JAR="$P3C_JAR"
    return 0
  fi

  # 优先级 3：默认位置
  if [[ -f "$P3C_DEFAULT_JAR" ]]; then
    RESOLVED_JAR="$P3C_DEFAULT_JAR"
    return 0
  fi

  # 尝试自动下载
  echo "[INFO] p3c-pmd jar 未找到，尝试自动下载到 $P3C_DEFAULT_DIR ..." >&2

  if ! command -v mvn &>/dev/null; then
    echo "[WARN] mvn 命令不可用，无法自动下载" >&2
    return 1
  fi

  mkdir -p "$P3C_DEFAULT_DIR"

  echo "[INFO] 正在下载 p3c-pmd ${P3C_VERSION}（约 8MB）..." >&2
  if mvn dependency:copy \
      -Dartifact="$P3C_ARTIFACT" \
      -DoutputDirectory="$P3C_DEFAULT_DIR" \
      -q 2>/dev/null; then
    if [[ -f "$P3C_DEFAULT_JAR" ]]; then
      echo "[INFO] p3c-pmd jar 下载成功: $P3C_DEFAULT_JAR" >&2
      RESOLVED_JAR="$P3C_DEFAULT_JAR"
      return 0
    fi
  fi

  echo "[WARN] p3c-pmd jar 自动下载失败" >&2
  return 1
}

# ── PMD 执行 ──
run_pmd() {
  local jar="$1"

  if ! command -v java &>/dev/null; then
    echo "[WARN] java 命令不可用" >&2
    return 1
  fi

  TMP_XML=$(mktemp "${TMPDIR:-/tmp}/p3c-pmd-XXXXXX.xml") || {
    echo "[WARN] 无法创建临时文件" >&2
    return 1
  }

  echo "[INFO] 执行 p3c-pmd 扫描: $SOURCE_DIR" >&2

  local pmd_exit=0
  java -cp "$jar" "$PMD_MAIN_CLASS" \
    -d "$SOURCE_DIR" \
    -R "$PMD_RULESET" \
    -f xml \
    > "$TMP_XML" 2>/dev/null || pmd_exit=$?

  # PMD 退出码 4 表示有违规（正常），0 表示无违规
  if [[ "$pmd_exit" -eq 0 ]] || [[ "$pmd_exit" -eq 4 ]]; then
    return 0
  else
    echo "[WARN] p3c-pmd 执行失败 (退出码: ${pmd_exit})" >&2
    return 1
  fi
}

# ── XML 解析与格式化输出 ──
parse_and_output() {
  local xml_file="$1"
  local threshold="$2"

  local max_priority
  case "$threshold" in
    blocker)  max_priority=1 ;;
    critical) max_priority=2 ;;
    major)    max_priority=5 ;;
    *)
      echo "[ERROR] 无效的 severity_threshold: $threshold" >&2
      exit 3
      ;;
  esac

  local violation_count=0
  local current_file=""
  local in_violation=false
  local v_line="" v_rule="" v_priority="" v_desc=""

  while IFS= read -r line || [[ -n "$line" ]]; do
    if [[ "$line" =~ \<file\ name=\"([^\"]+)\" ]]; then
      current_file="${BASH_REMATCH[1]}"
      continue
    fi

    if [[ "$line" =~ \<violation ]]; then
      in_violation=true
      v_desc=""

      if [[ "$line" =~ beginline=\"([^\"]+)\" ]]; then
        v_line="${BASH_REMATCH[1]}"
      fi
      if [[ "$line" =~ rule=\"([^\"]+)\" ]]; then
        v_rule="${BASH_REMATCH[1]}"
      fi
      if [[ "$line" =~ priority=\"([^\"]+)\" ]]; then
        v_priority="${BASH_REMATCH[1]}"
      fi

      # 同行文本（<violation ...>text</violation>）
      local after_tag="$line"
      after_tag="${after_tag#*>}"
      if [[ "$after_tag" =~ \<\/violation\> ]]; then
        after_tag="${after_tag%</violation>*}"
        v_desc="$after_tag"
        in_violation=false
      fi
      continue
    fi

    if $in_violation; then
      if [[ "$line" =~ \<\/violation\> ]]; then
        local before_end="$line"
        before_end="${before_end%</violation>*}"
        v_desc="${v_desc}${before_end}"
        in_violation=false
      else
        v_desc="${v_desc}${line}"
      fi
      continue
    fi

    if ! $in_violation && [[ -n "$v_rule" ]] && [[ -n "$v_priority" ]]; then
      if [[ "$v_priority" -le "$max_priority" ]]; then
        local level
        case "$v_priority" in
          1) level="Blocker" ;;
          2) level="Critical" ;;
          *) level="Major" ;;
        esac

        v_desc="$(echo "$v_desc" | sed 's/^[[:space:]]*//;s/[[:space:]]*$//' | tr -s ' [:space:]' ' ')"

        local rel_file="$current_file"
        rel_file="${rel_file#"$SOURCE_DIR"/}"
        rel_file="${rel_file#"$SOURCE_DIR"}"
        rel_file="${rel_file#\\}"
        rel_file="$(echo "$rel_file" | sed 's|\\|/|g')"

        echo "[P3C-${level}] ${rel_file}:${v_line} - ${v_desc} (${v_rule})"
        ((violation_count++)) || true
      fi

      v_rule="" v_priority="" v_line="" v_desc=""
    fi

  done < "$xml_file"

  echo "[INFO] P3C 违规数: ${violation_count}" >&2
  return $violation_count
}

# ── 主函数 ──
main() {
  # 1. 解析 jar 路径
  if ! resolve_jar; then
    echo "__P3C_TOOL_UNAVAILABLE__"
    exit 2
  fi

  # 2. 执行 PMD
  if ! run_pmd "$RESOLVED_JAR"; then
    echo "__P3C_TOOL_UNAVAILABLE__"
    exit 2
  fi

  # 3. 解析并输出
  local violation_count=0
  parse_and_output "$TMP_XML" "$SEVERITY_THRESHOLD" || violation_count=$?

  if [[ $violation_count -gt 0 ]]; then
    exit 1
  else
    exit 0
  fi
}

main

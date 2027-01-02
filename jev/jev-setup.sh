#!/usr/bin/env bash
# Interactive (TUI) optional setup for the Jev control plane, run from install.sh
# or standalone. Non-interactive override: JEO_SKILLS_JEV=skip|api|local|jevos|ollama|lmstudio|systemone
#   api      also reads JEV_API_KEY from the environment
#   local    defaults to qev-0.8b-text-Q8_0 (775 MB, ~1.0 GB RAM/VRAM, 16GB RAM / 6GB VRAM baseline) via llama-server on 127.0.0.1:8017 unless JEV_SKIP_MODEL_DOWNLOAD=true; pass --model h2o-lightning-4b-Q4_K_M, --model jevos-v5, or --model jev-9b-local
#   jevos    alias for local with jevos-v5 (CPU-only OpenVINO INT8)
#   ollama   pulls the quantized GGUF (Q4_K_M, ~5.6 GB) via the ollama CLI
#   lmstudio points the harness at LM Studio's OpenAI server (macOS)
#   systemone configures an operator-provided System One endpoint (no downloads or server start)
set -euo pipefail

JEV_HOME="$HOME/.agents/jev"
RULES_DIR="$HOME/.agents/rules"
RAW_BASE="${JEO_SKILLS_RAW_BASE:-https://raw.githubusercontent.com/akillness/jeo-skills/main/jev}"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
FILES=(jev-setup.sh jev-harness.mjs jev_local_server.py README.md jev-control-plane.rule.md)
[ -f "$SCRIPT_DIR/routing-engine.mjs" ] && FILES+=(routing-engine.mjs)
[ -f "$SCRIPT_DIR/jev-plugin.mjs" ] && FILES+=(jev-plugin.mjs)
[ -f "$SCRIPT_DIR/jev-gateway.mjs" ] && FILES+=(jev-gateway.mjs)
[ -f "$SCRIPT_DIR/com.jeo-skills.qev-server.plist" ] && FILES+=(com.jeo-skills.qev-server.plist)
[ -f "$SCRIPT_DIR/com.jeo-skills.qev-gateway.plist" ] && FILES+=(com.jeo-skills.qev-gateway.plist)
[ -f "$SCRIPT_DIR/com.jeo-skills.bge-m3-embed.plist" ] && FILES+=(com.jeo-skills.bge-m3-embed.plist)
[ -f "$SCRIPT_DIR/com.jeo-skills.bge-reranker-v2-m3.plist" ] && FILES+=(com.jeo-skills.bge-reranker-v2-m3.plist)
NATIVE_PLUGIN_DIR="$SCRIPT_DIR/plugins"
NATIVE_PLUGIN_FILES=(
  plugins/shared/jev-controller.mjs
  plugins/claude/shared/jev-controller.mjs
  plugins/claude/hooks/jev-hook.mjs
  plugins/claude/hooks/hooks.json
  plugins/claude/.claude-plugin/plugin.json
  plugins/omp/index.mjs
  plugins/omp/package.json
  plugins/omp/shared/jev-controller.mjs
  plugins/pi/index.mjs
  plugins/pi/package.json
  plugins/pi/shared/jev-controller.mjs
  plugins/jeopi/index.mjs
  plugins/jeopi/package.json
  plugins/jeopi/shared/jev-controller.mjs
  plugins/gjc/index.mjs
  plugins/gjc/package.json
  plugins/gjc/shared/jev-controller.mjs
  plugins/agy/index.mjs
  plugins/agy/package.json
  plugins/agy/hooks/hooks.json
  plugins/agy/hooks/jev-hook.mjs
  plugins/agy/shared/jev-controller.mjs
  plugins/cursor/hooks/jev-cursor-adapter.mjs
)
STANDALONE_SETUP=false
[ -f "$SCRIPT_DIR/jev-harness.mjs" ] || STANDALONE_SETUP=true

bold=$(tput bold 2>/dev/null || true); dim=$(tput dim 2>/dev/null || true); reset=$(tput sgr0 2>/dev/null || true)
info() { printf '%s[jev-setup]%s %s\n' "$bold" "$reset" "$*"; }
fail() { printf '[jev-setup] ERROR: %s\n' "$*" >&2; exit 1; }

PROFILE="${JEV_PROFILE:-}"
AGENT_TARGET="${JEO_SKILLS_AGENT:-}"
ACTION=configure
MODE="${JEO_SKILLS_JEV:-}"
MODE_CLI_SET=false
CONFIG_ONLY=false
ENDPOINT_OVERRIDE=""
ENDPOINT_OVERRIDE_SET=false
DRIVER_OVERRIDE=""
DRIVER_OVERRIDE_SET=false
MODEL_OVERRIDE=""
MODEL_OVERRIDE_SET=false
MODEL_DIR_OVERRIDE=""
MODEL_DIR_OVERRIDE_SET=false
KEY_ENV=""
KEY_ENV_SET=false
ROUTE_BACKEND=""
PRUNE_BACKEND=""
REVIEW_BACKEND=""
ROUTE_FALLBACK=""
PRUNE_FALLBACK=""
REVIEW_FALLBACK=""
VALIDATED_MODEL=""
AUTO_MODEL=false
MIGRATE_QEV=false
CALIBRATE_LOCAL=false
INSTALL_DAEMON=false

detect_ram_gib() {
  local bytes=""
  if [ "$(uname -s)" = Darwin ] && command -v sysctl >/dev/null 2>&1; then
    bytes="$(sysctl -n hw.memsize 2>/dev/null || true)"
    [ -n "$bytes" ] && echo $((bytes / 1073741824)) && return 0
  elif [ -r /proc/meminfo ]; then
    local kb
    kb="$(awk '/^MemTotal:/ {print $2; exit}' /proc/meminfo 2>/dev/null || true)"
    [ -n "$kb" ] && echo $((kb / 1048576)) && return 0
  fi
  echo 0
}
normalize_kind() {
  case "$1" in
    localhost) printf 'local\n' ;;
    api|local|ollama|lmstudio|systemone) printf '%s\n' "$1" ;;
    *) fail "Unknown backend kind '$1'; expected api, local, ollama, lmstudio, or systemone" ;;
  esac
}
probe_systemone_endpoint() {
  local endpoint="$1" model="${2:-}" safe_model payload resp
  safe_model="${model//\\/\\\\}"
  safe_model="${safe_model//\"/\\\"}"
  if [ -n "$safe_model" ]; then
    payload="{\"state\":\"probe\",\"model\":\"${safe_model}\",\"questions\":{\"p\":{\"type\":\"noul\",\"instructions\":\"ok?\"}}}"
  else
    payload='{"state":"probe","questions":{"p":{"type":"noul","instructions":"ok?"}}}'
  fi
  resp="$(curl -fsS --noproxy '*' --max-time 5 -X POST \
    -H 'Content-Type: application/json' \
    -H 'X-Jev-No-Cache: 1' \
    -d "$payload" \
    "$endpoint" 2>/dev/null)" || return 1
  case "$resp" in
    *'"answers"'*':'*) return 0 ;;
    *) return 1 ;;
  esac
}
validate_operation() {
  case "$1" in route-skills|prune-context|review) ;; *) fail "Unknown fallback operation '$1'; expected route-skills, prune-context, or review" ;; esac
}
parse_fallback() {
  local spec="$1" operation kinds kind normalized_kind normalized_kinds="" old_ifs
  case "$spec" in *=*) ;; *) fail '--fallback requires <op>=<kind[,kind]>' ;; esac
  operation="${spec%%=*}"
  kinds="${spec#*=}"
  validate_operation "$operation"
  [ -n "$kinds" ] || fail '--fallback requires at least one backend kind'
  case "$kinds" in ,*|*,|*,,*) fail '--fallback backend list contains an empty kind' ;; esac
  old_ifs="$IFS"; IFS=','
  for kind in $kinds; do
    normalized_kind="$(normalize_kind "$kind")" || exit 1
    normalized_kinds="${normalized_kinds:+$normalized_kinds,}$normalized_kind"
  done
  IFS="$old_ifs"
  case "$operation" in
    route-skills) ROUTE_FALLBACK="$normalized_kinds" ;;
    prune-context) PRUNE_FALLBACK="$normalized_kinds" ;;
    review) REVIEW_FALLBACK="$normalized_kinds" ;;
  esac
}
while [ "$#" -gt 0 ]; do
  case "$1" in
    --profile)
      [ "$#" -ge 2 ] && [ -n "$2" ] || fail '--profile requires a non-empty profile id'
      PROFILE="$2"; shift 2 ;;
    --agent)
      [ "$#" -ge 2 ] || fail '--agent requires a runtime target'
      AGENT_TARGET="$2"; shift 2 ;;
    --mode)
      [ "$#" -ge 2 ] || fail '--mode requires api, local, localhost, jevos, ollama, lmstudio, or systemone'
      MODE="$2"; MODE_CLI_SET=true; shift 2 ;;
    --config-only)
      CONFIG_ONLY=true; shift ;;
    --driver)
      [ "$#" -ge 2 ] && [ -n "$2" ] || fail '--driver requires a non-empty driver id'
      DRIVER_OVERRIDE="$2"; DRIVER_OVERRIDE_SET=true; shift 2 ;;
    --endpoint)
      [ "$#" -ge 2 ] && [ -n "$2" ] || fail '--endpoint requires a non-empty URL'
      ENDPOINT_OVERRIDE="$2"; ENDPOINT_OVERRIDE_SET=true; shift 2 ;;
    --model)
      [ "$#" -ge 2 ] && [ -n "$2" ] || fail '--model requires a non-empty model id'
      MODEL_OVERRIDE="$2"; MODEL_OVERRIDE_SET=true; shift 2 ;;
    --model-dir)
      [ "$#" -ge 2 ] && [ -n "$2" ] || fail '--model-dir requires a non-empty path'
      MODEL_DIR_OVERRIDE="$2"; MODEL_DIR_OVERRIDE_SET=true; shift 2 ;;
    --key-env)
      [ "$#" -ge 2 ] && [ -n "$2" ] || fail '--key-env requires a non-empty environment variable name'
      KEY_ENV="$2"; KEY_ENV_SET=true; shift 2 ;;
    --route-backend)
      [ "$#" -ge 2 ] || fail '--route-backend requires a backend kind'
      ROUTE_BACKEND="$(normalize_kind "$2")" || exit 1; shift 2 ;;
    --prune-backend)
      [ "$#" -ge 2 ] || fail '--prune-backend requires a backend kind'
      PRUNE_BACKEND="$(normalize_kind "$2")" || exit 1; shift 2 ;;
    --review-backend)
      [ "$#" -ge 2 ] || fail '--review-backend requires a backend kind'
      REVIEW_BACKEND="$(normalize_kind "$2")" || exit 1; shift 2 ;;
    --fallback)
      [ "$#" -ge 2 ] || fail '--fallback requires <op>=<kind[,kind]>'
      parse_fallback "$2"; shift 2 ;;
    --validated-model)
      [ "$#" -ge 2 ] && [ -n "$2" ] || fail '--validated-model requires a non-empty model id'
      VALIDATED_MODEL="$2"; shift 2 ;;
    --auto-model) AUTO_MODEL=true; shift ;;
    --migrate-qev) MIGRATE_QEV=true; shift ;;
    --calibrate) CALIBRATE_LOCAL=true; shift ;;
    --install-daemon) INSTALL_DAEMON=true; shift ;;
    --enable) ACTION=enable; shift ;;
    --disable) ACTION=disable; shift ;;
    --status) ACTION=status; shift ;;
    --stop) ACTION=stop; shift ;;
    --help|-h)
      printf 'Usage: jev-setup.sh [--profile <id>] [--agent <runtime>] [--mode api|local|jevos|ollama|lmstudio|systemone]\n'
      printf '       [--config-only] [--driver <typesafe|decide|vllm-jev-decision|gemini-decision>] [--endpoint <url>] [--model <id>] [--model-dir <path>] [--key-env <ENVNAME>]\n'
      printf '       [--route-backend <kind>] [--prune-backend <kind>] [--review-backend <kind>]\n'
      printf '       [--fallback <op>=<kind[,kind]>] [--validated-model <id>]\n'
      printf '       [--auto-model] [--migrate-qev] [--calibrate] [--install-daemon]\n'
      printf '       jev-setup.sh --profile <id> --enable|--disable|--status\n'
      printf '       jev-setup.sh [--profile <id>] --stop\n'
      exit 0 ;;
  esac
done
validate_env_name() {
  [[ "$1" =~ ^[A-Za-z_][A-Za-z0-9_]*$ ]] || fail 'Secret environment name must match [A-Za-z_][A-Za-z0-9_]*'
}
validate_flag_value() {
  local value="$1" label="$2"
  case "$value" in *$'\n'*|*$'\r'*) fail "$label must be single-line" ;; esac
  case "$value" in *'='*) fail "$label must not contain '='" ;; esac
}
validate_endpoint_url() {
  local url="$1" label="${2:-Endpoint}" authority host port
  [ -n "$url" ] || fail "$label must be a non-empty URL"
  validate_flag_value "$url" "$label"
  case "$url" in http://*|https://*) ;; *) fail "$label must use http:// or https://" ;; esac
  case "$url" in *'@'*|*'?'*|*'#'*|*' '*) fail "$label must not contain userinfo, query, hash, or spaces" ;; esac
  authority="${url#*://}"; authority="${authority%%/*}"
  [ -n "$authority" ] || fail "$label must include a host"
  case "$authority" in
    \[*\]:*) host="${authority%%]*}]"; host="${host#\[}"; host="${host%]}"; port="${authority##*]:}" ;;
    \[*\]) host="${authority#\[}"; host="${host%]}"; port="" ;;
    *:*) host="${authority%%:*}"; port="${authority##*:}" ;;
    *) host="$authority"; port="" ;;
  esac
  [ -n "$host" ] || fail "$label must include a host"
  if [ -n "$port" ]; then
    [[ "$port" =~ ^[0-9]+$ ]] || fail "$label port must be numeric"
    [ "$port" -ge 1 ] && [ "$port" -le 65535 ] || fail "$label port must be 1-65535"
  fi
}
validate_local_endpoint() {
  local url="$1" authority host port
  validate_endpoint_url "$url" 'Local endpoint'
  case "$url" in http://*) ;; *) fail 'Local endpoint must use http://' ;; esac
  authority="${url#*://}"; authority="${authority%%/*}"
  case "$authority" in
    \[*\]:*) host="${authority%%]*}]"; host="${host#\[}"; host="${host%]}"; port="${authority##*]:}" ;;
    \[*\]) host="${authority#\[}"; host="${host%]}"; port="" ;;
    *:*) host="${authority%%:*}"; port="${authority##*:}" ;;
    *) host="$authority"; port="" ;;
  esac
  case "$host" in 127.0.0.1|localhost|::1) ;; *) fail 'Local endpoint host must be loopback' ;; esac
  [ -n "$port" ] || port="${DEFAULT_LOCAL_PORT:-8017}"
  printf '%s\n%s\n' "$host" "$port"
}
if [ "$CONFIG_ONLY" = true ]; then
  [ -n "$PROFILE" ] || fail '--config-only requires --profile <id>'
  [ -n "$MODE" ] || fail '--config-only requires --mode <backend>'
  if [ "$MODE" = jevos ]; then
    MODE=local
    if [ "$MODEL_OVERRIDE_SET" = false ]; then MODEL_OVERRIDE='jevos-v5'; MODEL_OVERRIDE_SET=true; fi
  elif [ "$MODE" = localhost ]; then
    MODE=local
  fi
  case "$MODE" in api|local|ollama|lmstudio|systemone) ;; *) fail "Unknown config-only backend '$MODE'" ;; esac
  [ -z "$AGENT_TARGET" ] || { validate_flag_value "$AGENT_TARGET" 'Agent id'; case "$AGENT_TARGET" in *[!a-z0-9-]*|-*|*-|*--*) fail 'Agent id must contain lowercase letters, digits, and single hyphens only' ;; esac; }
  [ "$ENDPOINT_OVERRIDE_SET" = false ] || validate_endpoint_url "$ENDPOINT_OVERRIDE"
  [ "$MODEL_OVERRIDE_SET" = false ] || { validate_flag_value "$MODEL_OVERRIDE" 'Model id'; case "$MODEL_OVERRIDE" in *[[:space:]]*) fail 'Model id must not contain whitespace' ;; esac; }
  [ "$MODEL_DIR_OVERRIDE_SET" = false ] || validate_flag_value "$MODEL_DIR_OVERRIDE" 'Model directory'
  [ "$KEY_ENV_SET" = false ] || validate_env_name "$KEY_ENV"
  if [ "$KEY_ENV_SET" = true ]; then
    [ "${!KEY_ENV+x}" = x ] || fail "Secret environment variable '$KEY_ENV' is not set"
    CONFIG_SECRET_VALUE="${!KEY_ENV}"
    [ -n "$CONFIG_SECRET_VALUE" ] || fail 'Secret environment variable is empty'
    validate_flag_value "$CONFIG_SECRET_VALUE" 'Secret value'
  else
    CONFIG_SECRET_VALUE=""
  fi
  [ "$MODEL_DIR_OVERRIDE_SET" = false ] || [ "$MODE" = local ] || fail '--model-dir is only valid with local backend'
  if [ "$MODE" = local ] && [ "$MODEL_OVERRIDE_SET" = true ]; then
    case "$MODEL_OVERRIDE" in jev-9b-local|jevos|jevos-*|qev-0.8b*|h2o-lightning-4b*) ;; *) fail 'Local model id must be qev-0.8b-text-Q8_0 (or qev-0.8b*), h2o-lightning-4b-Q4_K_M, jevos-v5, or jev-9b-local' ;; esac
  fi
  if [ "$MODE" = local ] && [ "$ENDPOINT_OVERRIDE_SET" = true ]; then
    DEFAULT_LOCAL_PORT=8017
    if [ "$MODEL_OVERRIDE" = 'jev-9b-local' ] || [ "${JEV_LOCAL_ENGINE:-}" = legacy ]; then DEFAULT_LOCAL_PORT=8763; fi
    validate_local_endpoint "$ENDPOINT_OVERRIDE" >/dev/null
  fi
 fi
if [ -n "$PROFILE" ]; then
  case "$PROFILE" in *[!a-z0-9-]*|-*|*-|*--*) fail 'Profile id must contain lowercase letters, digits, and single hyphens only' ;; esac
  PROFILE_DIR="$JEV_HOME/profiles"
  PROFILE_CONFIG="$PROFILE_DIR/$PROFILE.env"
else
  PROFILE_DIR=""
  PROFILE_CONFIG="$JEV_HOME/.env"
fi
if [ -n "$PROFILE" ] && [ "$MODE_CLI_SET" = false ] && [ -f "$PROFILE_CONFIG" ]; then
  saved_mode="$(awk -F= '$1 == "JEV_MODE" { value = $2; gsub(/^[[:space:]]+|[[:space:]]+$/, "", value); print value; exit }' "$PROFILE_CONFIG")"
  [ -z "$saved_mode" ] || MODE="$saved_mode"
fi

if [ "$ACTION" = status ]; then
  command -v node >/dev/null 2>&1 || fail 'Node.js is required to read Jev status'
  HARNESS="$JEV_HOME/jev-harness.mjs"
  [ -f "$HARNESS" ] || HARNESS="$SCRIPT_DIR/jev-harness.mjs"
  [ -f "$HARNESS" ] || fail 'Jev harness not found; run setup first'
  if [ -n "$PROFILE" ]; then node "$HARNESS" --profile "$PROFILE" status; else node "$HARNESS" status; fi
  exit $?
fi

set_profile_enabled() {
  local enabled="$1" temp
  for destination in "$HOME/.agents" "$JEV_HOME" "$PROFILE_DIR" "$PROFILE_CONFIG"; do
    [ ! -L "$destination" ] || fail "Refusing symlink destination: $destination"
  done
  mkdir -p "$PROFILE_DIR"
  [ ! -d "$PROFILE_CONFIG" ] || fail "Profile config is a directory: $PROFILE_CONFIG"
  if [ "$enabled" = true ] && [ ! -f "$PROFILE_CONFIG" ]; then
    fail "No profile config exists for '$PROFILE'; configure a backend before enabling it"
  fi
  umask 177
  temp="$(mktemp "$PROFILE_DIR/.$PROFILE.env.XXXXXX")" || fail 'Cannot create profile config temporary file'
  if [ -f "$PROFILE_CONFIG" ]; then
    awk -v enabled="$enabled" 'BEGIN { seen = 0 } /^[[:space:]]*JEV_ENABLED[[:space:]]*=/ { if (!seen) print "JEV_ENABLED=" enabled; seen = 1; next } { print } END { if (!seen) print "JEV_ENABLED=" enabled }' "$PROFILE_CONFIG" > "$temp"
  else
    printf 'JEV_ENABLED=false\n' > "$temp"
  fi
  if ! chmod 600 "$temp" || ! mv -f "$temp" "$PROFILE_CONFIG"; then
    rm -f "$temp"
    fail 'Cannot update Jev profile toggle'
  fi
}

RUN_DIR="$JEV_HOME/run"

write_pid_file() {
  local pid_file="$1" pid="$2" engine="$3" model="$4" host="$5" port="$6" tmp
  [ ! -L "$JEV_HOME" ] || fail "Refusing symlink destination: $JEV_HOME"
  [ ! -L "$RUN_DIR" ] || fail "Refusing symlink destination: $RUN_DIR"
  mkdir -p "$RUN_DIR"
  [ ! -L "$pid_file" ] || fail "Refusing symlink destination: $pid_file"
  [ ! -d "$pid_file" ] || fail "PID destination is a directory: $pid_file"
  umask 177
  tmp="$(mktemp "$RUN_DIR/.pid.XXXXXX")" || fail 'Cannot create PID temporary file'
  printf '%s\t%s\t%s\t%s\t%s\n' "$pid" "$engine" "$model" "$host" "$port" > "$tmp"
  if ! chmod 600 "$tmp" || ! mv -f "$tmp" "$pid_file"; then
    rm -f "$tmp"
    fail "Cannot write PID file: $pid_file"
  fi
}

# Load one launchd agent. `launchctl bootstrap` refuses a label that was disabled
# (e.g. by `launchctl disable` from a resource guard), and the old silent `|| true`
# left the daemon down while setup reported success: re-enable it first and warn.
launchd_load() {
  local plist="$1" label
  label="$(basename "$plist" .plist)"
  launchctl enable "gui/$(id -u)/$label" >/dev/null 2>&1 || true
  if ! launchctl bootstrap "gui/$(id -u)" "$plist" >/dev/null 2>&1; then
    # bootout is asynchronous: the old instance may still be exiting, so retry once.
    sleep 1
    if ! launchctl bootstrap "gui/$(id -u)" "$plist" >/dev/null 2>&1 \
      && ! launchctl print "gui/$(id -u)/$label" >/dev/null 2>&1; then
      info "WARNING: launchd could not load $label ($plist); check: launchctl print gui/$(id -u)/$label"
    fi
  fi
}

stop_managed_server() {
  local pid_file="$1" old_pid="" old_engine="" old_model="" old_host="" old_port="" i base_name backend_pid_file
  [ ! -L "$RUN_DIR" ] || fail "Refusing symlink destination: $RUN_DIR"
  [ ! -L "$pid_file" ] || fail "Refusing symlink PID file: $pid_file"
  base_name="$(basename "$pid_file")"
  backend_pid_file=""
  if [[ "$base_name" == local-*.pid ]]; then
    backend_pid_file="$RUN_DIR/backend-${base_name#local-}"
  fi
  local stopped_any=1
  if [ -f "$pid_file" ]; then
    IFS=$'\t' read -r old_pid old_engine old_model old_host old_port < "$pid_file" || true
    if [[ "$old_pid" =~ ^[0-9]+$ ]] && [ "$old_pid" -gt 1 ] && kill -0 "$old_pid" 2>/dev/null; then
      info "Stopping Jev local server (${old_engine:-local}/${old_model:-unknown}, PID $old_pid)..."
      kill -TERM "$old_pid" 2>/dev/null || true
      for i in $(seq 1 20); do
        if ! kill -0 "$old_pid" 2>/dev/null; then break; fi
        sleep 0.25
      done
      if kill -0 "$old_pid" 2>/dev/null; then
        kill -KILL "$old_pid" 2>/dev/null || true
        for i in $(seq 1 4); do
          if ! kill -0 "$old_pid" 2>/dev/null; then break; fi
          sleep 0.25
        done
      fi
      stopped_any=0
    fi
    rm -f "$pid_file"
  fi
  if [ -n "$backend_pid_file" ] && [ -f "$backend_pid_file" ] && [ ! -L "$backend_pid_file" ]; then
    local b_pid="" b_engine="" b_model="" _bh="" _bp=""
    IFS=$'\t' read -r b_pid b_engine b_model _bh _bp < "$backend_pid_file" || true
    if [[ "$b_pid" =~ ^[0-9]+$ ]] && [ "$b_pid" -gt 1 ] && kill -0 "$b_pid" 2>/dev/null; then
      info "Stopping Jev local backend (${b_engine:-llama-server}/${b_model:-unknown}, PID $b_pid)..."
      kill -TERM "$b_pid" 2>/dev/null || true
      for i in $(seq 1 20); do
        if ! kill -0 "$b_pid" 2>/dev/null; then break; fi
        sleep 0.25
      done
      if kill -0 "$b_pid" 2>/dev/null; then
        kill -KILL "$b_pid" 2>/dev/null || true
        for i in $(seq 1 4); do
          if ! kill -0 "$b_pid" 2>/dev/null; then break; fi
          sleep 0.25
        done
      fi
      stopped_any=0
    fi
    rm -f "$backend_pid_file"
  fi
  return "$stopped_any"
}

if [ "$ACTION" = enable ] || [ "$ACTION" = disable ]; then
  [ -n "$PROFILE" ] || fail "--$ACTION requires --profile <id>"
  if [ "$ACTION" = enable ]; then set_profile_enabled true; info "Profile '$PROFILE' enabled; verify with jev-setup.sh --profile $PROFILE --status."
  else set_profile_enabled false; info "Profile '$PROFILE' disabled; its backend settings and credentials were retained."
  fi
  exit 0
fi

if [ "$ACTION" = stop ]; then
  stopped=0
  if [ -n "$PROFILE" ] && [ -f "$PROFILE_DIR/$PROFILE.local.env" ]; then
    target_port="$(awk -F= '$1 == "JEV_LOCAL_PORT" { gsub(/^[[:space:]]+|[[:space:]]+$/, "", $2); print $2; exit }' "$PROFILE_DIR/$PROFILE.local.env")"
    if [ -z "$target_port" ]; then
      target_ep="$(awk -F= '$1 == "JEV_LOCAL_ENDPOINT" { gsub(/^[[:space:]]+|[[:space:]]+$/, "", $2); print $2; exit }' "$PROFILE_DIR/$PROFILE.local.env")"
      if [ -n "$target_ep" ]; then
        ep_info="$(validate_local_endpoint "$target_ep" 2>/dev/null || true)"
        target_port="${ep_info#*$'\n'}"
      fi
    fi
    if [ -n "${target_port:-}" ] && [ -f "$RUN_DIR/local-${target_port}.pid" ]; then
      if stop_managed_server "$RUN_DIR/local-${target_port}.pid"; then stopped=$((stopped + 1)); fi
    fi
  elif [ -d "$RUN_DIR" ] && [ ! -L "$RUN_DIR" ]; then
    for pid_file in "$RUN_DIR"/local-*.pid; do
      [ -e "$pid_file" ] || continue
      if stop_managed_server "$pid_file"; then stopped=$((stopped + 1)); fi
    done
  fi
  if [ "$(uname -s)" = Darwin ]; then
    real_home="$(eval echo ~"$(id -un)")"
    if [ "$HOME" = "$real_home" ]; then
          for plist in \
        "$HOME/Library/LaunchAgents/com.jeo-skills.qev-gateway.plist" \
        "$HOME/Library/LaunchAgents/com.jeo-skills.qev-server.plist" \
        "$HOME/Library/LaunchAgents/com.jeo-skills.bge-m3-embed.plist" \
        "$HOME/Library/LaunchAgents/com.jeo-skills.bge-reranker-v2-m3.plist"; do
        if [ -f "$plist" ]; then
          launchctl bootout "gui/$(id -u)" "$plist" >/dev/null 2>&1 || true
        fi
      done
    fi
  fi
  if [ "$stopped" -gt 0 ]; then
    info "Stopped $stopped Jev local server(s)."
  else
    info 'No running Jev-managed local server found.'
  fi
  exit 0
fi

load_profile_defaults() {
  local file="$1" line key value wanted
  if [ "$KEY_ENV_SET" = false ] && [ -n "$PROFILE" ] && [ -f "$PROFILE_CONFIG" ] && [ -f "$file" ]; then
    case "$MODE" in
      api) wanted=JEV_API_KEY ;;
      systemone) wanted=JEV_SYSTEMONE_API_KEY ;;
      *) wanted="" ;;
    esac
    if [ -n "$wanted" ] && ! awk -F= -v wanted="$wanted" '{ lhs = $1; gsub(/^[[:space:]]+|[[:space:]]+$/, "", lhs); if (lhs == wanted) found = 1 } END { exit found ? 0 : 1 }' "$file" 2>/dev/null; then
      printf -v "$wanted" '%s' ''
      export "$wanted"
    fi
  fi
  [ -f "$file" ] || return 0
  while IFS= read -r line || [ -n "$line" ]; do
    [[ "$line" =~ ^[[:space:]]*(JEV_[A-Z_]+)[[:space:]]*=(.*)$ ]] || continue
    key="${BASH_REMATCH[1]}"; value="${BASH_REMATCH[2]}"
    case "$value" in "\""*"\"") value="${value#\"}"; value="${value%\"}" ;; "'"*"'") value="${value#\'}"; value="${value%\'}" ;; esac
    case "$key" in
      JEV_*_ENDPOINT|JEV_ENDPOINT) [ "$ENDPOINT_OVERRIDE_SET" = false ] || continue ;;
      JEV_*_MODEL|JEV_MODEL) [ "$MODEL_OVERRIDE_SET" = false ] || continue ;;
      JEV_*_KEY) [ "$KEY_ENV_SET" = false ] || continue ;;
    esac
    printf -v "$key" '%s' "$value"; export "$key"
  done < "$file"
}

if [ -z "$MODE" ]; then
  if [ ! -t 0 ]; then info 'No TTY and JEO_SKILLS_JEV unset — skipping optional Jev setup.'; exit 0; fi
  printf '\n%s╭──────────────────────────────────────────────────────╮%s\n' "$bold" "$reset"
  printf '%s│  Jev control plane (optional)                        │%s\n' "$bold" "$reset"
  printf '%s╰──────────────────────────────────────────────────────╯%s\n' "$bold" "$reset"
  printf '%sSkill routing, context pruning, and a review gate for the jeo runtime.%s\n' "$dim" "$reset"
  printf 'Install the Jev control plane? [y/N] '
  read -r yn
  case "$yn" in y|Y|yes|YES) ;; *) info 'Skipped. Re-run jev-setup.sh any time to enable it.'; exit 0 ;; esac
  printf '\nBackend mode:\n'
  printf '  %s1)%s API      — hosted TypeSafe System One (needs a JEV API key, paid)\n' "$bold" "$reset"
  printf '  %s2)%s Local    — qev-0.8b-text-Q8_0 via llama-server (~775 MB download, ~1.0 GB\n' "$bold" "$reset"
  printf '              RAM/VRAM, tuned for 16GB RAM / 6GB VRAM, hosts on 127.0.0.1:8017)\n'
  printf '  %s3)%s Ollama   — quantized JEV-9B GGUF Q4_K_M (~5.6 GB download, ~6 GB RAM,\n' "$bold" "$reset"
  printf '              runs offline; recommended on 16 GB machines)\n'
  if [ "$(uname -s)" = Darwin ]; then
    printf '  %s4)%s LMStudio — same quantized GGUF served by the LM Studio app (macOS)\n' "$bold" "$reset"
    printf '  %s5)%s System One — operator-provided endpoint (no download or server start)\n' "$bold" "$reset"
    printf 'Select [1/2/3/4/5]: '
  else
    printf '  %s4)%s System One — operator-provided endpoint (no download or server start)\n' "$bold" "$reset"
    printf 'Select [1/2/3/4]: '
  fi
  read -r pick
  if [ "$(uname -s)" = Darwin ]; then
    case "$pick" in 1) MODE=api ;; 2) MODE=local ;; 3) MODE=ollama ;; 4) MODE=lmstudio ;; 5) MODE=systemone ;; *) fail 'Pick a listed number' ;; esac
  else
    case "$pick" in 1) MODE=api ;; 2) MODE=local ;; 3) MODE=ollama ;; 4) MODE=systemone ;; *) fail 'Pick a listed number' ;; esac
  fi
fi
if [ "$MODE" = jevos ]; then
  MODE=local
  if [ "$MODEL_OVERRIDE_SET" = false ] && [ -z "${JEV_LOCAL_MODEL:-}" ]; then JEV_LOCAL_MODEL='jevos-v5'; fi
elif [ "$MODE" = localhost ]; then
  MODE=local
fi
case "$MODE" in skip) info 'JEO_SKILLS_JEV=skip — not installing Jev.'; exit 0 ;; api|local|ollama|lmstudio|systemone) ;; *) fail "JEO_SKILLS_JEV must be skip, api, local, jevos, ollama, lmstudio, or systemone (got '$MODE')" ;; esac
export JEV_MODE="$MODE"
if [ "$DRIVER_OVERRIDE_SET" = true ] && [ "$MODE" != systemone ]; then
  fail '--driver is only valid with systemone backend'
fi
if [ -n "$PROFILE" ] && [ "$CONFIG_ONLY" != true ]; then
  load_profile_defaults "$PROFILE_DIR/$PROFILE.$MODE.env"
fi
if [ "$CONFIG_ONLY" != true ]; then
  if [ "$KEY_ENV_SET" = true ]; then
    validate_env_name "$KEY_ENV"
    [ "${!KEY_ENV+x}" = x ] || fail "Secret environment variable '$KEY_ENV' is not set"
    EXPLICIT_KEY="${!KEY_ENV}"
    [ -n "$EXPLICIT_KEY" ] || fail 'Secret environment variable is empty'
    validate_flag_value "$EXPLICIT_KEY" 'Secret value'
    case "$MODE" in
      api) JEV_API_KEY="$EXPLICIT_KEY"; export JEV_API_KEY ;;
      systemone) JEV_SYSTEMONE_API_KEY="$EXPLICIT_KEY"; export JEV_SYSTEMONE_API_KEY ;;
    esac
  fi
  if [ "$ENDPOINT_OVERRIDE_SET" = true ]; then
    if [ "$MODE" = local ]; then
      DEFAULT_LOCAL_PORT=8017
      if [ "$MODEL_OVERRIDE" = 'jev-9b-local' ] || [ "${JEV_LOCAL_MODEL:-}" = 'jev-9b-local' ] || [ "${JEV_LOCAL_ENGINE:-}" = legacy ]; then DEFAULT_LOCAL_PORT=8763; fi
      validate_local_endpoint "$ENDPOINT_OVERRIDE" >/dev/null
    else
      validate_endpoint_url "$ENDPOINT_OVERRIDE"
    fi
    case "$MODE" in
      api) JEV_API_ENDPOINT="$ENDPOINT_OVERRIDE"; JEV_ENDPOINT="$ENDPOINT_OVERRIDE" ;;
      local) JEV_LOCAL_ENDPOINT="$ENDPOINT_OVERRIDE"; JEV_ENDPOINT="$ENDPOINT_OVERRIDE" ;;
      ollama) JEV_OLLAMA_ENDPOINT="$ENDPOINT_OVERRIDE"; JEV_ENDPOINT="$ENDPOINT_OVERRIDE" ;;
      lmstudio) JEV_LMSTUDIO_ENDPOINT="$ENDPOINT_OVERRIDE"; JEV_ENDPOINT="$ENDPOINT_OVERRIDE" ;;
      systemone) JEV_SYSTEMONE_ENDPOINT="$ENDPOINT_OVERRIDE"; export JEV_SYSTEMONE_ENDPOINT ;;
    esac
  fi
  if [ "$MODEL_OVERRIDE_SET" = true ]; then
    validate_flag_value "$MODEL_OVERRIDE" 'Model id'
    case "$MODEL_OVERRIDE" in *[[:space:]]*) fail 'Model id must not contain whitespace' ;; esac
    if [ "$MODE" = local ]; then
      case "$MODEL_OVERRIDE" in jev-9b-local|jevos|jevos-*|qev-0.8b*|h2o-lightning-4b*) ;; *) fail 'Local model id must be qev-0.8b-text-Q8_0 (or qev-0.8b*), h2o-lightning-4b-Q4_K_M, jevos-v5, or jev-9b-local' ;; esac
    fi
    case "$MODE" in
      api) JEV_API_MODEL="$MODEL_OVERRIDE" ;;
      local) JEV_LOCAL_MODEL="$MODEL_OVERRIDE" ;;
      ollama|lmstudio) JEV_LOCAL_MODEL="$MODEL_OVERRIDE" ;;
      systemone) JEV_SYSTEMONE_MODEL="$MODEL_OVERRIDE"; export JEV_SYSTEMONE_MODEL ;;
    esac
  fi
fi
MODEL_REPO="autotrust/JEV-9B"
JEVOS_RELEASE_BASE="${JEV_JEVOS_RELEASE_BASE:-https://github.com/feder-cr/jev/releases/download/jevos-v5}"
JEVOS_ROOT="$JEV_HOME/jevos"
JEVOS_APP_DIR="$JEVOS_ROOT/jev"
JEVOS_BIN="$JEVOS_APP_DIR/jev"
LLAMA_ROOT="$JEV_HOME/llama.cpp"
LLAMA_RELEASE_BASE="${JEV_LLAMA_RELEASE_BASE:-https://github.com/ggml-org/llama.cpp/releases/download/b12359}"
QEV_MODELS_ROOT="$JEV_HOME/models/qev"
LOCAL_ENGINE_KIND="qev"
if [ "$MODE" = local ]; then
  _eff_local_model="${MODEL_OVERRIDE:-${JEV_LOCAL_MODEL:-}}"
  if [ "$_eff_local_model" = 'jev-9b-local' ] || [ "${JEV_LOCAL_ENGINE:-}" = legacy ]; then
    LOCAL_ENGINE_KIND="legacy"
  elif [ "${JEV_LOCAL_ENGINE:-}" = jevos ] || [[ "$_eff_local_model" == jevos* ]]; then
    LOCAL_ENGINE_KIND="jevos"
  fi
fi
if [ "$LOCAL_ENGINE_KIND" = legacy ]; then
  if [ "$CONFIG_ONLY" = true ]; then MODEL_DIR="${MODEL_DIR_OVERRIDE:-$JEV_HOME/models/JEV-9B}"; else MODEL_DIR="${JEV_LOCAL_MODEL_DIR:-$JEV_HOME/models/JEV-9B}"; fi
elif [ "$LOCAL_ENGINE_KIND" = jevos ]; then
  if [ "$CONFIG_ONLY" = true ]; then MODEL_DIR="${MODEL_DIR_OVERRIDE:-$JEVOS_APP_DIR/model}"; else MODEL_DIR="${JEV_LOCAL_MODEL_DIR:-$JEVOS_APP_DIR/model}"; fi
else
  if [ "$CONFIG_ONLY" = true ]; then MODEL_DIR="${MODEL_DIR_OVERRIDE:-$QEV_MODELS_ROOT}"; else MODEL_DIR="${JEV_LOCAL_MODEL_DIR:-$QEV_MODELS_ROOT}"; fi
fi
PROFILE_MODE_CONFIG="${PROFILE_DIR:+$PROFILE_DIR/$PROFILE.$MODE.env}"
if [ "$CONFIG_ONLY" != true ] && [ "$MODE" = api ]; then
  KEY="${JEV_API_KEY:-}"
  if [ -z "$KEY" ]; then
    [ -t 0 ] || fail 'api mode without TTY requires JEV_API_KEY in the environment'
    printf 'Enter your JEV API key (input hidden): '
    read -rs KEY; printf '\n'
  fi
  [ -n "$KEY" ] || fail 'Empty API key'
fi
if [ "$CONFIG_ONLY" != true ] && [ "$MODE" = systemone ]; then
  SYSTEMONE_ENDPOINT="${ENDPOINT_OVERRIDE:-${JEV_SYSTEMONE_ENDPOINT:-}}"
  SYSTEMONE_DRIVER="${DRIVER_OVERRIDE:-${JEV_SYSTEMONE_DRIVER:-typesafe}}"
  SYSTEMONE_MODEL="${MODEL_OVERRIDE:-${JEV_SYSTEMONE_MODEL:-}}"
  SYSTEMONE_API_KEY="${JEV_SYSTEMONE_API_KEY:-}"
  SYSTEMONE_HEAD_JSON="${JEV_SYSTEMONE_HEAD_JSON:-}"
  SYSTEMONE_CALIBRATION_JSON="${JEV_SYSTEMONE_CALIBRATION_JSON:-}"
  SYSTEMONE_CHOICE_CAP="${JEV_SYSTEMONE_CHOICE_CAP:-}"
  case "$SYSTEMONE_DRIVER" in typesafe|decide|vllm-jev-decision|gemini-decision) ;; *) fail 'JEV_SYSTEMONE_DRIVER must be typesafe, decide, vllm-jev-decision, or gemini-decision' ;; esac
  if [ "$SYSTEMONE_DRIVER" = gemini-decision ]; then
    [ -n "$SYSTEMONE_ENDPOINT" ] || SYSTEMONE_ENDPOINT='https://generativelanguage.googleapis.com/v1beta/decisions'
    [ -n "$SYSTEMONE_MODEL" ] || SYSTEMONE_MODEL='gemini-decision-2'
    if [ -z "$SYSTEMONE_API_KEY" ] && [ -n "${GEMINI_API_KEY:-}" ]; then
      SYSTEMONE_API_KEY="$GEMINI_API_KEY"
    fi
  fi
  if [ -z "$SYSTEMONE_ENDPOINT" ]; then
    [ -t 0 ] || fail 'systemone mode without TTY requires JEV_SYSTEMONE_ENDPOINT in the environment'
    printf 'Enter the System One endpoint: '
    read -r SYSTEMONE_ENDPOINT
  fi
  [ -n "$SYSTEMONE_ENDPOINT" ] || fail 'Empty System One endpoint'
  if [ -z "$SYSTEMONE_MODEL" ]; then
    [ -t 0 ] || fail 'systemone mode without TTY requires JEV_SYSTEMONE_MODEL in the environment'
    printf 'Enter the System One model id: '
    read -r SYSTEMONE_MODEL
  fi
  [ -n "$SYSTEMONE_MODEL" ] || fail 'Empty System One model id'
  if [ -t 0 ] && [ -z "$SYSTEMONE_API_KEY" ]; then
    printf 'Enter the optional System One API key (input hidden; press Enter to skip): '
    read -rs SYSTEMONE_API_KEY; printf '\n'
  fi
  if [ -t 0 ] && [ -z "$SYSTEMONE_HEAD_JSON" ]; then
    printf 'Enter optional head JSON path (press Enter to skip): '
    read -r SYSTEMONE_HEAD_JSON
  fi
  if [ -t 0 ] && [ -z "$SYSTEMONE_CALIBRATION_JSON" ]; then
    printf 'Enter optional calibration JSON path (press Enter to skip): '
    read -r SYSTEMONE_CALIBRATION_JSON
  fi
fi
for value in "${KEY:-}" "${JEV_ENDPOINT:-}" "${JEV_API_ENDPOINT:-}" "${JEV_LOCAL_ENDPOINT:-}" "${JEV_OLLAMA_ENDPOINT:-}" "${JEV_LMSTUDIO_ENDPOINT:-}" "${JEV_LOCAL_MODEL:-}" "${SYSTEMONE_ENDPOINT:-}" "${SYSTEMONE_DRIVER:-}" "${SYSTEMONE_MODEL:-}" "${SYSTEMONE_API_KEY:-}" "${SYSTEMONE_HEAD_JSON:-}" "${SYSTEMONE_CALIBRATION_JSON:-}" "${SYSTEMONE_CHOICE_CAP:-}" "${VALIDATED_MODEL:-}" "$ROUTE_BACKEND" "$PRUNE_BACKEND" "$REVIEW_BACKEND" "$ROUTE_FALLBACK" "$PRUNE_FALLBACK" "$REVIEW_FALLBACK" "$MODEL_DIR"; do
  case "$value" in *$'\n'*|*$'\r'*) fail 'Jev configuration values must be single-line' ;; esac
done
command -v node >/dev/null 2>&1 || fail 'Node.js is required for the Jev harness'
CONFIG_DESTINATIONS=("$HOME/.agents" "$JEV_HOME" "$JEV_HOME/plugins" "$RULES_DIR" "$RULES_DIR/jev-control-plane.md" "$JEV_HOME/skills.json")
if [ -n "$PROFILE" ]; then CONFIG_DESTINATIONS+=("$PROFILE_DIR" "$PROFILE_CONFIG" "$PROFILE_MODE_CONFIG")
else CONFIG_DESTINATIONS+=("$JEV_HOME/.env")
fi
for destination in "${CONFIG_DESTINATIONS[@]}"; do
  [ ! -L "$destination" ] || fail "Refusing symlink destination: $destination"
done
[ ! -e "$HOME/.agents" ] || [ -d "$HOME/.agents" ] || fail "Refusing non-directory destination: $HOME/.agents"
[ ! -e "$JEV_HOME" ] || [ -d "$JEV_HOME" ] || fail "Refusing non-directory destination: $JEV_HOME"
[ ! -e "$RULES_DIR" ] || [ -d "$RULES_DIR" ] || fail "Refusing non-directory destination: $RULES_DIR"
for f in "${FILES[@]}" jev-plugin.mjs; do
  [ ! -L "$JEV_HOME/$f" ] || fail "Refusing symlink destination: $JEV_HOME/$f"
  [ ! -e "$JEV_HOME/$f" ] || [ -f "$JEV_HOME/$f" ] || fail "Refusing non-file destination: $JEV_HOME/$f"
done
if [ "$MODE" = local ]; then
  for destination in "$JEV_HOME/venv" "$JEV_HOME/venv/bin" "$JEV_HOME/models" "$JEV_HOME/models/JEV-9B" "$QEV_MODELS_ROOT" "$LLAMA_ROOT" "$JEVOS_ROOT" "$JEVOS_APP_DIR" "$JEVOS_APP_DIR/model" "$MODEL_DIR"; do
    [ ! -L "$destination" ] || fail "Refusing symlink destination: $destination"
  done
  destination="$MODEL_DIR"
  while [[ "$destination" == "$HOME/"* ]]; do
    [ ! -L "$destination" ] || fail "Refusing symlink destination: $destination"
    destination="$(dirname "$destination")"
  done
fi

native_destination_guard() {
  [ ! -L "$JEV_HOME/plugins" ] || fail "Refusing symlink destination: $JEV_HOME/plugins"
  [ ! -e "$JEV_HOME/plugins" ] || [ -d "$JEV_HOME/plugins" ] || fail "Refusing non-directory destination: $JEV_HOME/plugins"
  if [ -d "$JEV_HOME/plugins" ]; then
    [ -z "$(find "$JEV_HOME/plugins" -type l -print -quit)" ] || fail "Refusing nested symlink in destination: $JEV_HOME/plugins"
  fi
}

native_parent_guard() {
  local destination parent
  destination="$1"
  parent="$(dirname "$destination")"
  while [ "$parent" != "$JEV_HOME" ] && [ "$parent" != "/" ]; do
    [ ! -e "$parent" ] || [ -d "$parent" ] || fail "Refusing non-directory destination parent: $parent"
    parent="$(dirname "$parent")"
  done
}

native_collision_guard() {
  local source_path relative destination
  while IFS= read -r -d '' source_path; do
    relative="${source_path#"$NATIVE_PLUGIN_DIR/"}"
    destination="$JEV_HOME/plugins/$relative"
    native_parent_guard "$destination"
    if [ -d "$source_path" ]; then
      [ ! -e "$destination" ] || [ -d "$destination" ] || fail "Refusing non-directory native collision: $destination"
    else
      [ ! -e "$destination" ] || [ -f "$destination" ] || fail "Refusing non-file native collision: $destination"
    fi
  done < <(find "$NATIVE_PLUGIN_DIR" -mindepth 1 -print0)
}

native_preflight() {
  if [ "$STANDALONE_SETUP" = true ] && [ ! -d "$NATIVE_PLUGIN_DIR" ] && [ "$CONFIG_ONLY" != true ]; then
    native_destination_guard
    for native_file in "${NATIVE_PLUGIN_FILES[@]}"; do
      native_destination="$JEV_HOME/$native_file"
      [ ! -L "$native_destination" ] || fail "Refusing symlink destination: $native_destination"
      native_parent_guard "$native_destination"
      [ ! -e "$native_destination" ] || [ -f "$native_destination" ] || fail "Refusing non-file native collision: $native_destination"
    done
  fi
  if [ -e "$NATIVE_PLUGIN_DIR" ] || [ -L "$NATIVE_PLUGIN_DIR" ]; then
    [ -d "$NATIVE_PLUGIN_DIR" ] || fail "Refusing non-directory native plugin source: $NATIVE_PLUGIN_DIR"
    [ ! -L "$NATIVE_PLUGIN_DIR" ] || fail "Refusing symlink native plugin source: $NATIVE_PLUGIN_DIR"
    native_destination_guard
    [ -z "$(find "$NATIVE_PLUGIN_DIR" -type l -print -quit)" ] || fail "Refusing symlink in native plugin source: $NATIVE_PLUGIN_DIR"
    native_collision_guard
  fi
}

native_preflight
SETUP_STAGE="$(mktemp -d "${TMPDIR:-/tmp}/jev-setup.XXXXXX")" || fail 'Cannot create Jev setup staging directory'
cleanup_setup_stage() { rm -rf "${SETUP_STAGE:-}"; }
trap cleanup_setup_stage EXIT
trap 'cleanup_setup_stage; exit 130' INT
trap 'cleanup_setup_stage; exit 143' TERM
mkdir -p "$SETUP_STAGE/files"
PUBLISH_FILES=()
PUBLISH_NATIVE=false
PUBLISH_CATALOG=false

# ── Stage managed runtime assets before publishing any installed bytes ────────
for f in "${FILES[@]}"; do
  staged="$SETUP_STAGE/files/$f"
  source="$SCRIPT_DIR/$f"
  mkdir -p "$(dirname "$staged")"
  if [ -f "$source" ]; then
    cp "$source" "$staged"
    if [ ! -f "$JEV_HOME/$f" ] || [ ! "$source" -ef "$JEV_HOME/$f" ]; then PUBLISH_FILES+=("$f"); fi
  elif [ "$CONFIG_ONLY" = true ] && [ -f "$JEV_HOME/$f" ]; then
    cp "$JEV_HOME/$f" "$staged"
  elif [ "$CONFIG_ONLY" = true ]; then
    fail "Cannot install $f in config-only mode: no local copy"
  else
    curl -fsSL "$RAW_BASE/$f" -o "$staged" || fail "Cannot fetch $f (no local copy, download failed)"
    PUBLISH_FILES+=("$f")
  fi
done
if [ "$STANDALONE_SETUP" = true ] && [ ! -f "$SCRIPT_DIR/jev-plugin.mjs" ] && [ "$CONFIG_ONLY" != true ]; then
  curl -fsSL "$RAW_BASE/jev-plugin.mjs" -o "$SETUP_STAGE/files/jev-plugin.mjs" || fail 'Cannot fetch jev-plugin.mjs (no local copy, download failed)'
  PUBLISH_FILES+=(jev-plugin.mjs)
fi
if [ "$STANDALONE_SETUP" = true ] && [ "$CONFIG_ONLY" != true ]; then
  for opt_file in jev-gateway.mjs routing-engine.mjs com.jeo-skills.qev-server.plist com.jeo-skills.qev-gateway.plist com.jeo-skills.bge-m3-embed.plist com.jeo-skills.bge-reranker-v2-m3.plist; do
    if [ ! -f "$SCRIPT_DIR/$opt_file" ] && curl -fsSL "$RAW_BASE/$opt_file" -o "$SETUP_STAGE/files/$opt_file" 2>/dev/null; then
      PUBLISH_FILES+=("$opt_file")
    fi
  done
fi

if [ "$STANDALONE_SETUP" = true ] && [ ! -d "$NATIVE_PLUGIN_DIR" ] && [ "$CONFIG_ONLY" != true ]; then
  for native_file in "${NATIVE_PLUGIN_FILES[@]}"; do
    staged="$SETUP_STAGE/$native_file"
    mkdir -p "$(dirname "$staged")"
    curl -fsSL "$RAW_BASE/$native_file" -o "$staged" || fail "Cannot fetch $native_file (no local copy, download failed)"
  done
  PUBLISH_NATIVE=true
elif [ -d "$NATIVE_PLUGIN_DIR" ]; then
  mkdir -p "$SETUP_STAGE/plugins"
  cp -R "$NATIVE_PLUGIN_DIR/." "$SETUP_STAGE/plugins/"
  if [ ! -d "$JEV_HOME/plugins" ] || [ ! "$NATIVE_PLUGIN_DIR" -ef "$JEV_HOME/plugins" ]; then PUBLISH_NATIVE=true; fi
fi

# The catalog is staged and validated before any replacement is published.
CATALOG_SOURCE="${JEO_SKILLS_CATALOG:-$SCRIPT_DIR/../.agent-skills/skills.json}"
catalog_is_valid() {
  local candidate="$1"
  [ -f "$candidate" ] || return 1
  node -e 'const c = JSON.parse(require("fs").readFileSync(process.argv[1], "utf8")); process.exit(Array.isArray(c.skills) && c.skills.length && c.categories && typeof c.categories === "object" ? 0 : 1)' "$candidate" 2>/dev/null
}
catalog_keep_existing_or_warn() {
  local reason="$1"
  if catalog_is_valid "$JEV_HOME/skills.json"; then
    info "$reason; keeping the existing one."
  else
    info "$reason; no valid installed skills catalog remains, continuing without a snapshot."
  fi
}
if [ -f "$CATALOG_SOURCE" ]; then
  if [ "$CATALOG_SOURCE" -ef "$JEV_HOME/skills.json" ]; then
    if catalog_is_valid "$JEV_HOME/skills.json"; then
      :
    else
      info 'Configured skills catalog source is invalid; continuing without a catalog snapshot.'
    fi
  elif cp "$CATALOG_SOURCE" "$SETUP_STAGE/skills.json" && catalog_is_valid "$SETUP_STAGE/skills.json"; then
    PUBLISH_CATALOG=true
  else
    rm -f "$SETUP_STAGE/skills.json"
    catalog_keep_existing_or_warn 'Could not refresh the skills catalog snapshot'
  fi
elif [ "$CONFIG_ONLY" = true ]; then
  if [ -f "$JEV_HOME/skills.json" ] && ! catalog_is_valid "$JEV_HOME/skills.json"; then
    info 'Existing skills catalog snapshot is invalid; continuing without a snapshot.'
  fi
elif curl -fsSL "${RAW_BASE%/jev}/.agent-skills/skills.json" -o "$SETUP_STAGE/skills.json" 2>/dev/null && catalog_is_valid "$SETUP_STAGE/skills.json"; then
  PUBLISH_CATALOG=true
else
  rm -f "$SETUP_STAGE/skills.json"
  catalog_keep_existing_or_warn 'Could not refresh the skills catalog snapshot'
fi

# Every staged Node module is checked before anything is published: a broken plugin or
# native controller would crash every host hook that loads it.
while IFS= read -r -d '' staged_module; do
  node --check "$staged_module" >/dev/null || fail "Syntax check failed for staged ${staged_module#"$SETUP_STAGE/"}"
done < <(find "$SETUP_STAGE" -name '*.mjs' -type f -print0)
mkdir -p "$JEV_HOME" "$RULES_DIR"
if [ -n "$PROFILE" ]; then mkdir -p "$PROFILE_DIR"; fi
for f in ${PUBLISH_FILES[@]+"${PUBLISH_FILES[@]}"}; do
  destination="$JEV_HOME/$f"
  mkdir -p "$(dirname "$destination")"
  cp "$SETUP_STAGE/files/$f" "$destination"
done
if [ "$PUBLISH_NATIVE" = true ]; then
  mkdir -p "$JEV_HOME/plugins"
  cp -R "$SETUP_STAGE/plugins/." "$JEV_HOME/plugins/"
fi
if [ "$PUBLISH_CATALOG" = true ]; then
  cp "$SETUP_STAGE/skills.json" "$JEV_HOME/skills.json"
  info "Skills catalog snapshot installed at $JEV_HOME/skills.json"
elif [ -f "$JEV_HOME/skills.json" ]; then
  info 'Skills catalog snapshot retained'
else
  info 'No skills catalog snapshot: route-skills needs JEV_CATALOG_PATH or a jeo-skills checkout until setup is re-run online.'
fi
cp "$JEV_HOME/jev-control-plane.rule.md" "$RULES_DIR/jev-control-plane.md"
node --check "$JEV_HOME/jev-harness.mjs" >/dev/null || fail 'Harness syntax check failed'
info "Harness installed at $JEV_HOME (syntax check passed; no backend inference performed)"


write_env_file() { # write_env_file <path>; KEY=VALUE lines on stdin
  local destination="$1" directory env_tmp
  directory="$(dirname "$destination")"
  [ ! -d "$destination" ] || fail "Configuration destination is a directory: $destination"
  [ ! -L "$destination" ] || fail "Refusing symlink destination: $destination"
  mkdir -p "$directory"
  umask 177
  env_tmp="$(mktemp "$directory/.$(basename "$destination").XXXXXX")" || fail 'Cannot create Jev configuration temporary file'
  if ! cat > "$env_tmp" || ! chmod 600 "$env_tmp" || ! mv -f "$env_tmp" "$destination"; then
    rm -f "$env_tmp"
    fail "Cannot replace Jev configuration: $destination"
  fi
}
write_env() {
  if [ -z "$ROUTE_BACKEND$PRUNE_BACKEND$REVIEW_BACKEND$ROUTE_FALLBACK$PRUNE_FALLBACK$REVIEW_FALLBACK$VALIDATED_MODEL" ]; then
    write_env_file "$JEV_HOME/.env"
    return
  fi
  {
    cat
    [ -z "$VALIDATED_MODEL" ] || printf '%s=%s\n' "$VALIDATED_KEY" "$VALIDATED_MODEL"
    [ -z "$ROUTE_BACKEND" ] || printf 'JEV_ROUTE_SKILLS_BACKEND=%s\n' "$ROUTE_BACKEND"
    [ -z "$PRUNE_BACKEND" ] || printf 'JEV_PRUNE_CONTEXT_BACKEND=%s\n' "$PRUNE_BACKEND"
    [ -z "$REVIEW_BACKEND" ] || printf 'JEV_REVIEW_BACKEND=%s\n' "$REVIEW_BACKEND"
    [ -z "$ROUTE_FALLBACK" ] || printf 'JEV_ROUTE_SKILLS_FALLBACK=%s\n' "$ROUTE_FALLBACK"
    [ -z "$PRUNE_FALLBACK" ] || printf 'JEV_PRUNE_CONTEXT_FALLBACK=%s\n' "$PRUNE_FALLBACK"
    [ -z "$REVIEW_FALLBACK" ] || printf 'JEV_REVIEW_FALLBACK=%s\n' "$REVIEW_FALLBACK"
  } | write_env_file "$JEV_HOME/.env"
}
write_profile_base() {
  local enabled stored temp
  if [ -f "$PROFILE_CONFIG" ]; then
    stored="$(awk -F= '/^[[:space:]]*JEV_ENABLED[[:space:]]*=/ { value = $2; gsub(/^[[:space:]]+|[[:space:]]+$/, "", value) } END { print tolower(value) }' "$PROFILE_CONFIG")"
    case "$stored" in ''|true) enabled=true ;; false) enabled=false ;; *) fail 'Invalid JEV_ENABLED value in existing profile' ;; esac
  elif [ "$CONFIG_ONLY" = true ]; then
    enabled=false
  else
    enabled=true
  fi
  umask 177
  temp="$(mktemp "$PROFILE_DIR/.$PROFILE.env.XXXXXX")" || fail 'Cannot create profile config temporary file'
  {
    printf 'JEV_ENABLED=%s\nJEV_MODE=%s\n' "$enabled" "$MODE"
    if [ -f "$PROFILE_CONFIG" ]; then
      awk -v route="$ROUTE_BACKEND" -v prune="$PRUNE_BACKEND" -v review="$REVIEW_BACKEND" -v route_fallback="$ROUTE_FALLBACK" -v prune_fallback="$PRUNE_FALLBACK" -v review_fallback="$REVIEW_FALLBACK" '
        /^[[:space:]]*JEV_ENABLED[[:space:]]*=/ { next }
        /^[[:space:]]*JEV_MODE[[:space:]]*=/ { next }
        /^[[:space:]]*JEV_ROUTE_SKILLS_BACKEND[[:space:]]*=/ && route != "" { next }
        /^[[:space:]]*JEV_PRUNE_CONTEXT_BACKEND[[:space:]]*=/ && prune != "" { next }
        /^[[:space:]]*JEV_REVIEW_BACKEND[[:space:]]*=/ && review != "" { next }
        /^[[:space:]]*JEV_ROUTE_SKILLS_FALLBACK[[:space:]]*=/ && route_fallback != "" { next }
        /^[[:space:]]*JEV_PRUNE_CONTEXT_FALLBACK[[:space:]]*=/ && prune_fallback != "" { next }
        /^[[:space:]]*JEV_REVIEW_FALLBACK[[:space:]]*=/ && review_fallback != "" { next }
        { print }
      ' "$PROFILE_CONFIG"
    fi
    [ -z "$ROUTE_BACKEND" ] || printf 'JEV_ROUTE_SKILLS_BACKEND=%s\n' "$ROUTE_BACKEND"
    [ -z "$PRUNE_BACKEND" ] || printf 'JEV_PRUNE_CONTEXT_BACKEND=%s\n' "$PRUNE_BACKEND"
    [ -z "$REVIEW_BACKEND" ] || printf 'JEV_REVIEW_BACKEND=%s\n' "$REVIEW_BACKEND"
    [ -z "$ROUTE_FALLBACK" ] || printf 'JEV_ROUTE_SKILLS_FALLBACK=%s\n' "$ROUTE_FALLBACK"
    [ -z "$PRUNE_FALLBACK" ] || printf 'JEV_PRUNE_CONTEXT_FALLBACK=%s\n' "$PRUNE_FALLBACK"
    [ -z "$REVIEW_FALLBACK" ] || printf 'JEV_REVIEW_FALLBACK=%s\n' "$REVIEW_FALLBACK"
  } > "$temp"
  if ! chmod 600 "$temp" || ! mv -f "$temp" "$PROFILE_CONFIG"; then
    rm -f "$temp"
    fail 'Cannot update Jev profile base'
  fi
}
case "$MODE" in
  api) VALIDATED_KEY=JEV_API_VALIDATED_MODEL ;;
  local) VALIDATED_KEY=JEV_LOCAL_VALIDATED_MODEL ;;
  ollama) VALIDATED_KEY=JEV_OLLAMA_VALIDATED_MODEL ;;
  lmstudio) VALIDATED_KEY=JEV_LMSTUDIO_VALIDATED_MODEL ;;
  systemone) VALIDATED_KEY=JEV_SYSTEMONE_VALIDATED_MODEL ;;
esac
write_selected_config() {
  if [ -n "$PROFILE" ]; then
    local payload
    umask 177
    payload="$(mktemp "$SETUP_STAGE/profile-payload.XXXXXX")" || fail 'Cannot create profile config temporary file'
    if ! cat > "$payload"; then fail 'Cannot read Jev backend profile input'; fi
    [ -z "$VALIDATED_MODEL" ] || printf '%s=%s\n' "$VALIDATED_KEY" "$VALIDATED_MODEL" >> "$payload"
    write_config_only_selected < "$payload"
    rm -f "$payload"
  else
    write_env
  fi
}

profile_value() {
  local key="$1"
  [ -f "$PROFILE_MODE_CONFIG" ] || return 0
  awk -v key="$key" 'index($0, "=") > 0 { lhs = substr($0, 1, index($0, "=") - 1); gsub(/^[[:space:]]+|[[:space:]]+$/, "", lhs); if (lhs == key) { value = substr($0, index($0, "=") + 1); gsub(/^[[:space:]]+|[[:space:]]+$/, "", value); print value; exit } }' "$PROFILE_MODE_CONFIG"
}
write_config_only_selected() {
  local updates merged
  umask 177
  updates="$(mktemp "$SETUP_STAGE/profile-update.XXXXXX")" || fail 'Cannot create profile config temporary file'
  cat > "$updates" || { rm -f "$updates"; fail 'Cannot read Jev config-only profile input'; }
  if [ -f "$PROFILE_MODE_CONFIG" ]; then
    merged="$(mktemp "$SETUP_STAGE/profile-merge.XXXXXX")" || { rm -f "$updates"; fail 'Cannot create profile merge temporary file'; }
    awk -F= 'NR == FNR { key = $1; gsub(/^[[:space:]]+|[[:space:]]+$/, "", key); replace[key] = 1; next } { key = $1; gsub(/^[[:space:]]+|[[:space:]]+$/, "", key); if (!(key in replace)) print }' "$updates" "$PROFILE_MODE_CONFIG" > "$merged"
    cat "$updates" >> "$merged"
    write_env_file "$PROFILE_MODE_CONFIG" < "$merged"
    rm -f "$merged"
  else
    write_env_file "$PROFILE_MODE_CONFIG" < "$updates"
  fi
  rm -f "$updates"
  write_profile_base
}
if [ "$CONFIG_ONLY" = true ]; then
  SECRET_VALUE=""
  if [ "$KEY_ENV_SET" = true ]; then
    [ "${!KEY_ENV+x}" = x ] || fail "Secret environment variable '$KEY_ENV' is not set"
    SECRET_VALUE="${!KEY_ENV}"
    [ -n "$SECRET_VALUE" ] || fail 'Secret environment variable is empty'
    validate_flag_value "$SECRET_VALUE" 'Secret value'
  fi
  endpoint=""; model=""
  case "$MODE" in
    api)
      endpoint="${ENDPOINT_OVERRIDE:-$(profile_value JEV_API_ENDPOINT)}"; [ -n "$endpoint" ] || endpoint='https://api.typesafe.ai/v1/systemone'
      validate_endpoint_url "$endpoint" 'API endpoint'
      model="${MODEL_OVERRIDE:-$(profile_value JEV_API_MODEL)}"; [ -n "$model" ] || model='jev-latest'
      { printf 'JEV_API_ENDPOINT=%s\nJEV_API_MODEL=%s\n' "$endpoint" "$model"; [ "$KEY_ENV_SET" = true ] && printf 'JEV_API_KEY=%s\n' "$SECRET_VALUE" || :; } | write_config_only_selected
      ;;
    local)
      [ "$MODEL_DIR_OVERRIDE_SET" = false ] || :
      model="${MODEL_OVERRIDE:-$(profile_value JEV_LOCAL_MODEL)}"
      if [ "$model" = 'jev-9b-local' ] && [ "$MODEL_OVERRIDE_SET" = false ] && { [ "$MIGRATE_QEV" = true ] || [ "${JEV_MIGRATE_LEGACY_QEV:-false}" = true ]; }; then
        model=''
      fi
      if [ -z "$model" ]; then
        if [ "$AUTO_MODEL" = true ] && [ "$(detect_ram_gib)" -ge 24 ]; then
          model='h2o-lightning-4b-Q4_K_M'
        else
          model='qev-0.8b-text-Q8_0'
        fi
      fi
      case "$model" in jev-9b-local|jevos|jevos-*|qev-0.8b*|h2o-lightning-4b*) ;; *) fail 'Local model id must be qev-0.8b-text-Q8_0 (or qev-0.8b*), h2o-lightning-4b-Q4_K_M, jevos-v5, or jev-9b-local' ;; esac
      if [ "$model" = 'jev-9b-local' ]; then
        DEFAULT_LOCAL_PORT=8763
        endpoint="${ENDPOINT_OVERRIDE:-$(profile_value JEV_LOCAL_ENDPOINT)}"; [ -n "$endpoint" ] || endpoint='http://127.0.0.1:8763/v1/systemone'
        local_info="$(validate_local_endpoint "$endpoint")"
        local_host="${local_info%%$'\n'*}"; local_port="${local_info#*$'\n'}"
        model_dir="${MODEL_DIR_OVERRIDE:-$(profile_value JEV_LOCAL_MODEL_DIR)}"; [ -n "$model_dir" ] || model_dir="$JEV_HOME/models/JEV-9B"
        validate_flag_value "$model_dir" 'Model directory'
        printf 'JEV_LOCAL_ENGINE=legacy\nJEV_LOCAL_ENDPOINT=%s\nJEV_LOCAL_HOST=%s\nJEV_LOCAL_PORT=%s\nJEV_LOCAL_MODEL=%s\nJEV_LOCAL_MODEL_DIR=%s\n' "$endpoint" "$local_host" "$local_port" "$model" "$model_dir" | write_config_only_selected
      elif [[ "$model" == jevos* ]]; then
        DEFAULT_LOCAL_PORT=8017
        endpoint="${ENDPOINT_OVERRIDE:-$(profile_value JEV_LOCAL_ENDPOINT)}"; [ -n "$endpoint" ] || endpoint='http://127.0.0.1:8017/v1/systemone'
        local_info="$(validate_local_endpoint "$endpoint")"
        local_host="${local_info%%$'\n'*}"; local_port="${local_info#*$'\n'}"
        model_dir="${MODEL_DIR_OVERRIDE:-$(profile_value JEV_LOCAL_MODEL_DIR)}"; [ -n "$model_dir" ] || model_dir="$JEVOS_APP_DIR/model"
        validate_flag_value "$model_dir" 'Model directory'
        printf 'JEV_LOCAL_ENGINE=jevos\nJEV_LOCAL_ENDPOINT=%s\nJEV_LOCAL_HOST=%s\nJEV_LOCAL_PORT=%s\nJEV_LOCAL_MODEL=%s\nJEV_LOCAL_MODEL_DIR=%s\nJEV_LOCAL_BIN=%s\n' "$endpoint" "$local_host" "$local_port" "$model" "$model_dir" "$JEVOS_BIN" | write_config_only_selected
      else
        DEFAULT_LOCAL_PORT=8017
        endpoint="${ENDPOINT_OVERRIDE:-$(profile_value JEV_LOCAL_ENDPOINT)}"
        case "$endpoint" in ''|*:8763|*:8763/*) endpoint='http://127.0.0.1:8017/v1/systemone' ;; esac
        local_info="$(validate_local_endpoint "$endpoint")"
        local_host="${local_info%%$'\n'*}"; local_port="${local_info#*$'\n'}"
        model_dir="${MODEL_DIR_OVERRIDE:-$(profile_value JEV_LOCAL_MODEL_DIR)}"
        case "$model_dir" in ''|*/models/JEV-9B) model_dir="$QEV_MODELS_ROOT" ;; esac
        validate_flag_value "$model_dir" 'Model directory'
        model_file="$model_dir/$model.gguf"
        qev_llama_bin=""
        for cand in "$(command -v llama-server 2>/dev/null || true)" "$HOME/.unsloth/llama.cpp/build/bin/llama-server" "$LLAMA_ROOT/llama-server" "$LLAMA_ROOT/build/bin/llama-server"; do
          if [ -n "$cand" ] && [ -x "$cand" ]; then qev_llama_bin="$cand"; break; fi
        done
        {
          printf 'JEV_LOCAL_ENGINE=qev\nJEV_LOCAL_ENDPOINT=%s\nJEV_LOCAL_HOST=%s\nJEV_LOCAL_PORT=%s\nJEV_LOCAL_MODEL=%s\nJEV_LOCAL_MODEL_DIR=%s\nJEV_LOCAL_MODEL_FILE=%s\n' "$endpoint" "$local_host" "$local_port" "$model" "$model_dir" "$model_file"
          [ -n "$qev_llama_bin" ] && printf 'JEV_LOCAL_BIN=%s\n' "$qev_llama_bin" || :
        } | write_config_only_selected
      fi
      ;;
    ollama)
      [ "$MODEL_DIR_OVERRIDE_SET" = false ] || fail '--model-dir is only valid with local backend'
      endpoint="${ENDPOINT_OVERRIDE:-$(profile_value JEV_OLLAMA_ENDPOINT)}"; [ -n "$endpoint" ] || endpoint='http://127.0.0.1:11434'
      validate_endpoint_url "$endpoint" 'Ollama endpoint'
      model="${MODEL_OVERRIDE:-$(profile_value JEV_OLLAMA_MODEL)}"; [ -n "$model" ] || model="$(profile_value JEV_LOCAL_MODEL)"; [ -n "$model" ] || model='hf.co/mradermacher/JEV-9B-GGUF:Q4_K_M'
      printf 'JEV_OLLAMA_ENDPOINT=%s\nJEV_OLLAMA_MODEL=%s\n' "$endpoint" "$model" | write_config_only_selected
      ;;
    lmstudio)
      [ "$MODEL_DIR_OVERRIDE_SET" = false ] || fail '--model-dir is only valid with local backend'
      endpoint="${ENDPOINT_OVERRIDE:-$(profile_value JEV_LMSTUDIO_ENDPOINT)}"; [ -n "$endpoint" ] || endpoint='http://127.0.0.1:1234'
      validate_endpoint_url "$endpoint" 'LM Studio endpoint'
      model="${MODEL_OVERRIDE:-$(profile_value JEV_LMSTUDIO_MODEL)}"; [ -n "$model" ] || model="$(profile_value JEV_LOCAL_MODEL)"
      printf 'JEV_LMSTUDIO_ENDPOINT=%s\nJEV_LMSTUDIO_MODEL=%s\n' "$endpoint" "$model" | write_config_only_selected
      ;;
    systemone)
      [ "$MODEL_DIR_OVERRIDE_SET" = false ] || fail '--model-dir is only valid with local backend'
      prev_driver="$(profile_value JEV_SYSTEMONE_DRIVER)"; [ -n "$prev_driver" ] || prev_driver='typesafe'
      driver="${DRIVER_OVERRIDE:-$prev_driver}"
      case "$driver" in typesafe|decide|vllm-jev-decision|gemini-decision) ;; *) fail 'JEV_SYSTEMONE_DRIVER must be typesafe, decide, vllm-jev-decision, or gemini-decision' ;; esac
      if [ "$driver" = gemini-decision ]; then
        default_endpoint='https://generativelanguage.googleapis.com/v1beta/decisions'
        default_model='gemini-decision-2'
      else
        default_endpoint='https://api.typesafe.ai/v1/systemone'
        default_model='jev-latest'
      fi
      if [ "$DRIVER_OVERRIDE_SET" = true ] && [ "$driver" != "$prev_driver" ]; then
        endpoint="${ENDPOINT_OVERRIDE:-$default_endpoint}"
        model="${MODEL_OVERRIDE:-$default_model}"
      else
        endpoint="${ENDPOINT_OVERRIDE:-$(profile_value JEV_SYSTEMONE_ENDPOINT)}"; [ -n "$endpoint" ] || endpoint="$default_endpoint"
        model="${MODEL_OVERRIDE:-$(profile_value JEV_SYSTEMONE_MODEL)}"; [ -n "$model" ] || model="$default_model"
      fi
      validate_endpoint_url "$endpoint" 'System One endpoint'
      { printf 'JEV_SYSTEMONE_ENDPOINT=%s\nJEV_SYSTEMONE_DRIVER=%s\nJEV_SYSTEMONE_MODEL=%s\n' "$endpoint" "$driver" "$model"; [ "$KEY_ENV_SET" = true ] && printf 'JEV_SYSTEMONE_API_KEY=%s\n' "$SECRET_VALUE" || :; } | write_config_only_selected
      ;;
  esac
  info "Config-only $MODE profile '$PROFILE' written (disabled by default; no backend activation performed)."
  exit 0
fi
if [ "$MODE" = api ]; then
  if [ -n "$PROFILE" ]; then
    printf 'JEV_API_KEY=%s\nJEV_API_ENDPOINT=%s\nJEV_API_MODEL=%s\n' "$KEY" "${JEV_API_ENDPOINT:-${JEV_ENDPOINT:-https://api.typesafe.ai/v1/systemone}}" "${JEV_API_MODEL:-jev-latest}" | write_selected_config
    info "API mode configured for profile '$PROFILE' (private mode-600 files)."
  else
    printf 'JEV_MODE=api\nJEV_API_KEY=%s\nJEV_ENDPOINT=%s\n' "$KEY" "${JEV_ENDPOINT:-https://api.typesafe.ai/v1/systemone}" | write_env
    info 'API mode configured (~/.agents/jev/.env, mode 600).'
  fi
elif [ "$MODE" = ollama ]; then
  GGUF_MODEL="${JEV_LOCAL_MODEL:-hf.co/mradermacher/JEV-9B-GGUF:Q4_K_M}"
  command -v ollama >/dev/null 2>&1 || fail 'ollama CLI is required for ollama mode (brew install ollama)'
  if ! pgrep -x ollama >/dev/null 2>&1; then
    info 'Starting ollama serve in the background...'
    (nohup ollama serve >/dev/null 2>&1 &) ; sleep 2
  fi
  if ! ollama show "$GGUF_MODEL" >/dev/null 2>&1; then
    info "Pulling $GGUF_MODEL (quantized JEV-9B, ~5.6 GB)..."
    ollama pull "$GGUF_MODEL" || fail 'ollama pull failed'
  fi
  if [ -n "$PROFILE" ]; then
    printf 'JEV_LOCAL_MODEL=%s\nJEV_OLLAMA_ENDPOINT=%s\n' "$GGUF_MODEL" "${JEV_OLLAMA_ENDPOINT:-${JEV_ENDPOINT:-http://127.0.0.1:11434}}" | write_selected_config
  else
    printf 'JEV_MODE=ollama\nJEV_LOCAL_MODEL=%s\nJEV_ENDPOINT=%s\n' "$GGUF_MODEL" "${JEV_ENDPOINT:-http://127.0.0.1:11434}" | write_env
  fi
  info "Ollama mode configured${PROFILE:+ for profile '$PROFILE'} (Q4_K_M quantization, ~6 GB RAM at inference)."
  info 'Note: this is a quantized third-party distillation, not the original hosted model.'
elif [ "$MODE" = lmstudio ]; then
  [ "$(uname -s)" = Darwin ] || info 'Warning: lmstudio mode is intended for macOS.'
  if command -v lms >/dev/null 2>&1; then
    info 'Downloading quantized JEV-9B via LM Studio CLI (Q4_K_M, ~5.6 GB)...'
    lms get mradermacher/JEV-9B-GGUF@q4_k_m --gguf || info 'lms get failed — download JEV-9B-GGUF (Q4_K_M) in the LM Studio UI instead.'
    lms server start >/dev/null 2>&1 || info 'Could not start the LM Studio server — start it manually in Developer → Start Server.'
    lms load mradermacher/JEV-9B-GGUF >/dev/null 2>&1 || info 'Could not auto-load — find the exact model key with lms ls, then run lms load <model_key>.'
  else
    info 'LM Studio CLI (lms) not found. Install LM Studio (https://lmstudio.ai),'
    info 'download mradermacher/JEV-9B-GGUF (Q4_K_M), and start the server (Developer → Start Server).'
  fi
  # Model id is resolved at runtime from /v1/models (set JEV_LOCAL_MODEL to pin it).
  if [ -n "$PROFILE" ]; then
    printf 'JEV_LMSTUDIO_ENDPOINT=%s\nJEV_LOCAL_MODEL=%s\n' "${JEV_LMSTUDIO_ENDPOINT:-${JEV_ENDPOINT:-http://127.0.0.1:1234}}" "${JEV_LOCAL_MODEL:-}" | write_selected_config
  else
    printf 'JEV_MODE=lmstudio\nJEV_ENDPOINT=%s\nJEV_LOCAL_MODEL=%s\n' "${JEV_ENDPOINT:-http://127.0.0.1:1234}" "${JEV_LOCAL_MODEL:-}" | write_env
  fi
  info "LM Studio mode configured${PROFILE:+ for profile '$PROFILE'} (harness auto-detects the loaded model id)."
elif [ "$MODE" = systemone ]; then
  if [ -n "$PROFILE" ]; then
    {
      printf 'JEV_SYSTEMONE_ENDPOINT=%s\nJEV_SYSTEMONE_DRIVER=%s\nJEV_SYSTEMONE_MODEL=%s\n' "$SYSTEMONE_ENDPOINT" "$SYSTEMONE_DRIVER" "$SYSTEMONE_MODEL"
      [ -z "$SYSTEMONE_API_KEY" ] || printf 'JEV_SYSTEMONE_API_KEY=%s\n' "$SYSTEMONE_API_KEY"
      [ -z "$SYSTEMONE_HEAD_JSON" ] || printf 'JEV_SYSTEMONE_HEAD_JSON=%s\n' "$SYSTEMONE_HEAD_JSON"
      [ -z "$SYSTEMONE_CALIBRATION_JSON" ] || printf 'JEV_SYSTEMONE_CALIBRATION_JSON=%s\n' "$SYSTEMONE_CALIBRATION_JSON"
      [ -z "$SYSTEMONE_CHOICE_CAP" ] || printf 'JEV_SYSTEMONE_CHOICE_CAP=%s\n' "$SYSTEMONE_CHOICE_CAP"
    } | write_selected_config
  else
    {
      printf 'JEV_MODE=systemone\nJEV_SYSTEMONE_ENDPOINT=%s\nJEV_SYSTEMONE_DRIVER=%s\nJEV_SYSTEMONE_MODEL=%s\n' "$SYSTEMONE_ENDPOINT" "$SYSTEMONE_DRIVER" "$SYSTEMONE_MODEL"
      [ -z "$SYSTEMONE_API_KEY" ] || printf 'JEV_SYSTEMONE_API_KEY=%s\n' "$SYSTEMONE_API_KEY"
      [ -z "$SYSTEMONE_HEAD_JSON" ] || printf 'JEV_SYSTEMONE_HEAD_JSON=%s\n' "$SYSTEMONE_HEAD_JSON"
      [ -z "$SYSTEMONE_CALIBRATION_JSON" ] || printf 'JEV_SYSTEMONE_CALIBRATION_JSON=%s\n' "$SYSTEMONE_CALIBRATION_JSON"
      [ -z "$SYSTEMONE_CHOICE_CAP" ] || printf 'JEV_SYSTEMONE_CHOICE_CAP=%s\n' "$SYSTEMONE_CHOICE_CAP"
    } | write_env
  fi
  info "System One mode configured${PROFILE:+ for profile '$PROFILE'} (operator endpoint; no downloads or server start)."
else
  if [ "$LOCAL_ENGINE_KIND" = legacy ]; then
    PYBIN="$(command -v python3 || true)"; [ -n "$PYBIN" ] || fail 'python3 is required for legacy local mode (jev-9b-local)'
    VENV="$JEV_HOME/venv"
    if [ ! -x "$VENV/bin/python" ] || ! "$VENV/bin/python" -c 'import sys; sys.exit(sys.prefix == sys.base_prefix)' >/dev/null 2>&1 || ! "$VENV/bin/python" -m pip --version >/dev/null 2>&1; then
      info 'Creating/repairing Python venv (one-time)...'
      "$PYBIN" -m venv "$VENV" 2>/dev/null || "$PYBIN" -m venv --without-pip "$VENV"
    fi
    if ! "$VENV/bin/python" -c 'import torch, transformers, accelerate, huggingface_hub' >/dev/null 2>&1; then
      info 'Installing missing local backend dependencies...'
      "$VENV/bin/python" -m pip install --quiet --upgrade pip
      "$VENV/bin/python" -m pip install --quiet torch transformers accelerate "huggingface_hub[cli]" || fail 'pip install failed'
    fi
    if [ "${JEV_SKIP_MODEL_DOWNLOAD:-false}" != true ]; then
      info "Downloading/resuming $MODEL_REPO to $MODEL_DIR (~18 GB; cached files are reused)..."
      "$VENV/bin/python" - "$MODEL_REPO" "$MODEL_DIR" <<'PY' || fail 'Model download failed'
import sys
from huggingface_hub import snapshot_download
snapshot_download(repo_id=sys.argv[1], local_dir=sys.argv[2])
PY
    fi
    if [ -n "$PROFILE" ]; then
      printf 'JEV_LOCAL_ENGINE=legacy\nJEV_LOCAL_MODEL=jev-9b-local\nJEV_LOCAL_MODEL_DIR=%s\nJEV_LOCAL_ENDPOINT=%s\nJEV_LOCAL_HOST=%s\nJEV_LOCAL_PORT=%s\n' "$MODEL_DIR" "${JEV_LOCAL_ENDPOINT:-${JEV_ENDPOINT:-http://127.0.0.1:8763/v1/systemone}}" "${JEV_LOCAL_HOST:-127.0.0.1}" "${JEV_LOCAL_PORT:-8763}" | write_selected_config
      JEV_MODE=local "$VENV/bin/python" "$JEV_HOME/jev_local_server.py" --check --profile "$PROFILE" >/dev/null || fail 'Local server structural check failed'
      info "Local mode configured for profile '$PROFILE'. Start the backend with:"
      info "  JEV_PROFILE=$PROFILE $VENV/bin/python $JEV_HOME/jev_local_server.py --profile $PROFILE"
    else
      printf 'JEV_MODE=local\nJEV_LOCAL_ENGINE=legacy\nJEV_LOCAL_MODEL=jev-9b-local\nJEV_LOCAL_MODEL_DIR=%s\nJEV_ENDPOINT=%s\n' "$MODEL_DIR" "${JEV_ENDPOINT:-http://127.0.0.1:8763/v1/systemone}" | write_env
      "$VENV/bin/python" "$JEV_HOME/jev_local_server.py" --check >/dev/null || fail 'Local server structural check failed'
      info 'Local mode configured. Start the backend with:'
      info "  $VENV/bin/python $JEV_HOME/jev_local_server.py"
    fi
    info 'Note: JEV-9B is a third-party distillation of Jev 1.13, not the original hosted model.'
  elif [ "$LOCAL_ENGINE_KIND" = jevos ]; then
    LOCAL_MODEL="${JEV_LOCAL_MODEL:-jevos-v5}"
    DEFAULT_LOCAL_PORT=8017
    LOCAL_ENDPOINT_VAL="${JEV_LOCAL_ENDPOINT:-${JEV_ENDPOINT:-http://127.0.0.1:8017/v1/systemone}}"
    local_info="$(validate_local_endpoint "$LOCAL_ENDPOINT_VAL")"
    local_host="${local_info%%$'\n'*}"; local_port="${local_info#*$'\n'}"
    jevos_asset=""
    case "$(uname -s):$(uname -m)" in
      Darwin:arm64) jevos_asset="jev-macos-arm64.tar.gz" ;;
      Linux:x86_64|Linux:amd64) jevos_asset="jev-linux-x64.tar.gz" ;;
    esac
    jevos_model_present=false
    if [ -f "$MODEL_DIR/model.json" ] && [ -f "$MODEL_DIR/openvino_model.bin" ] && [ -f "$MODEL_DIR/openvino_model.xml" ] && [ -f "$MODEL_DIR/tokenizer.gguf" ]; then
      jevos_model_present=true
    fi
    if [ "${JEV_SKIP_MODEL_DOWNLOAD:-false}" != true ] && { [ ! -x "$JEVOS_BIN" ] || [ "$jevos_model_present" != true ]; }; then
      [ -n "$jevos_asset" ] || fail "Prebuilt jevos-v5 binaries support macOS arm64 and Linux x86_64; use default qev-0.8b-text-Q8_0 or --model jev-9b-local"
      command -v curl >/dev/null 2>&1 || fail 'curl is required to download jevos-v5'
      command -v tar >/dev/null 2>&1 || fail 'tar is required to unpack jevos-v5'
      command -v unzip >/dev/null 2>&1 || fail 'unzip is required to unpack jevos-v5-openvino-int8.zip'
      verify_sha256() {
        local sums_file="$1" target_file="$2" base expected actual
        base="$(basename "$target_file")"
        expected="$(awk -v name="$base" '{ gsub(/\r$/, "") } $2 == name || $2 == ("*" name) { print $1; exit }' "$sums_file")"
        [ -n "$expected" ] || fail "Missing SHA-256 entry for $base in SHA256SUMS.txt"
        if command -v shasum >/dev/null 2>&1; then
          actual="$(shasum -a 256 "$target_file" | awk '{print $1}')"
        elif command -v sha256sum >/dev/null 2>&1; then
          actual="$(sha256sum "$target_file" | awk '{print $1}')"
        else
          actual="$(python3 -c 'import hashlib,sys; print(hashlib.sha256(open(sys.argv[1],"rb").read()).hexdigest())' "$target_file")"
        fi
        [ "$actual" = "$expected" ] || fail "SHA-256 verification failed for $base"
      }
      JEVOS_STAGE="$SETUP_STAGE/jevos"
      mkdir -p "$JEVOS_STAGE/model-unpack"
      info "Downloading jevos-v5 ($jevos_asset + OpenVINO INT8 model, ~650 MB)..."
      curl -fsSL "$JEVOS_RELEASE_BASE/SHA256SUMS.txt" -o "$JEVOS_STAGE/SHA256SUMS.txt" || fail 'Failed to download jevos-v5 SHA256SUMS.txt'
      if [ ! -x "$JEVOS_BIN" ]; then
        curl -fsSL "$JEVOS_RELEASE_BASE/$jevos_asset" -o "$JEVOS_STAGE/$jevos_asset" || fail "Failed to download $jevos_asset"
        verify_sha256 "$JEVOS_STAGE/SHA256SUMS.txt" "$JEVOS_STAGE/$jevos_asset"
        mkdir -p "$JEVOS_ROOT"
        tar -xzf "$JEVOS_STAGE/$jevos_asset" -C "$JEVOS_ROOT" || fail "Failed to extract $jevos_asset"
      fi
      if [ "$jevos_model_present" != true ]; then
        curl -fsSL "$JEVOS_RELEASE_BASE/jevos-v5-openvino-int8.zip" -o "$JEVOS_STAGE/jevos-v5-openvino-int8.zip" || fail 'Failed to download jevos-v5-openvino-int8.zip'
        verify_sha256 "$JEVOS_STAGE/SHA256SUMS.txt" "$JEVOS_STAGE/jevos-v5-openvino-int8.zip"
        unzip -oq "$JEVOS_STAGE/jevos-v5-openvino-int8.zip" -d "$JEVOS_STAGE/model-unpack" || fail 'Failed to extract jevos-v5-openvino-int8.zip'
        mkdir -p "$MODEL_DIR"
        if [ -d "$JEVOS_STAGE/model-unpack/model" ]; then
          cp -R "$JEVOS_STAGE/model-unpack/model/." "$MODEL_DIR/"
        else
          cp -R "$JEVOS_STAGE/model-unpack/." "$MODEL_DIR/"
        fi
      fi
    elif [ -x "$JEVOS_BIN" ] && [ "$jevos_model_present" = true ]; then
      info "jevos-v5 binary and OpenVINO INT8 model already present at $JEVOS_APP_DIR."
    fi
    if [ -n "$PROFILE" ]; then
      printf 'JEV_LOCAL_ENGINE=jevos\nJEV_LOCAL_MODEL=%s\nJEV_LOCAL_MODEL_DIR=%s\nJEV_LOCAL_BIN=%s\nJEV_LOCAL_ENDPOINT=%s\nJEV_LOCAL_HOST=%s\nJEV_LOCAL_PORT=%s\n' "$LOCAL_MODEL" "$MODEL_DIR" "$JEVOS_BIN" "$LOCAL_ENDPOINT_VAL" "$local_host" "$local_port" | write_selected_config
    else
      printf 'JEV_MODE=local\nJEV_LOCAL_ENGINE=jevos\nJEV_LOCAL_MODEL=%s\nJEV_LOCAL_MODEL_DIR=%s\nJEV_LOCAL_BIN=%s\nJEV_ENDPOINT=%s\n' "$LOCAL_MODEL" "$MODEL_DIR" "$JEVOS_BIN" "$LOCAL_ENDPOINT_VAL" | write_env
    fi
    local_url_host="$local_host"
    case "$local_url_host" in *:*) local_url_host="[$local_url_host]" ;; esac
    health_url="http://$local_url_host:$local_port/health"
    _profile_disabled=false
    if [ -n "$PROFILE" ] && [ -f "$PROFILE_CONFIG" ] && grep -q '^JEV_ENABLED=false$' "$PROFILE_CONFIG"; then
      _profile_disabled=true
    fi
    if [ "$_profile_disabled" != true ] && [ "${JEV_SKIP_SERVER_START:-false}" != true ] && [ -x "$JEVOS_BIN" ] && [ -f "$MODEL_DIR/openvino_model.bin" ]; then
      PID_FILE="$RUN_DIR/local-${local_port}.pid"
      if [ -f "$PID_FILE" ] && [ ! -L "$PID_FILE" ]; then
        IFS=$'\t' read -r old_pid old_engine old_model _old_host _old_port < "$PID_FILE" || true
        if [[ ! "${old_pid:-}" =~ ^[0-9]+$ ]] || ! kill -0 "$old_pid" 2>/dev/null; then
          rm -f "$PID_FILE"
        elif [ "${old_engine:-}" != "jevos" ] || [ "${old_model:-}" != "$LOCAL_MODEL" ]; then
          stop_managed_server "$PID_FILE" || true
        fi
      fi
      if curl -fsS --noproxy '*' --max-time 2 "$health_url" >/dev/null 2>&1; then
        if ! probe_systemone_endpoint "$LOCAL_ENDPOINT_VAL" "$LOCAL_MODEL"; then
          fail "System One probe failed for $LOCAL_ENDPOINT_VAL (port is occupied by an incompatible service)"
        fi
        info "jevos server already listening on http://$local_url_host:$local_port"
      else
        mkdir -p "$JEVOS_ROOT"
        info "Starting jevos server on http://$local_url_host:$local_port ..."
        nohup "$JEVOS_BIN" serve --host "$local_host" --port "$local_port" --model-dir "$MODEL_DIR" </dev/null > "$JEVOS_ROOT/jevos.log" 2>&1 &
        server_pid=$!
        write_pid_file "$PID_FILE" "$server_pid" "jevos" "$LOCAL_MODEL" "$local_host" "$local_port"
        jevos_ready=false
        jevos_crashed=false
        for _wait_sec in $(seq 1 60); do
          if curl -fsS --noproxy '*' --max-time 1 "$health_url" >/dev/null 2>&1; then
            jevos_ready=true
            break
          fi
          if ! kill -0 "$server_pid" 2>/dev/null; then
            rm -f "$PID_FILE"
            jevos_crashed=true
            break
          fi
          sleep 0.25
        done
        if [ "$jevos_ready" = true ]; then
          info "jevos server ready on $LOCAL_ENDPOINT_VAL (PID $server_pid)"
        elif [ "$jevos_crashed" = true ]; then
          rm -f "$PID_FILE"
          fail "jevos server exited early before becoming ready (check $JEVOS_ROOT/jevos.log)"
        else
          info "jevos server still warming up (PID $server_pid; check $JEVOS_ROOT/jevos.log)"
        fi
      fi
    fi
    info "Local mode configured${PROFILE:+ for profile '$PROFILE'} with $LOCAL_MODEL ($LOCAL_ENDPOINT_VAL)."
    info "Note: jevos-v5 is an open-source OpenVINO INT8 decision model (feder-cr/jev), not the original hosted TypeSafe Jev model."
  else
    _def_qev_model='qev-0.8b-text-Q8_0'
    _ram_gib="$(detect_ram_gib)"
    if [ "$AUTO_MODEL" = true ] && [ "$_ram_gib" -ge 24 ]; then
      _def_qev_model='h2o-lightning-4b-Q4_K_M'
    elif [ -z "${JEV_LOCAL_MODEL:-}" ] && [ "$_ram_gib" -ge 24 ]; then
      info "Detected ${_ram_gib} GiB RAM: optional 4B local model available via --model h2o-lightning-4b-Q4_K_M (or --auto-model)."
    fi
    LOCAL_MODEL="${JEV_LOCAL_MODEL:-$_def_qev_model}"
    if [ "$LOCAL_MODEL" = 'jev-9b-local' ] && { [ "$MIGRATE_QEV" = true ] || [ "${JEV_MIGRATE_LEGACY_QEV:-false}" = true ]; }; then
      LOCAL_MODEL="$_def_qev_model"
    fi
    DEFAULT_LOCAL_PORT=8017
    LOCAL_ENDPOINT_VAL="${JEV_LOCAL_ENDPOINT:-${JEV_ENDPOINT:-http://127.0.0.1:8017/v1/systemone}}"
    case "$LOCAL_ENDPOINT_VAL" in *:8763|*:8763/*) [ "$ENDPOINT_OVERRIDE_SET" = false ] && LOCAL_ENDPOINT_VAL='http://127.0.0.1:8017/v1/systemone' ;; esac
    case "$MODEL_DIR" in */models/JEV-9B) MODEL_DIR="$QEV_MODELS_ROOT" ;; esac
    local_info="$(validate_local_endpoint "$LOCAL_ENDPOINT_VAL")"
    local_host="${local_info%%$'\n'*}"; local_port="${local_info#*$'\n'}"
    case "$LOCAL_MODEL" in
      h2o-lightning-4b*)
        QEV_REPO_BASE="${JEV_QEV_MODEL_BASE:-https://huggingface.co/h2oai/h2o-lightning-4b-gguf/resolve/main}"
        GGUF_NAME="${LOCAL_MODEL%.gguf}.gguf"
        GGUF_SHA256="${JEV_QEV_SHA256:-}"
        if [ "$GGUF_NAME" = 'h2o-lightning-4b-Q4_K_M.gguf' ] && [ -z "$GGUF_SHA256" ]; then
          GGUF_SHA256="5ec969c6edbad5f1750141742f635cc7f01576bf9432151f730f0a6c30042768"
        fi
        ;;
      *)
        QEV_REPO_BASE="${JEV_QEV_MODEL_BASE:-https://huggingface.co/labqoat/qev-0.8b-GGUF/resolve/main}"
        GGUF_NAME="${LOCAL_MODEL%.gguf}.gguf"
        GGUF_SHA256="${JEV_QEV_SHA256:-}"
        if [ "$GGUF_NAME" = 'qev-0.8b-text-Q8_0.gguf' ] && [ -z "$GGUF_SHA256" ]; then
          GGUF_SHA256="07856dd5d6c7d1e19a9579ef324e5377649890a6438f7735ea5ac8935f2b2140"
        fi
        ;;
    esac
    MODEL_FILE="${JEV_LOCAL_MODEL_FILE:-$MODEL_DIR/$GGUF_NAME}"
    sha256_file() {
      local f="$1"
      if command -v shasum >/dev/null 2>&1; then
        shasum -a 256 "$f" | awk '{print $1}'
      elif command -v sha256sum >/dev/null 2>&1; then
        sha256sum "$f" | awk '{print $1}'
      else
        python3 -c 'import hashlib,sys; print(hashlib.sha256(open(sys.argv[1],"rb").read()).hexdigest())' "$f"
      fi
    }
    LLAMA_BIN="${JEV_LLAMA_SERVER_BIN:-}"
    if [ -z "$LLAMA_BIN" ]; then
      for cand in \
        "$(command -v llama-server 2>/dev/null || true)" \
        "$HOME/.unsloth/llama.cpp/build/bin/llama-server" \
        "$LLAMA_ROOT/llama-server" \
        "$LLAMA_ROOT/build/bin/llama-server"; do
        if [ -n "$cand" ] && [ -x "$cand" ]; then
          LLAMA_BIN="$cand"
          break
        fi
      done
    fi
    if [ "${JEV_SKIP_MODEL_DOWNLOAD:-false}" != true ]; then
      command -v curl >/dev/null 2>&1 || fail 'curl is required to download local qev/llama-server assets'
      if [ -z "$LLAMA_BIN" ] || [ ! -x "$LLAMA_BIN" ]; then
        llama_asset=""; llama_sha=""
        case "$(uname -s):$(uname -m)" in
          Darwin:arm64)
            llama_asset="llama-b12359-bin-macos-arm64.tar.gz"
            llama_sha="82b00abc740160e1b9980e6cc79c117345fa34af058c80e6c0a69aa8ddccde75"
            ;;
          Darwin:x86_64)
            llama_asset="llama-b12359-bin-macos-x64.tar.gz"
            llama_sha="25320d529077ef5a3d16e7b5da26438f7221d88c8c0930a32b0c79457f5eede56"
            ;;
          Linux:x86_64|Linux:amd64)
            if command -v nvidia-smi >/dev/null 2>&1; then
              llama_asset="llama-b12359-bin-ubuntu-cuda-12.8-x64.tar.gz"
              llama_sha="50c937bec5bbd9f74c99138034f7403283ee21f1943f2429d7b1e4c079eafc11"
            else
              llama_asset="llama-b12359-bin-ubuntu-x64.tar.gz"
              llama_sha="0bc1f091e8916102b6d8f2cf944233a620e90a0f856c72d0ce41150c65c2e72e"
            fi
            ;;
          Linux:aarch64|Linux:arm64)
            llama_asset="llama-b12359-bin-ubuntu-arm64.tar.gz"
            llama_sha="dc7aa17a67884619b7223870aca9fd6addbc01717713b04a714add1c31137359"
            ;;
          MINGW*:x86_64|MINGW*:amd64|MSYS*:x86_64|MSYS*:amd64|CYGWIN*:x86_64|CYGWIN*:amd64|Windows_NT:x86_64|Windows_NT:amd64)
            llama_asset="llama-b12359-bin-win-cpu-x64.zip"
            llama_sha="837c1655e87df3b66989f4be33a792a1399c785bf259038dc75c900096683e69"
            ;;
          MINGW*:aarch64|MINGW*:arm64|MSYS*:aarch64|MSYS*:arm64|CYGWIN*:aarch64|CYGWIN*:arm64|Windows_NT:aarch64|Windows_NT:arm64)
            llama_asset="llama-b12359-bin-win-cpu-arm64.zip"
            llama_sha="d27564c754478d2832789dfcebfc5ace018e36a224c41d810b7cbc1ba8243ec0"
            ;;
        esac
        [ -n "$llama_asset" ] || fail "No prebuilt llama-server binary for $(uname -s)/$(uname -m); install llama-server (>= b11622) or pass --model jevos-v5"
        LLAMA_STAGE="$SETUP_STAGE/llama"
        mkdir -p "$LLAMA_STAGE/unpack"
        info "Downloading llama-server ($llama_asset)..."
        curl -fsSL "$LLAMA_RELEASE_BASE/$llama_asset" -o "$LLAMA_STAGE/$llama_asset" || fail "Failed to download $llama_asset"
        actual_llama_sha="$(sha256_file "$LLAMA_STAGE/$llama_asset")"
        [ "$actual_llama_sha" = "$llama_sha" ] || fail "SHA-256 verification failed for $llama_asset"
        case "$llama_asset" in
          *.zip)
            if command -v unzip >/dev/null 2>&1; then
              unzip -q "$LLAMA_STAGE/$llama_asset" -d "$LLAMA_STAGE/unpack" || fail "Failed to extract $llama_asset"
            elif command -v python3 >/dev/null 2>&1; then
              python3 -m zipfile -e "$LLAMA_STAGE/$llama_asset" "$LLAMA_STAGE/unpack" || fail "Failed to extract $llama_asset"
            else
              fail 'unzip or python3 is required to unpack llama-server zip'
            fi
            ;;
          *)
            command -v tar >/dev/null 2>&1 || fail 'tar is required to unpack llama-server'
            tar -xzf "$LLAMA_STAGE/$llama_asset" -C "$LLAMA_STAGE/unpack" || fail "Failed to extract $llama_asset"
            ;;
        esac
        mkdir -p "$LLAMA_ROOT"
        found_srv="$(find "$LLAMA_STAGE/unpack" \( -name 'llama-server' -o -name 'llama-server.exe' \) -type f -print -quit)"
        [ -n "$found_srv" ] || fail "llama-server binary not found inside $llama_asset"
        cp -R "$(dirname "$found_srv")/." "$LLAMA_ROOT/"
        srv_name="$(basename "$found_srv")"
        chmod 755 "$LLAMA_ROOT/$srv_name"
        LLAMA_BIN="$LLAMA_ROOT/$srv_name"
      fi
      if [ ! -f "$MODEL_FILE" ] || [ ! -s "$MODEL_FILE" ]; then
        mkdir -p "$MODEL_DIR"
        MODEL_STAGE="$SETUP_STAGE/$GGUF_NAME"
        info "Downloading $LOCAL_MODEL ($GGUF_NAME, tuned for 16GB RAM / 6GB VRAM)..."
        curl -fsSL "$QEV_REPO_BASE/$GGUF_NAME" -o "$MODEL_STAGE" || fail "Failed to download $GGUF_NAME"
        if [ -n "$GGUF_SHA256" ]; then
          actual_gguf_sha="$(sha256_file "$MODEL_STAGE")"
          [ "$actual_gguf_sha" = "$GGUF_SHA256" ] || fail "SHA-256 verification failed for $GGUF_NAME"
        fi
        mv -f "$MODEL_STAGE" "$MODEL_FILE"
      else
        info "$LOCAL_MODEL already present at $MODEL_FILE."
      fi
    fi
    if [ -z "$LLAMA_BIN" ]; then
      case "$(uname -s)" in
        MINGW*|MSYS*|CYGWIN*|Windows_NT) LLAMA_BIN="$LLAMA_ROOT/llama-server.exe" ;;
        *) LLAMA_BIN="$LLAMA_ROOT/llama-server" ;;
      esac
    fi
    if [ -n "$PROFILE" ]; then
      printf 'JEV_LOCAL_ENGINE=qev\nJEV_LOCAL_MODEL=%s\nJEV_LOCAL_MODEL_DIR=%s\nJEV_LOCAL_MODEL_FILE=%s\nJEV_LOCAL_BIN=%s\nJEV_LOCAL_ENDPOINT=%s\nJEV_LOCAL_HOST=%s\nJEV_LOCAL_PORT=%s\n' "$LOCAL_MODEL" "$MODEL_DIR" "$MODEL_FILE" "$LLAMA_BIN" "$LOCAL_ENDPOINT_VAL" "$local_host" "$local_port" | write_selected_config
    else
      printf 'JEV_MODE=local\nJEV_LOCAL_ENGINE=qev\nJEV_LOCAL_MODEL=%s\nJEV_LOCAL_MODEL_DIR=%s\nJEV_LOCAL_MODEL_FILE=%s\nJEV_LOCAL_BIN=%s\nJEV_ENDPOINT=%s\n' "$LOCAL_MODEL" "$MODEL_DIR" "$MODEL_FILE" "$LLAMA_BIN" "$LOCAL_ENDPOINT_VAL" | write_env
    fi
    local_url_host="$local_host"
    case "$local_url_host" in *:*) local_url_host="[$local_url_host]" ;; esac
    health_url="http://$local_url_host:$local_port/health"
    _profile_disabled=false
    if [ -n "$PROFILE" ] && [ -f "$PROFILE_CONFIG" ] && grep -q '^JEV_ENABLED=false$' "$PROFILE_CONFIG"; then
      _profile_disabled=true
    fi
    use_gateway=false
    if [ "${JEV_QEV_GATEWAY:-on}" != "off" ] && [ "${JEV_QEV_GATEWAY:-on}" != "false" ] && [ -f "$JEV_HOME/jev-gateway.mjs" ] && command -v node >/dev/null 2>&1; then
      use_gateway=true
    fi
    qev_slots="${JEV_QEV_SLOTS:-1}"
    [[ "$qev_slots" =~ ^[0-9]+$ ]] && [ "$qev_slots" -ge 1 ] || qev_slots=1
    if [ "$use_gateway" = true ]; then
      if [ -n "${JEV_QEV_BACKEND_PORT:-}" ] && [[ "${JEV_QEV_BACKEND_PORT}" =~ ^[0-9]+$ ]]; then
        backend_port="$JEV_QEV_BACKEND_PORT"
      elif [ "$local_port" = "8017" ]; then
        backend_port=18017
      else
        backend_port="$(node -e "const net=require('node:net');const s=net.createServer();s.listen(0,'$local_host',()=>{console.log(s.address().port);s.close();});")"
      fi
    else
      backend_port="$local_port"
    fi
    if [ "$_profile_disabled" != true ] && [ "$INSTALL_DAEMON" != true ] && [ "${JEV_SKIP_SERVER_START:-false}" != true ] && [ -x "$LLAMA_BIN" ] && [ -f "$MODEL_FILE" ]; then
      PID_FILE="$RUN_DIR/local-${local_port}.pid"
      BACKEND_PID_FILE="$RUN_DIR/backend-${local_port}.pid"
      if [ -f "$PID_FILE" ] && [ ! -L "$PID_FILE" ]; then
        IFS=$'\t' read -r old_pid old_engine old_model _old_host _old_port < "$PID_FILE" || true
        if [[ ! "${old_pid:-}" =~ ^[0-9]+$ ]] || ! kill -0 "$old_pid" 2>/dev/null; then
          rm -f "$PID_FILE"
          [ -f "$BACKEND_PID_FILE" ] && stop_managed_server "$PID_FILE" || true
        elif [ "${old_engine:-}" != "qev" ] || [ "${old_model:-}" != "$LOCAL_MODEL" ]; then
          stop_managed_server "$PID_FILE" || true
        fi
      fi
      if curl -fsS --noproxy '*' --max-time 2 "$health_url" >/dev/null 2>&1; then
        if ! probe_systemone_endpoint "$LOCAL_ENDPOINT_VAL" "$LOCAL_MODEL"; then
          fail "System One probe failed for $LOCAL_ENDPOINT_VAL (port is occupied by an incompatible service)"
        fi
        info "Local qev llama-server already listening on http://$local_url_host:$local_port"
      else
        mkdir -p "$MODEL_DIR"
        if [ "$qev_slots" -gt 1 ]; then
          kv_args=(-np "$qev_slots" --kv-unified --kv-unified-per-slot "${JEV_QEV_CTX:-32768}")
        else
          kv_args=(-np 1 --no-kv-unified)
        fi
        info "Starting $LOCAL_MODEL via llama-server on http://$local_url_host:$backend_port ..."
        nohup "$LLAMA_BIN" -m "$MODEL_FILE" --alias "$LOCAL_MODEL" --host "$local_host" --port "$backend_port" -c "${JEV_QEV_CTX:-32768}" --cache-reuse 256 "${kv_args[@]}" -fa on -b 2048 -ub 1024 -ctk q8_0 -ctv q8_0 -ngl 99 --no-webui </dev/null > "$MODEL_DIR/llama-server.log" 2>&1 &
        server_pid=$!
        backend_health_url="http://$local_url_host:$backend_port/health"
        qev_ready=false
        qev_crashed=false
        gw_crashed=false
        for _wait_sec in $(seq 1 80); do
          if curl -fsS --noproxy '*' --max-time 1 "$backend_health_url" >/dev/null 2>&1; then
            qev_ready=true
            break
          fi
          if ! kill -0 "$server_pid" 2>/dev/null; then
            qev_crashed=true
            break
          fi
          sleep 0.25
        done
        if [ "$use_gateway" = true ] && [ "$qev_crashed" != true ]; then
          write_pid_file "$BACKEND_PID_FILE" "$server_pid" "qev-backend" "$LOCAL_MODEL" "$local_host" "$backend_port"
          info "Starting jev-gateway queue proxy on http://$local_url_host:$local_port -> http://$local_url_host:$backend_port ..."
          nohup node "$JEV_HOME/jev-gateway.mjs" --host "$local_host" --port "$local_port" --upstream "http://$local_url_host:$backend_port" --concurrency "$qev_slots" </dev/null > "$MODEL_DIR/jev-gateway.log" 2>&1 &
          gw_pid=$!
          write_pid_file "$PID_FILE" "$gw_pid" "qev" "$LOCAL_MODEL" "$local_host" "$local_port"
          qev_ready=false
          for _wait_sec in $(seq 1 40); do
            if curl -fsS --noproxy '*' --max-time 1 "$health_url" >/dev/null 2>&1; then
              qev_ready=true
              break
            fi
            if ! kill -0 "$gw_pid" 2>/dev/null; then
              gw_crashed=true
              break
            fi
            if ! kill -0 "$server_pid" 2>/dev/null; then
              qev_crashed=true
              break
            fi
            sleep 0.25
          done
        elif [ "$qev_crashed" != true ]; then
          write_pid_file "$PID_FILE" "$server_pid" "qev" "$LOCAL_MODEL" "$local_host" "$local_port"
        fi
        if [ "$qev_ready" = true ]; then
          info "Local $LOCAL_MODEL ready on $LOCAL_ENDPOINT_VAL"
        elif [ "$gw_crashed" = true ]; then
          stop_managed_server "$PID_FILE" || true
          fail "jev-gateway exited early before becoming ready (check $MODEL_DIR/jev-gateway.log)"
        elif [ "$qev_crashed" = true ]; then
          stop_managed_server "$PID_FILE" || true
          fail "Local $LOCAL_MODEL exited early before becoming ready (check $MODEL_DIR/llama-server.log)"
        else
          info "Local $LOCAL_MODEL still warming up (check $MODEL_DIR/llama-server.log)"
        fi
      fi
    fi
    info "Local mode configured${PROFILE:+ for profile '$PROFILE'} with $LOCAL_MODEL ($LOCAL_ENDPOINT_VAL)."
    info "Note: $LOCAL_MODEL is an open-weight System One decision model (~1.0 GB RAM/VRAM), not TypeSafe's calibrated cloud Jev."
    if [ "$INSTALL_DAEMON" = true ] && [ "$(uname -s)" = Darwin ] && [ -x "$LLAMA_BIN" ] && [ -f "$MODEL_FILE" ] && [ -f "$JEV_HOME/com.jeo-skills.qev-server.plist" ]; then
      LAUNCH_DIR="$HOME/Library/LaunchAgents"
      PLIST_DST="$LAUNCH_DIR/com.jeo-skills.qev-server.plist"
      GW_PLIST_DST="$LAUNCH_DIR/com.jeo-skills.qev-gateway.plist"
      mkdir -p "$LAUNCH_DIR"
      python3 -c '
import pathlib, re, sys
tpl = pathlib.Path(sys.argv[1]).read_text()
for k, v in zip(["__LLAMA_BIN__", "__MODEL_FILE__", "__MODEL_NAME__", "__HOST__", "__PORT__", "__LOG_PATH__"], sys.argv[2:8]):
    tpl = tpl.replace(k, v)
ctx = sys.argv[8]
if ctx.isdigit():
    tpl = re.sub(r"(<string>-c</string>\s*<string>)\d+(</string>)", rf"\g<1>{ctx}\g<2>", tpl, count=1)
slots = int(sys.argv[9]) if sys.argv[9].isdigit() and int(sys.argv[9]) >= 1 else 1
if slots > 1:
    tpl = re.sub(r"<string>-np</string>\s*<string>1</string>\s*<string>--no-kv-unified</string>", f"<string>-np</string>\n    <string>{slots}</string>\n    <string>--kv-unified</string>\n    <string>--kv-unified-per-slot</string>\n    <string>{ctx if ctx.isdigit() else 32768}</string>", tpl)
pathlib.Path(sys.argv[10]).write_text(tpl)
' "$JEV_HOME/com.jeo-skills.qev-server.plist" "$LLAMA_BIN" "$MODEL_FILE" "$LOCAL_MODEL" "$local_host" "$backend_port" "$MODEL_DIR/llama-server.log" "${JEV_QEV_CTX:-32768}" "$qev_slots" "$PLIST_DST"
      if [ "$use_gateway" = true ] && [ -f "$JEV_HOME/com.jeo-skills.qev-gateway.plist" ]; then
        NODE_BIN="$(command -v node)"
        python3 -c '
import pathlib, sys
tpl = pathlib.Path(sys.argv[1]).read_text()
for k, v in zip(["__NODE_BIN__", "__GATEWAY_SCRIPT__", "__HOST__", "__PORT__", "__UPSTREAM__", "__CONCURRENCY__", "__LOG_PATH__"], sys.argv[2:9]):
    tpl = tpl.replace(k, v)
pathlib.Path(sys.argv[9]).write_text(tpl)
' "$JEV_HOME/com.jeo-skills.qev-gateway.plist" "$NODE_BIN" "$JEV_HOME/jev-gateway.mjs" "$local_host" "$local_port" "http://$local_url_host:$backend_port" "$qev_slots" "$MODEL_DIR/jev-gateway.log" "$GW_PLIST_DST"
      fi
      if command -v launchctl >/dev/null 2>&1; then
        PID_FILE="$RUN_DIR/local-${local_port}.pid"
        stop_managed_server "$PID_FILE" >/dev/null 2>&1 || true
        launchctl bootout "gui/$(id -u)" "$GW_PLIST_DST" >/dev/null 2>&1 || true
        launchctl bootout "gui/$(id -u)" "$PLIST_DST" >/dev/null 2>&1 || true
        sleep 1
        launchd_load "$PLIST_DST"
        if [ "$use_gateway" = true ] && [ -f "$GW_PLIST_DST" ]; then
          for _ in $(seq 1 40); do
            curl -fsS --noproxy '*' --max-time 1 "http://$local_url_host:$backend_port/health" >/dev/null 2>&1 && break
            sleep 0.25
          done
          launchd_load "$GW_PLIST_DST"
        fi
        for _ in $(seq 1 40); do
          curl -fsS --noproxy '*' --max-time 1 "$health_url" >/dev/null 2>&1 && break
          sleep 0.25
        done
      fi
      info "Installed macOS launchd daemon at $PLIST_DST${use_gateway:+ and $GW_PLIST_DST}"
    fi
    if [ "${JEV_ROUTING_MODELS:-auto}" = on ] || { [ "${JEV_ROUTING_MODELS:-auto}" = auto ] && [ "$INSTALL_DAEMON" = true ]; }; then
      EMBED_DIR="$JEV_HOME/models/bge-m3"
      EMBED_FILE="$EMBED_DIR/bge-m3-Q8_0.gguf"
      EMBED_URL="${JEV_EMBED_MODEL_URL:-https://huggingface.co/gpustack/bge-m3-GGUF/resolve/main/bge-m3-Q8_0.gguf}"
      EMBED_PORT="${JEV_EMBED_PORT:-18018}"
      RERANK_DIR="$JEV_HOME/models/bge-reranker-v2-m3"
      RERANK_FILE="$RERANK_DIR/bge-reranker-v2-m3-Q8_0.gguf"
      RERANK_URL="${JEV_RERANK_MODEL_URL:-https://huggingface.co/gpustack/bge-reranker-v2-m3-GGUF/resolve/main/bge-reranker-v2-m3-Q8_0.gguf}"
      RERANK_PORT="${JEV_RERANK_PORT:-18019}"
      if [ "${JEV_SKIP_MODEL_DOWNLOAD:-false}" != true ] && command -v curl >/dev/null 2>&1; then
        if [ ! -s "$EMBED_FILE" ]; then
          mkdir -p "$EMBED_DIR"
          info "Downloading routing embedding model (bge-m3-Q8_0.gguf)..."
          if curl -fSL "$EMBED_URL" -o "$EMBED_FILE.part"; then
            mv "$EMBED_FILE.part" "$EMBED_FILE"
          else
            rm -f "$EMBED_FILE.part"
            info "WARNING: could not download bge-m3-Q8_0.gguf (hybrid routing will fall back to BM25)"
          fi
        fi
        if [ ! -s "$RERANK_FILE" ]; then
          mkdir -p "$RERANK_DIR"
          info "Downloading routing cross-encoder reranker (bge-reranker-v2-m3-Q8_0.gguf)..."
          if curl -fSL "$RERANK_URL" -o "$RERANK_FILE.part"; then
            mv "$RERANK_FILE.part" "$RERANK_FILE"
          else
            rm -f "$RERANK_FILE.part"
            info "WARNING: could not download bge-reranker-v2-m3-Q8_0.gguf (routing will fall back to qev-0.8b)"
          fi
        fi
      fi
      if [ "$INSTALL_DAEMON" = true ] && [ "$(uname -s)" = Darwin ] && [ -x "$LLAMA_BIN" ] && command -v launchctl >/dev/null 2>&1; then
        LAUNCH_DIR="$HOME/Library/LaunchAgents"
        mkdir -p "$LAUNCH_DIR"
        install_routing_plist() {
          local tpl_src="$1" plist_dst="$2" model_file="$3" model_name="$4" port="$5" log_path="$6"
          [ -f "$tpl_src" ] && [ -s "$model_file" ] || return 0
          mkdir -p "$(dirname "$log_path")"
          python3 -c '
import pathlib, sys
tpl = pathlib.Path(sys.argv[1]).read_text()
for k, v in zip(["__LLAMA_BIN__", "__MODEL_FILE__", "__MODEL_NAME__", "__HOST__", "__PORT__", "__LOG_PATH__"], sys.argv[2:8]):
    tpl = tpl.replace(k, v)
pathlib.Path(sys.argv[8]).write_text(tpl)
' "$tpl_src" "$LLAMA_BIN" "$model_file" "$model_name" "127.0.0.1" "$port" "$log_path" "$plist_dst"
          launchctl bootout "gui/$(id -u)" "$plist_dst" >/dev/null 2>&1 || true
          sleep 1
          launchd_load "$plist_dst"
          for _ in $(seq 1 40); do
            curl -fsS --noproxy '*' --max-time 1 "http://127.0.0.1:$port/health" >/dev/null 2>&1 && break
            sleep 0.25
          done
          info "Installed macOS routing daemon at $plist_dst (127.0.0.1:$port)"
        }
        install_routing_plist \
          "$JEV_HOME/com.jeo-skills.bge-m3-embed.plist" \
          "$LAUNCH_DIR/com.jeo-skills.bge-m3-embed.plist" \
          "$EMBED_FILE" "bge-m3" "$EMBED_PORT" "$EMBED_DIR/llama-server.log"
        install_routing_plist \
          "$JEV_HOME/com.jeo-skills.bge-reranker-v2-m3.plist" \
          "$LAUNCH_DIR/com.jeo-skills.bge-reranker-v2-m3.plist" \
          "$RERANK_FILE" "bge-reranker-v2-m3" "$RERANK_PORT" "$RERANK_DIR/llama-server.log"
      fi
      INDEX_BUILDER="$SCRIPT_DIR/../scripts/build-skill-routing-index.mjs"
      if [ "${JEV_SKIP_SERVER_START:-false}" != true ] && [ -f "$INDEX_BUILDER" ] && curl -fsS --noproxy '*' --max-time 1 "http://127.0.0.1:$EMBED_PORT/health" >/dev/null 2>&1; then
        info "Building/refreshing hybrid skill routing index..."
        JEV_EMBED_ENDPOINT="http://127.0.0.1:$EMBED_PORT/v1/embeddings" \
          node "$INDEX_BUILDER" >/dev/null 2>&1 || info "WARNING: routing index rebuild skipped or failed"
      fi
    fi
  fi
fi

if [ "$CALIBRATE_LOCAL" = true ] && [ "$MODE" = local ]; then
  info "Running golden calibration for local profile '${PROFILE:-legacy}'..."
  if [ -n "$PROFILE" ]; then
    node "$JEV_HOME/jev-harness.mjs" --profile "$PROFILE" calibrate-judge --golden --save-calibration >/dev/null 2>&1 || info 'WARNING: local golden calibration skipped or server unavailable'
  else
    JEV_MODE="$MODE" node "$JEV_HOME/jev-harness.mjs" calibrate-judge --golden --save-calibration >/dev/null 2>&1 || info 'WARNING: local golden calibration skipped or server unavailable'
  fi
fi


if [ -n "$PROFILE" ]; then JEV_MODE="$MODE" node "$JEV_HOME/jev-harness.mjs" --profile "$PROFILE" status || true
else JEV_MODE="$MODE" node "$JEV_HOME/jev-harness.mjs" status || true
fi

if [ -n "$PROFILE" ]; then
  ROUTER="$HOME/.agents/skills/jeo-skill/scripts/jeo-skill.py"
  LOCAL_ROUTER="$SCRIPT_DIR/../.agent-skills/jeo-skill/scripts/jeo-skill.py"
  if [ ! -f "$ROUTER" ] && [ -f "$LOCAL_ROUTER" ]; then ROUTER="$LOCAL_ROUTER"; fi
  if [ -f "$ROUTER" ]; then
    INSTALL_AGENT="${AGENT_TARGET:-$PROFILE}"
    ROUTER_ARGS=(install jev-control-plane --agent "$INSTALL_AGENT" --global --yes)
    if [ "$INSTALL_AGENT" = aside ]; then
      if [ -z "${JEO_SKILLS_ASIDE_ACCOUNT:-}" ]; then
        info "Profile configured; install the skill after choosing an Aside account: jeo-skill install jev-control-plane --agent aside --global --aside-account <u/N> --yes"
        ROUTER=""
      else
        ROUTER_ARGS+=(--aside-account "$JEO_SKILLS_ASIDE_ACCOUNT")
        if [ -n "${JEO_SKILLS_ASIDE_HOME:-}" ]; then ROUTER_ARGS+=(--aside-home "$JEO_SKILLS_ASIDE_HOME"); fi
      fi
    fi
    if [ -n "$ROUTER" ]; then
      CATALOG_SOURCE="$SCRIPT_DIR/../.agent-skills/skills.json"
      if [ -f "$CATALOG_SOURCE" ]; then JEO_SKILLS_CATALOG="$CATALOG_SOURCE" python3 "$ROUTER" "${ROUTER_ARGS[@]}"
      else python3 "$ROUTER" "${ROUTER_ARGS[@]}"
      fi
      info "Agent Skill installed for profile '$PROFILE' to runtime '$INSTALL_AGENT'."
    fi
  else
    info "Profile configured; install the plugin when the jeo-skill router is available: jeo-skill install jev-control-plane --agent ${AGENT_TARGET:-$PROFILE} --global --yes"
  fi
fi

if [ -n "$PROFILE" ]; then
  info "Setup complete for '$PROFILE'; check status with: node ~/.agents/jev/jev-harness.mjs --profile $PROFILE status"
else
  info 'Setup complete; status distinguishes configuration from backend readiness: node ~/.agents/jev/jev-harness.mjs status'
fi

# AI 模拟实验自检与交接（2026-11-29）

## 诊断结论与配置
附件把 deepseek-flash、thinking 与 reasoning_effort 一概认定为非法，这与当前官方 Chat Completions 文档不符。官方列出 deepseek-flash/deepseek-v4-pro 并支持这些参数和图片输入： https://api-docs.deepseek.com/api/create-chat-completion/ 。本次保留全站现有模型，不回退无关聊天/视觉链路，不动智谱Embedding。
实际已修：笼统吞掉HTTP诊断、未展示reasoning进度、快速模式也强制思考、模型标签写死、前端没有总超时、MVC异步期限未显式对齐、SSE防缓冲头缺失、请求/错误区缺少清晰反馈。

| 配置 | 默认 | 用途 |
| --- | --- | --- |
| DEEPSEEK_API_KEY | 空 | 仅从运行环境注入，不写聊天、Git、日志 |
| DEEPSEEK_BASE_URL | https://api.deepseek.com | 兼容端点根地址；不要包含 /chat/completions、凭据或查询串 |
| DEEPSEEK_SIMULATION_MODEL | deepseek-flash | 快速生成；官方V4请求显式关闭思考 |
| DEEPSEEK_SIMULATION_DEEP_MODEL | deepseek-v4-pro | 深度模式独立选模 |
| DEEPSEEK_SIMULATION_THINKING_PARAMETERS_ENABLED | true | 仅已知官方V4模型附带thinking参数；中转不兼容时可关闭 |
| DEEPSEEK_SIMULATION_IMAGE_INPUT_ENABLED | false | 自定义中转模型需确认支持图片后开启；官方V4自动允许，旧chat/reasoner明确拒绝图片并建议改贴文字 |
| DEEPSEEK_READ_TIMEOUT_SECONDS | 150 | 上游读/空闲超时；服务另有总时限 |
| ARGUS_MVC_ASYNC_TIMEOUT | 210s | MVC异步响应上限，避免容器提前关闭SSE |

仅当部署端明确使用旧版兼容接口时，将快速/深度模型分别设为 deepseek-chat/deepseek-reasoner。旧文本模型不发送thinking/reasoning_effort或image_url；reasoner不传temperature。其他自定义模型仅发送标准字段。代理是否接受模型名必须以该端点实际支持列表为准。
前端总时限210秒，取消、超时和断流均回收reader与连接；后端4秒状态心跳与独立上游时限不会因对外心跳无限续命。思考正文不透出给浏览器，仅显示“正在推导”状态。

## 负责人在服务器执行的只读自检
以下是人工清单，本次未SSH、未改服务器或重启服务。先按项目既有发布流程安装修复版本，再检查**运行中进程**环境，单看.env文件存在不代表已注入。

```bash
sudo python3 - <<'PY'
import subprocess, pathlib, urllib.parse
pid = subprocess.check_output(['systemctl','show','argus','-p','MainPID','--value'],text=True).strip()
if not pid.isdigit() or int(pid)==0: raise SystemExit('argus 未运行，停止检查')
env = dict(item.split(b'=',1) for item in pathlib.Path('/proc/'+pid+'/environ').read_bytes().split(b'\0') if b'=' in item)
print('DEEPSEEK_API_KEY:', '已注入非空值' if env.get(b'DEEPSEEK_API_KEY',b'').strip() else '缺失或空值')
base=env.get(b'DEEPSEEK_BASE_URL',b'https://api.deepseek.com').decode()
u=urllib.parse.urlsplit(base)
print('上游地址（不输出凭据/查询串）:',u.scheme+'://'+str(u.hostname)+(u.path or ''))
for key,default in [('DEEPSEEK_SIMULATION_MODEL','deepseek-flash'),('DEEPSEEK_SIMULATION_DEEP_MODEL','deepseek-v4-pro'),('DEEPSEEK_READ_TIMEOUT_SECONDS','150')]:
    value=env.get(key.encode(),default.encode()).decode()
    print(key+':',value if len(value)<80 and not value.startswith('sk-') else '[异常值已隐藏]')
PY
```

命令不输出Key或完整进程环境。外置YAML、systemd覆盖和启动参数仍可能改变最终配置；余额需负责人在供应商控制台确认，非空Key不等于有效或有余额。不要使用 `systemctl show ... Environment`、`cat /proc/.../environ` 或带`-v`的认证curl来分享日志。

Nginx现有API location应包含（合并到已启用站点，不要创建相互冲突的重复location）：

```nginx
location /api/ {
    proxy_pass http://127.0.0.1:10001;
    proxy_http_version 1.1;
    proxy_buffering off;
    proxy_cache off;
    gzip off;
    proxy_read_timeout 180s;
    chunked_transfer_encoding on;
    proxy_set_header Host $host;
    proxy_set_header X-Real-IP $remote_addr;
    proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    proxy_set_header X-Forwarded-Proto $scheme;
}
```

人工修改代理前备份实际站点。只有 `sudo nginx -t` 成功后才由负责人reload；失败则恢复备份并再次检查。仓库deploy/nginx.conf是模板，不代表服务器已启用它；compose方案未修改。

## 公网验收
先真实登录网页，在浏览器Network输入“霍尔效应测螺线管磁场”生成。应观察POST /api/college/practice/simulate-stream、200、text/event-stream、防缓冲头、status/delta/done。服务立即发送status且约每4秒心跳；首个delta取决于模型实际出字，不能保证上游5秒内必定输出HTML。完成后检查滑块、读数、曲线及隔离iframe。

也可在服务器本机用真实**后端访问令牌**（不是DeepSeek Key）核验，不把令牌发到聊天或Git：

```bash
API_BASE=https://studyproof-api.duckdns.org
read -rsp '当前登录会话的后端访问令牌: ' ACCESS_TOKEN; printf '\n'
curl --no-buffer --silent --show-error --max-time 215 \
  -D /tmp/argus-simulation-response-headers.txt \
  "$API_BASE/api/college/practice/simulate-stream" \
  -H "Authorization: Bearer $ACCESS_TOKEN" -H 'Content-Type: application/json' \
  --data '{"experimentName":"霍尔效应测螺线管磁场","simulationGoal":"可调电流与实时磁感应强度曲线","reasoningMode":"fast"}'
unset ACCESS_TOKEN
```

SSE开始后HTTP可能一直是200，业务失败体现在event:error，必须检查事件内容。401/403检查登录/权限，400/404检查该端点模型/参数，402余额，429频率，502/504检查服务及代理。不要因为200就判为生成成功。
回退：恢复备份代理配置和上一版JAR，保持环境凭据不变；或暂时引导使用7套本地实验。不要放宽iframe的sandbox/CSP来绕过生成错误。

## 本地验证
- JDK21：mvnw clean compile；mvnw test。包括本地上游HTTP夹具、模型参数兼容、脱敏、思考进度、MVC响应头及取消/超时释放并发槽测试。
- 前端npm run build（含type-check）、只读Oxlint。
- tests/simulation-stream-ui.py：HTTP错误、无效SSE、UTF-8跨包、断流、超时、错误滚动、清空query、重试到沙盒，全部模拟API，不写数据库。
- 实际上游验证若执行，其统计另见 simulation-stream-validation.md；不把模拟API测试称作公网验收。

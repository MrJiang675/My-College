# 模拟实验修复验证（2026-11-29）

分支：codex/fix-simulation-stream。背景：附件中关于deepseek-flash无效、thinking/reasoning_effort不支持的判断已与当前官方文档不符。本机真实API调用也验证当前配置模型可用，因此保留全站官方模型默认值，新增模拟实验深度模型和兼容参数配置，不回退其他聊天/视觉链路或智谱Embedding。

## 已修复
- 后端：快速模式不再强制思考；深度模型独立配置；旧chat/reasoner/custom文本参数兼容；图片不兼容时明确拒绝。HTTP 400/401/402/429/5xx分类诊断，日志仅记录脱敏的上游错误字段，不记录请求体、Key或任意上游HTML。
- 流式：思考阶段发送状态且不透出思考正文；保留4秒心跳；上游150秒、MVC210秒、前端210秒限时；取消/报错释放并发槽；SSE显式X-Accel-Buffering/Cache-Control/Connection头。
- 前端：明确submit、输入错误滚动、拦截旧local-demo-token、清空modelId query、动态usedModel标签；SSE解析/HTTP状态/HTML网关错误/断流/超时可读，提供重试、返回修改和内置兜底。
- 提示词：真实测试首轮在8192 token上限截断，新增紧凑完整单文件的生成预算，优先完成必备交互，未为了避免报错而截断或放宽HTML安全校验。
- Nginx：模板关闭缓存和缓冲、180秒读超时、显式chunked；上游用127.0.0.1；修复原HTTPS注释示例中游离的gzip行。不修改compose文件、不部署服务器。

## 验证结果
- JDK21：mvnw clean compile通过；mvnw test共93项，0失败/0错误/0跳过。含本地HTTP夹具的五类上游状态、脱敏、兼容字段、reasoning状态、MVC头、超时与取消释放。
- 前端：npm run build（含type-check）、只读Oxlint通过。tests/simulation-stream-ui.py覆盖502 HTML、403 JSON、非法SSE、跨UTF-8分包、提前关闭、超时、可见表单错误、无残留query、402诊断到重试成功的沙盒、离线假身份拦截。
- 本机真实上游测试：由环境变量读取已配置Key，不输出/写入Key。题目为“霍尔效应测螺线管磁场”，直接调用真实后端生成服务（不启动数据库或共享工作台），使用默认8192 token限额。
  - 首个status：804ms；首个delta：1409ms；完整done：20152ms。
  - 模型：deepseek-flash；安全包装后HTML：16077字符；生成成功：True。

- 将实际生成HTML放入sandbox=allow-scripts的隔离iframe执行，滑块可改变值，无脚本错误回传；截图 simulation-live-sandbox.png。此检查证明调用、输出和基本交互，不等于科学模型/每种实验生成质量均已认证。
- 真实探针源码为临时文件，已删除；最终clean清除其编译产物，普通测试不会重复调用收费API。生成HTML仅保留在本机TEMP，不提交随机生成代码或凭据。

## 部署与边界
尚未推送/合并/部署。真实上游服务测试不是“公网HTTPS浏览器端到端验收”；服务器环境、余额、实际启用的Nginx站点仍需负责人按 simulation-stream-troubleshooting.md 检查。没有SSH，也没有修改运行中服务器。
新增环境变量、兼容策略、无泄密进程自检及curl验收命令见同一自检文档。

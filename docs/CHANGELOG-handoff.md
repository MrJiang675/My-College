# 第三方对接变更记录

> **当前部署口径（2026-11-26）**：正式演示使用 Qoder Sites 前端 + `https://106.14.125.122/api`。发布根目录 `Argus-replica`，静态目录 `Argus-frontend/dist`，启用 SPA，更新现有站点，不新建站点；根目录 `.Argus 数据洞察中心.qoder.site` 为准，前端目录内描述文件为旧快照。下文 11/23—11/25 的域名、证书和服务器同源前端安排均为历史记录，不作为当前操作步骤。

## [2026-11-26] 部署路线更正为 Sites + IP API

- 用户明确当前正式演示不再使用 DuckDNS 域名直连或 DNS-01/HTTP-01 交接方案，改为 Qoder Sites + `https://106.14.125.122/api`。
- 发布固定为：根目录 `Argus-replica`、静态目录 `Argus-frontend/dist`、启用 SPA、更新现有站点、不新建站点。
- 根目录 `.Argus 数据洞察中心.qoder.site` 是当前发布依据；`Argus-frontend/.Argus 数据洞察中心.qoder.site` 为旧快照，两个描述文件均保留且不手改。
- 前端构建使用被 Git 忽略的 `.env.production.local` 注入 `VITE_API_BASE_URL=https://106.14.125.122/api`；只改环境变量不重新构建仍会得到旧 dist。2026-11-26 19:46 的本地 dist 已静态确认包含该地址，但 Sites 远端更新未验收。
- 当前后端 JAR 为打包后重命名的 `Argus-backend/target/Argus-backend-0.0.1-SNAPSHOT1126.jar`，102,951,711 字节，SHA-256 `c7754c533e9badb06b8f8864269baedd1e51d673598faf27dcff770457db47eb`；服务器启动未验收。
- 旧域名/DNS/证书交接改为历史归档；现行操作清单和教程同步更新。本次只改 docs，未修改 README、环境文件、站点描述文件或凭据。
- 上传边界：不得上传 `.env`、`deploy/local-run.env`、`target`、`node_modules` 或任何凭据。

## [2026-11-25] 组员甲 25 日下午投入与 G0 保底链路

- 新情况：用户确认 Qoder Sites 已发布；一名组员 11 月 25 日下午可投入，正在执行域名、DNS 与证书交接。
- 计划调整：G0 争取 11 月 25 晚完成，11 月 26 白天最终复核、晚上仅作缓冲；服务器操作仍由用户负责，组员甲不接触 SSH/Nginx/JAR/数据库。
- 最小体验范围：基础保底链路固定为“登录 → 群组列表 → 创建小组 → 刷新可见 → 重新登录”，只依赖 PostgreSQL 与认证；QA 冲刺在模型 Key、ES 和样板资料就绪时追加。
- 当时优先项：配置前端 `VITE_API_BASE_URL=https://<API_DOMAIN>/api`、精确 Sites Origin 的 CORS、跨站 `SameSite=None; Secure`、Nginx 443 与服务器 JAR 启动；上传、分片、课程功能和自动 401 刷新不先改。
- 已发布产物核查：本地 Sites 发布描述文件解码后的 index 与本地 `dist/index.html` 引用同一组资源；对应 `dist/assets/http-CnshRjXp.js` 的 Axios `baseURL` 为空，并在请求发出前抛“仅前端预览”错误。因此 11/25 记录的发布产物不能调用后端，当时计划待真实 API 地址确定后重建并重新发布；该域名方案现已归档。
- 文档同步：更新当时的计划、待办、域名/证书交接、外部前置缺口表和公网入口教程；为 11/24 的 QA/上传候选与生产整改交接补上范围说明。旧公网教程曾采用“已发布 Sites 跨站访问 API 域名”和独立 ACME webroot；现行教程已改为 Sites + 固定 IP API。
- 状态：仅更新文档并核查本地产物；未修改源码、未注册域名、未修改 DNS/证书、未登录或修改服务器，也未把未验证项标记为完成。

## [2026-11-25] 域名、DNS 与证书协作边界

- 改动动机：用户确认服务器由本人操作，外网同学只协助域名、DNS 和证书，不接触 SSH、Nginx、JAR、防火墙或数据库。
- 新增交接：[handoff-2026-11-25-域名DNS与证书协作.md](./handoff-2026-11-25-域名DNS与证书协作.md)。要求同学把根域名 A 记录指向 `106.14.125.122`，首选 DNS-01 在自己电脑上签发证书，并交回安全交付的 `fullchain.pem`、`privkey.pem`、续期方案和完整公网入口傻瓜教程。
- 完整教程模板：[公网入口傻瓜教程-待同学填写](./公网入口傻瓜教程-待同学填写.md)。覆盖证书落地、前端 `/api` 构建、Nginx 80/443 与 `/api/` 反代、防火墙、后端 prod 回环启动、验收与回退；同学填写实际值，用户本人执行服务器命令。
- 证书依据：Certbot 官方说明 DNS 插件可在非 Web 服务器机器上签发；Let’s Encrypt 官方说明 DNS-01 不要求公网 Web 服务器，但需要 DNS API 自动化。HTTP-01 仅作为服务器 80 端口就绪后的备选。
- 状态：仅编写交接与同步文档；未注册域名、未修改 DNS、未申请证书、未登录或修改服务器，也未生成或交付任何真实私钥。

## [2026-11-25] 本机一键启动与 Origin 尾斜杠兼容

- 改动动机：用户手动启动旧 JAR 时误用默认 dev profile，且 PostgreSQL 密码为占位/错误值，启动在恢复任务访问数据库时退出。
- 涉及文件：新增 `Argus-backend/deploy/local-run.env.example`、`start-backend.ps1`；本机 `local-run.env` 只含占位符且被 Git 忽略；更新 `.gitignore`、CORS 配置/测试和交接文档。
- 当前启动方式：编辑 `Argus-backend/deploy/local-run.env`，至少填写真实 `DB_PASSWORD`，运行 `start-backend.ps1 -ValidateOnly` 校验后再运行 `start-backend.ps1`。脚本固定 prod、自动生成 JWT 密钥；MinIO/智谱 Key 留占位时会警告但允许先启动。
- 测试影响：数据库密码错误会阻止启动；MinIO 凭据影响上传/对象存储；智谱 Key 影响文档处理、向量化和 QA；JWT 自动生成会使后端重启后的登录态失效。
- CORS 修复：配置 Origin 的尾部斜杠会归一化，确保用户提供的 `https://argus-insights-6ymqxlsdfpp.qoder.website/` 能匹配浏览器不带斜杠的 Origin。
- 验证：后端 31 项测试通过；Java 21 重新打包，JAR 102,937,021 字节，SHA-256 `df38e9d6842aa38daccbac24cdc0544a0540c919799dc62ad0a1bf6e0755465d`。真实数据库、MinIO、模型和公网入口仍未验收。

## [2026-11-24] 生产配置、准确 Origin 与 10MB 直传边界

- 改动动机：提供独立非 dev 配置，消除通配 Origin + 凭据组合，并统一已选择的 ≤10MB 直传候选限制。
- 涉及文件：`application-prod.yml`、`application-prod.env.example`、`CorsConfiguration.java`、`UploadDialog.vue`、`nginx.conf`、`server-b.compose.yml` 及 StudyHack 交接文档。
- 当前对接要求：`ARGUS_RAG_CORS_ALLOWED_ORIGINS=https://argus-insights-6ymqxlsdfpp.qoder.website/`；跨站 Cookie 使用 `None + Secure`；前端/后端文件上限 10MB，Nginx 请求包络 12MB；prod/test 不要求 `DASHSCOPE_API_KEY`。
- 服务器证据：`106.14.125.122` 的 5432/9200/9000/9001 可达，ES 为 yellow；80/443/10001 不可达，真实 CORS、HTTPS 和上传仍未验收。

## [2026-11-23] 配置跨域来源与 Nginx 前端入口

- 改动动机：开发演示需要从不同来源调用带 refresh cookie 的接口；生产前端需要统一的静态页面、API 与文件上传入口。
- 涉及文件：后端 application.yml、CorsConfiguration.java、deploy/nginx.conf，以及 docs/learning-notes.md 和本记录。
- 改动内容摘要：API 按可配置的来源模式处理带凭据请求；Nginx 在 80 端口提供前端文件，将 /api/ 原路径转发至本机 10001 端口。
- 对接注意事项：CORS 默认全放开仅用于开发或内网演示。生产建议设置 ARGUS_RAG_CORS_ALLOWED_ORIGINS=http://106.14.125.122，多来源用逗号分隔。将 deploy/nginx.conf 作为站点配置由 Nginx 的 http 块引入，按服务器实际目录调整 root，使其指向含 index.html 的 dist。前端构建使用 VITE_API_BASE_URL=/api 以经由同源代理。Nginx 请求体上限为 110m；当前 dev 后端的单文件上限为 50MB，整次 multipart 请求为 100MB。

## [2026-11-23] 修复小组页面日期回退格式的类型检查
- 改动动机：vue-tsc 在三个页签的日期回退逻辑中报告 TS2532，导致生产构建失败。
- 涉及文件：InvitationsTab.vue、JoinedGroupsTab.vue、OwnedGroupsTab.vue、docs/learning-notes.md 和本记录。
- 改动内容摘要：直接移除日期文本中从首个空格或 T 开始的后缀，消除连续数组索引；有效日期和空值分支沿用原行为。
- 对接注意事项：本地生产构建通过，dist 共 35 个文件、1,806,961 字节。依赖版本和前后端接口均沿用原配置。

## [2026-11-23] 支持托管前端通过 HTTPS 跨站刷新会话
- 改动动机：托管前端需要携带 refresh cookie 并持续接收 AI 流式响应。
- 涉及文件：CorsConfiguration、AuthProperties、AuthCookieSupport、application.yml、application-dev.yml、deploy/nginx.conf、CrossDomainConfigurationTest、HybridChunkRetrievalServiceTest 及本目录的 https-setup.md、learning-notes.md、本记录。
- 改动内容摘要：API 预检允许请求方法与请求头并缓存一小时；刷新与清除 Cookie 共用 SameSite 配置；Nginx 保留 SSE 即时转发并增加读超时和 443 模板。同步已有检索测试的 mock 参数以执行测试套件。
- 对接注意事项：ARGUS_RAG_CORS_ALLOWED_ORIGINS 生产填入实际前端 HTTPS 来源；跨站设置 ARGUS_RAG_AUTH_REFRESH_COOKIE_SAME_SITE=None、ARGUS_RAG_AUTH_REFRESH_COOKIE_SECURE=true。本地 HTTP 默认 Lax/false。Nginx 处理 TLS、SPA、110m 上传及 API 转发，启用 443 前先配置 DNS、安全组和有效证书，操作与回退见 https-setup.md。

## [2026-11-23] 增加本地隔离数据库 profile
- 改动动机：在本机检验登录与跨域 cookie，避免 dev 初始化器更新共享数据库。
- 涉及文件：Argus-backend/src/main/resources/application-test.yml、docs/https-setup.md、本记录。
- 改动内容摘要：test 绑定回环地址，数据源固定为 argus_test；沿用智谱模型及上传限制，使用独立 cookie、存储桶和索引。
- 对接注意事项：只启用 test。数据库密码通过 ARGUS_TEST_DB_PASSWORD 注入，模型及对象存储凭据均由后端运行环境提供；启动命令和已验证结果见 https-setup.md。

## [2026-11-28] 工作台九项核心体验与功能升级
- 改动动机：修复过期会话与保存失败的恢复路径，整合导航，补齐图片/短文档提取、模拟面试与情境助教，并同步提升上传能力。
- 涉及文件：前端 api/http 与 SSE API、DefaultLayout/router、MaterialFileUploader、ContextualAssistantDrawer、MockInterviewView、UnifiedQaAssistantView、工作台与主题样式；后端 CollegeFileExtractController、MockInterviewController、WorkspaceController、NoticeController、文件上传与解析器；application 配置、deploy 模板与本次测试。完整清单见 upgrade-nine-prompts-report.md。
- 改动内容摘要：REST 与 SSE 共用单次刷新重试；工作台 800ms 防抖与最多两次自动重试、备份/清理恢复；树形侧栏；经历并入项目，问答双 Tab；云端 OCR 与短文档提取；五题面试及导出；50 MB/3 MB 分片与磁盘合并；深色主题及醒目切换。
- 对接注意事项：知识库默认 50 MiB，multipart 60 MiB，Nginx 60m；短材料文档 15 MiB、图片 5 MiB。新增 ARGUS_VISION_MODEL、ARGUS_VISION_MAX_IMAGE_MB、ARGUS_VISION_TIMEOUT_SECONDS，沿用后端 ZHIPUAI_API_KEY。旧路由保留跳转。没有数据库迁移，没有部署公网服务器；云端模型可用性和容量验收以本次报告为准。

## [2026-11-28] 战略对齐：通知防坑、校园协作与经历驱动面试
- 改动动机：聚焦通知截图/原文到资格核查、问老师、日历与报名陈述的行动闭环，强化小组贡献沉淀和面试证据深挖。
- 涉及文件：TaskController、NoticeAnalysisSupport、NoticeApplicationController、GroupCollaborationController/Mapper、MockInterviewController 与对应 Skill/测试；NoticeActionDashboard、noticeScenarios、icsExport、CollaborationOverview、小组容器/创建对话框、MockInterviewView、工作台协调与首页/引导文案。完整清单见 strategy-alignment-report-2026-11-28.md。
- 改动内容摘要：证据约束红绿灯、问老师话术、纯浏览器 .ics；成员范围小组统计、场景与邀请文案、AI 分拆团队/本人贡献；携带经历与目标的面试薄弱点和二轮追问。
- 对接注意事项：无 DDL、无新密钥配置，建议先发兼容后端再发前端；小组 description 增加场景前缀，旧纯文本照常显示。实验模型、实验台与实践 Skill 零改动，RAG 检索/低内存配置不变。示例协作数据明确标记且不计真实统计；具体测试和外部模型限制以本次报告为准。


## [2026-11-28] 材料包闭环、动态公式实验和渐进申请流程
- 改动动机：把通知分析落到逐项材料核对和浏览器打包，升级多学科实践，降低申请页面信息负担，并统一安全 Markdown。
- 涉及文件：MarkdownContent/safeMarkdown、moduleInputConfig、models/formulaEvaluator/ExperimentWorkspace、PracticeModelProtocol/TaskController/practice.st、PublicNoticeFetcher/NoticeController/NoticeAnalysisSupport、通知工作流和 zipPackager/demoMaterialGenerator/noticeMaterials、CareerWorkflow、工作台协调、类型/样例、面试/情境助教及本轮测试。逐文件清单与证据见 upgrade-seven-experience-report.md。
- 改动内容摘要：七套本地实验和受限公式求值；认证且防 SSRF 的官网正文抓取；三视图通知工作流、缺附件/时间提醒、候选入单、本地多文件核对、真结构错格式示例、红条阻塞与 ZIP、确认日期后 ICS；三步申请与保存后带目标/经历进面试。
- 对接注意事项：无 DDL/依赖升级/新环境变量，建议后端先上线。学生提交材料仅浏览器内存，刷新需重选，JSON 导入需重新确认；内容和签字由本人核实。新模型协议与旧前端回退需配套。本机 DNS 为 198.18.* 虚拟测试网段，新接口正确拒绝，公开网页抓取成功待正常公网 DNS 部署环境复验；不放开地址规则绕过。后端 78 测试、前端构建、10 项 Node 测试和浏览器夹具流程通过，真实 AI damped/formula 实测通过。


## [2026-11-28] 全站生成迁移 DeepSeek，保留智谱向量化与实践两页实验台
- 改动动机：统一对话/推理/视觉供应商，并让专业实践先清爽提问、再进入独立动态画布，避免同页堆叠。
- 涉及文件：OpenAI Starter、DeepSeekApiConfiguration/Properties、默认 ChatModel 与各模块注入/JSON 选项/监控/视觉、application 与四套环境模板；仿真 service/controller/HTML 安全封装/提示词；simulation API、PracticeSetupPage/PracticeLabPage/AiSimulationSandbox、路由/导航与测试。完整列表见 deepseek-migration-practice-handoff.md。
- 改动内容摘要：常规请求在同步/流式传输前强制关闭 thinking，修复 Spring AI 工具调用丢参数；独立仿真保留 low/high，可靠释放并发许可，完成 HTML 后才加载禁止联网的 opaque iframe；支持报错修复、记录/HTML 导出及七套确定性/公式兜底。
- 对接注意事项：DEEPSEEK_API_KEY 负责生成/视觉，**ZHIPUAI_API_KEY 继续负责 embedding-2/1024维，不迁移 pgvector**；模型、基址、仿真限额环境变量见交接表。先后端再前端，无 compose/数据库迁移。本机真实生成8192预算曾截断，16000覆盖后完整；光学样例临界条件已通过真实修复接口校正，不把 AI 仿真等同真实实验。88后端测试、前端构建、10项Node、浏览器回归与真实供应商链路已核验。


## [2026-11-29] AI 模拟实验流式诊断与完整生成修复
- 改动动机: 生成过程缺少具体诊断和连接边界，快速模式强制思考；真实调用还暴露HTML达到token上限时无法完整输出。
- 涉及文件: 后端college/DeepSeekProperties、DeepSeekSimulationController、DeepSeekSimulationService及两个测试；application.yml/application-prod.yml；practice_simulation.st；deploy/nginx.conf；前端api/simulation与PracticeSetupPage/PracticeLabPage、流式回归脚本；两份simulation-stream文档及真实沙盒截图。
- 改动内容摘要: 独立快速/深度模型和兼容参数，HTTP错误脱敏及SSE思考状态、防缓冲、协调超时；前端校验/鉴权/清query/解析和错误重试；紧凑完整生成预算。编译、93项后端测试、前端构建/流式回归通过；本机真实上游霍尔实验完整生成并运行隔离画布。
- 对接注意事项: 当前官方及实测deepseek-flash有效，未盲目回退附件旧模型；新增DEEPSEEK_SIMULATION_DEEP_MODEL、DEEPSEEK_SIMULATION_THINKING_PARAMETERS_ENABLED、DEEPSEEK_SIMULATION_IMAGE_INPUT_ENABLED、ARGUS_MVC_ASYNC_TIMEOUT；读超时默认150秒。Nginx模板需部署方合并并核验实际站点，未部署/未改compose。Key只从环境注入，详见simulation-stream-troubleshooting.md。


## [2026-11-29] 学生工作台七项体验修复
- 改动动机：精简入口、降低评委体验门槛，补齐短主题学习与快速生涯分析，避免通知抓取卡住和结果文字墙。
- 涉及文件：认证Controller/Service/响应模型/过滤器、新DemoGuestMapper及XML与Lifecycle，sql/demo-guest.sql；TaskController/PublicNoticeFetcher；CollegeView和档案/通知/生涯/面试组件；恢复composable、字典及学习样例；对应回归测试。完整列表见 student-experience-refinement-2026-11-29.md。
- 改动内容摘要：三个顶部入口；演示首次档案、省市全量学校；120秒恢复与30秒物理清理；四学科示范讲义与短词通识讲解；安全压缩抓取/取消/明确反馈；通知结构化证据排版；简历/经历/一句话快速对标并带入面试。
- 对接注意事项：启用新版演示入口前必须执行sql/demo-guest.sql；沿用ARGUS_DEMO_GUEST_ENABLED；恢复令牌只存摘要且轮换。只清已登记演示账号，保留共享他人数据；外部MinIO/ES垃圾回收未纳入。Java编译与105测试通过；前端构建、lint和夹具交互验证通过；官网因本机保留地址DNS被拒，真实模型和正常公网环境仍需联调。详见专项交接。


## [2026-11-29] AI模拟实验宽屏沉浸与公告列表引用
- 改动动机：去掉内置模型和模式选择对AI入口的干扰，为画布释放宽度，修复公开来源引用后未能直达分析区的问题。
- 涉及文件：实验需求/实验台/沙盒组件、DefaultLayout与路由，入口与说明文案；PublicNoticeFetcher、OpportunitiesPanel、CollegeView、NoticeActionDashboard，以及对应测试和截图。
- 改动内容摘要：六张提示词、固定fast、meta沉浸布局、笔记/助教抽屉与退出取消；Page.links同站公告列表、点引用抓详情、自动填入聚焦、失败手动提交引导。
- 对接注意事项：无新增SQL或环境变量；前后端同步更新。后端110项测试通过，前端检查与夹具交互通过；真实高校抓取在本机被保留地址DNS拦截，正常公网环境仍需复测。旧部署交付包未覆盖，详见immersive-lab-notice-handoff-2026-11-29.md。

## [2026-11-29] 深青视觉体系与组件升级
- 改动动机：统一首页、认证与学生工作台视觉层次，保留高密度表单可读性。
- 涉及文件：前端 main.css、college.css、HomeView、LoginView、LoginModal、DefaultLayout、模块页头及相关业务视图、components/ui、package.json 与锁文件、视觉检查脚本。
- 改动内容摘要：Lucide 图标、主题令牌、极光背景、聚光卡片、微倾预览、标题流光、统一模块页头和双栏登录弹窗。
- 对接注意事项：新增 clsx、tailwind-merge 与已有 Lucide 依赖。未引入 React。无新增后端环境变量或数据库迁移。最新内存构建和模拟接口页面检查通过，磁盘 dist 需重新构建。详见 visual-upgrade-progress-2026-11-29.md。

# 学生工作台体验修复交接（2026-11-29）

分支：`codex/refine-student-experience`。覆盖《My_College_体验痛点与全模块精细化修复提示词》的 6 个 Prompt / 7 项痛点。仅在本机修改、构建与测试，未部署或推送。

## 已实现

1. 顶部最多三个操作入口：档案胶囊、统一使用引导、更多菜单。同步状态为行内文字；统一引导同时保留总览与当前模块说明。低频导出、重置和清历史收进菜单。
2. 演示账号首次进入展开预填校园档案，保存/收起后按账号在 sessionStorage 记忆。学校支持31省、市浏览，全量1412所本科高校按拼音排序和虚拟滚动，全局搜索不受当前省市限制，允许自定义校名。接口仍只保存学校字符串。
3. 演示账号退出后120秒内继续，刷新令牌立即吊销；恢复签发新 access/refresh，并轮换恢复令牌，数据保持原账号。新演示传入旧恢复令牌则清理旧账号。每30秒处理过期账号，实际物理删除存在最多约30秒调度延迟，120秒后恢复立即拒绝。
4. 学习助手增加微积分、阻尼振动、需求弹性、合同法四份完整讲义，短于30字的输入使用通用概念讲解、前提和2道检验题，明确标记为通用知识，不伪造课堂引文。
5. 公网通知抓取增加浏览器UA、语言头、gzip/两种deflate解码，压缩前后均限制2MB；12秒后关闭活动Socket，前端15秒超时，可取消，成功/失败明确提示。保留DNS钉扎、重定向复核与保留地址拦截。
6. 通知结果使用中文资格徽章、核心结论、折叠原句、机会键值表、待核实清单及综合建议摘要/分段要点；原文与完整分析仍可查看。
7. 升学就业支持简历/一句话介绍/已有经历任一种加目标即可对标，逐条佐证降为默认折叠高级区。快速入口走真实 `/college/career`，面试保存同一工作台背景并自动出题；自述不当作已核验能力。

## 文件定位

- 认证：`Argus-backend/src/main/java/com/argus/rag/auth/{controller/AuthController.java,service/AuthService.java,service/DemoGuestLifecycle.java,mapper/DemoGuestMapper.java}`；对应锁查询在 `src/main/resources/mappers/DemoGuestMapper.xml`。响应模型和JWT白名单同步调整。
- 数据迁移：`sql/demo-guest.sql`，新增状态表、过期索引及受保护清理函数。恢复令牌为32字节随机秘密，仅保存SHA-256摘要，日志字符串脱敏。
- 问答/抓取：后端 `college/{TaskController,PublicNoticeFetcher}.java`。
- 前端页面：`src/views/college/{CollegeView,MockInterviewView}.vue`、`useCollegeWorkspace.ts`，及 `components/{CampusProfileCard,CareerWorkflow,NoticeActionDashboard,NoticeEvidencePanel,OpportunitiesPanel,WorkspaceOverview}.vue`。
- 演示恢复：`src/composables/useDemoResume.ts`、`components/DemoGuestButton.vue`、`stores/auth.ts`、`api/auth.ts`。LoginView和LoginModal复用同一按钮组件。
- 字典/样例：`src/constants/china-{universities,campus-cities}.json`、`chinaUniversities.ts`、`learningSamples.ts`、`public/samples/learning-*.md`、高校数据生成脚本。
- 测试：后端 `DemoGuestLifecycleTest`、`PublicNoticeFetcherTest`；前端 `tests/{student-experience-ui,demo-resume-ui,notice-fetch-ui,campus-profile-ui,competition-ui}.py`；数据库 `sql/tests/demo-guest-cleanup.py`。

## 上线前必须执行的迁移

以下是交接命令，本次没有连接或修改共享/生产数据库。先备份，再由部署方对正确数据库执行：

```bash
# 已有实例确认 schema.sql 与 college.sql 已执行；新库依次执行三份。
psql -h <数据库地址> -U <数据库用户> -d <数据库名> -v ON_ERROR_STOP=1 -f sql/demo-guest.sql
```

新后端启用演示入口前必须完成迁移，否则演示创建/恢复会因缺表失败。沿用现有 `ARGUS_DEMO_GUEST_ENABLED` 开关，无新增必填模型或数据库凭据。dev/prod 现有开关默认true，其他未配置环境默认false。

清理只作用于状态表登记且用户名严格匹配演示格式、系统角色为USER的账号。共享小组转交其他成员/有效数据拥有者，保留其他用户文档和问答；不做全库宽泛CASCADE。旧版本未登记的历史演示账号不自动纳入清理，避免误删。

**清理边界**：本次物理删除PostgreSQL账号及关联行（含pgvector元数据对应记录）；不额外删除MinIO物理对象或ES残留索引，也未声称已完成对象存储垃圾回收。未改原有access JWT过期策略；退出吊销refresh，access仍按原有效期处理。关闭浏览器不等于调用退出接口，不承诺所有闲置账号自动过期。

## 本地验证及限制

- Java21：`./mvnw clean compile`、`./mvnw test`（使用本机Maven镜像设置），105项测试全部通过。
- 前端：`npm run type-check`、`npm run build`通过（产物2,717,757字节，约2.59MiB），oxlint零错误零警告；新增Playwright脚本使用Edge和本地API夹具验证交互与请求数据，不冒充真实模型结果。
- 档案回归：1440/390宽度、浅深色、跨省搜索、自定义、保存和滚动条拖拽通过；全量学校保存在数据源，虚拟列表只渲染可见行，并无60条业务截断。
- 演示恢复界面：倒计时、恢复/换新请求、令牌轮换存储、到期清空通过。后端固定时钟单测验证120秒边界、错误令牌、开关与定时清理。
- 数据清理：本机原 `localhost:5432/argus_test` 当前未连接成功；使用新建临时PostgreSQL（127.0.0.1:15439）事务隔离测试真实关系表与清理SQL，验证共享归属、普通账号保护、文档/切片/问答/上传/助手会话/令牌清理与真实用户数据保留，最后ROLLBACK。测试夹具仅把向量列换为普通数组，不验证pgvector检索或外部MinIO/ES。
- 矿大官网真实抓取尝试：本机DNS返回 `198.18.0.104`（保留测试网段），被安全规则拒绝，约41ms返回明确错误。**未验证该官网真实公网正文获取成功**；需正常公网DNS环境复测，不能放开保留地址来绕过此限制。
- 本次未消耗真实模型进行AI生成验收，尚需部署环境做一次真实学习问答/生涯对标/面试联调。没有把夹具内容宣称为生产模型输出。

## 数据来源

高校城市来自既有教育部2026高校名单（原来源与哈希见 `src/constants/campus-data-sources.json`）；行政浏览参考 [modood公开行政区划数据](https://github.com/modood/Administrative-divisions-of-China)，并补入官方名单中实际出现的所在地名称，不作为行政区划权威实时服务。法学讲义为通俗示例，参考[最高检网站民法典全文](https://www.spp.gov.cn/spp/fl/202006/t20200602_463888.shtml)，不能替代具体案件法律意见。

## 回退

先停用演示入口并回退前后端同一版本；新表/函数可先保留，不影响普通账号。物理删除的演示数据无法靠代码回退恢复，需数据库备份。不要为了回退直接删除共享表或批量清理普通用户。恢复令牌存于localStorage，部署应继续采用HTTPS并保持既有XSS防护。


## 可复跑的验证入口

```bash
cd Argus-backend
./mvnw clean compile
./mvnw test
cd ../Argus-frontend
npm run type-check
npm run build
# 启动本地Vite :15173 后，另一个终端运行（需Playwright和Edge）：
python tests/student-experience-ui.py
python tests/demo-resume-ui.py
python tests/notice-fetch-ui.py
python tests/campus-profile-ui.py
python tests/competition-ui.py
python tests/gewu-interview-ui.py
python tests/campus-dictionaries.py
```

关系表清理测试使用 `sql/tests/demo-guest-cleanup.py`，需psycopg2，并通过PGHOST/PGPORT/PGUSER/PGDATABASE指定**可销毁本地测试库**。脚本仅接受本地地址，全部DDL/夹具在事务末尾回滚；本次临时数据库仅绑定127.0.0.1，测试后停止。不要改成共享服务器地址。

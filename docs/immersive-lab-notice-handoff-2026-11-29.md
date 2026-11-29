# AI沉浸实验与通知抓取交接（2026-11-29）

分支：codex/immersive-lab-notice-fetch；基于已推送的ec008f0。本次仅本地代码修改、构建和测试，未部署。

## 完成范围

1. 总览入口移除“核心优势”标签；登录页删除免登录实验入口，保留账号和评委快速登录/恢复。同步移除首页、预览页、说明中已过时的7套内置实验承诺，首页AI入口转到需登录的需求页。
2. 需求页桌面58/42双栏，左侧实验需求/上传，右侧六张跨学科提示词卡；移动端上下排列。提示词只填表，不冒充预制实验。移除内置卡、内置兜底和快/深模式选择，提交及实验台请求固定fast。
3. 实验台路由meta.immersiveLab=true，由DefaultLayout在此路由隐藏导航/顶栏并消除左侧占位，不修改用户原有折叠偏好。画布100%宽，桌面左右24px、手机16px边距；高度max(680px,calc(100dvh - 128px))。
4. 实验笔记/快照比较和AI助教改为el-drawer浮层；保留保存快照、重生、看代码、HTML/记录导出、原理摘要与微调、运行错误自动修复。退出先abort请求再返回需求页，保留输入；未登录旧预览实验URL转回提示词预览，不再加载内置模型。
5. 公共抓取Page新增links（title/url），兼容原4参构造。提取同host的6–80字标题，优先title属性与文章路径，去重最多15条；排除脚本、站外、附件、锚点。多条链接返回列表；已识别文章正文容器保留嵌套内容，不将相关阅读当列表。gzip/deflate、大小和12秒限制、SSRF/DNS钉扎等原保护继续保留。
6. 公共来源按“标题＋引用正文”展示，引用会再次调用同一fetch-url接口。详情成功同步page.source、sourceName、清理旧分析/材料，并切回通知第1步、滚动聚焦。失败保留具体原因，加统一手动提交说明和“前往下方提交”按钮。

## 文件

- 前端：PracticeSetupPage.vue、PracticeLabPage.vue、AiSimulationSandbox.vue、DefaultLayout.vue、router/index.ts；OpportunitiesPanel.vue、CollegeView.vue、NoticeActionDashboard.vue。
- 配套入口/文案：LoginView.vue、HomeView.vue、CampusLanding.vue、PreviewWorkspace.vue、DemoGuestButton.vue、constants/moduleGuides.ts。
- 后端：PublicNoticeFetcher.java；现有NoticeController.fetchUrl返回Page，自动输出新增links，无需更改业务端点。
- 测试：PublicNoticeFetcherTest.java；新增tests/immersive-lab-notice-ui.py，调整competition-ui.py、notice-fetch-ui.py、simulation-stream-ui.py适配有意删除的旧UI。
- 截图：Argus-frontend/docs/ai-lab-setup-1440.png是实际需求页；immersive-lab-1440.png里的画布是明确的测试夹具，非真实AI生成效果。

## 验证

- Java21：mvnw clean compile、mvnw test（本机使用Maven镜像设置），110项测试通过；新增覆盖列表过滤/去重上限、长摘要标题、详情相关阅读、嵌套正文容器。
- 前端：npm run type-check、npm run build、oxlint。
- Edge夹具回归：6提示词、fast请求、1440px窗口下1392px画布、手机不横向溢出、抽屉笔记/助教、快照/CSV/代码、退出中止未完成流及恢复导航、列表到详情填入、失败回第1步聚焦。旧SSE错误/超时/重试和通用预览/主题/档案回归同步更新。
- 本机实际调用抓取器测试清华列表 https://www.cs.tsinghua.edu.cn/index/tzgg.htm 和正文 https://www.cs.tsinghua.edu.cn/info/1087/6487.htm ：系统DNS返回198.18.0.22，均被保留地址保护拒绝，分别约29ms/0ms返回。不能记为真实后端抓取成功。
- 独立网页访问确认这两个公开页面可打开，但不等于本机Java网络链路已打通。仍需正常公网DNS环境复测列表→详情→分析区；不应通过放开保留地址来绕过SSRF检查。未消耗真实AI进行生成验收。

## 对接与回退

没有新增数据库迁移、环境变量或依赖版本。后端Page新增links，前端需与后端一起更新才能识别列表。本次前端仍使用既有VITE_API_BASE_URL/后端凭据注入机制。

这是启发式HTML提取，不保证所有高校网站都支持；JS渲染、WAF/登录、PDF附件仍可能需要复制正文或上传文件。沿用16000字分析输入上限，超长正文会明确提示截取；不会自动抓附件或绕登录。

回退时前后端同时切回ec008f0即可，无需回滚数据库；本次没有执行服务器操作，也没有覆盖此前ec008f0的部署交付包。

# 竞赛前端改造交接（2026-11-29）

## 范围与入口
仅修改 Argus-frontend，未修改后端接口、数据库、部署配置和依赖版本。分支 codex/frontend-demo-science-workbench。
本地 Vite：http://127.0.0.1:15173；公开实验入口 /preview?module=practice；直接实验 /preview/practice/lab?modelId=rc。

## 七步交付
1. DemoGuestButton 网络/超时/5xx 降级到标记清楚的公开预览；不写假 token，4xx 保留服务端错误。公开路由不依赖登录。
2. src 用户可见名称统一为“模拟实验”，原 app 路径不变。
3. CampusProfileCard 四字段下拉、搜索/自定义、分组专业、可见滚动条、360px 面板与工具栏摘要；字段和 save 事件保持兼容。
4. PracticeSetupPage 七套经典实验优先，AI 自定义在下；PracticeLabPage 三栏/移动标签、变量单位与范围、30 条快照上限、同模型 A/B 数值差、按实验保存的本地笔记、上下文助教。ExperimentWorkspace 保留公式计算和实际输入范围，滑块使用实用显示区间；AI 沙盒权限不放宽。
5. 登录页桌面 52/48 品牌布局与移动布局；登录弹窗挂载 body，层级2500。
6. 首页学生文案、公开实验主入口、深色激活态与按钮、预览当前导航、悬浮控件72px间距、档案开关对齐。
7. CollegeView 压缩函数展开并注释；清理未使用导入及 ZIP 文件名过滤规则的 lint 标记。侧栏拆分为可选项，本次未进行结构性抽离。

## 主要新增文件
- src/constants/campusOptions.ts：档案选项。
- src/views/college/components/ExperimentStudyNotes.vue：每个实验的本地笔记。
- src/views/college/components/ExperimentComparison.vue：快照比较。
- src/views/college/components/ExperimentTutor.vue：上下文提问，沿用已有助教接口。
- src/views/college/experimentStudy.ts：快照类型与可比性规则。
- tests/competition-ui.py：离线浏览器回归；先启动 Vite 15173，再用已装 Playwright/Edge 的 Python 执行。
- docs/competition-ui/：桌面及手机实验台截图。

## 验证与边界
每步 npm run build（含 type-check）通过；最终单独 type-check、只读 Oxlint、build 通过。Vite 保留单个产物大于500kB的警告，不是构建错误。
浏览器检查：七套公开实验免登录、后端断网的评委入口、快照、笔记刷新保留、离线原理说明、档案搜索选择并保存摘要、首页底部登录弹窗、1440/390 下浅深主题与无横向溢出。
本轮只验证前端离线交互，不代表公网部署或真实 AI 链路已联调成功。离线助教明确提示未调用 AI；在线沿用既有登录态与流式 API，需部署方另行验证真实后端。
笔记仅保存在当前浏览器；跨设备同步未新增接口。自动化测试主动阻断 /api/ 请求，不会写共享数据库。

## 运行
在 Argus-frontend 中执行 npm run dev -- --host 127.0.0.1 --port 15173。
本轮未推送、未合并、未部署；已有根目录未跟踪文件保留不动。

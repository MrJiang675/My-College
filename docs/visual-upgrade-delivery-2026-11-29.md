# 格物问津视觉升级交付清单

日期 2026-11-29，分支 codex/flagship-visual-system。

## 组件与基础体系
- main.css、college.css 提供浅深成对令牌、OKLCH 主色及焦环、深青侧栏、表单描边、卡片层次与响应式布局。
- Vue 组件包括 AuroraBackground/AuroraHeroBg、GridPattern、SpotlightCard、TiltedCard、BorderBeam、ShimmerButton、BlurRevealText、ShinyText、NumberTicker、PageHeroBanner、BrandIcon、WorkspacePreview。
- 动效以 Vue/CSS 实现，组件注明灵感来源，支持 prefers-reduced-motion。未引入 React/ReactDOM。
- package.json/package-lock.json 包含 Lucide、clsx、tailwind-merge。

## 页面落地
- HomeView 提供极光双栏首屏、诚实标注的工作台示意、微倾/流光与五模块聚光卡片。
- LoginView/LoginModal 提供深青展示区、认证表单与评委入口，手机隐藏弹窗展示区，保留 Teleport 与 2500 层级。
- DefaultLayout、ModuleGuideHeader 统一侧栏图标和模块氛围页头。
- CollegeView、MockInterviewView、CareerWorkflow、NoticeActionDashboard、PracticeSetupPage 精修卡片、按钮和工作流表现。
- MaterialFileUploader 提供上传图标与 Ctrl+V 键帽。学习主交互与伴读栏维持双栏及手机堆叠。
- PracticeLabPage 保留沉浸实验画布与退出中止逻辑，生成中显示光束与无虚假百分比的进度指示。

## 验证与交付范围
- vue-tsc app/noEmit 检查、Oxlint 与 Vite 内存生产构建通过，3723 模块。
- 36 组页面/主题/宽度检查覆盖桌面1440与手机390，检查脚本、溢出、页头、侧栏和减少动态效果。
- 另测两种宽度登录弹窗打开、关闭、输入区与响应式布局。
- 18 组主题页面文字对比度检查无失败。渐变采用代表色估算，此自动结果不能替代人工无障碍认证。
- 测试接口均为模拟数据。后端API、数据库、模型配置没有改动。真实登录与付费AI生成未作为此次视觉验收。
- 当前Codex内Node写磁盘受EPERM限制，用户终端此前构建通过。最新源码内存构建通过，发布前须在用户终端重新运行 npm run build 生成最新 dist。
- 未部署、未推送GitHub。已有flagship截图早于部分最新改动，请以当前15179运行页面为准。

## 运行
在 Argus-frontend 下运行 npm run dev。生产产物命令 npm run build，输出 dist/。依赖安装命令 npm install。

## 业务内部样式终检补充
学习上下文检查器使用 Lucide 图标及语义色带。Element Plus 文档/小组表格统一边框、表头、悬停配色，输入框焦环与弹窗采用浅深主题令牌。通知结论卡片分步入场，减少动态效果时静止。未连接本机或服务器后端，检查采用模拟API。

## 人工复核补充
复核已有首页截图与当前源码后，修正四步工作流仍写“三步”的文案，精简首屏重复按钮文案为“评委快速体验”，将“免注册直接体验”改为与评委入口一致的说明。旧截图捕获了标题入场过程，不能作为最终静态交付图。

## 源码提交验收
2026-11-29 最终源码内存生产构建通过（3723模块），vue-tsc 与 Oxlint 通过，git diff --check 通过。提交仅包含前端源码/依赖锁、验证脚本/对比度报告及交接文档。历史截图保持本地参考，不作为最新验收证据提交。此提交可供代码评审，发布负责人仍须在具备写权限的环境运行 npm ci 与 npm run build。既有后端接口契约和数据库均保持当前版本。

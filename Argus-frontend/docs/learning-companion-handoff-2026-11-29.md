# 学习助手伴读布局交接（2026-11-29）

## 改动与范围
仅前端 UI/UX 改造，分支 codex/learning-companion-layout。未修改后端、数据库、Pinia 状态结构、辅导提交函数或接口格式。
- src/views/college/CollegeView.vue：学习页1240px容器、65/35双栏；模式激活胶囊与档案开关同栏；行内回答依据；文件/文本双标签；材料芯片；一体提问框；右栏样例和上下文；同步状态移至页头，学习页取消重复悬浮助教，保留顶部“问助手”。materialTab 仅本组件展示状态。
- src/views/college/college.css：学习页独立样式，1024px起双栏，窄屏上下堆叠；伴读栏sticky top20px；使用现有主题变量。其他模块不应用学习专属样式。
- src/components/MaterialFileUploader.vue：新增可选compact外观、轻量上传区和拖拽入口，沿用原upload方法、提取接口、图片压缩、5MB图片/15MB短材料限制和extracted事件；默认外观仍可用于其他模块。
- src/components/DemoSampleBar.vue：可选compact样例卡，原预览、下载、载入及预置问题事件不变。
- src/views/college/components/LearningContextPanel.vue：文件名徽章、材料标题及原文条件分节、引导空状态。提炼逻辑保持原样，仍基于当前原文，不伪造AI分析结果。
- tests/learning-layout-ui.py：浏览器回归脚本；docs/learning-layout/：1440/390浅深主题与空状态截图。

## 本地查看与验证
运行现有前端开发服务后，访问 http://127.0.0.1:15173/preview?module=learn；正式页面仍为 /app/college/learn。
已执行 npm run type-check、只读Oxlint及npm run build。构建通过，保留既有主入口大于500kB的体积警告。
Python脚本需要已安装Playwright和Edge；执行 python tests/learning-layout-ui.py。验证模式切换与自测草稿、样例载入、材料上传提取（模拟API）、文本切换、移除、右栏内容联动、65/35布局、手机堆叠、浅深主题、同步状态位置及无横向溢出。
原 tests/competition-ui.py 七条演示路径回归通过。
本轮未运行真实文件提取或真实AI服务；模拟接口仅用于自动化测试，不写入产品代码，不代表线上已部署。

## 交付状态
本地提交保存，尚未推送或合并。既有根目录未跟踪文件保持原样；无需数据库迁移或后端重新打包。

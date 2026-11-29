# 校园档案全量词典交接（2026-11-29）

## 实际收录范围
- 高校：1412 所、31 个省级地区。按教育部 2026-06-17 全国普通高等学校名单筛选全部“本科”行，含职业本科。未加入专科、成人高校、港澳台高校和独立科研院所，不把它们冒充本科院校；海外及新设/更名学校可自行输入。
- 学院：80 个跨校常见名称，为通用输入词典，不声称是用户所在高校的真实院系目录。
- 专业：完整提取教育部 2026 年本科专业目录 883 个名称。覆盖原十二门类及 2026 新增交叉学科，共十三组；去除专业代码与授予学位备注。
- 年级：大一至大五、研一至研三、博士在读、已毕业/其他。原有存储字符串继续读取，不强制覆盖旧值。

## 数据来源与复现
高校官方原表：https://www.moe.gov.cn/jyb_xxgk/s5743/s5744/202606/W020260618416094865984.xls
专业官方目录：https://www.moe.gov.cn/srcsite/A08/moe_1034/s3882/202604/W020260427440749576927.pdf
具体版本日期、原件 SHA-256 和数量在 src/constants/campus-data-sources.json。
一次性生成工具 scripts/generate-campus-data.py 使用 Python xlrd 与 pypdf（仅生成时需要，不是前端依赖）。安装工具后运行 `python scripts/generate-campus-data.py`；会从上述固定版本来源重新生成三个 JSON，断言高校1412条/31省、专业883条/13类且名称去重无空项。未来更新版本需同步更改来源、预期计数并人工复核目录结构。

## 实现与兼容
- CampusProfileCard.vue：学校仍使用 el-select，filter-method 从全量词典按校名或省份查询，默认60条、搜索最多80条；创建自定义值时另显示创建选项。当前已选学校保留在默认列表。
- 学校词典通过动态 import 在展开档案后加载，失败可重试，也可直接输入；不把千余项一次性渲染。带省份副标签、匹配数量与截断提示。
- 学院与专业可搜索、自定义；专业保留门类分组。所有下拉统一 campus-profile-select-popper、260px列表与常显可拖动滚动条；档案卡360px可滚动，继续支持收起及工具栏摘要。
- 保持 state.school/dept/major/grade 四个字符串、save/close 事件与既有接口契约；不新增后端字段，不自动猜测学校对应院系。
- 新数据位于 src/constants/china-universities.json、china-majors.json、campusDict.ts、chinaUniversities.ts；campusOptions.ts 保留词典兼容导出。

## 验证
- npm run type-check、只读 Oxlint、npm run build。
- python tests/campus-dictionaries.py：离线数量、去重、31省、跨省样本和专业门类断言。
- python tests/campus-profile-ui.py：Vite先启动15173端口，需本机已装Python Playwright和Edge。覆盖五所跨省高校、省份筛选、手动创建学校/学院/专业、年级、保存摘要、滚动条拖动、1440/390浅深主题、弹层边界及无横向溢出；截图输出到 docs/campus-profile-*.png。
- python tests/competition-ui.py：原竞赛七条路径回归，学校选项定位已适配新增省份标签。
- 本地五校检索（含浏览器自动化与界面更新）约17–35ms，非低配设备性能保证。
- 学校独立产物约79.56kB / gzip9.08kB；原始JSON约108KiB。主入口JS仍约915.81kB，保留已有大于500kB警告；词典未塞入首页主包。

## 范围与交付
仅修改 Argus-frontend；未修改后端、sql、依赖版本或部署文件。无需数据库迁移。真实后端读写沿用原接口，本轮验证使用离线预览，不代表线上部署已更新。
分支：codex/campus-profile-full-dictionaries。本轮完成后保存在本地提交，未推送或合并。

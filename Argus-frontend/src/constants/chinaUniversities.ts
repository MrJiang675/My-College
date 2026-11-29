// 由 scripts/generate-campus-data.py 生成数据，来源与日期见 campus-data-sources.json。
import universities from './china-universities.json'
export type University = { name: string; province: string; city: string }
export { universities }

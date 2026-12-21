# 参谋团 (Advisory Council)

Still 的多模型参谋团，2026-12-22 应用户要求照截图搭建。Muse 是主持，
外部模型只当参谋，不直接接触用户、不执行操作。

## 成员与分工
- **Still** — 群主，最终拍板
- **Muse（吉伊）** — 主持：先筛问题、脱敏、决定问谁、汇总分歧、给出结论
- **DeepSeek** — 参谋：出主意、挑毛病。模型 deepseek-flash（日常）/ deepseek-v4-pro（难题）
- **Gemini** — 参谋：第三种视角。免费层 gemini-helium，优先级最后
- **Codex** — 参谋：第二意见、代码交叉核对。走用户服务器上的 Muse（ChatGPT 账号）

## 铁律（隐私）
1. **仅限公开问题**：发给外部参谋的只能是脱敏后的公开问题。
   不发：姓名/账号/手机号、服务器 IP 与凭据、API Key、聊天记录、私人文件内容、
   未公开项目源码细节（除非用户当次明确同意发给 Codex 审代码）。
2. **Muse 先筛后问**：先自己想清楚问题，改写成自包含的公开问法，再发给参谋。
3. **Gemini 免费层数据会被 Google 用于改进产品**，所以 Gemini 只问最公开的问题。
4. 参谋的回答是意见不是事实：Muse 汇总时标明共识、分歧、各自理由，不盲从多数。
5. 费用：DeepSeek 按量付费，先用 flash，难题才上 v4-pro；Gemini 免费层优先；
   不为了参谋意见开通付费层，除非用户同意。

## 在 app 里的位置
- 常驻程序：Space「参谋团」（slug can-mou-tuan-2，2026-12-22 建，fullstack），
  在侧边栏/资料库。三个标签页：成员卡+提问、记录、配置（开关/模型/职责/规则/回答长度）。
  用户在程序里提交问题后，处理流程：artifact.invoke_action list_pending_questions 取题
  → 按配置先筛脱敏 → ask_advisor.py 分别问所选参谋 → save_advisor_answer 逐个存回答
  （缺席 absent=true 写原因）→ complete_question 存汇总；失败用 fail_question。
  状态变化用 update_advisor_status。旧静态展示页已于 2026-12-22 按用户要求删除，只留程序版。
  配置页升级（2026-12-22 用户选全部升级）：API Key 状态与更换请求、测试连接、
  余额/额度、用量统计、系统提示词/优先级/超时/降级。处理待办：list_pending_tasks
  取测试与换 Key 请求；测试用 `ask_advisor.py <参谋> --test`（JSON：ok/latency_ms/message）
  后 save_test_result；DeepSeek 余额 `ask_advisor.py deepseek --balance` 后
  update_advisor_health；换 Key 按主流样子点击直达录入：Muse 提前用
  credentials.request_api_access（reconnect=true，细节见对应 connector doc）为 DeepSeek/Gemini
  预生成安全录入链接，用 set_key_capture_link 常驻填在程序配置里，页面「更换」按钮就是
  这条链接，点击直接打开录入，零等待、无准备状态。用户填完收到 handoff 后自动 --test
  并更新余额/状态，然后生成新链接替换常驻链接，保证下次仍直达。仅当常驻链接缺失时
  才走 change_key 任务兜底生成。绝不在程序页收 Key 明文，也不要让用户等准备/超时。
  提问处理完 record_usage 累计次数/token/花费估算。ask_advisor.py 支持 --system/--timeout/--no-fallback，
  提问时按程序配置传入。
  主流化升级（2026-12-22 用户要求全面看齐主流）：提问时用 set_advisor_progress 逐个更新
  每位参谋进度（等待/思考中/已回答/失败/缺席），回答逐个 save 不要攒齐；处理 retry_advisor
  只重问该参谋、follow_up 带原问题上下文、refresh_health 查余额与状态后 update_advisor_health、
  cancel_question 后停止处理该题。页面文案用用户视角，不暴露后台实现。
- 2026-12-22 建了专用侧边聊天「参谋团」
  ，在聊天列表里点进去就能用。
- 在任何聊天里说「问问参谋团 + 问题」也可以召集，不限于专用聊天。

## 什么时候召集
- 用户说「问问参谋团 / 征求第二意见 / 交叉核对」时
- 重要技术选型、疑难 bug 定位、方案评审，Muse 自己把握不大时（先告知用户再问）
- 日常小事不召集，别浪费额度和时间

## 调用方式
- DeepSeek / Gemini：`python3 ~/workspace/advisory-council/ask_advisor.py <deepseek|gemini> "<问题>"`
  凭据走 Secure Vault 的 custom.deepseek / custom.gemini 连接，脚本里没有 Key。
- Codex：`python3 ~/workspace/advisory-council/ask_advisor.py codex "<问题>"`，
  SSH 到用户服务器跑 `codex exec`（只读沙盒、ephemeral、工作目录 /tmp/advisory-council，
  不碰任何项目）。SSH 必须显式带 `-i ~/.ssh/id_ed25519 -o IdentitiesOnly=yes`，
  默认查找会漏掉这把钥匙、报 Permission denied（2026-12-22 实测，钥匙本身没问题）。
  服务器 Codex 已用 ChatGPT 账号登录，模型 gpt-6.3-astra。
- 每个参谋独立提问（不把 A 的回答喂给 B），汇总时再对比，避免互相带偏；
  需要交叉核对时，第二轮把匿名化后的对立观点发回去让对方反驳。

## 状态
- [x] 架构与规则（本文件）、调用脚本 ask_advisor.py
- [x] Gemini API Key 已接入免费层并试运行成功（2026-12-22；用户有 Gemini Pro 订阅，决定不用 Pro 赠金付费层。免费模型高负载会 503，脚本自动按 helium → 4-hydrogen → 3.5-flash-lite 降级）
- [x] DeepSeek API Key 已接入并验证鉴权（2026-12-22）；账户余额为零返回 402，待用户在 platform.deepseek.com 充值后试运行
- [x] Codex 通道已恢复并试运行成功（2026-12-22，gpt-6.3-astra，走 ChatGPT 账号）
- [ ] 首次全团试运行：一个公开问题，三参谋各答一次，Muse 汇总（等 DeepSeek 充值）

# 参谋团 Advisory Council

Still 的多模型参谋团，跑在 Muse 里。Muse 当主持，先筛问题、脱敏，
再分别问三位参谋，最后汇总共识与分歧。仅限公开问题。

## 成员

| 角色 | 谁 | 职责 |
|---|---|---|
| 群主 | Still | 最终拍板 |
| 主持 | Muse | 先筛后问、脱敏、汇总 |
| 参谋 | DeepSeek | 出主意、挑毛病（deepseek-flash / deepseek-v4-pro） |
| 参谋 | Gemini | 第三种视角（免费层，优先级最后） |
| 参谋 | Codex | 第二意见交叉核对（服务器上的 Muse，ChatGPT 账号） |

## 仓库内容

- `SKILL.md` — 参谋团规则与主持流程（Muse custom skill）
- `ask_advisor.py` — 调用参谋的脚本：提问、测试连接、查 DeepSeek 余额
- `connectors/` — DeepSeek / Gemini 的连接器说明（Key 进 Muse 安全保险库，仓库里没有 Key）
- `docs/space-spec.md` — 程序版界面（提问/记录/配置）的功能与后台动作规格

## 恢复到自己的 Muse

1. 把 `SKILL.md` 放到 `~/workspace/custom-skills/advisory-council/`
2. 把 `ask_advisor.py` 放到 `~/workspace/advisory-council/`
3. 按 `connectors/` 里的说明接入 DeepSeek 和 Gemini 的 API Key（进安全保险库）
4. Codex 通道：服务器装 Muse 并用 ChatGPT 登录，设置环境变量
   `CODEX_SSH_TARGET=root@你的服务器`，SSH 密钥放 `~/.ssh/id_ed25519`
5. 按 `docs/space-spec.md` 让 Muse 重建程序版界面

## 常用命令

```bash
python3 ask_advisor.py deepseek "问题"          # 问 DeepSeek
python3 ask_advisor.py gemini "问题"            # 问 Gemini（自动降级模型）
python3 ask_advisor.py codex "问题"             # 问 Codex
python3 ask_advisor.py deepseek --test          # 测试连接（JSON 结果）
python3 ask_advisor.py deepseek --balance       # 查 DeepSeek 余额
```

## 铁律

- 只问脱敏后的公开问题；不发姓名、账号、服务器信息、Key、聊天记录、私人文件
- Gemini 免费层数据会被 Google 用于改进产品，只问最公开的问题
- 参谋意见不是事实，主持汇总时标明共识、分歧和理由

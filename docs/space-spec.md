# 参谋团程序版规格

Muse 里的常驻程序（fullstack Space，slug can-mou-tuan-2），底部三标签页。
页面本身不直连模型、不存 Key 明文；所有实测、余额、回答由 Muse 后台填回。

## 参谋团页

- 成员卡：五位成员头像、角色；三位参谋职责、状态、模型、规则、余额、调用次数
- 提问区：多行输入（草稿自动保存、字数、示例一键填入）、勾选参谋、
  预估花费、不可用参谋缺席提醒、「召集参谋」提交
- 每位参谋独立进度（等待/思考/已回答/失败/缺席），回答逐个出现
- 可取消提问、失败/缺席单独重试、已完成可追问、回答 Markdown 渲染与复制

## 记录页

- 历史提问倒序：问题、所选参谋、状态、每位回答、主持汇总
- 搜索、状态筛选、相对时间、复制整条、删除二次确认、进行中角标

## 配置页

- 每位参谋：启用开关、模型、职责、系统提示词（字数/恢复默认）、
  提问顺序上移下移、超时步进器、失败自动降级
- API Key 行：`API Key •••••••• 已保存 ［更换］`，更换按钮是预生成的安全录入
  链接，点击直达录入（零等待）；填完后台自动测试、更新余额、换新链接备用
- 测试连接（单个/全部）、余额额度与刷新、用量统计、状态点跟随检测结果
- 改动自动保存并显示保存时刻；恢复默认配置（不动记录和 Key 状态）
- 规则开关：仅限公开问题、Muse 先筛后问；回答长度偏好

## 后台动作（Muse 用）

- 提问：list_pending_questions、mark_question_processing、set_advisor_progress、
  save_advisor_answer、complete_question、fail_question、cancel_question、
  retry_advisor、follow_up、get_question、delete_question
- 配置：get_config、save_config、reset_config、update_advisor_status、
  update_advisor_health、record_usage
- 待办：list_pending_tasks、save_test_result、test_all_connections、
  refresh_health、set_key_capture_link、complete_task、cancel_task

## 处理流程

1. 用户提交问题 → Muse 取题、先筛脱敏
2. 按配置逐个问参谋，进度和回答逐个填回（不攒齐）
3. 汇总共识/分歧/建议，记录用量
4. 测试连接/余额刷新/换 Key 请求同理走待办队列

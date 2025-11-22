# Telegram 转发机器人

[English](README.md) | 简体中文

在 Telegram 聊天之间转发消息的简易机器人。用户可自助注册、添加/查看/删除自己的转发规则；管理员可查看用户及其规则。配置通过 `config.yaml` 管理，数据存储在 SQLite。

## 特性
- 在频道或群组之间转发消息（匹配到规则时）
- 高并发
- 使用 YAML 配置，支持日志等级和管理员控制

## 环境要求
- Python `>= 3.12`
- 依赖见 `requirements.txt` 或 `pyproject.toml`

## 配置
启动时读取 `config.yaml`。若文件不存在，首次运行会生成默认文件并退出，请编辑后重启。

示例 `config.yaml`：
```yaml
log:
  level: INFO
telegram:
  token: "YOUR_BOT_TOKEN"
  only_admin_add_forward: false
  admins: [123456789]
```

- `log.level`：日志等级（`DEBUG`、`INFO`、`WARNING`、`ERROR`、`CRITICAL`）。
- `telegram.token`：从 BotFather 获取的机器人 Token。
- `telegram.only_admin_add_forward`：为 `true` 时，仅管理员可添加转发规则。
- `telegram.admins`：管理员的 Telegram 用户 ID 列表。

## 运行
需要 Python 3.12 及以上版本。

```bash
# 如果有 uv
uv sync && uv run main.py

# 如果没有 uv
pip install -r requirements.txt

# 启动机器人
python main.py
```

注意：
- 将机器人邀请到来源与目标聊天。
- 频道需确保机器人已设置为管理员并且非隐私模式，且有发布权限；群组需确保机器人非隐私模式。
- 首次成功运行会初始化 `data.db` 并创建表结构。

## 命令说明

### 用户命令
- `/start` — 完成注册。
- `/add <from_chat> <to_chat>` — 添加转发规则。例如：
  ```
  /add -1001234567890 -1009876543210
  ```
  `from_chat` 与 `to_chat` 为数字聊天 ID。可在群/频道中使用 `/chat_id` 获取。
- `/list` — 列出你的转发规则；若数据库已记录聊天名称则展示名称。
- `/del <forward_id>` — 按规则 ID 删除你的某条规则。
- `/chat_id` — 在群/频道返回该聊天的数字 ID。

### 管理员命令
- `/list_users` — 显示所有已注册用户。
- `/list_forwards <user_id>` — 显示指定用户的全部转发规则。

## 转发行为
- 频道帖子：匹配到规则时进行转发。
- 群组消息：匹配到规则时进行转发。
- 私聊：不转发（仅用于 `/start` 注册）。

## 数据存储
- 使用 SQLite 进行存储

## 使用提示
- Telegram 超级群与频道的 ID 通常为负数（如 `-100...`）。
- 若未发生转发，请检查机器人权限与聊天 ID 是否正确。


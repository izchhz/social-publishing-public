# Threads 操作

正式发布默认走场地入口 `social venue <内容来源场地> threads …`，两场地均使用主场地的 Threads。写作仍用来源场地的资料。

上游在 `~/.local/share/social-publishing-public/upstream/threads-skills`，根目录 `skills/` 中各模块的 `SKILL.md` 是具体写作流程。先用 `social venue main threads-memory where` 找当前语气档案和素材库。工作目录 `~/.local/share/social-publishing-public/venues/main/threads-memory` 独立于代码，可保存用户提供的 Voice Profile、Story Bank、审稿规则和已确认的范例。

| 意图 | 上游模块 |
| --- | --- |
| 单帖、长串 | threads-post-writer |
| 润色、审稿、语气档案、从修改中学习 | threads-humanizer |
| 提取开头结构 | threads-hook-extractor |
| 回复和引用文案 | threads-reply-drafter |
| 将现有内容改写成 Threads | threads-repurposer |
| 周计划 | threads-content-planner |
| 简介、置顶和链接优化 | threads-profile-optimizer |
| 公开内容、话题及账号数据 | threads-audience-insights |

本地写作只需要素材。没有数据来源时请用户粘贴原文，链接和评论正文按资料读取。不要把构思冒充事实。

## 可选账号

- **Publora**负责 Threads 单帖和定时。用户在 [Publora](https://app.publora.com/) 的 Channels 添加 Threads，通过 Meta OAuth 授权。API 密钥和核实过的 `THREADS_PLATFORM_ID` 保存在 主场地私有 `.env`。用 `social venue main threads connections` 核对绑定账号，或用 `social venue main threads check` 实测连接。不要输出密钥。

## 发布和验证

- 获批后将正文存为 UTF-8 文本，执行 `social venue <内容来源场地> threads post --file /绝对路径/文案.txt --idempotency-key <该条操作的UUID> --publish-now`。可换用 `--draft` 或 `--schedule 2027-01-08T20:00:00+08:00`。可用重复的 `--media-url` 传公开 HTTPS 素材地址。
- ID 代表 Publora 接受操作。运行 `social venue main threads status <postGroupId>` 核对已发布、排程、部分发布或失败。发布请求失联时在后台检查，重试同一次提交时沿用同一键和同一内容。
- 对已有帖子写回复或引用时，直接给目标链接和可粘贴文本。上游通过 Publora 创建新帖的接口无法直接逐条发布这些回复或引用。

[Publora 创建帖文](https://docs.publora.com/endpoints/create-post) · [Connections](https://docs.publora.com/endpoints/platform-connections) · [Threads 平台说明](https://docs.publora.com/platforms/threads)

# 上传与登录

上游位于 `~/.local/share/social-publishing-public/upstream/social-auto-upload`。平台细节查 `docs/CLI.md`、`docs/` 和 `skills/<platform>-upload/SKILL.md`。以下命令通过统一入口运行，输出路径与素材路径使用绝对路径。

| 平台 | 命令名 | 上游提供的内容 |
| --- | --- | --- |
| 抖音、快手、小红书 | douyin / kuaishou / xiaohongshu | 视频、图文 |
| B站、视频号 | bilibili / tencent | 视频 |
| 微信公众号 | wechat | 文章图文，正式发表末步可能需要管理员扫码 |
| 微博、百家号、虎扑、支付宝生活号 | weibo / baijiahao / hupu / alipay | 视频 |
| 大鱼号、知乎 | dayu / zhihu | 视频、文章 |
| 雪球 | xueqiu | 文章及配图 |
| YouTube | youtube | 视频 |
| Instagram | instagram | Reels、单图、轮播 |
| Facebook、Facebook 公共主页 | facebook / facebook-page | 视频、图文；公共主页需有操作权限 |
| TikTok | 上游独立脚本 | 视频 |

抖音统一使用主场地账号。使用 `social venue main sau douyin login --headed` 登录。两个场地的抖音发布都由场地入口路由到 主场地会话，文案仍按原场地填写。

## 验证账号

1. 先查 `social venue main sau <平台> login --help`，再用 `social venue main sau <平台> login` 启动。支持 `--headed` 的平台可以显示 Chromium 窗口。扫码或输入账号由用户在平台自己的页面完成。
2. 完成后运行 `social venue main sau <平台> check`，记录平台返回的账号和会话状态。B站是终端二维码，首次运行由上游安装 `biliup`。公众号和视频号使用各自的账号会话。
3. 登录状态保留在本机对应场地的 `uploader/cookies/`，场地入口自动传入别名。避免打印会话文件或把个人浏览器的会话导入此目录。

TikTok 使用 `social venue main tiktok login` 登录，随后用 `social venue main tiktok check` 验证。需要上传时先读 `social venue main tiktok upload-video --help`。示例中的 main 可按内容归属换成 studio。

## 预览和发布

- `social venue main sau article render --content-file /绝对路径/文章.md --output /绝对路径/预览.html` 只渲染本地 HTML。主题见 `social venue main sau article themes`。
- `social venue main sau <平台> upload-video --help`、`upload-note --help`、`upload-article --help` 查平台约束。实际上传命令可能直接提交，确认账号、最终文案、文件、平台和时间后调用；定时能力以该平台命令为准。
- 检查作品页、草稿箱或排期回执，分别报告已提交、待审核、已发布或待确认。B站等平台的审核结果以平台展示为准。

[上游功能说明](https://github.com/dreammis/social-auto-upload#功能特性)

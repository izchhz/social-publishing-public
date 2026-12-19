# 双场地操作

| 内容归属 | 场地入口 | 独立账号 | 共用主场地账号 |
| --- | --- | --- | --- |
| 主场地 | `social venue main` | 主场地小红书、公众号、视频号、Instagram | 抖音、Threads |
| 分场地 | `social venue studio` | 分场地小红书、公众号、视频号、Instagram | 抖音、Threads |

运行目录默认是 `~/.local/share/social-publishing-public`，也可在安装前把 `SOCIAL_PUBLIC_HOME` 设为仓库外的绝对路径，后续用同一个设置。两个场地的资料分别在运行目录下的 `venues/main` 和 `venues/studio`。

每个目录下的 `profile.md` 记录对应场地的账号名称、已核实资料和品牌用语。用 `social venue <场地别名> status` 看资料路径及已保存的会话。运行 `social venue <场地别名> threads-memory where` 定位语气档案和素材库。

两个场地各自在 `uploader/cookies/` 保存浏览器登录状态，也各自保存运行日志和平台调试输出。登录一次后，发布和检查命令会自动复用对应场地的状态。会话失效或平台要求扫码、短信或两步验证时，再请用户在本机平台页面完成验证。

密码由用户在平台页面输入，也可由用户本人保存在 macOS「密码」中。浏览器会话是敏感凭据，保存在本机私有目录。Skill 目录只放操作说明和脚本。

## 上传与现场登录

- 用 `social venue main sau xiaohongshu login --headed` 打开 主场地的登录页。扫分场地的账号时用 `social venue studio sau xiaohongshu login --headed` 独立启动。逐个登录，核对页面账号名后用同一入口运行 `sau xiaohongshu check`。上传命令自动带上本场地会话别名。
- TikTok 使用 `social venue <场地别名> tiktok login|check|upload-video`。网页登录完成后在 Playwright Inspector 继续，再复核 TikTok Studio 的账号身份。Facebook 公共主页从场地私有 `.env` 读取 `FACEBOOK_PAGE` 以锁定发布主体。
- Instagram、Threads 和抖音的账号由下方发布规则决定。已经授权的 Instagram 和 Threads 账号优先走 Publora。
- 平台未在当前场地绑定前，用 `status` 扫描会话文件或打开该场地登录流程。已登录的页面也要明确场地归属。昵称相近时以账号主页、ID 或用户确认来判断。

## 连接与核对

安装会为两个场地创建各自的空白 `.env`。由账号持有人在本地填写，凭据和会话始终保存在运行目录。更换设备后重新在平台授权。

- 每个场地填写 `XIAOHONGSHU_NAME`、`WECHAT_NAME`、`TENCENT_NAME`，内容为创作者后台显示的完整名称。主场地另填 `DOUYIN_NAME`，使用后台可见的抖音号。用 `social venue studio open wechat --verify` 核验。去掉 `--verify` 可在可见窗口核对账号。
- 使用 Publora 时，在主场地填写 `PUBLORA_API_KEY`。运行 `social venue main threads connections` 和各场地的 `instagram connections` 获取连接列表。两个场地分别填入不同的 `INSTAGRAM_PLATFORM_ID` 与相应的 `INSTAGRAM_NAME`，主场地另填 `THREADS_PLATFORM_ID` 和 `THREADS_NAME`。名称使用连接返回的 username。分场地可单独配置 Publora 密钥，默认复用主场地的密钥。
- `social check-accounts` 逐项核验上述十个目标，只显示状态。未配置的项目会标为未设置，任一项目未通过时命令返回非零。仅使用部分平台时，按需检查目标即可。
- 抖音登录、核验和上传统一路由到 main。Threads 的帖子和编辑也使用 main。演出归属、地点、草稿和语气档案仍归各自场地。发布前核对实际账号。

- `social venue <场地别名> instagram check` 和 `social venue <场地别名> threads check` 核对将要使用的账号及当前授权状态。
- Instagram 的单图、轮播或视频可用公开 HTTPS 素材链接直接提交，命令为 `social venue <场地别名> instagram post --file /绝对路径/配文.md --media-url <素材链接> --idempotency-key <本次操作UUID> --publish-now`。定时用带时区的 `--schedule`。
- Instagram 与 Threads 的本地素材先用同一入口的 `post --draft` 创建已获准的云端草稿，记录 `postGroupId`。每份素材用 `instagram attach <postGroupId> --file /绝对路径/素材` 上传，保留所需顺序。素材就绪后用 `instagram publish <postGroupId> --idempotency-key <本次操作UUID> --publish-now` 或明确的 `--schedule` 提交。完成后用 `instagram status <postGroupId>` 验证。上传结果不明时先检查草稿的素材状态。
- Threads 帖子仍使用 `social venue <内容来源场地> threads post …`。查看发布结果时同时记录演出的来源场地与实际账号。

## 编辑与留版本

- 将新稿或一次修改存成 UTF-8 Markdown 或纯文本，用 `social venue <场地别名> draft <项目名> --file /绝对路径/修改稿.md` 归档。相同项目名的稿件会按修改时间保存为独立文件。跨平台需要分别改写时可在项目名附加平台名。
- Threads 和 Instagram 在 Publora 保存的草稿或已排程内容可就地更新正文。使用 `social venue <场地别名> threads edit <postGroupId> --file /绝对路径/确认稿.txt --idempotency-key <这次修改的UUID>`。Instagram 使用相同参数的 `instagram edit`。命令先核对目标账号和状态，更新后读回平台稿件。
- 其他平台的已发布内容，在该账号的创作者后台按作品链接或 ID 定位，核对可编辑字段及是否需重新审核，再依照用户授权操作和复查。上传命令会创建新作品。只有明确要发新作品时才运行。
- 对两场地同时安排的内容，各自确认文案、素材和发布账号，按场地分别记录平台回执。

[Publora 编辑草稿与定时帖](https://docs.publora.com/endpoints/update-post)

同一平台的多图操作见 [轮播与排版](carousel.md)。

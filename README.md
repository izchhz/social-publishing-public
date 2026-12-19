# 双场地演出宣发 Skill

用一份演出资料制作跳转图、公众号开头、VJ 大屏和月历，按平台整理图文、视频或文章，管理两个场地的草稿、发布与排程。Agent 入口为 [SKILL.md](SKILL.md)。

## 快速开始

只试制图时，下载仓库并在本地浏览器打开 [assets/design/index.html](assets/design/index.html)。两个场地都配有虚构样例和指向 example.org 的二维码。点击「新建」填入自己的资料，可保存含图 JSON 和导出 PNG。

命令行适用于 macOS 或具备 POSIX shell 的桌面环境。准备 Git、Python 3、uv、Node.js 和 npm，在希望安装 Skill 的父目录运行以下命令。安装器联网获取锁定版本的上游源码、Python 3.11 环境、文章渲染依赖与 Chromium。部分创作者后台还需要本机 Chrome。

```sh
git clone https://github.com/izchhz/social-publishing-public.git
cd social-publishing-public
./scripts/social setup
./scripts/social doctor
./scripts/social design assets/design/样张/main.json "$HOME/social-demo-main" --route web
```

制图输出使用新目录。安装中断时重新运行 setup。运行目录默认为 `~/.local/share/social-publishing-public`，可在首次安装前用 `SOCIAL_PUBLIC_HOME` 指向仓库外的空目录。使用支持 Skill 的 Agent 时，将整个仓库放入其技能目录，加载 `social-publishing-public`。

## 两个场地如何使用

| 内容来源 | 小红书、微信公众平台、视频号、Instagram | 抖音、Threads |
| --- | --- | --- |
| main | 主场地账号 | 主场地账号 |
| studio | 分场地账号 | 主场地账号 |

配置自己的场地资料和平台授权，按 [账号与登录说明](references/venues.md) 操作。首次安装创建空白配置。可先用本地草稿和制图功能。运行目录中各场地的 `profile.md`、`.env`、会话和草稿由本机保管。

```sh
./scripts/social venue studio status
./scripts/social venue main threads-memory where
./scripts/social venue studio sau xiaohongshu login --help
./scripts/social venue main sau wechat upload-article --help
```

可以让 Agent「为分场地准备一条小红书和一条 Threads 预告，先给我看配图、分行和发布账号」。具体操作见 [平台说明](references/uploader.md) 和 [轮播流程](references/carousel.md)。平台登录、审核和最终可用功能以各自后台为准。

## 源码与依赖

- [threads-skills](https://github.com/sergebulaev/threads-skills) 提供 Threads 写作模块与 Publora 客户端。
- [social-auto-upload](https://github.com/dreammis/social-auto-upload) 提供创作者平台上传与文章渲染。安装时应用 [微信公众号昵称识别补丁](assets/wechat.patch)，相关许可见 [MIT](assets/social-auto-upload.LICENSE)。
- 上游版本见 [versions.txt](assets/versions.txt)。制图工具内含 [jsQR](https://github.com/cozmo/jsQR)，适用 [Apache-2.0](assets/design/src/jsQR.LICENSE)。Adobe 路线的母版和字体由使用者提供。

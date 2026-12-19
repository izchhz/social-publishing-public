# 多图发布与编辑

## 先确定这次发什么

为每个目标记下内容场地、实际账号、最终标题及正文、按顺序的文件名、首图、发布日期和时区。把用户已发的账号从本次列表移出。对同一批共用内容，按平台与实际账号去重。抖音和 Threads 各发一次；两场各有独立稿件时先区分稿件。改动素材后重新核对待发版本。预览、测试和交接沿用当前任务的授权范围。

逐段核对中文标点、艺人名大小写和空格。保留原稿段间空行，品牌和地点各占一行，空一行再写标签。去掉 Markdown 换行用的反斜线。平台出现话题候选时，检查有没有混入其他标签。核对首末段、图片顺序、上传完成状态和手机预览。用实际标题栏读回全文，出现截断时采用用户确认的短标题。

## 创作者后台

用 social venue 场地 open 平台 打开可见后台。操作前查管理列表和草稿，确认账号、作品标题、图片数量与时间。通过后台原生编辑器制作贴图或编辑已有作品。自动填表时参考以下定位信息，以当前可见文字和操作结果为准。

| 平台 | 制作及核对方法 |
| --- | --- |
| 小红书 | 图片笔记上传后核对 n/18 等实际计数。标题栏与正文独立，ProseMirror 的每个 p 对应原稿一行，包括空行。笔记管理里悬停标题选「编辑」，校验原笔记 ID 和已有图数，再追加图片。以更新成功及「已发布」中同 ID 的记录核验。 |
| 抖音 | 在首页核对抖音号，作品发布选「发布图文」。曾出现 20 字符标题限制，和微信、小红书计法有差异。正文编辑器 zone-container 逐行输入，每个换行按一次 Enter，空行也保留。读回时去掉零宽占位符，逐行比对。核对公开范围、发布时间和图片数，在作品详情查看作品状态。 |
| 微信公众号贴图 | 首页选「贴图」，核对新窗口的账号。标题和描述分别在 title-editor__input 和 js_pmEditorArea 内的 ProseMirror。整段粘贴曾合并换行，逐行按 Enter，比较描述的 inner_text 与原文。用 image-selector__bottom-list-item 中已载入的缩略图计数。位置、合集、首图按本次选择。保存后看实际弹窗，在当前确认框内定位发表按钮。最终从近期发表打开公开页，核对轮播数字、海报、地点、完整正文和分段。 |
| 微信公众号文章 | upload-article 属于文章。默认群发，--no-broadcast 为仅发表，--prepare-only 用于经允许的后台填表。月历、转载、回顾按 editorial.md 操作。贴图后台曾明确提示只进贴图区和主页。用户要通知粉丝但当前贴图没有开关时，先确认改文章群发还是接受贴图展示。 |
| 视频号 | 两场地各核对视频号昵称。使用 tencent upload-video --help 检查当前参数。封面、短标题、字幕、场地和署名先预览。 |

后台跳转、超时、用户接管或弹窗消失后，先查作品管理、发表记录或排期。已有作品就按原 ID 继续。审核中单列，用户要的账号或张数有差异时逐项说明。原创声明、位置、合集和音乐按实际授权处理。

## Instagram 与 Threads 多图

两个平台都可用下列命令形式，使用时将 PLATFORM 换成 instagram 或 threads，VENUE 换成 main 或 studio。上传按清单逐张进行。准备本地图片时先用副本检查横竖混排、边缘文字和裁切。涉及居中裁切或补边时，先检查首图和横图可能损失的内容并确定适配方式。海报应先确认白边、印刷线及底部文字。

```text
social venue VENUE PLATFORM check
social venue VENUE PLATFORM post --file /绝对路径/正文.txt --draft --idempotency-key 创建UUID
social venue VENUE PLATFORM attach 组ID --file /绝对路径/01.jpg
social venue VENUE PLATFORM status 组ID
social venue VENUE PLATFORM publish 组ID --publish-now --idempotency-key 提交UUID
social venue VENUE PLATFORM status 组ID
```

仅在用户要求云端草稿或正式发布时创建。每个目标的创建、修改、提交分别生成独立 UUID，重试同一动作沿用同一键。记录组 ID 和有序文件名。发送前读回单一账号、正文、media 数量与顺序，逐一核对 ready。按时间发布用带时区的 --schedule 替换 --publish-now。已发布后此入口无法补图。删除重发、另开帖子或评论补发须用户另行决定。

status 可能包含临时媒体地址，交接仅记录 platform、status、postedId、publishedAt、公开 permalink 和必要的组 ID。scheduled 或 pending 继续查询，published 才计成功。中途新增海报时，先更新仍可编辑的目标并核对已提交目标。把发布成功、平台审核、失败原因及尚需用户处理的事项逐一写入对应场地的发布记录。

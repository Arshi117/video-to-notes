[English](README.md) | **简体中文**

# video-to-notes

一个 [Claude Code](https://claude.com/claude-code) skill，把课程、讲座、分享类视频变成：

- **中文字幕**：纠错后的 `.srt`，可选再生成一个带软字幕或硬字幕的新视频（原视频不动）；
- **非常详细的笔记**：按时间顺序，对照文字稿逐帧看画面写成，讲过的、屏幕上出现过的都不漏；故意不写的（闲聊、政治话题）另列一份省略清单，注明时间；
- **笔记网站**：部署到 Cloudflare Pages，可公开或加密码，一个系列一个网站。

适合那些本来需要反复观看的视频：课程录播、技术讲座、经验分享。笔记每一节都标了时间段，需要时可以直接跳回视频的对应位置。

> **这是为 Claude Code 写的 skill。** 目前只在 Claude Code 上用过，Codex、Gemini CLI 等其他 agent 都没有测试过；有些步骤用的是 Claude Code 自带的工具，换个平台不一定能照常运行。

## 笔记长什么样

每一节最多三块，读的时候分得清是谁说的：

- 🖥️ **画面**：课件原文、白板内容、现场敲的代码、打开的网页、演示操作；
- 🎙️ **讲者说了什么**：按讲的顺序整理，保留例子和数字；
- 🔍 **拓展解释**：整理者（AI）补充的背景知识、纠正和参考答案，和讲者原话分开放；适合用图讲的地方配示意图或分步动图。

每集结尾有总结图、术语表、实操示例、可直接套用的 prompt 模板和自检清单。

## 工作流程

1. 检查视频，并在开始时一次问完所有问题（要不要字幕视频、网站叫什么、公开还是私密、密码），之后的长时间处理不用再等你回答。
2. 在本地用 Whisper（`large-v3-turbo`）转写：有 NVIDIA 显卡就用显卡，没有就用 CPU。
3. 每秒抽一帧，去掉几乎重复的画面，剩下的拼成带时间戳的 2×2 缩略图。
4. 按顺序逐张看缩略图，同时读对应时间的文字稿；画面上的文字用来纠正语音识别的错别字。
5. 生成字幕（需要的话再生成字幕视频）。
6. 写笔记、检查笔记、构建网站、部署，并核对线上页面和构建结果一致。

## 环境要求

| 用途 | 需要什么 |
|---|---|
| 运行 skill | Claude Code |
| 抽音频、抽帧、做字幕 | [ffmpeg](https://ffmpeg.org/)（含 `ffprobe`），已加入 `PATH` |
| 语音转写 | Python 3、`openai-whisper`、`torch`、`numpy`、`Pillow` |
| 构建网站 | Node.js 18 及以上 |
| 发布网站（可选） | Cloudflare 账号，并运行过一次 `npx wrangler@4 login` |

```bash
pip install -U openai-whisper numpy Pillow
```

**显卡还是 CPU。** 有 NVIDIA 显卡的话，安装 CUDA 版 PyTorch（见 [pytorch.org](https://pytorch.org/get-started/locally/)），RTX 4070 转写 3 小时音频约 10–15 分钟。没有显卡时脚本会自动改用 CPU，能用但很慢（常常比视频本身还长）。想在 CPU 上快一点，可以用环境变量 `WHISPER_MODEL` 换小模型，比如 `WHISPER_MODEL=small`，代价是准确率低一些。

## 安装

### 自动安装（推荐）

把下面这段 prompt 复制到 Claude Code 里，Claude 会帮你装好 skill 和它需要的东西：

```text
请帮我安装 video-to-notes 这个 skill，仓库地址：https://github.com/Arshi117/video-to-notes

1. 用 git clone 把它放到 ~/.claude/skills/video-to-notes（Windows 上是我的用户文件夹下的 .claude\skills\video-to-notes）。如果这个文件夹已经存在，而且就是这个仓库，就改用 git pull 更新；如果是别的内容，先停下来问我。不要删除或覆盖里面的 local/ 文件夹。
2. 阅读它的 README.zh-CN.md 里的"环境要求"，检查这台电脑上已经有哪些：ffmpeg 和 ffprobe、Python 3、openai-whisper、torch、numpy、Pillow、Node.js 18 及以上。
3. 告诉我还缺什么、打算怎么装，等我同意之后再安装。如果我有 NVIDIA 显卡，请按 pytorch.org 给出的命令安装 CUDA 版 PyTorch。
4. 检查安装结果：SKILL.md 在正确的位置，ffmpeg、ffprobe 和 node 能运行，Python 能导入 whisper、torch、numpy 和 PIL，并告诉我 torch 能不能用上显卡。
5. 不要替我登录 Cloudflare。告诉我：发布笔记网站需要 Cloudflare 账号，并且要由我自己运行一次 `npx wrangler@4 login`。
6. 最后简单总结：装了什么、还缺什么、提醒我重启 Claude Code，以及怎么使用这个 skill。
```

以后想更新，把同一段 prompt 再发一次就行。

### 手动安装

先装好[环境要求](#环境要求)里列出的东西，再把这个文件夹放到 `~/.claude/skills/video-to-notes`（Windows 上是 `C:\Users\<你的用户名>\.claude\skills\video-to-notes`）。

用 git：

```bash
git clone https://github.com/Arshi117/video-to-notes.git ~/.claude/skills/video-to-notes
```

以后在这个文件夹里运行 `git pull` 就能更新。也可以下载 ZIP 解压到那里。装好后重启 Claude Code。

## 使用

这个 skill 只在你手动调用时运行：

```
/video-to-notes <视频路径、多个路径或一个文件夹> [课程编号]
```

例子：

```
/video-to-notes "D:\videos\lecture-01.mp4"
/video-to-notes "D:\videos\my-series"
```

Claude 会在开始时一次问完问题，然后跑完整个流程。最后它会告诉你网站地址、字幕文件和网站文件夹在哪，以及改了笔记之后怎么重新构建、重新部署。

## 个人设置（可选）

只对你自己电脑有用的设置，放在 skill 文件夹里的 `local/` 文件夹。git 会忽略它，所以 `git pull` 不会覆盖它，也不会被推送到 GitHub。

- `local/local.md`：已经有自己网站的系列（网站在哪、课程编号怎么起、怎么部署）、你自己的输出文件夹、其他个人规则。skill 开始时先读它；没写到的地方按默认流程走。
- `local/corrections.json`：你自己攒的 Whisper 听错词表，skill 会从它开始，并把新发现的词加进去。
- `local/sites.md`：由 skill 自动生成。一张表，记录你发布过的所有笔记网站：系列、网站、密码（公开网站写 `public`）、网站文件夹（网站的源文件，以后往网站里加新视频要用）。之后你用 skill 处理新视频时，它会拿视频标题和文件夹名去比对系列名；如果看起来是已发布系列的新一集，会先问你要不要加到原来的网站，而不是新建一个。
- `local/sites/<网站名>/`：skill 存放新网站源文件（明文笔记和密码）的地方。会话结束后也不会丢，也不会被上传。

`local/sites.md` 和 `local/sites/` 里是明文密码和笔记，所以只留在你自己电脑上：skill 会先确认 git 忽略了它们，不会在对话里显示密码，也不会把它复制到别处。

没有 `local/` 文件夹时，skill 直接按默认流程运行。

## 耗 token 吗

**比较耗**，主要原因是：

- **要看大量图片**：为了不漏掉课件和白板，模型要逐张看缩略图，而图片比文字费 token 得多。20 分钟的视频约 30–40 张，3 小时的课要几百张，加起来是几十万 token 的量级；
- 要和画面一起读完整的文字稿；
- 笔记按"宁可啰嗦不能漏"来写，20 分钟的视频就有一万多字；
- 步骤多，工具调用多。

已经做的节省：语音转写在本地跑（不花 token），几乎重复的画面会被去掉，4 帧拼成一张图再给模型看。

## 隐私与安全

- 中间文件（音频、截图）放在 Claude Code 的临时目录，不会放到你的视频旁边。
- 部署时只上传构建好的 `dist` 文件夹。网站文件夹里有明文笔记和 `build/password.txt`，不要放进 git 仓库或共享盘。
- 私密网站加密的是内容，但页面本身是公开的：密码太短只能挡住随手点开的人，因为别人可以把页面下载下来离线猜。
- 画面上出现的学员名字、账号信息不会写进笔记。

## 目录结构

```
SKILL.md                 给 Claude 的 skill 说明
references/              各步骤细节：流程命令、读图方法、笔记格式、配图、发布、纠错词表
scripts/                 transcribe.py、minutes.py、frames.py、make_srt.py、new_site.py
assets/site/             笔记网站模板和构建脚本
AGENTS.md                给修改这个 skill 的 agent 的规则
docs/                    维护文档：项目概况、证据规则、发布检查清单
examples/                dry-run 场景、评分表、运行记录模板
tools/validate.py        仓库检查脚本，每次提交前运行
CHANGELOG.md、VERSION    每个版本改了什么、为什么改
```

`assets/site/build/vendor/marked.min.js` 来自 [marked](https://github.com/markedjs/marked)（MIT 许可）。

## 一起完善

这个 skill 还在打磨，欢迎一起来改：

- 拿你需要反复看的课程或视频试一试，遇到不好用的地方欢迎提 Issue；
- 讨论笔记本身：格式、详细程度、哪些该留哪些该删、怎样更方便复习；
- 提出**省 token 又不降低质量**的办法。

也欢迎直接提 Pull Request。

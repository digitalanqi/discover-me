# discover-me

[English](README.md)

一个给 AI 编程助手用的 Skill：检查**你的个人网站能不能被别人的 AI 找到、读懂、核实**，并在不改设计的前提下帮你修好。

它只解决一个场景：有人问自己的 AI「帮我找合适的人」。问的人可能是招聘方、创始人、客户、合作方或投资人。如果你的作品集是最能证明你能力的地方，那个 AI 必须能访问它，不运行 JavaScript 也能读到正文，能确认你是谁，还能找到联系你的方式。

市面上的 GEO 工具大多是给企业和市场团队做的。这个是给有作品集的个人做的。

## 它做什么

1. **先问你的目标。** 你希望被谁找到（招聘方、创始人、客户、合作方、投资人、媒体），他们为了什么来找你（全职岗位、项目合作、咨询、演讲），以及哪些内容不能公开、哪些地方不能动。一共三个问题，一轮问完。
2. **镜像阅读。** 让一个不知道你目标的 AI 只读你的网站，说出它觉得别人会为了什么来找你、哪些内容它没法核实、哪些页面互相矛盾。
3. **技术体检。** 一个脚本给网站打分，满分 100，分为可访问、身份、可读、证据与联系方式四部分。
4. **对照（diff）。** 把你想要的和 AI 实际读到的逐项对照。这时候才问你不想被归到哪一类，因为对着 AI 列出来的结果更好回答。
5. **征得同意后再改。** 先给建议，你同意了才动。设计和文风保持原样。
6. **前后对比报告。** 改完后同一套检查再跑一遍。

## 不用 AI 助手也能先体检

需要 Python 3.8 以上，没有其他依赖。

```bash
git clone https://github.com/digitalanqi/discover-me.git
cd discover-me
python3 skills/discover-me/scripts/audit.py audit https://你的网站
```

也可以检查本地文件夹，并做前后对比：

```bash
python3 skills/discover-me/scripts/audit.py audit ./my-site --json before.json
# 修改网站
python3 skills/discover-me/scripts/audit.py audit ./my-site --json after.json
python3 skills/discover-me/scripts/audit.py compare before.json after.json
```

## 作为 Skill 安装

discover-me 采用开放的 [Agent Skills](https://agentskills.io) 格式（一个带 `SKILL.md` 的文件夹），支持这个格式的助手都能用，包括 Claude Code、Codex、Cursor、Gemini CLI、Factory Droid 和 OpenCode。

**一条命令，适用于所有支持的助手。** [`skills`](https://github.com/vercel-labs/skills) 安装器会识别你电脑上装了哪些助手，并把 Skill 放到正确的位置：

```bash
npx skills add digitalanqi/discover-me
```

加上 `-g` 会装到全局，所有项目都能用；不加只装在当前项目。

**手动安装。** 把 `skills/discover-me` 文件夹复制到你的助手的 skills 目录，具体位置请查看该助手的文档。

**助手不支持 Skill？** 把这个仓库给它，然后说：「阅读 `skills/discover-me/SKILL.md`，按里面的步骤检查我的网站。」这个 Skill 只是普通的 Markdown 文档加一个 Python 脚本。

然后对助手说：「用 discover-me 检查我的作品集 https://你的网站」。

## 示例

[`examples/rowan-vale`](examples/rowan-vale) 是一位虚构设计师的作品集，包含改造前和改造后两个版本。两个版本在浏览器里看起来一样，分数从 **12 分升到 100 分**。原因是第一版的文字全部由 JavaScript 生成，而且没有 robots.txt、sitemap、结构化数据和可读的联系方式。

![示例作品集首页](examples/rowan-vale/screenshot.png)

## 分数代表什么

分数说明的是 AI 能不能访问、读懂和核实你的网站。它**不**预测排名、流量，也不代表你会被推荐。能不能被找到还取决于网站之外的因素：搜索引擎收录、你的 LinkedIn 和 GitHub、别人的页面有没有提到你。这些在 Skill 里列为需要人工核对的项目。

## 它不做什么

- 不写给 AI 看的隐藏文字或隐藏指令。
- 不给爬虫和访客展示不同的内容。
- 不编造数字、头衔、奖项或推荐语。
- 不堆关键词，不批量生成问答页。

评估候选人的 AI 同样会检查有没有人为操纵。被标记的代价比没被找到更大。

## 开发

```bash
python3 -m unittest discover -s tests
```

## 许可证

MIT。作者：[Digital Anqi](https://digitalanqi.com)、[qianyuans](https://github.com/qianyuans)。

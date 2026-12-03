# visa-application

[中文](#中文) · [English](#english)

## 中文

用于 Codex / Claude Code 的签证申请技能：核验旅游或访问签证类别、准备访问目的材料、复核表格与附件。内含澳大利亚 Visitor 600 参考，其他目的地按当前官方要求核验。

### 安装

根据使用的工具，执行一组命令（需要 Git）：

```sh
# Codex
mkdir -p ~/.agents/skills
git clone https://github.com/sherrywong1220/visa-application-skill.git ~/.agents/skills/visa-application
```

```sh
# Claude Code
mkdir -p ~/.claude/skills
git clone https://github.com/sherrywong1220/visa-application-skill.git ~/.claude/skills/visa-application
```

### 使用

在申请材料目录中开启会话，输入 Codex 的 `$visa-application` 或 Claude Code 的 `/visa-application`，并说明需求，例如：

> 帮我准备澳大利亚旅游签证。材料在当前目录，请先核对我的护照、居住身份、递交地点和访问计划，确认适用类别，再整理材料并交给我复核。

个人材料存放在独立申请目录，勿提交到本技能仓库。联网核验、网页操作需要相应工具；可选的清单审计脚本需要 Python 3。完整说明见 [SKILL.md](SKILL.md)。

## English

A visa application skill for Codex / Claude Code: check tourist or visitor visa eligibility, prepare purpose-of-visit materials, and review forms and attachments. Includes an Australian Visitor 600 reference; other destinations require checking current official guidance.

### Install

Run the commands for your tool (Git required):

```sh
# Codex
mkdir -p ~/.agents/skills
git clone https://github.com/sherrywong1220/visa-application-skill.git ~/.agents/skills/visa-application
```

```sh
# Claude Code
mkdir -p ~/.claude/skills
git clone https://github.com/sherrywong1220/visa-application-skill.git ~/.claude/skills/visa-application
```

### Use

Start a session in your application materials directory. Enter `$visa-application` in Codex or `/visa-application` in Claude Code, followed by your request, for example:

> Help me prepare an Australian tourist visa application. My documents are in the current directory. Check my passport, residence status, application location, and visit plans to identify the appropriate visa, then organize the materials for my review.

Keep personal documents in a separate application directory, outside this skill repository. Online checks and browser actions require corresponding tools; the optional manifest audit script requires Python 3. See [SKILL.md](SKILL.md) for full instructions.

Installation docs / 安装文档：[Codex](https://learn.chatgpt.com/docs/build-skills#where-codex-loads-local-skills) · [Claude Code](https://code.claude.com/docs/en/skills#choose-where-skills-load)

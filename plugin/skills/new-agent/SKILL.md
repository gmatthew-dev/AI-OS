---
name: new-agent
description: 交互式创建新 Agent 模板文件，并安装到 ~/.claude/agents/。当用户想新建一个 AI Team OS 团队成员 Agent 时使用。
---

# /new-agent — 创建新 Agent 模板

## 用途

当需要为 AI Team OS 创建新的团队成员 Agent 时，本 skill 引导你完成信息收集、模板生成和安装全流程。

调用方式：
- `/new-agent` — 纯交互模式，逐步引导
- `/new-agent frontend-specialist engineering` — 带参数，跳过对应提示

---

## 执行步骤

### Step 1: 收集必要信息

如果用户调用时未提供足够参数，依次询问以下信息（已提供的跳过）：

**1. Agent 名称**
- 询问："请输入 Agent 名称（英文，用连字符分隔，如 `frontend-specialist`、`data-pipeline-engineer`）："
- 名称将用于文件名，必须符合 `[a-z0-9-]+` 格式

**2. Agent 类别**
- 询问："请选择 Agent 类别："
  ```
  engineering  — 工程实现类（开发、架构、DevOps 等）
  management   — 管理协调类（项目管理、技术负责人等）
  specialized  — 专项领域类（安全、性能、数据分析等）
  testing      — 测试质量类（QA、测试自动化等）
  support      — 支撑服务类（文档、运维支撑等）
  debate       — 辩论评审类（技术辩护、批判性评审等）
  ```

**3. Agent 职责描述**
- 询问："请用一句中文描述该 Agent 的核心职责（将显示在 Agent 列表中）："
- 示例："专注React前端开发的工程师，负责组件开发和性能优化"

**4. 使用的模型**（可选，默认 sonnet）
- 询问："选择基础模型 [opus/sonnet/haiku]（直接回车使用默认 sonnet）："
- 参考：
  - `opus` — 复杂推理任务（架构设计、代码审查、辩论分析）
  - `sonnet` — 通用工程任务（默认推荐）
  - `haiku` — 简单快速任务（文档生成、格式转换）

**5. 颜色标识**（可选）
- 询问："选择颜色标识（直接回车使用类别默认色）："
- 类别默认色参考：engineering→blue, management→orange, specialized→purple, testing→green, support→cyan, debate→red

---

### Step 2: 生成 Agent 模板

收集完信息后，运行生成脚本：

```bash
python scripts/create_agent.py \
  --name <name> \
  --category <category> \
  --description "<description>" \
  --model <model> \
  --color <color> \
  --output-dir plugin/agents
```

脚本会在 `plugin/agents/` 下生成 `{category}-{name}.md` 文件。

---

### Step 3: 安装到 Claude Code

将生成的文件复制到 Claude Code agents 目录：

```bash
cp plugin/agents/{category}-{name}.md ~/.claude/agents/{category}-{name}.md
```

验证安装成功：
```bash
ls ~/.claude/agents/ | grep {name}
```

---

### Step 4: 确认并告知用户

安装完成后，向用户报告：

```
✓ Agent 创建完成！

名称: {name}
类别: {category}
文件: plugin/agents/{category}-{name}.md
已安装: ~/.claude/agents/{category}-{name}.md

现在可以在 Claude Code 中通过以下方式使用：
- 在子 Agent 调用中指定：subagent_type: "{name}"
- 在团队编排中直接引用该角色

建议后续步骤:
1. 检查生成的模板，按实际需要调整「核心使命」和「不可违反的规则」
2. 如需注册到 AI Team OS 团队，通过 Leader 执行 team_member_add
3. 将 plugin/agents/{category}-{name}.md 提交到版本控制
```

---

## 注意事项

- 生成的模板包含所有标准 OS 集成规范（task_memo_read/add、汇报格式、安全底线），无需手动添加
- 如果 `~/.claude/agents/` 目录不存在，先创建：`mkdir -p ~/.claude/agents/`
- 同名文件会被覆盖，如需保留旧版本请先备份
- 模板生成后建议阅读并自定义「核心使命」部分，使其更贴合实际角色需求

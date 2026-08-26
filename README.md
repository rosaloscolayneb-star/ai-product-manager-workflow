# AI Product Manager Workflow

面向 Codex 的 AI/Agent 产品经理 Skill：把模糊想法推进为有证据的产品决策、AI/Agent 行为契约、评测计划、PRD、独立评审与研发交付包。

## 一次安装

在已安装 Codex 的新设备上运行：

```bash
python3 "${CODEX_HOME:-$HOME/.codex}/skills/.system/skill-installer/scripts/install-skill-from-github.py" --repo rosaloscolayneb-star/ai-product-manager-workflow --path . --name ai-product-manager-workflow
```

安装完成后，在下一轮 Codex 对话中直接提出 AI/Agent 产品工作，或显式使用：

```text
$ai-product-manager-workflow
```

安装器会把仓库复制到 `${CODEX_HOME:-$HOME/.codex}/skills/ai-product-manager-workflow`。如果同名目录已经存在，安装器会安全退出而不会覆盖。

## 能力范围

- 产品发现与最小验证切口
- 证据台账和产品决策卡
- AI、RAG、Copilot、Agent 必要性判断
- 工具权限、上下文、记忆、失败恢复和人工控制
- 离线/在线评测、成本与延迟阈值合同
- AI/Agent PRD、独立评审和版本绑定交付

## 本地验证

```bash
python3 scripts/validate_delivery.py --help
python3 -m unittest discover -s scripts/tests -p 'test_*.py'
```

当前测试基线：32 个单元测试。

## 兼容性

- Codex Skills 目录结构
- Python 3.10 或更高版本
- 运行 Skill 本身不依赖第三方 Python 包


# Plan-and-Solve 智能体

项目把“规划”和“执行”拆成两个清晰阶段。适合步骤相对稳定的题目，例如旅行方案、数学应用题、流程梳理。

## 运行

复制 `.env.example` 为 `.env` 并填好模型配置，然后执行：

```powershell
pip install -r requirements.txt
python main.py
```

注意：本版本的计划是静态计划。现实任务若在执行中失败，应加入“重新规划”分支；这是下一步可练习的扩展。

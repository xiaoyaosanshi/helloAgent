# Reflection 智能体

这个项目演示“生成 -> 审查 -> 优化”的迭代过程，适合代码、报告等对质量要求较高、能接受更多模型调用的任务。

## 运行

复制 `.env.example` 为 `.env`，填写模型配置后执行：

```powershell
pip install -r requirements.txt
python main.py
```

`max_rounds=2` 是防止成本和耗时持续增加的停止条件。另一个停止条件是结构化审查结果中的 `approved: true`。

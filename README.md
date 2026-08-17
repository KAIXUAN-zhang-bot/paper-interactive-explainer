# paper-interactive-explainer

把**任意领域**的学术论文，变成**单文件、自包含、可交互**的讲解网页。读者边滚动边看，关键概念配「可播放动画」，公式用 KaTeX 渲染，示意数据明确标注诚实边界。

> 一个 AI Agent Skill：输入一篇论文（arXiv 链接 / PDF / 粘贴文本 / 仅元信息），输出一个 `<论文>_standalone.html`，双击即可打开，无构建步骤，可部署到任意静态托管。

## 为什么不一样（核心质量铁律）

动画不能「通用步进」了事。流程强制：**识别领域 → 引入该领域顶级专家角色深读 → 由专家判定「什么可视化最直观」→ 按领域选最合适的可视化工具（D3 / GSAP / Three.js / 手写 SVG）**。换领域动画泛化性差，本质是没让领域专家参与设计。

同时坚持两条红线：

- **证明脊柱不可跳过**：可视化必须覆盖论文的「逻辑脊柱」（核心定理/方法 → 关键证据 → 结论），不能只做「设定 + 结论」外壳。
- **诚实性**：每一处图都标注「论文原始数据 / 论文报告值 / 教学示意重建 / 概念示意」。

## 特性

- **单文件、零依赖交付**：`build_html.py` 把 D3 / GSAP / KaTeX 及其字体全部内联，离线也能完整呈现（避免 CDN 版「一错全挂」事故）。
- **自动渲染测试**：`test_render.py` 用 headless Chromium 真实加载页面，断言「无 JS 错误 / 视图不溢出 / 连线不散落 / 动画末步完成」，未通过不得交付。
- **按领域选工具箱**：AI/ML、材料、医学、物理、定量社科，各有预封装的推荐组合。
- **响应式 + 无障碍**：`viewBox` 自适应、键盘可达、`prefers-reduced-motion` 降级。

## 目录结构

```
paper-interactive-explainer/
├── SKILL.md          # Skill 完整方法论（Agent 读取）
├── build_html.py     # 把 CDN 依赖内联为零依赖单文件
├── test_render.py    # Playwright 渲染测试（交付前质量门禁）
├── libs/             # 本地依赖：d3 / gsap / katex + KaTeX 字体
├── README.md
└── LICENSE
```

## 快速开始

### 1. 生成讲解页（由 Agent 执行 SKILL.md 流程）

Agent 按 `SKILL.md` 的「原子化制作流程」（阶段 0 → 5）产出一篇论文的讲解 HTML（CDN 版）。

### 2. 构建零依赖单文件

```bash
python3 build_html.py <论文>.html
# 产出 <论文>_standalone.html（库与字体已内联）
```

可选参数：`--libs <dir>` 指定依赖目录；`--out <path>` 指定输出路径。

### 3. 渲染测试（质量门禁，未过不交付）

```bash
pip install playwright && playwright install chromium
python3 test_render.py <论文>_standalone.html
# 全部 ✅ 方可交付
```

## 依赖

- **构建**（`build_html.py`）：仅 Python 3 标准库，无需安装第三方包。
- **测试**（`test_render.py`）：需要 `playwright`（含 `chromium`）。
- **运行产物**：`_standalone.html` 零外部网络依赖，双击即用。

## 示例产物（由本 Skill 生成）

- Attention Residuals 交互讲解页（Kimi Team, 2026）
- 高氮双相不锈钢双峰晶粒设计（Zhang et al., Acta Materialia 2022）
- 三维挂谷猜想（Wang & Zahl, 2025, arXiv:2502.17655）
- Kimi K3 技术报告（Kimi Team / Moonshot AI, arXiv:2607.24653, 2026）

## License

MIT — 见 [LICENSE](./LICENSE)。

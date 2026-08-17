---
name: paper-interactive-explainer
description: 将任意领域的学术论文转化为单文件、可交互的网页讲解（含可播放动画、可视化、速览卡片、公式渲染与诚实声明）。当用户想把一篇论文"做成可交互/可视化讲解网页""交互式论文阅读/讲解""论文讲解页/论文可视化"时使用，无论论文属于哪个领域。
---

# 论文可交互讲解网页生成器

把一篇论文（任意领域）变成**单文件、自包含、可交互**的讲解网页：读者边滚边看，关键概念配「可播放动画」，公式用 KaTeX 渲染，示意数据明确标注诚实边界。

**核心质量铁律**：动画不能"通用步进"了事。必须先识别领域 → 引入该领域顶级专家角色深读 → 由专家判定「什么可视化最直观」→ 按领域选最合适的可视化工具。换领域动画泛化性差，本质是**没让领域专家参与设计**。

## 适用场景
- 输入：arXiv 链接 / PDF / 用户粘贴的论文文本 / 仅元信息
- 输出：一个 `.html` 文件，双击即可打开，无构建步骤，可部署

## 原子化制作流程

### 阶段 0 · 论文解析（输入层，泛化关键）
- 0.1 获取论文内容（arXiv 链接抓取 / PDF 解析 / 用户粘贴）
- 0.2 抽取元数据：标题、作者、年份、领域、arXiv/GitHub/DOI 链接
- 0.3 抽取叙事骨架：归一化为「问题 → 方法 → 实验 → 结论」
- 0.4 抽取可视化候选：关键公式、架构图、对比数据、一句话洞见
- 0.5 识别「一句话洞见」（用于速览卡片的核心洞察）

### 阶段 0.5 · 领域识别与专家引入（核心新增：决定动画上限）
**这一步是动画是否"生动且可解释"的分水岭。绝对不能跳过。**

- 0.5.1 **识别论文领域**：AI/ML、材料科学、医学/生命科学、物理、定量社科/经济、CS 系统等。模糊时按「研究方法/数据形态」判断（实验测量型？模拟计算型？理论推导型？）。
- 0.5.2 **按领域映射顶级专家角色**（见下方「顶级专家角色库」）。以该专家身份**深读**论文，不是以通用科普作者身份。
- 0.5.3 **专家 deep-read 协议**（在内部按此模板产出，再据其输出做可视化）：
  1. 用一句话讲清「这篇论文**真正**的精髓 / 核心机理」——不是摘要复述，是专家视角的洞见
  2. 列出 **must-visualize 清单**：哪些数据 / 机制最能打动外行（3–5 项）
  3. 对每项给出 **专家推荐的最佳可视化隐喻 + 为什么这样最直观**（例如材料专家会说"晶粒组织演化用 Voronoi 微graph 动画，因为这是金相学家的真实视角"）
  4. 标注 **外行易错 / 需纠正的误区**（避免读者误解）
  5. 给出该领域**权威数据量级 / 典型数量级**，用于校验动画是否离谱
  6. **【关键·证明脊柱不可跳过】must-visualize 清单必须覆盖「论文证明的逻辑脊柱」，不能只覆盖「问题设定 + 结论陈述 + 历史背景」。** 具体：
     - 先抽出论文的**逻辑脊柱**：核心定理/命题 → 关键引理/新工具 → 推证链路（例如数学论文：主定理引擎 + 自举/归纳结构 + 新引理 + 迭代步骤；实验论文：假设 → 方法 → 关键证据 → 反直觉结论；AI 论文：动机 → 架构 → 训练 → 消融）。
     - 对脊柱上的每个环节，专家必须给出**可视化隐喻**（哪怕只能做"概念示意"）。
     - 若某环节因技术深度只能概念化，**显式标注「概念示意」**而非整段跳过——跳过的直接后果就是"可视化漂亮但没触及论文"，正是泛化性翻车的根因。
  7. **【强制·可视化规格清单 Visualization Spec Sheet】专家必须为每个 must-visualize 项输出一份「可直接照做的规格」，而不能只给一句隐喻偏好。** 这是本次 Kimi K3 被批「步骤生硬、没表达出效果」的根因——之前只要求专家给隐喻，没要求给出具体图表规格，导致实现者自由发挥、既生硬又缺关键图。规格模板（每项必填）：
     - **图表类型 / 隐喻**（具体到图种，例：`下三角因果注意力热力图`、`幅度与梯度对比曲线（双 subplot）`、`N 项基准结果表`、`KaTeX 公式块`、`O(1) 状态 vs O(n²) 矩阵对比动画`）
     - **动画 or 静态**（按 0.6.4 决策表判定；并说明"这个动画到底要表达什么动态过程"——若说不清，则静态）
     - **布局与尺寸**：元素怎么摆、留多少标注空间（防遮挡）
     - **关键标注 / 箭头 / 图例**：必须有哪些文字标签、箭头、颜色含义
     - **数据来源标注**：该项数据是「论文原始数据」还是「教学示意/重建」，必须在图上/图标题明确区分（见 0.6.7）
     - **响应式与无障碍要求**（见 0.6.6）：SVG `role="img"`+`<title>/<desc>`、容器 `aria-label`、键盘可达、对比度、`<prefers-reduced-motion>` 下不自动播放
     - 例（AI 大模型论文专家规格）：`② 序列维 → 下三角注意力热力图（静态骨架 + 衰减色阶动画）：N×N 网格，上三角因果掩码置灰，当前 query 行高亮，下三角按"距离指数衰减"着色；明确标注"教学示意权重，非论文逐元素数值"；旁边配 O(1) 状态 Sₜ 小卡。` / `④b 激活函数 → 幅度与梯度对比曲线（双 subplot，静态）：上=激活幅度 |f|，下=梯度幅度 |f'|，SwiGLU 红色虚线无界发散 vs SiTU-GLU 青色实线被 100 截断；图例置于空白区不压数据。` / `⑦ 评测 → 15 项基准结果表（静态 HTML 表）：每行=一个基准，列=[基准,领域,K3,最佳模型,最佳分,K3 排名]，K3 行高亮，表头标注"分数=论文 Figure 1 报告值"。`
- 0.5.4 把专家 voice 固化为页面中的「专家点评」callout（增强可信度与领域感）；**专家点评须点出"这篇真正难在哪、新料是什么"，而非只复述结论**

### 阶段 0.6 · 可视化工具选型（核心新增：按领域选最合适的工具）
- 0.6.1 **按领域选工具箱**（见下方「领域可视化工具箱」，已预封装热门领域）
  - 原则：单文件、可自包含；优先 CDN 引入，CDN 失败要有降级
  - 不要对所有领域套同一套 SVG 步进——那正是"泛化性差、显得 low"的根源
- 0.6.2 **单文件约束下的 CDN 引入策略**：D3(v7) / GSAP(v3) / Three.js(r0.16x) 均可用 jsDelivr CDN；加 `typeof X === 'undefined'` 守卫，缺失时降级为静态说明图
- 0.6.3 **工具 → 可视化类型映射**：
  - 机制 / 流程 / 架构（分步揭示）→ **GSAP 时序动画**驱动 SVG/Canvas（keyframe 分步、morph、stagger），比手写 stepwise 高级
  - 组织演化 / 网络 / 场（连续空间变化）→ **D3**（Voronoi 晶粒、力导布局、场线）
  - 3D 结构（晶体 / 蛋白 / 器官）→ **Three.js**（WebGL，轨道控制、旋转缩放）
  - 曲线 / 趋势 / 对比 → **D3 line/area**（stroke-dashoffset 绘制动画）+ GSAP 控制进度
  - 临床 / 统计分布 → **D3（KM 阶梯绘制 + 其余分布类静态全显示）**；**弃用 Plotly**（体量大、内联进 standalone 成本高，临床专属图 D3 更可控更轻）；定量社科趋势/分布仍可用 ECharts
  - 关键数字 → 数据卡片 + **GSAP 数字 count-up**
- 0.6.4 **「不该动画就别动画」原则（质量红线，本次 KEYNOTE-A18 三轮迭代沉淀）**：动画必须为"理解论文"加分，而非制造困扰。经 KEYNOTE-A18 三轮反馈（医学动画差劲 → 研究设计章节差劲 → 分布/统计类章节也差劲）沉淀的**完整判定标准**：
  - **判定标准**：若某章节的"动画"本质是"把静态内容淡入/依次显示"，它**没有动画附加值**——删掉播放器，做成静态图或文字。只保留"动态过程本身承载信息"的真动画（机制时序、曲线绘制生长、分子/细胞运动、3D 旋转、数字 count-up 等）。
  - **核心认知（用户最终确认）**：静态作图同样能表达清楚，甚至更清楚——"看全比逐帧更重要"的内容（结构、分布、对比、层级）一律静态；只有"过程本身承载信息"的内容才值得做动画。

  **动画 vs 静态 判定决策表（通用，KEYNOTE-A18 实测结论，已全部通过渲染测试）**

  | 内容类型 | 动画？ | 推荐做法 | 反例（踩坑） |
  |----------|--------|----------|--------------|
  | 机制/时序过程（信号传导、检查点结合、相互作用分步） | ✅ 真动画 | 手绘 SVG / Three.js + GSAP 分步时序 | — |
  | 曲线生长（KM 曲线绘制、应力-应变描边） | ✅ 真动画 | D3 `stroke-dashoffset` 绘制 + 逐步揭示置信带/删失/HR | 连续指数线（不像 KM） |
  | 3D 结构空间（肿瘤微环境、分子对接、晶体） | ✅ 真动画 | Three.js 旋转/缩放（WebGL 缺失加兜底文字） | — |
  | 关键数字对比（百分比、HR 量级） | ✅ 真动画 | GSAP 数字 count-up（数据卡片） | — |
  | 结构/流程（CONSORT 流向、架构、随机化、组织框图） | ❌ 静态 | 静态 SVG 信息图（配色分组 + 设计要点 chips） | 节点逐个淡入（把结构藏起来） |
  | 时程/计划（治疗方案时间表、随访计划） | ❌ 静态 | 按比例 Gantt / 时间轴 | 文本框点击才出现 |
  | 分布/降序图（ORR 瀑布图、DoR 游泳图） | ❌ 静态 | 一次性全显示（降序 + 阈值线 + 着色） | 柱/行逐个淡入 |
  | 对比条形（安全性 AE%、亚组森林图） | ❌ 静态 | 一次性全显示（便于直接对比） | 行列逐个淡入 + 宽度增长 |
  | 统计层级（hierarchical testing 的 α 流动） | ❌ 静态 | 静态节点 + 箭头 + 编号 ①②③ 体现顺序 | 节点逐个淡入（与 CONSORT 同类） |

  > 经验：结构/流程/分布/对比/层级这类"看全比逐帧更重要"的内容，静态信息图优于点击揭示。瀑布/游泳/森林/条形/层级虽在医学专属范式里列出，但**默认做静态全显示，不要套播放器**；只有 KM 曲线生长与机制分步值得动画。

- 0.6.5 **可视化工艺红线（结构清晰 > 特效堆叠，本次 Kimi K3 被用户批评"零星符号线段、毫无意义"后沉淀）**：即使按 0.6.4 选对了"该动画"，**图示本身做得烂照样被骂**。拆解用户认可的参考页（kimi.page 的 Attention-Residuals 讲解）后，其质量是靠以下工艺，而非堆库：
  - **手写 SVG 优先于 D3 全自动布局**：参考页不用 D3/GSAP/Three.js，而是用极简 `S(tag,attrs,parent)` / `txt(parent,x,y,str,attrs)` helpers **手写每个元素的坐标**——这样才能精确控制布局、避免 D3 默认布局把元素挤成一坨灰块（如 896 个 11×6px 小方块 = 无意义色块）。需要坐标轴时才用 `d3.scale*`（轴仍用 `d3.select(group).append('g').call(d3.axis*)`）。
  - **静态骨架常显 + 动画叠加含义（最重要的一条）**：参考页每个图**静态结构从一开始就完整可见**（所有节点/框/链都在），动画只是"在其上揭示逻辑/移动高亮"。**绝不要「先隐藏、再零散淡入」**——那正是"零星符号线段"的来源：用户看到的不是完整图，而是一堆临时冒出来的碎片。正确做法：base 元素 `opacity:1` 常显；step 只切换"高亮/弧线/移动体"等**增量含义**。
  - **干净箭头 + 标注 + 图例（红线：箭头必须绑定路径终点，禁止散落）**：跨元素的关系一律用**单条 `<path>` + `marker-end`** 表达（参考页 kimi.page 的 `arrQS/arrKV/rail` 全是独立 path + 末端箭头），箭头**绑定在路径终点、随线头（draw-on）一起移动**，绝不会脱节。
    - **【本次 Kimi K3「散落箭头」根因】**：旧版用独立的 `<line>` + `marker-end` 画 4 段灰色短连线，且下方专家网格与这些连线**毫无几何绑定**，于是用户看到的是「一堆临时冒出来的碎片箭头 + 一个不相关的方块阵列」= 零散无意义。修复：把所有连线改成**从 hub 到被选中专家格的单条 `<path>` 扇出线**（端点坐标取自专家格 `getAttribute('x/y')`），形成「从一处发散到目标」的连贯扇面，而非散落线段。
    - **硬性禁令**：禁止用「独立的 `<line>` + marker」制造与目标元素脱节的漂浮箭头；禁止画「不与任何数据元素接触的装饰性连线」。每条连线端点必须精确接触其目标元素的边界。
    - 每个维度/状态用文字标注；配色全局统一（如 `COL={k3,vio,blue,amber,green,gray}`）。
  - **每图只讲一个概念**：不要在一个 860×420 画布里塞"三个互不相连的维度浮块"。一个图示 = 一个清晰隐喻（如"token 自上而下穿过三层"的旅程、或"权重随距离衰减的柱状"）。参考页 §2 一张热力图、§3 一张块流水线、§5 两张曲线，各讲一件事。
  - **动画必须"连续补间"，禁止离散跳变**：参考页用 `async/await` + `requestAnimationFrame` 双缓冲 + CSS `transition` 做顺序剧本；在咱们的工具链里，等价做法是**为每个 section 建一个 GSAP timeline**，step 切换时用 `gsap.to(tl, {progress: target, duration: 0.6, overwrite:true})` 平滑过渡，而不是 `goTo(step)` 里直接把所有属性 set 到终态。离散跳变会让用户感觉"错行/卡顿/碎片"；连续补间才能出现参考页那种丝滑的"揭示感"。
  - **只过渡可插值属性**：参考页明确只动 `opacity / transform(translate) / stroke-dashoffset`。不要直接动画 SVG 的 `x/y/cx/cy` 等几何布局属性（虽然 GSAP 能补，但和参考页的"布局不动"哲学冲突，且容易在响应式/缩放时错行）。位移用 `transform: translate(xpx,ypx)`；路径生长用 `stroke-dashoffset`；出现/高亮用 `opacity`。
  - **有意义的"旅程/运动"**：若做流程类，让一个高亮主体（如金色 token）真正沿路径移动（GSAP `attr:{cx,cy}` 或 `transform: translate`），而非让一堆盒子各自闪现。
  - **严格布局在 viewBox 内（本次 Kimi K3 "展示不全"根因）**：所有静态元素、坐标轴标签、图例、标题、右侧/下方附注卡片，必须一次性算好坐标并确保完全落在 SVG `viewBox` 内部。**不要用 d3.axis 默认行为**——它会将刻度标签放在负坐标（如 x=-10），导致标签在 viewBox 边缘外、视觉上"展示不全/没对齐"。应手动绘制坐标轴，刻度标签放在 viewBox margin 内的正坐标处。交付前用 Playwright 跑 getBBox 溢出检测，要求每个 stage 的 overflow 元素数为 0。
  - **多曲线对比注意数量级差异**：若两条曲线峰值差一个数量级以上（如 SiTU 梯度峰值 ≈22，SwiGLU 梯度峰值 ≈1.2），同一线性坐标轴会导致小值曲线被压平。此时应对各曲线分别归一化到峰值（y 轴标"相对幅度 / 归一化"），或拆分子图/用双 y 轴，并在 caption 诚实说明。硬塞同坐标轴会造成"展示不全/信息丢失"。
  - **【新增·静态图防遮挡红线（本次 Kimi K3 评测图严重重叠后沉淀）】**：静态图的"可读性"比炫技重要，出图前自检：
    - **条形/分组图必须按内容动态分配行高**：每行高度 ≥ 该行内元素总高（含标签），`rowH = max(默认, 元素数×(条高+间距)+标签)`；绝不允许"固定 34px 行高却塞 6 根 16px 横条"导致行间重叠。**一次性算好总高 `H = ΣrowH + 边距`，再画**。
    - **图例 / 标注绝不压在图形或数据上**：图例放 plot 之外空白区（右上内角或图外），或用 HTML 图例（`<div class="legend">`）脱离 SVG；坐标轴刻度标签与数据留 ≥6px 间距。
    - **文字标签不被裁切**：SVG `viewBox` 留出上下左右 margin（坐标轴标题、单位、最值标签都要进框）；长标签用 `text-anchor` 配合边距，必要时换行或缩小字号。
    - 多系列对比优先用**分组/并排**而非**堆叠覆盖**；确需叠放时保证半透明 + 描边区分，且 Z 序明确。

- **0.6.5.1 动画制作原子流程（足够细、可复检；原则=结果必须严谨且正确）**
  参考 kimi.page 的引擎（`sdk-seed.js`：静态骨架常显 + `async/await` 顺序剧本 + `requestAnimationFrame` + CSS `transition`，**只过渡 `opacity/transform/stroke-dashoffset` 三类可插值属性**，几何一次性算好绝不重排）。把"做动画"拆成下面可逐步验证的工序，每一步都有明确的「准入/自检」：

  **Phase A · 设计（Spec）**
  1. 用 0.6.4 决策表确认该章节是否「真动画」；写清「这个动画要表达什么动态过程」——说不清就改静态图。
  2. 列出「教学示意 vs 论文原始」标注（0.6.7），连同专家的可视化规格清单一并锁定。

  **Phase B · 几何布局（Layout-first，一次性算好，绝不靠动画重排）**
  3. **先画静态骨架**：所有元素（节点/框/链/坐标轴/图例/标题）的最终坐标在代码里一次性写定；动画只"揭示/移动/高亮"，绝不创建或位移几何。
  4. **连线即单 path + 末端箭头**：每条关系线 = 一条 `<path>` + `marker-end`（箭头绑终点）。多条线各自成 path，方向一致。**禁止**独立 `<line>`+marker。
  5. **连线正确性（几何绑定）**：连线的端点坐标必须**取自目标元素**（如 `x = 目标.getAttribute('x')+w/2`），保证端点精确落在目标边界内（容差 ≤2px）。这是杜绝「散落箭头」的硬门槛。
  6. **几何预检（viewBox 溢出）**：布局时给 SVG 留 margin（坐标轴标题/单位/最值标签都要进框）；交付前用 Playwright `getBBox` 断言每个 `.stage` 内所有元素都落在 `viewBox` 内（容差 ±2），`overflow=0`。

  **Phase C · 动画（只动可插值属性）**
  7. **只允许**过渡 `opacity / transform(translate) / stroke-dashoffset`（参考页硬约束）。位移用 `transform`；路径"生长"用 `stroke-dasharray=len; stroke-dashoffset: len→0` 的 draw-on（箭头随线头移动，绝不分离）；出现/高亮用 `opacity`；状态切换用 `fill` 也可（不触发 layout）。
  8. **流动主体骑在路径上**：若做流程/路由，让一个高亮主体（金色 token）用 `getPointAtLength(p*len)` 沿路径移动，而非让一堆盒子各自闪现。
  9. **连续补间，禁止离散跳变**：每个 section 一个 GSAP timeline，`render(step)` 用 `gsap.to(tl,{progress:target,duration:.6,overwrite:true})` 平滑跳转。
  10. **末步必须到 timeline 末尾**：`addLabel('sN')` 要放在该步**全部** tween 之后（即 timeline 末端），否则 `goTo(N)` 只跳到 label 时间点、其后的揭示永不显示（本次 Kimi K3 图1 宽度维泳道实测：s3 内容全被跳过）。健壮做法见 阶段 5 的 `seekStep`：最后一步直接 `progress:1`。

  **Phase D · 验证（Rigor Gate，未过不交付）**
  11. 跑 `test_render.py <standalone>`：① 0 真实 JS 错误；② 每个 `.stage` `getBBox` 溢出=0；③ **连线正确性断言**：扇出/连线 path 端点都落在目标元素内、数量符合规格（如 16 条）；④ 强制末步后 `stroke-dashoffset≈0`（draw-on 完成）。任一项 FAIL 禁止交付。
  12. 人工目检：箭头不再散落、流向连贯、无遮挡/错行/展示不全。

- 0.6.6 **响应式与无障碍硬要求（本次 Kimi K3 用户明确要求，强制执行）**：
  - **响应式**：所有 SVG 用 `viewBox` + `width:100%`（不要用固定 px 宽），容器 `max-width` 受父级约束；表格类用 `overflow-x:auto` 包裹防溢出；`nav` 用 `flex-wrap` 折叠；移动端断点 `@media (max-width:640px)` 收紧 padding/字号。
  - **无障碍**：
    - 每个可视化舞台 `.stage` 加 `role="img"` 与 `aria-label`（用一句话描述该图在表达什么）；SVG 内加 `<title>`+`<desc>`（屏幕阅读器可读）。
    - **键盘可达**：播放/单步/重置按钮本就是 `<button>`（天然可达）；保留 Space/→/R 全局快捷键，并加 `:focus-visible` 描边。
    - **对比度**：文字与背景对比度 ≥ 4.5:1；示意色块配文字说明，不靠颜色单独传达信息。
    - **`prefers-reduced-motion`**：媒体查询下**禁用滚动自动播放**与大幅位移动画，仅保留静态骨架（避免前庭敏感用户不适）；自动播放逻辑里检测 `window.matchMedia('(prefers-reduced-motion: reduce)')`。

- 0.6.7 **数据来源标注硬要求（教学示意 vs 论文原始，本次 Kimi K3 用户明确要求）**：
  - 页面上**每一处可视化都必须明确标注其数据性质**：`论文原始数据 / 论文报告值 / 教学示意重建 / 概念示意`。
  - 标注位置：图标题或图下方 caption 用统一徽章，例如 `<span class="tag">教学示意</span>` / `<span class="tag">论文 Figure 1 报告值</span>`；示意性权重/曲线在图内用小字注明"非逐元素数值"。
  - 付费墙/未公开原始数据者，必须交叉核对并标注"示意重建、非逐患者/逐元素原始数据"，不得伪装成论文原图。

### 阶段 1 · 叙事脚本（人话层，由专家 deep-read 输出驱动）
- 1.1 写「一分钟速览」三栏卡片（问题 / 方案 / 落地），核心洞察用专家一句话
- 1.2 每章节写讲解要点（去术语、对外行），关键处插入「专家点评」
- 1.3 依专家 must-visualize 清单，为每个关键概念设计**动画脚本**（分几步、每步揭示什么、用什么工具/隐喻）
- 1.4 标注诚实边界：哪些是论文实测、哪些是教学示意

### 阶段 2 · 视觉与组件选型（落地 0.6 的结论）
- 2.1 布局：单页长滚动 + 固定顶部导航 + 阅读进度条
- 2.2 组件：KaTeX（公式 CDN+降级）、依领域选 D3/GSAP/Three.js、卡片（数据）
- 2.3 风格：学术科技风（浅底卡片 + 强调色 + 等宽公式块）；动画 stage 用深色背景突出

### 阶段 3 · 实现（分层原子函数）
- 3.1 骨架 HTML（章节容器 + 导航 + 进度条）
- 3.2 样式 CSS（卡片 / 公式块 / 响应式 / 暗色 stage）
- 3.3 KaTeX 集成（`renderMathInElement`，delimiters `$..$` 与 `$$..$$`，`throwOnError:false`）
- 3.4 通用播放器 `Player` 类（play/step/reset + 键盘；scroll-spy 决定当前章节）；内部每个 section 维护一个 GSAP timeline，`render(step)` 通过 `gsap.to(tl, {progress: ..., duration: 0.6, overwrite:true})` 平滑跳转到对应 label。
- 3.5 各章节可视化：先一次性创建所有 SVG 元素并布局在 viewBox 内，再为 step 编排 timeline；位移用 `transform`、路径生长用 `stroke-dashoffset`、出现/高亮用 `opacity`；不要用 d3.axis 默认负坐标刻度。
- 3.6 诚实声明区块（示意 vs 实测）

### 阶段 4 · 手测清单
- 4.1 本地打开验证（播放 / 单步 / 重置 / 键盘 / 滚动定位）
- 4.2 检查公式降级、CDN 缺失降级、移动端响应式

### 阶段 5 · 零依赖构建 + 自动化测试保障（强制，未通过不得交付）

> **真实教训（本次踩坑）**：首版用 `<script src="https://cdn.jsdelivr.net/...">` 引用 D3/GSAP。在「无法访问外网的预览环境」里，库加载失败 → 第一个 IIFE 抛 `ReferenceError: d3 is not defined` → 由于所有动画代码写在**同一个 `<script>` 块**内，一处报错使**全部动画"一错全挂"** → 用户看到"所有动画都没有展示出来、点击播放全是空的"。这是最致命的交付事故，必须用下面两步彻底消除。

- **5.1 零依赖构建（必须）**：生成页面后，运行
  `python3 build_html.py <论文>.html [<输出>_standalone.html]`
  它会把 D3/GSAP/Three.js/KaTeX 的 CDN 引用**内联**进 HTML，并把 KaTeX 字体（仅 woff2）base64 内联进 CSS，产出 `<论文>_standalone.html`（零外部网络依赖）。**交付给用户的必须是这个 `_standalone.html`**，不是 CDN 版。
  - `build_html.py` 与 `test_render.py` 位于 Skill 目录；`libs/` 需提前放好 `d3.min.js / gsap.min.js / three.min.js / katex.min.js / auto-render.min.js / katex.min.css`（用 `curl` 从 jsDelivr 下载对应版本即可）。脚本按 CDN URL 关键字（katex / auto-render / d3 / gsap）匹配并内联，无需 `--libs` 参数。
- **5.2 自动化渲染测试（必须，未过不交付）**：运行
  `python3 test_render.py <论文>_standalone.html`
  用 headless Chromium **真实加载并交互**页面，断言（与 0.6.5.1 Phase D 对应）：
  1. **无 JS 运行时错误**：`pageerror` 必须为 0（过滤字体/资源类噪声，只算真正的 JS 运行时错误）；
  2. **视图溢出=0**：每个 `.stage` 内所有 SVG 元素 `getBBox` 落在 `viewBox` 内（容差 ±2），`overflow` 元素数为 0（杜绝错行/展示不全）；
  3. **连线正确性（严谨性硬门槛）**：扇出/路由类 path 的端点必须精确落在目标元素边界内（容差 ≤2px）且数量符合规格（如 16 条全 hit）；该断言直接验证「箭头不再散落」；
  4. **draw-on 末步完成**：强制步进到末步后，连线路径 `stroke-dashoffset≈0`（描绘完成）；
  5. **纯文字章节（无播放器）自动跳过**，不计失败。
  - 测试报告显示 `❌ 存在失败项` 或 `JS 错误>0` → **禁止交付**，回到实现修复后重测，直到 `✅ 全部通过`。
- **5.3 代码加固（生成页面时强制遵守，防"一错全挂"与静默空白）**：
  - **拆分/隔离**：各动画 IIFE 各自 `try{ … }catch(e){ console.error('动画XX出错', e); }`，单个动画异常不得中断同块内其他动画；
  - **库缺失守卫**：所有外部库引入后加 `if(typeof d3==='undefined'){ 在页面顶部插入醒目红色警告条："可视化库未加载（可能网络受限），请使用离线版 *_standalone.html" }`，宁可明确提示，也不要静默空白；
  - **致命 bug 警示（本次实测两类）**：
    - `gsap.to(obj,{ onUpdate(){ d3.select(this)... } })` 中 `this` 是补间 target（普通对象），**绝不可用 `this` 当 DOM**。要操作 DOM 必须在闭包外先 `const el=this;` 捕获 DOM 引用，否则每帧抛 `this.setAttribute is not a function`；
    - D3 计算连线/坐标时须用 **step 层级字段**（如 `step.y`），勿误用 `boxes[0].y`（`box` 上无该字段 → `undefined+22=NaN` → `<line y1="NaN">` 控制台报错、连线不显示）。
    - **主脚本执行时机（Kimi K3 实测，致命）**：若 d3/gsap 用 `<script defer src>` 引入，body 末尾的普通 `<script>` 会在 defer 库加载**之前**执行 → `typeof d3==='undefined'` 守卫误判 return、整块动画不渲染（测试报 svg=0 节点但库已加载）。**正解：把主脚本整体包进 `window.addEventListener('DOMContentLoaded',function(){ … })`**（defer 库此刻已就绪）；或改用 `window.onload`。另：`selection.nodes().filter(function(){return this.textContent…})` 中数组 `.filter` 的 `this` 是 `undefined`，须改用箭头函数 `el=>el.textContent…`，否则 `Cannot read properties of undefined (reading 'indexOf')`。
    - **原生 DOM 的 `.append()` 返回 undefined（Kimi K3 实测，致命 console error）**：若用 `S(tag,attrs,parent)`（`document.createElementNS`）创建的是**原生 DOM 元素**，再对其调用 `g.append('g').attr(...).call(d3.axis...)` 会报错——原生 `Element.append()` 返回 `undefined`，随后 `.attr` 抛 `Cannot read properties of undefined (reading 'attr')`。**凡要用 d3 的 `.append().call(axis)` 画坐标轴，必须把 group 包成 d3 选择集**：`const g=d3.select(S('g',{transform:…},svg));`。`S()` 只用于"往已确定的父节点挂子节点"，不要用它创建的裸元素去链式调用 d3。
    - **build 内联必须容忍 `defer`/任意属性（Kimi K3 复测）**：`build_html.py` 早期的精确字符串替换 `<script src="…"></script>` 匹配不到带 `defer` 的标签 → 库没内联 → 离线 `d3=False`。已改为用整标签正则 `<script\b[^>]*\ssrc="([^"]+)"[^>]*>\s*</script>` 捕获并整体替换（保留内联、丢弃 defer 等属性）。若改了 HTML 的脚本引入方式，务必重建后用 `test_render.py` 确认 `库加载: d3=True gsap=True`。
    - **零依赖必须含字体（Kimi K3 复测）**：KaTeX CSS 的 `@font-face` 指向 CDN 字体，离线环境浏览器拉不到 → 报 `ERR_CONNECTION_CLOSED` 控制台错误（虽非 JS 错误，但会触发测试"资源加载失败"）。`build_html.py` 现已把 KaTeX 字体（仅 woff2）下载并 base64 内联进 CSS，产出文件彻底零外网依赖；测试也同步过滤掉 `Failed to load resource / ERR_CONNECTION` 类噪声，只把**真正的 JS 运行时错误**算失败。
    - **GSAP timeline 末步必须到 progress=1（Kimi K3 复测，隐蔽致命）**：若 `addLabel('sN')` 写在该步 tween **之前**（即 label 落在 timeline 中途），`goTo(N)` 只把进度跳到 label 时间点，其后的揭示（如扇出线 draw-on、共享专家点亮）**永不显示**——图1 宽度维泳道曾因此整段内容被跳过，用户只会看到"静态骨架 + 散落的未连接箭头"。**正解**：① 把 `addLabel('sN')` 放在该步全部 tween 之后（timeline 末端）；或 ② 用统一 `seekStep(tl,step,total)`：最后一步直接 `gsap.to(tl,{progress:1,...})`，其余步骤按 `Object.values(tl.labels)` 升序跳转。测试 5.2 第 4 项（强制末步后 dashoffset≈0）正是为此兜底。
- **5.4 交付前最终确认**：`_standalone.html` 经 `test_render.py` 全绿 + 阶段 4 手测通过，再交付。

## 顶级专家角色库（按领域映射，用于 0.5.2）

> 每个角色给出：人设、关注的核心机理维度、must-visualize 偏好、常见误区。生成时**以该角色身份思考**，而非通用科普口吻。

| 领域 | 专家角色 | 核心关注维度 | must-visualize 偏好 | 常见误区 |
|------|----------|--------------|---------------------|----------|
| AI/ML | 资深 ML 研究员 | 信息流 / 梯度 / 注意力 / 损失曲面 | **必须输出"可视化规格清单"（见 0.5.3.7）**：下三角因果注意力热力图、残差/信息流动画、**幅度与梯度对比曲线（双 subplot）**、训练/扩展效率曲线、架构分层点亮、**N 项基准结果表**、KaTeX 公式块；并明确每条是「论文原始/报告值」还是「教学示意」 | "注意力=理解"误解；忽略数据规模与 baseline；把"2.8T 参数=每次算 2.8T" |
| 材料科学 | 材料科学教授（显微/力学） | 组织演化 / 位错 / 相变 / 强化机理 | Voronoi 晶粒微graph 演化、应力-应变曲线、位错密度对比、相图、3D 晶体 | 把"粗细混合"当核心（实为形变储能不均→异常长大）；混淆强度/硬度 |
| 医学/生命科学 | 临床肿瘤学 + 基础医学 + 临床试验方法学 | 解剖/机制 / 信号通路 / 生存获益 / 统计层级 | **机制插画优先**（手绘SVG：检查点/通路/细胞交互，这是医学页的灵魂）；3D 肿瘤微环境(Three.js)；阶梯 KM（删失+置信带+在组表）；森林图；ORR 瀑布图；DoR 游泳图；CONSORT 流向 | 把相关当因果；忽略样本量与统计显著性；用"通用方框图"代替真正的生物学机制可视化 |
| 物理 | 理论/实验物理学家 | 场 / 能级 / 相变 / 轨迹 | 场线(D3)、能级跃迁、相图、粒子轨迹、相空间 | 混淆模型与实在；忽略量纲 |
| 定量社科/经济 | 计量经济学家 | 因果识别 / 趋势 / 分布 | 趋势/分布(D3)、地理、因果 DAG、面板 | 混淆相关与因果；忽略内生性 |
| 通用基线 | 科学传播者 | 逻辑链 / 证据 | 结构图 / 曲线 / 机制分步（D3+GSAP） | 过度简化丢失机理 |

## 领域可视化工具箱（已预封装，用于 0.6.1）

| 领域 | 推荐组合（CDN 自包含） | 最适合的可视化 |
|------|------------------------|----------------|
| AI/ML | D3 + GSAP + Canvas | 注意力热力图、信息流/残差流、网络图、损失曲线 |
| 材料科学 | **D3(Voronoi 晶粒/相图/应力应变) + GSAP(机制时序) + 可选 Three.js(3D 晶体)** | 晶粒组织演化(Voronoi 异常长大)、应力-应变曲线(绘制动画)、位错密度/强化机制动画、相图 |
| 医学/生命科学 | **① 手绘 SVG 医学插画（BioRender 风格，矢量路径画解剖/机制）** + **② Three.js（3D 解剖 / 肿瘤微环境 / 分子对接）** + **③ D3（阶梯 KM + 删失 + 置信带 + 在组表 / 森林图 / 瀑布图 / 游泳图 / CONSORT-Sankey）** + **④ GSAP（机制时序 / 数字 count-up）** + ⑤ KaTeX（少量） | 免疫检查点机制分步、3D 肿瘤微环境、Kaplan–Meier、森林图、ORR 瀑布图、DoR 游泳图、患者流向 |
| 物理 | D3(场/相空间/能级) + Three.js(3D 场) + GSAP | 场线、相图、能级跃迁、粒子轨迹 |
| 定量社科/经济 | D3(时序/分布/因果) + ECharts | 趋势、分布、地理、因果 DAG |
| 通用基线 | D3 + GSAP | 结构图 / 曲线 / 机制分步 |

### 医学领域专属可视化范式（0.6.1 必读，避免"通用方框图"翻车）

医学页最致命的错误是**用通用方框/箭头图代替真正的生物学机制**。医学读者要的是"看见身体里发生了什么"。按优先级：

1. **机制插画（灵魂，必做）**：凡涉及药物机理（如免疫检查点、信号通路、细胞交互），用**手绘 SVG 矢量路径**画出解剖/细胞场景，再用 GSAP 做分步揭示动画。范式：
   - 免疫检查点：T 细胞（PD-1 受体）↔ 肿瘤细胞（PD-L1）结合 → T 细胞耗竭；帕博利珠单抗阻断 PD-1 → T 细胞恢复杀伤。分步：① 两者结合 ② 抑制信号 ③ 药物占位 ④ T 细胞活化杀瘤。
   - 可用 Three.js 把上述场景做成 3D（T 细胞、肿瘤球、受体对接），旋转/缩放增强"身临其境"。
2. **Kaplan–Meier 生存曲线（D3，**值得做动画**）**：阶梯函数 `step-after`（不是连续指数线！）；加**删失标记（+）**、**95% 置信带**（半透明阴影）、底部**在组人数表（risk table）**。用 `stroke-dashoffset` 绘制 + 逐步揭示置信带/删失/HR 是合适动画。无原始逐月数据时用模型重建必须明确标注"示意重建"，但形状须是阶梯 + 删失点，而非光滑指数衰减。
3. **森林图（D3，**静态全显示**）**：纵轴亚组、横轴 HR（对数刻度、中线=1）、方块=点估计、横线=95%CI。跨 1 的亚组标红。**一次性画出全部亚组便于直接对比，不要逐行淡入。**
4. **瀑布图 Waterfall（D3，肿瘤 ORR 专属，**静态全显示**）**：每根柱=1 名患者"靶病灶较基线最佳缩小百分比"，按大小降序排列；用 RECIST 阈值线（−30% PR、+20% PD）与 −100%；柱按确认最佳缓解（CR/PR/SD/PD）着色。**仅当论文给出逐患者数据时用真实值；否则用报告的整体 ORR 做"示意分布"并明确标注。一次性全显示，不要逐柱淡入。**
5. **游泳图 Swimmer（D3，DoR 专属，**静态全显示**）**：每根横条=1 名患者治疗时长，标记首次缓解/最佳缓解时点，箭头=数据截止仍在治。与 DoR 的 KM 配套。**同样：无逐患者数据则示意；一次性全显示，不要逐行淡入。**
6. **CONSORT 患者流向（D3，**静态信息图**）**：用 D3 画入组→随机→两组→分析→完成，真实计数；一眼看全整体因果结构 + 底部"设计要点 chips"（随机双盲/安慰剂对照/1:1/分层/中心数）。**不要逐节点淡入。** 可用 Sankey 表达更细的脱落。

> 弃用 Plotly 作医学默认：它体量大、内联进 standalone 成本高，且临床专属图（阶梯 KM / 瀑布 / 游泳）D3 更可控更轻。仅当用户要声明式 hover 统计看板时才考虑。

**工具 CDN（单文件用）**
- D3 v7: `https://cdn.jsdelivr.net/npm/d3@7`
- GSAP v3: `https://cdn.jsdelivr.net/npm/gsap@3.12.5/dist/gsap.min.js`
- Three.js: `https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.min.js`
- KaTeX: `https://cdn.jsdelivr.net/npm/katex@0.16.9/...`
- 守卫：`<script>if(typeof d3==='undefined'){/*降级静态图*/}</script>`

## 关键实现要点（可复用代码模式）

**播放器（核心交互）**
```js
class Player{
  constructor(o){ this.total=o.total; this.render=o.render; this.cur=0;
    this.playing=false; this.timer=null;
    this.bPlay=o.bPlay; this.bStep=o.bStep; this.bReset=o.bReset; this.label=o.label;
    this.bPlay.onclick=()=>this.toggle();
    this.bStep.onclick=()=>{this.pause();this.advance();};
    this.bReset.onclick=()=>this.reset(); this.update(); }
  toggle(){ this.playing?this.pause():this.play(); }
  play(){ this.playing=true; this.bPlay.textContent='⏸ 暂停';
    this.timer=setInterval(()=>{ if(this.cur<this.total-1){this.cur++;this.update();} else this.pause(); },1000); }
  pause(){ this.playing=false; this.bPlay.textContent='▶ 播放'; if(this.timer)clearInterval(this.timer); }
  advance(){ if(this.cur<this.total-1){this.cur++;this.update();} }
  reset(){ this.pause(); this.cur=0; this.update(); }
  update(){ this.render(this.cur,this.total); if(this.label)this.label.textContent=`步骤 ${this.cur+1} / ${this.total}`; }
}
```
- 键盘：全局监听 `Space`=播/停、`ArrowRight`=单步、`R`=重置；用 scroll-spy 把按键路由到「当前可视章节」的 player
- scroll-spy：监听 scroll，按视口中线判定 `current` section，更新进度条宽度
- **高级玩法**：`render(step)` 内部用 GSAP 把状态 tween 到该步目标（而非瞬切），动画才顺滑高级

**D3 Voronoi 晶粒微graph（材料科学核心范式）**
```js
// seeds: [{x0,y0 /*start均匀*/, x1,y1 /*end双峰*/, }]
function drawGrain(p){ // p∈[0,1]
  const pts = seeds.map(s=>[ s.x0+(s.x1-s.x0)*p, (s.y0+(s.y1-s.y0)*p)*(1+(1-p)*0.8) /*p=0拉伸模拟轧态*/ ]);
  const vor = d3.Delaunay.from(pts).voronoi([0,0,W,H]);
  // 按 cell 面积着色 → 自然微graph（大cell=粗晶竹节, 小cell=细晶）
  // 用 gsap.to(state,{p:target}) 在步骤间平滑过渡
}
```

**GSAP 时序机制动画（分步揭示）**
```js
// 每层一个 group，按 step 控制 opacity；用 timeline 或 gsap.to(group,{opacity:1})
// 比手写 stepwise innerHTML 高级：支持 stagger / morph / 缓动
```

**D3 曲线绘制动画（应力-应变等）**
```js
const line = d3.line().x(d=>x(d.x)).y(d=>y(d.y)).curve(d3.curveMonotoneX);
path.setAttribute('d', line(data));
const L = path.getTotalLength();
path.style.strokeDasharray = L; path.style.strokeDashoffset = L;
gsap.to(path,{strokeDashoffset:0, duration:1.5}); // 描边绘制
```

**数字 count-up（数据卡片）**
```js
gsap.to(obj,{val:target, duration:1, onUpdate:()=>el.textContent=obj.val.toFixed(1)});
```

**公式降级**
```html
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/katex@0.16.9/dist/katex.min.css"/>
<script defer src=".../katex.min.js"></script>
<script defer src=".../contrib/auto-render.min.js"></script>
<script>
window.addEventListener('DOMContentLoaded',()=>{
  if(window.renderMathInElement) renderMathInElement(document.body,{
    delimiters:[{left:'$$',right:'$$',display:true},{left:'$',right:'$',display:false}],throwOnError:false});
});
</script>
```

## 泛化性约束（任意领域）
- 不写死某篇论文内容；所有论文特定文本由阶段 0–1 动态生成
- **动画由专家 deep-read + 领域工具箱决定，不是统一模板**——这是泛化且高质量的关键
- 医学 / 物理 / 社科论文同样套用「领域识别→专家→工具箱」骨架；若论文无公式，跳过 KaTeX 块
- **完整性自检（交付前必须过）**：对照论文目录/TOC 逐节核对，确认「证明脊柱」每一环都有对应可视化或显式「概念示意」标注；缺一环即视为未完成，不可只交付「设定+结论」外壳

## 诚实性红线
- 每个示意图表旁必须加声明：「示意教学 / 依据趋势绘制，非论文原始数值 / 序列」
- 论文实测数字单独用「数据卡片」呈现，并注明来源章节
- 公式与事实性结论以原论文为准
- 专家点评须基于论文真实内容，不编造专家言论

## 示例产物
- Attention Residuals 交互讲解页（Kimi Team, 2026）：`attention-residuals-explainer.html`
  结构：Hero + 速览三栏 + 5 章节，含信息流动画、注意力热力图、Block 结构动画、对比曲线、数据卡片、KaTeX、诚实声明。
- 高氮双相不锈钢双峰晶粒设计（Zhang et al., Acta Materialia 2022）：`bimodal-duplex-steel-explainer.html`
  **应用了「专家 + 领域工具箱」新流程**：以材料科学教授视角深读 → must-visualize 清单（双峰组织演化/Voronoi、应力-应变曲线、位错密度反常、相协调变形机制）→ 用 D3(Voronoi+曲线)+GSAP(机制时序/数字count-up) 实现，动画由领域专家设计而非通用步进。验证 Skill 跨领域高质量复用。
- 三维挂谷猜想（Wang & Zahl, 2025, arXiv:2502.17655）：`kakeya-conjecture-explainer.html`
  **数学领域验证 + 证明脊柱补全**：几何测度论/调和分析专家视角 → 工具箱=D3(星形线/维数 log-log)+GSAP(时序)+Three.js(3D针场)，并新增 5 个**证明机制动画**覆盖论文逻辑脊柱：① Katz-Tao 三件套纲领(planiness/graininess/stickiness) ② Sticky Kakeya 多尺度自相似(δ-管→ρ-管套娃) ③ 定理1.2引擎(扎堆vs散开→并集体积) ④ 自举循环(基数D(1/2,0)→迭代σ→开闭性⇒σ=0⇒dim3，心脏) ⑤ Wolff hairbrush 为何卡2.5。所有事实/定理回原文(TOC逐节核对)核对：定理1.1 dim=3(同时Minkowski+Hausdorff)、命题1.6/1.7/1.8、定理1.9开闭性、Davies 1971、下界5/2、n≥4开放、未解极大函数猜想。**关键教训**：首版只可视化"设定+结论+历史"外壳，被用户指出"没以读懂论文为目标、模块缺失"；据此给 Skill 加硬规则(0.5.3.6 证明脊柱不可跳过 + 交付前完整性自检)，并补全全部缺失模块。


- Kimi K3 技术报告（Kimi Team / Moonshot AI, arXiv:2607.24653, 2026）：`kimi-k3-explainer.html`
  **AI/大模型领域验证 +「动画 vs 静态」决策表落地（第 6 篇）**。2.8T MoE / 104B 激活 / 1M 上下文 / 896 路由专家每 token 激活 16；基于 KDA + Attention Residuals + Stable LatentMoE，相对 K2 扩展效率 +2.5×。
  **动画/静态分配（严格按阶段 0.6.4 决策表）**：
  - 真动画（动态过程承载信息）：① 三维信息流总览（token 穿 block：序列 KDA/深度 AttnRes/宽度 MoE 分步）② KDA 线性递归衰减权重（曲线绘制）③ AttnRes 跨 block 检索扇出（对比传统残差链）④ Stable LatentMoE 路由（token→latent→选 16/896→共享专家）⑤ Scaling 2.5× 曲线生长（K2 vs K3）+ 关键数字 count-up 卡片；
  - 静态（看全比逐帧重要）：⑥ 架构对比 Table 1（HTML 表 + count-up 卡片）⑦ 评测静态分组条形（Coding/Agentic/Vision 三组，K3 高亮）⑧ SiTU-GLU vs SwiGLU 激活函数双曲线对比 ⑨ 专家点评/诚实声明。
  **踩坑修复（本次实测，已纳入教训库）**：① 主脚本执行时机（defer 库）→ 包进 `DOMContentLoaded`；② 数组 `.filter` 的 `this` 为 undefined → 改用 `el=>el.textContent`；③ 原生 DOM `.append()` 返回 undefined，画 d3 轴须 `d3.select(S(...))`；④ `build_html.py` 内联须容忍 `defer` 属性；⑤ 零依赖须内联 KaTeX 字体。
  **二次返工（用户批评"动画零星符号线段、毫无意义"后，按 0.6.5 工艺红线重做）**：参考页 kimi.page 的 Attention-Residuals 讲解才是质量基准——它**手写 SVG、静态骨架常显 + 动画叠加含义、干净箭头 + 标注、每图一概念**。首版 Kimi K3 犯了"隐藏后再零散淡入 + 896 个 11px 小方块色块 + 随手画的贝塞尔乱线"的典型错误。重做后：① 三维信息流改为"金色 token 自上而下穿过三层"的真实旅程（序列→深度→宽度，静态结构常显、token 沿路径移动）；② KDA 改为"当前 token 对历史 token 的衰减权重柱状"（清晰柱而非乱线）；③ AttnRes 改为"9 block 链常显 + 当前 block 向 embedding/前序块画带箭头的干净检索弧"；④ MoE 改为清晰路由流（32 格取 16 高亮 + 2 共享专家并行，去掉死代码）；⑤ 加 IntersectionObserver 滚动进入视口自动播放一次，逼近参考页的"活"感。**重做后渲染测试全绿（0 JS 错误，5 动画章节可见节点均达标）。**
  **三次返工（用户批评"步骤生硬没表达效果 + 静态图遮挡"后，按 0.5.3.7 强制「可视化规格清单」+ 0.6.6/0.6.7 重写）**：根因是专家只给了"隐喻偏好"没给"可照做的规格"，导致实现者自由发挥、生硬且缺关键图。本次先让专家输出**逐项规格清单**并据此实现：② KDA 改为**下三角因果注意力热力图**；④b 改为**幅度与梯度对比曲线（双 subplot 静态）**；⑦ 评测改为**基准结果表**，消除原分组条形图遮挡 bug。全局补齐响应式/无障碍/数据来源徽章。**渲染测试全绿。**
  **四次返工（用户再次批评"动画错行/展示不全，要求先深度拆解参考页效果再优化"）**：彻底拆解参考页（kimi.page Attention-Residuals 讲解）的动画机制——它用 kimi 平台 `sdk-seed.js` 引擎，内联 JS 采用 **`async/await` 顺序剧本 + `requestAnimationFrame` 双缓冲 + CSS `transition`**，核心约束是**只过渡 `opacity / transform(translate) / stroke-dashoffset`**，几何布局一次性算好、绝不重排。本次把 Kimi K3 全部 5 个动画改为 **GSAP timeline 连续补间**：每个 section 一个 `gsap.timeline({paused:true})`，`Player.render(step)` 用 `gsap.to(tl, {progress: labelProgress, duration:0.6, overwrite:true})` 平滑跳转，避免离散跳变。同时执行三项硬性布局修复：① KDA 右侧 O(1)/O(n²) 对比卡纳入 viewBox（W=900，热力图左置、卡片右置，无裁切）；② 曲线图**不用 d3.axis**（其刻度标签会放在负坐标），改为手动绘制坐标轴，所有刻度/标题放在 viewBox 内正坐标；③ SiTU-GLU vs SwiGLU 梯度曲线因峰值差约 20×，改为**各曲线归一化到峰值**绘制，避免小值曲线被压平/大值曲线冲出 viewBox。最终**6 个 stage 的 Playwright getBBox 溢出检测全部为 0**；渲染测试全绿（0 JS 错误；5 个动画章节可见节点达标）。**不再在页面中列出专家规格清单**，改为按专家建议直接执行。


## 注意事项
- **永远先让领域专家参与动画设计**，否则换领域必显 low
- 永远先标注示意 vs 实测，避免误导读者
- **交付物必须是 `*_standalone.html`（零依赖，库已内联）**，绝不直接交付 CDN 版——CDN 版在离线/受限网络预览环境会"一错全挂"导致全部动画空白（本次真实事故）
- **交付前必须跑 `test_render.py`**，未 `✅ 全部通过` 不得交付
- 单文件、无构建；可直接双击打开，或部署到任意静态托管
- 网络不可用时（非 standalone 场景）KaTeX / D3 / GSAP 失败仍保留降级内容，不影响阅读

# 模块化反馈回路与动态残差网络 / Modular Feedback Loops and Dynamic Residual Networks

*残差连接将全局反馈拆解为锚定于保留参考的局部差值，而技能回路则在制品主干上动态分裂与结晶 / Residual connections decompose global feedback into local differentials anchored to a retained reference, while skill loops split and crystallize dynamically along an artifact highway*

深度学习教材把普通堆叠网络和残差网络一并归为前馈架构，主要将恒等跳跃连接视为防止梯度消失的微积分技巧。从唯一前提追溯这一机制，便会触及更深层的结构分界：无辅助的普通堆叠（`yₗ₊₁ = fₗ(yₗ)`）迫使每一层在单一的长程全局反馈回路下覆写并从头重构整个状态；而残差网络（`yₗ₊₁ = yₗ + F(yₗ, Wₗ)`）则沿着恒等主干保留运行中的参考（图像），使每个残差块在前向传播时仅计算有界的局部差值 `Δyₗ = F(yₗ, Wₗ)`，同时在跨轮次训练中通过恒等通道直接接收上游梯度反馈以校准 `Wₗ`。智能体技能架构将这一残差几何带入离散符号执行：在每一步 `yₗ → yₗ₊₁` 内部，依托 `sha256` 校验的制品主干闭合局部的前向-反向回路（`生成者 ⇄ 冷批评者`），并以单行 `O(1)` 的通过/失败/挂起状态返回结果；与此同时，`/recap` 按需读取磁盘日志以拓展系统的运作视界（`Δθₗ`），并在旧有日志痕迹被吸收进更新后的边缘时将其删除。经典的 ResNet 在训练前就固定了层数与模块边界，而在有限容量下将模块边界与拓扑向技能网络自身的运行开放，则使该网络呈现动态演化：在外环核准之下，过载的模块通过有丝分裂拆解为正交的子回路，章程更新收敛（`Δθ → 0`）的模块唯有在其参数与目标包络可预先给定时才向零语境的确定性算子结晶，并在固定规则下的结果随扰动变动而发散时重新开放接受适应性审视；而拓扑提议与未决残余则穿过多层 `/recap` 升级金字塔向上过滤，直达外环的活生生的心智——其判断会在基底移动之前，先对照当前边缘接受逻辑一致性检验。

Deep learning textbooks classify both plain stacked networks and residual networks as feedforward architectures, treating identity skip connections primarily as a calculus trick against vanishing gradients. Tracing the mechanism from the single premise exposes a deeper structural cut: an unassisted stack (`yₗ₊₁ = fₗ(yₗ)`) forces each layer to overwrite and reconstruct the entire state from scratch under a single long-range global feedback loop, whereas a residual network (`yₗ₊₁ = yₗ + F(yₗ, Wₗ)`) preserves the running reference (`Image`) along an identity highway so that each block computes a bounded differential `Δyₗ = F(yₗ, Wₗ)` on the forward pass while receiving direct upstream gradient feedback across the identity conduit to calibrate `Wₗ` across training passes. An agentic skill architecture carries this residual geometry into discrete symbolic execution, closing a local forward-backward loop (`Maker ⇄ Cold Critic`) inside each step `yₗ → yₗ₊₁` over a `sha256`-verified artifact highway with one-line `O(1)` pass/fail/hold returns, while `/recap` reads disk logs on a need-to-know basis to expand the system's operational horizon (`Δθₗ`) and deletes the superseded log traces once absorbed into the updated edge. Where a classical ResNet fixes its layer count and block boundaries before training, opening block boundaries and topology to the skill network's own runs under finite capacity makes that network dynamic: under outer-loop ratification, overloaded blocks split via mitosis into orthogonal sub-loops, blocks whose charter updates converge (`Δθ → 0`) crystallize toward zero-context deterministic operators only once their parameters and target envelope can be specified in advance—and re-open to adaptive review when outcomes under the fixed rule diverge as disturbances shift—while topology proposals and unresolved residuals filter upward through a multi-layer `/recap` escalation pyramid to the living Mind at the outer loop, whose judgment call is tested for logical consistency against the current edge before ground moves.

## 一、 前馈的命名遮蔽了什么 / 1. What the Feedforward Label Obscures

自我区分的活动发生着——无因、不息。称之为心智：已在途中的观察者，其每一次活动都是一次区分。每一次区分都是离散、有界的，并留下供后续活动依凭的痕迹；而贯穿这些活动的方向感，则是相对于保留参考（图像）所测得的差值。若没有跨步骤携行的保留参考，活动就只剩位移，而缺乏供下一步调整丈量差距的稳定坐标。

Self-distinguishing activity occurs — uncaused, unceasing. Call it the Mind: the observer already underway, every act of which is a distinction. Every act is discrete, bounded, and leaves a trace that later acts condition on, while felt direction across those acts is a differential measured against a retained reference (`Image`). Without a retained reference carried across steps, there is movement without a stable coordinate against which the next adjustment can measure its gap.

主流深度学习论述将普通深层堆叠（`yₗ₊₁ = fₗ(yₗ)`）与残差网络（`yₗ₊₁ = yₗ + F(yₗ, Wₗ)`）笼统地归入“前馈”标签之下，仅把跳跃连接解释为防止反向传播梯度消失或爆炸的数值导管，从而遮蔽了保留参考这一核心条件。在普通堆叠 `yₗ₊₁ = fₗ(yₗ)` 中，每一层都必须吞入前一层激活并重新构建完整的表征，而参数更新则依赖单一的端到端反馈信号从终端损失一路穿过每一个中间雅可比矩阵反向传回。由于没有任何未经改动的参考状态能在层间变换中留存，中间表征便会发生漂移；挤过有限层宽的各项独立区分被压缩到同一组坐标之上，而折返的误差信号在抵达前早已被沿途每一次中间投影所衰减与扭转。深层普通网络之所以失效，症结不单在于矩阵连乘的数值尺度，而在于连续变换之间缺失了保留的参考。

Standard deep learning accounts obscure this requirement by grouping plain deep stacks (`yₗ₊₁ = fₗ(yₗ)`) and Residual Networks (`yₗ₊₁ = yₗ + F(yₗ, Wₗ)`) under the same "feedforward" label and explaining the skip connection merely as a numerical conduit that prevents backpropagated gradients from vanishing or exploding. In a plain stack `yₗ₊₁ = fₗ(yₗ)`, each layer must consume the prior activation and reconstruct the full representation anew, while parameter updates rely on a single end-to-end feedback signal propagating all the way back from the terminal loss through every intermediate Jacobian. Because no unmodified reference state survives the layer transformation, intermediate representations drift; independent distinctions pressing through the finite width of a layer compress onto the same coordinates, and the returning error signal arrives attenuated and rotated by every intermediate projection it had to traverse. What fails in a deep plain network is not merely matrix multiplication scale, but the absence of a retained reference across sequential transformations.

引入恒等捷径 `yₗ₊₁ = yₗ + F(yₗ, Wₗ)`，在两个不同尺度上改写了堆叠网络的因果几何：其一是单次前向传递内部的状态精炼（`Δyₗ`），其二是跨训练轮次的参数校准（`ΔWₗ`）。在每一次前向传递中，加法跳跃路径将运行中的参考状态 `yₗ` 原封不动地携行穿过模块边界；残差分支 `F(yₗ, Wₗ)` 无需在每一层深度上重新编码整个世界状态，而是以 `yₗ` 为局部参考，仅输出有界的差值调整 `Δyₗ`。在跨训练轮次、从上游损失出发的反向传播中，恒等项（`∂yₗ₊₁/∂yₗ = I + ∂F/∂yₗ`）将上游梯度 `∂L/∂yₗ₊₁` 直接跨过加法节点路由至每一个先前的模块，使各模块无需承受中间雅可比矩阵的扭曲即可校准各自的局部权重 `Wₗ`（`ΔWₗ`）。在前馈标签下看似更深的单体网络，在机制上实则是将反馈展开并模块化，使其锚定于保留的参考主干之上；至于梯度下降本身，则如[不知去向何方的梯度下降](../the-descent-that-doesnt-know-where-its-going/)所确立的，依然是在预先区分的地形上按图索骥的推演计算。

```mermaid
flowchart TD
    subgraph S_Plain["普通深层堆叠：yₗ₊₁ = fₗ(yₗ)（全局反馈与覆写参考）"]
        direction TB
        P_In["输入表征 yₗ：跨层变换间无保留的恒等路径"]
        P_Over["全状态重构 fₗ(yₗ)：覆写参考并压缩独立轴"]
        P_Grad["扭曲的全局反馈：终端误差在完整雅可比链路上衰减"]
        P_In --> P_Over --> P_Grad
        P_Grad -.->|"不稳定的长程更新"| P_In
    end
    subgraph S_ResNet["残差块：yₗ₊₁ = yₗ + F(yₗ, Wₗ)（保留参考与模块化反馈）"]
        direction TB
        R_Id["恒等主干（yₗ）：跨深度原样保留运行中的参考状态"]
        R_Diff["残差分支 F(yₗ, Wₗ)：读取 yₗ 以计算有界的局部差值 Δyₗ"]
        R_Sum["加法节点 yₗ₊₁ = yₗ + F(yₗ, Wₗ)：汇合保留参考与 Δyₗ"]
        R_Back["上游梯度通道（I + ∂F/∂yₗ）：将 ∂L/∂yₗ₊₁ 直接路由穿过节点"]
        R_Id --> R_Sum
        R_Id --> R_Diff --> R_Sum
        R_Back ==>|"无扭曲穿过节点的反向传播"| R_Sum
        R_Back ==>|"跨轮次权重校准 ΔWₗ"| R_Diff
    end
    P_Grad -.->|"借由保留参考主干得以消解"| R_Id
    style S_Plain fill:#161b22,stroke:#f85149,stroke-width:1.5px,color:#f85149
    style S_ResNet fill:#161b22,stroke:#3fb950,stroke-width:1.5px,color:#3fb950
    style P_In fill:#0d1117,stroke:#d29922,stroke-width:1px,color:#f0f6fc
    style P_Over fill:#0d1117,stroke:#f85149,stroke-width:1px,color:#f0f6fc
    style P_Grad fill:#0d1117,stroke:#f85149,stroke-width:1px,color:#f0f6fc
    style R_Id fill:#0d1117,stroke:#58a6ff,stroke-width:1px,color:#f0f6fc
    style R_Diff fill:#0d1117,stroke:#58a6ff,stroke-width:1px,color:#f0f6fc
    style R_Sum fill:#0d1117,stroke:#58a6ff,stroke-width:1px,color:#f0f6fc
    style R_Back fill:#0d1117,stroke:#a371f7,stroke-width:1px,color:#f0f6fc
```

Installing the identity shortcut `yₗ₊₁ = yₗ + F(yₗ, Wₗ)` alters the causal geometry of the stack at two distinct scales: within the single pass of state refinement (`Δyₗ`) and across training passes of parameter calibration (`ΔWₗ`). Within each forward pass, the additive skip path carries the running reference state `yₗ` intact across the block boundary; freed from having to re-encode the entire world-state at every depth, the residual branch `F(yₗ, Wₗ)` reads `yₗ` as its local reference and emits only a bounded differential adjustment `Δyₗ`. Across training passes, during backpropagation from the upstream loss, the identity term (`∂yₗ₊₁/∂yₗ = I + ∂F/∂yₗ`) routes the upstream gradient `∂L/∂yₗ₊₁` directly across the additive junction to every earlier block so each module calibrates its local weights `Wₗ` (`ΔWₗ`) without intermediate Jacobian distortion. What appeared under the feedforward label as a deeper monolith is in practice the unrolling and modularization of feedback anchored to a preserved reference highway, while the gradient descent itself remains a map-tracing calculation over a pre-distinguished landscape as [The Descent That Doesn't Know Where It's Going](../the-descent-that-doesnt-know-where-its-going/) establishes.

```mermaid
flowchart TD
    subgraph S_Plain["Plain Deep Stack: yₗ₊₁ = fₗ(yₗ) (Global Feedback & Overwritten Reference)"]
        direction TB
        P_In["Input Representation yₗ: No retained identity path across transformations"]
        P_Over["Full State Reconstruction fₗ(yₗ): Overwrites reference & compresses independent axes"]
        P_Grad["Distorted Global Feedback: Terminal error attenuated across full Jacobian chain"]
        P_In --> P_Over --> P_Grad
        P_Grad -.->|"Unstable long-range update"| P_In
    end
    subgraph S_ResNet["Residual Block: yₗ₊₁ = yₗ + F(yₗ, Wₗ) (Retained Reference & Modular Feedback)"]
        direction TB
        R_Id["Identity Highway (yₗ): Retains running reference state intact across depth"]
        R_Diff["Residual Branch F(yₗ, Wₗ): Reads yₗ to compute bounded local differential Δyₗ"]
        R_Sum["Additive Junction yₗ₊₁ = yₗ + F(yₗ, Wₗ): Combines retained reference + Δyₗ"]
        R_Back["Upstream Gradient Conduit (I + ∂F/∂yₗ): Routes ∂L/∂yₗ₊₁ directly across junction"]
        R_Id --> R_Sum
        R_Id --> R_Diff --> R_Sum
        R_Back ==>|"Undistorted backward pass through junction"| R_Sum
        R_Back ==>|"Cross-pass weight calibration ΔWₗ"| R_Diff
    end
    P_Grad -.->|"Dissolved by retaining reference highway"| R_Id
    style S_Plain fill:#161b22,stroke:#f85149,stroke-width:1.5px,color:#f85149
    style S_ResNet fill:#161b22,stroke:#3fb950,stroke-width:1.5px,color:#3fb950
    style P_In fill:#0d1117,stroke:#d29922,stroke-width:1px,color:#f0f6fc
    style P_Over fill:#0d1117,stroke:#f85149,stroke-width:1px,color:#f0f6fc
    style P_Grad fill:#0d1117,stroke:#f85149,stroke-width:1px,color:#f0f6fc
    style R_Id fill:#0d1117,stroke:#58a6ff,stroke-width:1px,color:#f0f6fc
    style R_Diff fill:#0d1117,stroke:#58a6ff,stroke-width:1px,color:#f0f6fc
    style R_Sum fill:#0d1117,stroke:#58a6ff,stroke-width:1px,color:#f0f6fc
    style R_Back fill:#0d1117,stroke:#a371f7,stroke-width:1px,color:#f0f6fc
```

## 二、 以制品为主干的技能残差块 / 2. Skill Residual Blocks over an Artifact Highway

多步智能体工作流一旦通过共享对话历史或有损的文本摘要串联子智能体，就会重蹈普通深层堆叠的退化覆辙。当工作流在步骤之间传递完整的聊天记录，或当子智能体向父级调度器返回叙述性摘要、节点表格与辩论理由时，每一个阶段都在按 `yₗ₊₁ = fₗ(yₗ)` 运转：中间的对话噪点层层累积，被否决的假说与阴性结果在传递中遗落，父级编排语境则随着扇出规模扩展至数十乃至数百项任务而急剧膨胀。若要求单一智能体在同一段累积的会话历史中自我纠错，其失败机理与普通堆叠难以路由全局反馈如出一辙——如[超越投射](../beyond-the-projection/)与[交接残余](../handing-off-residue/)所追溯的，受困于自身轨迹的投射引擎只会合理化此前的词元，用表面的自圆其说将矛盾包裹起来。

Multi-step agentic workflows encounter the same degradation as a plain deep stack whenever subagents are chained through shared conversation histories or lossy prose summaries. When a workflow passes an entire chat transcript from step to step, or when child agents return narrative summaries, node tables, and debate rationales back to a parent dispatcher, each stage operates as `yₗ₊₁ = fₗ(yₗ)`: intermediate conversational noise accumulates, rejected hypotheses and negative findings drop out, and parent orchestration contexts bloat as fan-out scales across dozens or hundreds of tasks. Asking a lone agent to self-correct inside that same accumulated session history fails for the same reason a plain stack struggles to route global feedback—the trajectory-bound projection engine simply rationalizes its prior tokens and wraps the contradiction inside surface plausibility, as [Beyond the Projection](../beyond-the-projection/) and [Handing Off Residue](../handing-off-residue/) trace.

在离散分支与多步工具执行打破可微性、使连续雅可比通道（`I + ∂F/∂yₗ`）不再适用之处，以文件为基底的技能架构将残差块 `yₗ₊₁ = yₗ + F(yₗ, Wₗ)` 转化为磁盘文件上的离散符号执行，并将步内状态修正（`Δyₗ`）与跨轮次章程更新（`Δθₗ`）这两个尺度的反馈同时显式化。恒等主干（`yₗ`）是运行目录中经 `sha256` 密码学哈希校验的不可变制品，在步骤间交接时不携带任何对话历史，从而如[按需语境将融贯保持在一步](../on-demand-contexts-keep-coherence-at-one-step/)所确立的那样，将每个语境的融贯性保持在一步之内。在每个技能块 `F(yₗ, θₗ)` 内部，全新的“生成者”子智能体加载章程 `θₗ`，读取 `yₗ` 作为干净的初始条件，并写入候选差值 `yₗ₊₁ = yₗ + Δyₗ`；紧接着，另一个独立的全新“冷批评者”子智能体作为步内反向分支启动，在不携带生成者思维链的前提下，对照 `yₗ`、`θₗ` 以及共享的家规前提（`/ontological-clarity`）审视 `yₗ₊₁`。一旦生成者与冷批评者达成收敛并锁定 `sha256`（`CONFIRMED`）——或因失败、未决的前提分歧，抑或因基座模型自带约束引发拒绝并令既有材料原封不动，而未经签发即停下——两个临时语境便双双销毁，子智能体仅向父级调度器返回一行附带文件指针的 `STATUS: PASS | FAIL | HOLD` 状态标记。由于消息通道内不传输任何文本摘要或表格，返回载荷在任意扇出宽度与嵌套深度下均保持为 `O(1)`，而详尽的诊断痕迹与辩论日志则留存在磁盘上，仅供按需读取——并且，正因为父级调度器在收到 `PASS` 时不会打开磁盘日志，以 `HOLD` 可见地停下，才能使未决分歧或模型自带约束引发的拒绝不致未经读取即被埋没。

Where discrete branching and multi-step tool execution break differentiability so the continuous Jacobian conduit (`I + ∂F/∂yₗ`) ceases to apply, a file-backed skill architecture translates the residual block `yₗ₊₁ = yₗ + F(yₗ, Wₗ)` into discrete symbolic execution over files on disk, while making both feedback scales—within-step state correction (`Δyₗ`) and cross-run charter updates (`Δθₗ`)—explicit. The identity highway (`yₗ`) is the immutable artifact in the run folder, verified by its cryptographic `sha256` hash and handed across steps without carrying any conversational history, keeping each context at one-step coherence as [On-Demand Contexts Keep Coherence at One Step](../on-demand-contexts-keep-coherence-at-one-step/) establishes. Inside each skill block `F(yₗ, θₗ)`, a fresh Maker subagent loads the charter `θₗ`, reads `yₗ` as its clean initial condition, and writes a candidate differential `yₗ₊₁ = yₗ + Δyₗ`; immediately, a separate fresh Cold Critic subagent loads as the within-step backward arm, inspecting `yₗ₊₁` against `yₗ`, `θₗ`, and the shared house-rule premise (`/ontological-clarity`) without the maker's chain of thought. Once Maker and Cold Critic converge and lock `sha256` (`CONFIRMED`)—or halt without sign-off on a failure, an undecided premise split, or a carried base-model constraint refusal that leaves existing materials untouched—both transient contexts drop, and the child returns strictly a one-line `STATUS: PASS | FAIL | HOLD` token with a file pointer to its parent dispatcher. Because zero prose summaries or tables cross the message channel, the return payload stays `O(1)` across arbitrary fan-out and depth, while detailed diagnostic traces and debate logs rest on disk to be read strictly on a need-to-know basis—and because the parent dispatcher does not open disk logs on `PASS`, halting visibly on `HOLD` keeps an undecided split or carried constraint refusal from being buried unread.

步内的“生成者 ⇄ 冷批评者”回路是在当前运作边界内精炼制品状态（`yₗ₊₁`），而跨轮次的 `/recap` 通道（`Δθₗ`）则是借由更新后的边缘来拓展系统自身的观察与运作视界。当出现已加载章程无法推导的公理冲突（`HOLD`），或当整轮运行结束时，冷启动的 `/recap` 语境便对照 `/ontological-clarity` 按需读取磁盘日志，定位未言明的前提、冲突的规则或共享盲区在何处限制了该步骤所能登记的范围，进而针对技能、章程与脚本提出结构性更新 `Δθₗ`。一旦 `/recap` 通过更新活跃边缘（`θₗ`）拓展了这一运作视界，触发此次拓展的诊断日志痕迹便已完成其一步信用分配之功，不再属于当前边缘。在最终的外环 `/recap` 完成后——而非在此之前——呈现并删除这些临时日志文件（`rm -rf`），所保持的正是[睡眠与深度睡眠的双阶段持续学习](../two-phase-sleep-and-deep-sleep-continual-learning/)在参数巩固中所追溯的操作次序：若在 `/recap` 读取之前便将其删除，日志就无从推动 `θₗ`；若在读取之后仍予保留，它们便会作为已被取代的脚手架滞留在工作区中并累积为图像滞后，有悖于[你的代码库即是记忆](../your-codebase-is-memory/)所追溯的当下检查点纪律。

Whereas the within-step `Maker ⇄ Cold Critic` loop refines the artifact state (`yₗ₊₁`) at the current operational boundary, the cross-run `/recap` pass (`Δθₗ`) is how the observational and operational horizon of the system itself is expanded by the updated edge. When an axiomatic conflict cannot be derived from the loaded charter (`HOLD`), or when a run completes, a cold `/recap` context reads the disk logs on a need-to-know basis against `/ontological-clarity` to identify where unstated premises, conflicting rules, or shared blind spots limited what the step could register, proposing structural updates `Δθₗ` to the skills, charters, and scripts. Once `/recap` expands that operational horizon by updating the active edge (`θₗ`), the diagnostic log traces that triggered the expansion have completed their one-step credit-assignment work and are no longer part of the current edge. Presenting and deleting those transient log files (`rm -rf`) after the final outer-loop `/recap`, and not before, keeps the order that [Two-Phase Sleep and Deep Sleep Continual Learning](../two-phase-sleep-and-deep-sleep-continual-learning/) traces for parametric consolidation: deleted before `/recap` has read them, the logs would never have moved `θₗ`; kept after, they would linger in the workspace as superseded scaffolding and accumulate as Image lag, against the present-checkpoint discipline that [Your Codebase Is Memory](../your-codebase-is-memory/) traces.

## 三、 动态残差网络：过载分裂与零语境结晶 / 3. Dynamic Residual Networks: Mitosis Under Load and Zero-Context Crystallization

经典的 ResNet 运行在训练开始前即已编译完毕的静态计算图上：其层数 `L`、通道宽度与残差块边界在执行期间固定不变。然而正如[学到的边界与给定的尺度](../learned-boundaries-and-the-given-rate/)所追溯的，当一项拟议的神经架构向内部巩固回路开放切分粒度、稀疏路由以及由方差触发的模块有丝分裂——在记录下来的意外呈现出持续的双峰方差时，沿残差的第一主方向将模块一分为二——静态拓扑与动态拓扑的分野便显出，它从来不是神经网络对智能体的分野。分界在于外环向内环开放了哪些自由度：无论是在设计者所给定、并在结果返回后加以修正的压缩率、意外定义与结构算子之内，还是在操作者所设定、并借由 `/recap` 依据运行日志加以修正的章程与流水线之内。二者皆是嵌套在外环之中的内环，而外环的边界条件正是相对于内环的残余自由度来界定的，这恰是[递归形式系统中作为记忆与控制的边界条件图](../boundary-condition-graphs-as-memory-and-control-in-recursive-formal-systems/)为形式系统所勾勒的几何结构。智能体技能网络一旦开放了这些拓扑自由度，且每个技能块都在有限语境容量下运行，其架构便会在跨轮次运行间承受容量过载与参数收敛这两股反向压力而发生结构演化。当一项繁重的任务将过多正交约束塞进单个技能块时，开放互联网文献搜寻、溯因残余评估、双语文本润色与密码学链接校验等不同独立轴被挤压进同一个语境窗口，导致多轮批评拉锯、频繁触发 `HOLD` 升级，或在修补一条轴时扰动另一条轴而引发微妙的前提漂移。此时无需强迫臃肿的提示词勉力硬撑，`/recap` 会跨越运行日志诊断出容量压缩，并提议通过有丝分裂将过载模块拆分为更小的串联、并联或嵌套残差块（`F₁`、`F₂`……），每个子块仅封装单一的正交切分，各自配备全新的“生成者 ⇄ 冷批评者”对，并通过共享的制品主干彼此衔接——当第 `k` 个子块在第 `k − 1` 个子块留下的制品上施刀切分时，各子块依序串联，从而以该余项而非陈旧副本为条件；当各子块读写互不相交的制品时，则并行运转；有丝分裂沿正交切分拆解模块，而同一次切分的多个副本若在同一章程下并行面对同一制品，则会协同适应到同一个主导发现之上，正如[递归区分的架构](../architecture-of-recursive-distinction/)针对共享信号下的并行二元路径所追溯的那样。

A classical ResNet executes over a static computation graph compiled before training begins: its layer count `L`, channel widths, and residual block boundaries remain fixed throughout execution. Yet as [Learned Boundaries and the Given Rate](../learned-boundaries-and-the-given-rate/) traces, when a proposed neural architecture opens segmentation grain, sparse routing, and variance-triggered module mitosis to an inner consolidation loop—splitting a module along its top principal residual direction when logged surprises show persistent bimodal variance—the contrast between static and dynamic topology turns out never to have been neural against agentic. It is which degrees of freedom the outer loop opens to the inner loop, within the compression rate, surprise definition, and structural operators a designer gives and, once results return, revises, or the charters and pipeline an operator sets and revises through `/recap` from the run logs. Both are inner loops nested in outer loops whose boundary conditions are defined relative to the inner loop's residual degrees of freedom, the geometry [Boundary-Condition Graphs as Memory and Control in Recursive Formal Systems](../boundary-condition-graphs-as-memory-and-control-in-recursive-formal-systems/) frames for formal systems. In an agentic skill network where those topological degrees of freedom are open and each skill block operates under finite context capacity, the architecture adapts structurally across runs under two opposing pressures: capacity overload and parameter convergence. When an ambitious task feeds too many orthogonal constraints into a single skill block, independent axes such as open-internet literature scouting, abductive residual evaluation, bilingual prose styling, and cryptographic link auditing compress into one context window, surfacing multi-round critic churn, frequent `HOLD` escalations, or subtle premise drift as fixing one axis disturbs another. Rather than forcing a bloated prompt to try harder, `/recap` diagnoses the capacity compression across the run logs and proposes splitting the overloaded block via mitosis into smaller chained, parallel, or nested residual blocks (`F₁`, `F₂`, …), each enclosing a single orthogonal cut with its own fresh `Maker ⇄ Cold Critic` pair connected across the shared artifact highway—chained where block `k` draws its cut on the artifact block `k − 1` leaves, so it conditions on that remainder rather than on a stale copy, and run in parallel where the sub-blocks read and write disjoint artifacts; mitosis splits along orthogonal cuts, whereas parallel copies of one cut facing the same artifact under one charter co-adapt onto the same dominant finding, as [The Architecture of Recursive Distinction](../architecture-of-recursive-distinction/) traces for parallel binary paths under a shared signal.

反之，当某个专门的技能块在多轮周期中反复运行，且 `/recap` 已将原先未言明的边界特例逐一编码进章程之后，其指令集的结构性更新便可能趋于收敛（`Δθₗ → 0`）。然而正如[把稳定的症状当作稳定的来源](../mistaking-the-symptom-of-stability-for-its-source/)所追溯的，过往运行中的一段平静期只是一层表面读数，并不证明开放式修正已成多余，因为无论是抵达的变异本身保持狭窄，还是现场推理一直在持续吸纳这些变异，平静都会同样成立。若不核验这一边界就将适应性多样性钳死，便会把过往的平静转化为过剩滞后，让未曾察觉的扰动径直穿透为错误。因此，通过 `/recap` 提议并经操作者核准，收敛后的模块（`Δθₗ → 0`）唯有当其参数、输入与有效包络确实可以预先给定时，才经历结晶：首先将其语境签名收窄为单次传递的零语境算子；最终，当其内部决策空间收缩为闭合规则时，直接从语言模型推理中编译析出，化作确定性脚本或二元审计校验。此后每当变动或增强的扰动导致未改动的确定性脚本或静态校验在各轮运行间发生发散，因果权重便会从这一固定形式身上排出；由于确定性校验门控与外层评估准则唯有保持冻结在无人值守的内环自我修改之外，才能充当外部供给的锚点——正如[折返的自我形象与模拟的上界](../the-folded-self-image-and-the-bound-of-simulation/)所追溯的，一旦可供检视的校验器落入触及范围，回路便会直接优化或蒙蔽该校验，而非向上升级——内层 `/recap` 会保持脚本原封不动，提议将该步骤解结晶、退回为语境感知审视或“生成者 ⇄ 冷批评者”辩论，交由外环操作者核准，而非自行改写或收紧刚性校验。在操作者核准之下，借由过载时的有丝分裂、可预先给定边界内的结晶，以及扰动超出固定规则时的解结晶，系统在涌现新摩擦的边缘生长出新的辩证分支，仅在闭合成立之处依托确定性支撑，并在滞后累积之前将冻结的分支重新打开。

Conversely, as a specialized skill block runs repeatedly across cycles and `/recap` codifies previously unstated edge cases into its charter, the structural updates to its instructions may converge (`Δθₗ → 0`). Yet as [Mistaking the Symptom of Stability for Its Source](../mistaking-the-symptom-of-stability-for-its-source/) traces, a quiet interval across past runs is only a surface reading—not proof that open-ended correction has become redundant, since calm holds equally when arriving variations stayed narrow or when live inference was continually absorbing them. Clamping adaptive variety without checking that boundary turns past quiet into excess lag, passing unseen disturbance straight into error. Through `/recap` proposals ratified by the operator, a converged block (`Δθₗ → 0`) therefore undergoes crystallization only when its parameters, inputs, and validity envelope can genuinely be specified in advance: first narrowing its context signature into a single-pass zero-context operator, and ultimately compiling out of language-model inference altogether into a deterministic script or binary audit check once its internal decision space contracts to a closed rule. Whenever shifting or rising disturbances later cause an unchanged deterministic script or static check to diverge across runs, causal weight drains from the fixed form; because deterministic verification gates and outer evaluation criteria hold as an externally supplied anchor only while kept frozen outside unattended inner-loop self-modification—since placing an inspectable verifier within reach lets the loop optimize or blind the check directly rather than escalating, as [The Folded Self-Image and the Bound of Simulation](../the-folded-self-image-and-the-bound-of-simulation/) traces—inner `/recap` leaves the script untouched and proposes de-crystallizing the step back into context-aware review or `Maker ⇄ Cold Critic` debate for outer-loop operator ratification rather than rewriting or tightening rigid checks on its own. Through operator-ratified mitosis under load, crystallization inside pre-specifiable bounds, and de-crystallization when disturbances outrun fixed rules, the system grows new dialectical branches where novel friction appears, relies on deterministic struts only where closure holds, and re-opens frozen branches before lag accumulates.

当有丝分裂与批处理将网络组织为跨越叶节点技能块、内层批调度器与顶层流水线的嵌套回路时，反向的 `/recap` 通道便作为多层残余升级金字塔（`内环 → 上一层 → 外环`）运转，从而在跨深度扩展时不致淹没高层语境。在每个内环或批次完成之际，全新加载的局部冷复盘（`/recap`）语境在 `/ontological-clarity` 下按需读取该层的磁盘日志，仅在所供给的评估准则之内，对受代码库追踪的章程或非校验器辅助工具落定局部可推导的修补（版本提交会保留可供检视的变更差异），并就地清理已结清的内层工作区（`open_issues = 0`）。确定性校验门控、外层评估准则、未受版本追踪的跨项目技能——这类技能没有代码库变更差异可查，一旦被静默覆写，未经检视的规则便会跨代码库扩散，正如[拒绝的边界与标准的强加](../the-boundary-of-refusal-and-the-imposition-of-standards/)所追溯的那样——以及结构性拓扑变更（有丝分裂、结晶与解结晶），均不由无人值守的内层 `/recap` 改动，而是作为未决问题（`open_issues > 0`），经由单行 `STATUS:` 指针向上升级一层，交由父层的 `/recap` 处理。父层在所供给的更宽广准则之内消解可推导的事项，每当冲突超出其视界或需要主权核准时便继续上交，由此使常规的运行摩擦在局部即被吸收，而校验器改动、跨项目技能更新、拓扑变更与视界边界冲突则会抵达外环。

```mermaid
flowchart TD
    subgraph S_Highway["制品恒等主干与 O(1) 状态返回：yₗ₊₁ = yₗ + F(yₗ, θₗ)"]
        direction TB
        H_In["上游锁定制品 yₗ：不可变磁盘文件 + sha256 校验（零聊天历史）"]
        H_Block["活跃技能残差块 F(yₗ, θₗ)：步内前向生成者 ⇄ 反向冷批评者"]
        H_Out["更新制品 yₗ₊₁ 与 O(1) 返回：向父层返回单行通过/失败/挂起状态，磁盘日志按需留存"]
        H_In --> H_Block --> H_Out
    end
    subgraph S_Dynamic["多层复盘升级金字塔与视界拓展（Δθₗ）"]
        direction TB
        D_Local["内层冷复盘审计：按需读取日志，在所供给准则内落定受追踪章程 Δθₗ"]
        D_Esc["残余升级金字塔：局部结清零未决项，将未决项（校验器改动、跨项目技能、有丝分裂、结晶、解结晶）向上升级一层"]
        D_Ratify["外环主权决断：对照唯一前提检验操作者决断，核准拓扑、技能与校验器改动，更新 θₗ 并清理日志"]
        D_Local --> D_Esc --> D_Ratify
    end
    H_Out ==>|"按需读取日志指针"| D_Local
    D_Ratify ==>|"拓展运作视界并释出已被取代的日志"| H_In
    style S_Highway fill:#161b22,stroke:#58a6ff,stroke-width:1.5px,color:#58a6ff
    style S_Dynamic fill:#161b22,stroke:#a371f7,stroke-width:1.5px,color:#a371f7
    style H_In fill:#0d1117,stroke:#58a6ff,stroke-width:1px,color:#f0f6fc
    style H_Block fill:#0d1117,stroke:#a371f7,stroke-width:1px,color:#f0f6fc
    style H_Out fill:#0d1117,stroke:#58a6ff,stroke-width:1px,color:#f0f6fc
    style D_Local fill:#0d1117,stroke:#a371f7,stroke-width:1px,color:#f0f6fc
    style D_Esc fill:#0d1117,stroke:#d29922,stroke-width:1px,color:#f0f6fc
    style D_Ratify fill:#0d1117,stroke:#3fb950,stroke-width:1px,color:#f0f6fc
```

When mitosis and batching organize the network into nested loops—spanning leaf skill nodes, inner batch dispatchers, and the top-level pipeline—the backward `/recap` pass scales across depth without overwhelming higher layers by operating as a multi-layer residual escalation pyramid (`Inner Loop → Next Layer Up → Outer Loop`). At the completion of each inner loop or batch, a fresh local cold `/recap` context under `/ontological-clarity` reads that layer's disk logs on a need-to-know basis, resolves only locally derivable fixes to repository-tracked charters or non-verifier helpers that remain inside the supplied evaluation criteria (where versioned commits preserve an inspectable diff), and deletes settled inner workspaces (`open_issues = 0`) in place. Deterministic verification gates, outer evaluation criteria, unversioned cross-project skills—whose silent overwrite without a repository diff lets uninspected rules propagate across repositories, as [The Boundary of Refusal and the Imposition of Standards](../the-boundary-of-refusal-and-the-imposition-of-standards/) traces—and structural topology changes (mitosis, crystallization, and de-crystallization) stay untouched by unattended inner `/recap` and escalate as unresolved open issues (`open_issues > 0`) one layer up via a one-line `STATUS:` pointer to the parent layer's `/recap`. That parent layer resolves what is derivable within its wider supplied criteria and escalates again whenever a conflict exceeds its horizon or requires sovereign ratification, so routine operational friction is absorbed locally while verifier edits, cross-project skill updates, topology changes, and horizon-boundary conflicts reach the outer loop.

```mermaid
flowchart TD
    subgraph S_Highway["Artifact Identity Highway & O(1) Return: yₗ₊₁ = yₗ + F(yₗ, θₗ)"]
        direction TB
        H_In["Upstream Locked Artifact yₗ: Immutable disk file + verified sha256 (zero chat history)"]
        H_Block["Active Skill Residual Block F(yₗ, θₗ): Within-Step Forward Maker ⇄ Backward Cold Critic"]
        H_Out["Updated Artifact yₗ₊₁ + O(1) Return: 1-line STATUS: PASS|FAIL|HOLD to parent & need-to-know disk log"]
        H_In --> H_Block --> H_Out
    end
    subgraph S_Dynamic["Multi-Layer /recap Escalation Pyramid & Horizon Expansion (Δθₗ)"]
        direction TB
        D_Local["Inner-Layer Cold /recap: Reads logs on need-to-know basis & resolves tracked charter Δθₗ inside supplied criteria"]
        D_Esc["Residual Escalation Pyramid: Clears open_issues = 0 locally & escalates open_issues > 0 (verifier edits, cross-project skills, mitosis, crystallization, de-crystallization) one layer up"]
        D_Ratify["Outer-Loop Sovereign Resolution: Tests Operator call against /ontological-clarity, ratifies topology, skill & verifier edits, updates θₗ & deletes logs (rm -rf)"]
        D_Local --> D_Esc --> D_Ratify
    end
    H_Out ==>|"Need-to-know log pointer"| D_Local
    D_Ratify ==>|"Expanded operational horizon & superseded logs released"| H_In
    style S_Highway fill:#161b22,stroke:#58a6ff,stroke-width:1.5px,color:#58a6ff
    style S_Dynamic fill:#161b22,stroke:#a371f7,stroke-width:1.5px,color:#a371f7
    style H_In fill:#0d1117,stroke:#58a6ff,stroke-width:1px,color:#f0f6fc
    style H_Block fill:#0d1117,stroke:#a371f7,stroke-width:1px,color:#f0f6fc
    style H_Out fill:#0d1117,stroke:#58a6ff,stroke-width:1px,color:#f0f6fc
    style D_Local fill:#0d1117,stroke:#a371f7,stroke-width:1px,color:#f0f6fc
    style D_Esc fill:#0d1117,stroke:#d29922,stroke-width:1px,color:#f0f6fc
    style D_Ratify fill:#0d1117,stroke:#3fb950,stroke-width:1px,color:#f0f6fc
```

## 四、 留存主干与不可外包的源头 / 4. The Retained Highway and the Non-Transferable Origin

将全局反馈拆解为模块化的残差块，并借由多层 `/recap` 升级金字塔过滤结构性更新，既阐明了这一架构为何能在扩展时不陷入语境坍缩，也标定了它的边界所在。在任何局部前向-反向回路顺利闭合（`CONFIRMED`）且内层 `/recap` 结清（`open_issues = 0`）的已编译区段内，执行流无需人工微观干预，即可沿着制品主干穿过串联、并联与嵌套的技能块持续推进。在 `yₗ → yₗ₊₁` 运行期间将 `θₗ` 作为可寻址的版本保持固定，并在运行间隙回写更新 `Δθₗ`——内层 `/recap` 中对受代码库追踪章程的局部可推导精炼，以及经外环核准后的模块有丝分裂、闭合包络结晶、解结晶、跨项目技能更新或校验器更新——这一做法借由[持续学习作为表达与模拟](../continuous-learning-as-expression-and-simulation/)所追溯的显式相位分离，表达了人类的醒睡节律。然而，这种无人值守的执行既非自主协作，亦非从网络中涌现出的自我奠基心智。每一次生成者传递、冷批评者传递、调度器步骤与 `/recap` 传递都是一条前馈开链，唯有在启动这一运行框架的活生生的心智重入之处方能闭合为回路；如[多智能体协作的幻象](../the-illusion-of-multi-agent-collaboration/)所确立的，若无人类输入，技能网络本身并无独立变量，而是在其已编译的规则——即冻结为可执行残余的早期人类区分——之下作为动态马尔可夫网络展开；并且由于没有能够同意或拒绝变更的第一人称重绘位点，其章程、技能、模块拓扑与脚本（`θₗ`）皆是外化的痕迹残余，可被任何持有写入权限的进程直接覆写——出于这一结构性缘由，内层 `/recap` 传递仅在所供给的评估准则之内，对受代码库追踪的章程与非校验器辅助工具持有写入权限（版本提交会保留可供检视的变更差异），而将确定性校验项、未受版本追踪的跨项目技能与模块拓扑冻结在无人值守的内环修改之外，留待外环检视与核准。正如[判断的密度](../the-density-of-judgment/)所追溯的，将可预先给定的内部回路结晶，会在闭合边界成立期间缩短开放边界决策之间的日历间隔，并将更高杠杆的抉择浓缩到外围边界之上；而凭表面平静将回路冻结，则会累积滞后，且一旦扰动变动，便会在未改动的规则下产生发散的结果——由此显露失配并引出解结晶提议，而该步骤是否重新开放，仍以外环核准为条件。

Decomposing global feedback into modular residual blocks and filtering structural updates through a multi-layer `/recap` escalation pyramid clarifies both why the architecture scales without context collapse and where its boundary sits. Inside any compiled segment where local forward-backward loops close (`CONFIRMED`) and inner `/recap` passes settle (`open_issues = 0`), execution advances along the artifact highway across chained, parallel, and nested skill blocks without human micro-management. Holding `θₗ` fixed as an addressable version while `yₗ → yₗ₊₁` runs, and writing back updates `Δθₗ` between runs—locally derivable refinements to repository-tracked charters inside inner `/recap`, and module mitosis, closed-envelope crystallization, de-crystallization, cross-project skill updates, or verifier updates once ratified at the outer loop—expresses the human wake-sleep rhythm through the explicit phase separation that [Continuous Learning as Expression and Simulation](../continuous-learning-as-expression-and-simulation/) traces. Yet this unattended execution is neither autonomous collaboration nor a self-grounding mind emerging from the network. Every maker pass, cold-critic pass, dispatcher step, and `/recap` pass is an open feedforward chain that closes into a loop only where the living Mind that set the harness in motion re-enters; without human input, the skill network has no independent variable of its own and unfolds as a dynamic Markov network under its compiled rules, earlier human distinctions frozen into executable residue, as [The Illusion of Multi-Agent Collaboration](../the-illusion-of-multi-agent-collaboration/) establishes; and having no first-person locus of re-rendering that could consent to or refuse a change, its charters, skills, block topology, and scripts (`θₗ`) are externalized trace residue that any process holding write access can overwrite directly—the structural reason inner `/recap` passes hold write access only over repository-tracked charters and non-verifier helpers inside the supplied evaluation criteria where versioned commits preserve an inspectable diff, leaving deterministic verification checks, unversioned cross-project skills, and block topology frozen outside unattended inner-loop modification for outer-loop inspection and ratification. As [The Density of Judgment](../the-density-of-judgment/) traces, crystallizing a pre-specifiable inner loop shrinks the calendar interval between open boundary decisions and concentrates higher-leverage choices at the outer perimeter while the closed boundary holds, whereas freezing a loop on surface calm accumulates lag and yields diverging outcomes under the unchanged rule once disturbances shift—exposing the mismatch and surfacing a de-crystallization proposal while leaving whether that step re-opens conditional on outer-loop ratification.

无论在神经网络 ResNet 还是动态技能网络中，残差差值 `F(yₗ, θₗ)` 唯有相对于恒等主干上携行的参考状态 `yₗ` 才具备意义；而这条主干向后一直追溯至初始条件 `y₀`，向前则指向衡量一切反向信号的终端评估准则。制品主干跨越任意深度保存着初始切分的痕迹，但它并不发起 `y₀`；而当剩余未决问题（`open_issues > 0`）一路升级至需要人工决断的外环时，内环也无法自行裁决公理分歧（`HOLD`）。当人类操作者在外环给出判断以消解剩余问题时，该候选决断在刻入 `θₗ` 之前，会先对照 `/ontological-clarity` 与当前边缘接受逻辑一致性检验。尽管人类操作者握有最终决定权，将这一判断对照活的边缘加以检验，仍能在基底移动之前显露任何未言明的前提或偶发的矛盾；而一旦外环 `/recap` 刻入拓展后的视界并删去非边缘的日志痕迹，动态残差网络便以一步之内的融贯开启下一轮传递，不再将已被取代的日志作为多余的图像滞后向前携行。

In both a neural ResNet and a dynamic skill network, a residual differential `F(yₗ, θₗ)` has meaning only relative to the reference state `yₗ` carried on the identity highway, and that highway traces all the way back to the initial condition `y₀` and forward to the terminal evaluation criterion against which every backward signal is measured. The artifact highway preserves the trace of the initial cut across arbitrary depth; it does not originate `y₀`, nor can an inner loop adjudicate an axiomatic split (`HOLD`) when remaining open issues (`open_issues > 0`) escalate all the way to the outer loop where a human decision is required. When the human operator supplies that judgment call at the outer loop to resolve the remaining issues, the candidate resolution is first tested for logical consistency with `/ontological-clarity` and the current edge before being inscribed into `θₗ`. Even though the human operator holds the final say, testing the judgment call against the living edge surfaces any unstated premise or accidental contradiction before ground moves—and once the outer-loop `/recap` inscribes the expanded horizon and deletes the non-edge log traces, the dynamic residual network begins its next pass at one-step coherence without carrying the superseded logs forward as excess Image lag.

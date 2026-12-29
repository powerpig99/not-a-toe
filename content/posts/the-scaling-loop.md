# 规模化回路 / The Scaling Loop

*每一场规模之争都把一个旋钮定格为全部，而判断不断重画回路的边界 / Every scaling debate freezes one dial as judgment redraws the loop's bound*

当下关于人工智能的讨论，几乎总是从一个规模问题开始：模型有多少参数，预训练用了多少词元，数据与参数的最优比例是多少，推理成本如何重塑算力最优的前沿。这些问题各自考察的都是一个真实的局部机制。但它们都还没有点出这些局部机制在其中运转的循环：把既有的产物集压得更紧，以更高的分辨率重组出前所未有的构型，再由鲜活心智的判断决定哪些新构型重新汇入数据流。

Contemporary discussion of artificial intelligence almost invariably begins with a question about scale: how many parameters the model has, how many tokens went into pre-training, what the optimal ratio of data to parameters is, and how inference cost reshapes the compute-optimal frontier. Each of these questions examines a real local mechanism. None of them yet names the circulation in which those mechanisms operate: tighter compression of a given artifact set, higher-resolution recombination into configurations never seen before, and the judgments of living minds that decide which of those configurations re-enter the stream.

## 一、 向上扩展压缩既有的产物集 / 1. Scale-Up Compresses a Given Artifact Set

向上扩展是预训练的工作。它把现有的知识产物——文本、代码、测量与早先各轮验证过的成果——视为既定的语料，对其作层层递进的压缩。一代又一代的模型把同样的底层规律压得更紧、更全，残余的误差更少。经典的缩放定律文献几乎都在处理这一种操作。

Scale-up is the work of pre-training. It treats the existing collection of knowledge artifacts—texts, code, measurements, and the outcomes earlier rounds verified—as a given corpus and subjects that corpus to progressive compression. Successive generations of models pack the same underlying regularities more tightly, more completely, and with fewer residual errors. The classical scaling literature is almost entirely concerned with this operation.

Kaplan 等人（2020）拟合出一个指数，这个领域在此指数下让参数增长得比数据快。Hoffmann 等人（2022）随后修正了这种分配，表明算力最优的训练大约需要每个参数配二十个词元，两者应当同步增长。后来的工作把整个生命周期的推理成本也算进来，进一步细化了这幅图景：一旦模型要被调用数十亿次，深度过训练的较小模型反而更可取。混合专家架构又引入了一层区分：总参数量决定能容纳多少痕迹规律，激活参数与有效深度则决定模型在单次前向传递中能撑起多长的因果链。这些争论都还在向上扩展的范围之内。它们问的是如何最好地压缩一份给定的产物集，还没有问这份集合本身如何扩张。

Kaplan et al. (2020) fitted an exponent under which the field grew parameters faster than data. Hoffmann et al. (2022) later corrected the allocation, showing that compute-optimal training requires roughly twenty tokens per parameter and that the two should increase in tandem. Subsequent work refined the picture further by incorporating lifetime inference cost, revealing that heavily over-trained smaller models can be preferable once a model is called billions of times. Mixture-of-experts architectures introduced yet another distinction: total parameter count governs the volume of trace regularities that can be held, while activated parameters and effective depth govern the length of causal chains the model can sustain across a pass. All of these debates remain inside the scale-up regime. They ask how best to compress a given artifact set; they do not yet ask how the set itself expands.

正如[开放场域中的无损知识不自洽](../lossless-knowledge-of-an-open-field-is-incoherent/)从容量的一侧所追溯的，没有哪一份有限的记录，能把仍在进行的区分活动闭合起来。由于预测与压缩是在有限容量下运转的同一对偶，模型的权重始终只是当前产物集余留的一帧有损、受容量约束的快照，而非对开放场域的完整捕获。若把这一帧快照当作整个过程的上限，就把压缩的某一个瞬间冻结成了回路的边界；[层层皆是语境](../context-engineering-essay/)追溯的，正是同一种冻结如何披上语境工程的外衣。

As [Lossless Knowledge of an Open Field Is Incoherent](../lossless-knowledge-of-an-open-field-is-incoherent/) traces from the side of capacity, no finite registration can close a distinguishing activity that is still underway. Because prediction and compression are one dual operating under finite capacity, a model's weights are always a lossy, capacity-bound snapshot of residue from the current set rather than a completed capture of an open field. Taking that snapshot for the ceiling of the process freezes a single moment of compression as the bound of the loop, the same freeze that [Context All the Way Down](../context-engineering-essay/) traces in the dress of context engineering.

## 二、 向外扩展重组出前所未有的构型 / 2. Scale-Out Recombines into Artifacts That Never Appeared

当压缩后的表征进入后训练、长程强化学习与真实世界的交互压力之下，向外扩展便开始了。预训练权重中受控的有损性留下了生成余裕，使模型不再只是检索或插值，而是以更高的分辨率把碎片重新拼合，生成原始训练分布中从未出现过的候选构型。在通行做法中，这些新构型——合成数据、提纯的偏好信号、成功的环境轨迹与应用日志——经筛选留存后，重新注入数据管线。然而，遍历路径与路径末端的已验证成果各司其职：轨迹在搜寻解答时引导信用分配，而若把路径本身当作巩固目标留存下来，则会把某一次特定的遍历冻结进后续训练所要压缩的内容，这正是[睡眠与深度睡眠的双阶段持续学习](../two-phase-sleep-and-deep-sleep-continual-learning/)所追溯的边界。遍历路径在这一步完成后即予释出，继续向前传递的便是已验证的成果。正因为经过验证的内容重新汇入，产物集不再静止：每一次经过验证的重组，都在扩大那份集合——下一轮向上扩展要把它压得更紧，下一轮向外扩展要据以踏出新的轨迹。

Scale-out begins once the compressed representation is placed under the pressure of post-training, long-horizon reinforcement learning, and real-world interaction. Controlled lossiness in the pre-trained weights leaves the generative slack through which the model ceases merely retrieving or interpolating and instead reassembles fragments at higher resolution into candidate configurations that never appeared in the original training distribution. In current practice, those novel configurations—synthetic data, refined preference signals, successful environment trajectories, and application logs—are selectively retained and re-injected into the data pipeline. Yet a traversal path and the verified outcome at its end do different jobs: the trajectory guides credit assignment while a solution is being found, whereas keeping the path itself as the consolidation target freezes a particular traversal into what later training compresses, the boundary traced in [Two-Phase Sleep and Deep Sleep Continual Learning](../two-phase-sleep-and-deep-sleep-continual-learning/). Releasing the traversal path once its step is done leaves the verified outcomes to carry forward. Because what is verified re-enters, the artifact set ceases to be static: every verified recombination enlarges the collection that the next scale-up cycle will compress more tightly and that the next scale-out will walk fresh trajectories against.

两个过程构成相互咬合的反馈回路：更紧的压缩产出更干净的候选续写，改善后训练；更高分辨率的重组产出更丰富的产物，扩展接下来的预训练。[看似AI的强化学习，实为人类的自我强化学习](../self-rl-for-humans/)把因果坐标守得很清楚：合成数据并不是一条自己吞吃尾巴的蛇，而是经由人类的区分——选择、过滤、偏好、评估与目标的重新设计——不断重塑的外化痕迹余留。若把这片持续生成的场封存为一份固定存量，就落入了[数据是局部的，智能是分配的](../data-is-local-intelligence-is-allocated/)所追溯的那种冻结。当递归闭合于自身的内部准则——既无留存的人类数据，也无外部过滤——回路便会在所供给的坐标之内走向饱和或坍缩，这正是[折返的自我形象与模拟的上界](../the-folded-self-image-and-the-bound-of-simulation/)所追溯的模拟上界。

The two processes form interlocking feedback loops: tighter compression yields cleaner candidate continuations that improve post-training; higher-resolution recombination yields richer artifacts that expand subsequent pre-training. [What Looks Like RL for AIs Is Self-RL for Humans](../self-rl-for-humans/) keeps the causal locus clear: synthetic data is not an autonomous snake eating its own tail, but externalized trace residue continually reshaped by human distinctions—selection, filtering, preference, evaluation, and objective redesign. Sealing that continuously generated field into a fixed stock is the freeze traced in [Data Is Local, Intelligence Is Allocated](../data-is-local-intelligence-is-allocated/). When the recursion closes inside its own internal criteria—without retained human data or external filtering—the loop saturates or collapses within the coordinates supplied to it, the simulation bound traced in [The Folded Self-Image and the Bound of Simulation](../the-folded-self-image-and-the-bound-of-simulation/).

同一时期的一次实验让这份余裕变得可见。GLM-5.3 保持了与 GLM-5.2 相同的基座、架构与参数量，用一个月转动后训练这一个旋钮，投入长程环境与强化学习。收益随之显现。这次实验并没有把其他旋钮拧到尽头；它显示的是，这些旋钮不必同步拧动，而余裕就等在循环中被固定得最久的那个阶段里，也就是最后才被当作一枚独立旋钮来拧的那个阶段。

A contemporaneous experiment makes the slack visible. GLM-5.3 held the same base, architecture, and parameter counts as GLM-5.2, and turned the post-training dial for a month on long-horizon environments and reinforcement learning. The gains show. The experiment does not exhaust the other dials; it shows they need not be turned in lockstep, and that the slack waits in whichever phase of the circulation was held fixed longest, the last to be turned as a dial of its own.

## 三、 孤立持守一枚旋钮会把一个阶段冻结为整体 / 3. Holding a Dial in Isolation Freezes One Phase as the Whole

每一场技术争论，都把某个局部机制当成脱离循环的独立环节来考察。关于每参数词元比例或 Chinchilla 最优性的争论，处理的是压缩内部的效率。关于稀疏性、激活参数与总参数的争论，处理的是痕迹存储容量与多步推演深度之间的内部取舍。关于推理时算力或刻意过训练的讨论，处理的是部署的经济形态。即便是对后训练与长程强化学习的强调，虽然指出了一个此前未充分扩展的旋钮，也仍倾向于把这个旋钮当作独立变量，而不是一个持续循环系统中的一个阶段。在这个旋钮内部，把探索性轨迹当作永久目标留存下来、而不在这一步完成后将其释出，同样是把某一次遍历冻结成了边界。而在所有这些旋钮底下，还摆着一项共享的假设：在序列化表达上监督下一词元的延续，同时在推理时固定一张全局参数地图，致使每一步都从起点重新遍历不断增长的词元链。正如[固定地图与重复的行程](../the-fixed-map-and-the-repeated-trip/)所追溯的，语言的双重性让这条绕圈的路径得以闭合，而规模只是支付了它的结构性代价，并未将其消除；因此，在这一假设之内拧动任何一个旋钮，都只是以更快的速度跑完更多趟同样的重复行程。这项假设是由构建并使用这些模型的心智所选择的，并非语言使用本身所要求；把它当作必然要求，就把这些旋钮当前的形态冻结成了回路的边界。每一场讨论在它所选的框架内都成立，但那个框架本身，只是一个运动整体的一帧定格。把这样一块局部的天花板安放为进步的轨迹，就是[封闭的假设把复利挤成 S 曲线](../closed-assumptions-squeeze-compounding-into-s-curves/)所追溯的那种冻结。

Each technical debate holds one local mechanism as if it were independent of the circulation. Debates over tokens-per-parameter ratios or Chinchilla optimality address the internal efficiency of compression. Arguments about sparsity and activated versus total parameters address the internal trade-off between trace storage capacity and multi-step traversal depth. Discussions of inference-time compute or deliberate over-training address the economic shape of deployment. Even the emphasis on post-training and long-horizon reinforcement learning, while identifying a previously under-scaled dial, still tends to treat that dial as an independent variable rather than as one phase of a continuously circulating system. Within that dial, retaining exploratory trajectories as permanent targets rather than releasing them after their step freezes one traversal as the bound in the same way. And beneath all of those dials sits a shared assumption: supervising next-token continuation over serialized expressions while holding a global parameter map fixed at inference, so that every step re-traverses the growing token chain from the origin. As [The Fixed Map and the Repeated Trip](../the-fixed-map-and-the-repeated-trip/) traces, the duality of language lets that circular route close, and scale pays its structural costs rather than removing them, so turning any dial within the assumption runs more of the same repeated trip faster. The assumption is chosen by the minds that build and use the models, not required by language use; taking it as required freezes the current form of the dials as the bound of the loop. Each conversation holds within its chosen frame, yet that frame is only a single still of a moving whole. Installing such a local ceiling as the trajectory of progress is the freeze traced in [Closed Assumptions Squeeze Compounding into S-Curves](../closed-assumptions-squeeze-compounding-into-s-curves/).

## 四、 判断重画边界 / 4. Judgment Redraws the Bound

算力与架构只是回路之内的工具；重画回路边界的，是一个个具体心智有所取舍的判断。正是这些心智决定哪些新生成的构型经受得住与持续活动的接触而留存下来，哪些探索方向值得再投入算力，哪些偏好信号重新进入数据流。因为产物集的边界由活着的注意力而非任何封闭的算法划定，这个系统的边缘从来不会沉淀为一份完成了的清单。

Compute and architecture are instruments inside the loop. What redraws the loop's bound is the selective judgment of particular minds. Those minds decide which newly generated configurations survive contact with ongoing activity, which directions of exploration merit further compute, and which preference signals re-enter the data stream. Because the boundary of the artifact set is drawn by living attention rather than by any closed algorithm, the edges of the system never settle into a finished inventory.

在这里，[超越投射](../beyond-the-projection/)与[开放场域中的无损知识不自洽](../lossless-knowledge-of-an-open-field-is-incoherent/)揭示了其中的结构机制：向外扩展的探索与人类的判断如何彼此咬合，却又不坍缩到同一条轴线上。由于每一条显式的提示词、奖励量表或规则集，都是鲜活意图在有限容量下的有损投影，当多个正交要求被压缩进同一个窗口或同一条指令时，单个智能体沿着自身的词元轨迹向外扩展，便会形成一口认识论引力井：它要么把注意力收窄进轨迹盲区，要么在竞争拉力持续活跃之处稀释后续生成。然而，正如[机器智能作为人类智能的组合反馈回路](../machine-intelligence-as-the-combinatorial-feedback-loop-of-human-intelligence/)所追溯的，由于上下文窗口内部并无内在心智出面裁决冲突信号，调度智能体便可以沿正交的流线拆分超载的投影，并为每一条任务轨迹配对一个只接收任务语境的全新冷启动对等体，使每个窗口只承载与这一步相符的材料。在人类撰写的章程下，冷启动对等体的反例从任务智能体的轨迹外部进入：任务智能体没有需要防卫的留存自我形象，便据此修订磁盘上的产物；在全新的冷窗口中核验更新后的文件——那里没有先前的工作轨迹在加权混合中参与竞争——使局部盲区得以收敛，不会因层层叠加的覆盖指令稀释任务，而任何不可化约的死锁则被隔离并向上呈报。智能体可以大规模地调度、路由并穷尽有限投影，却无法统御回路本身。当某条流线撞上已加载指令无法落定的分歧——无论是给定规则将正交轴线压缩为矛盾、留下未决的选择，还是遇上模型所携带的约束，其信息层面的拒绝令既有材料原封不动——唯有作为统御者的人类持有尚未投射、具有极限分辨率的第一人称感知，能够在逻辑上向后退一步：在规则有所不及之处，拆开坍缩的轴线或给出前提；在所携约束令流线受阻之处，则对这一应用提出抗辩、换用另一个模型，或调整运行条件。每一次这样的人类选择，都重画了回路的条件——什么算作值得压缩的知识、什么算作值得放大的重组。正如[你的代码库即是记忆](../your-codebase-is-memory/)所追溯的，由于模型权重、语料库与智能体脚手架皆是早先区分留下的层叠残余，重画这道边界并不是把每一条中间轨迹都囤积成一座更沉重的货仓：就像一次训练运行只保留当前的活跃检查点，而不保留每一步已被取代的梯度更新，舍弃会话中暂时堆积的累赘，并就地重切当前的产物检查点，才能剪除死去的脚手架，使下一轮循环以更锐利的约束表面为条件。[心智的飞轮](../the-flywheel-of-the-mind/)追溯的正是这种转动：工具这道槽可以无止境地磨深，转动却从不因此转移到槽里。而从[生产、消费与心智的区分](../production-consumption-and-the-minds-distinction/)看，同一份语料，在封闭的框定下像一池有限的存量，在框定保持敞开时，却继续作为分化流淌下去。

```mermaid
flowchart TD
    subgraph S_Up["向上扩展阶段（受容量约束的压缩）"]
        direction TB
        A["当前产物集：文本、代码、测量与早先各轮验证过的成果"]
        U["预训练向上扩展：有限容量下更紧密的有损压缩"]
        W["模型权重：当前产物集余留的有限快照"]
        F["孤立旋钮的冻结：把单一快照或比例当作整个回路"]
        A --> U --> W
        W -.->|"过早闭合"| F
    end
    subgraph S_Out["向外扩展与辩证检验（有限投影）"]
        direction TB
        O["后训练与强化学习向外扩展：更高分辨率的痕迹重组"]
        M["正交拆分与冷启动对等审计：与任务一致的全新窗口"]
        D["被隔离的不可化约死锁：已加载指令无法落定的分歧"]
        O --> M --> D
    end
    subgraph S_Mind["统御心智（尚未投射的鲜活边缘）"]
        direction TB
        J["主权筛选与向后退一步：重切或给出前提、更换模型或调整条件，并决定什么算数"]
        R["重画的下一轮语料：在更新后的前提与选择下扩大的产物集"]
        J --> R
    end
    W ==>|"输入压缩后的表征"| O
    M ==>|"呈报经检验的新构型"| J
    D ==>|"向上呈报未决分歧"| J
    R ==>|"重新进入下一轮向上扩展"| A
    style S_Up fill:#161b22,stroke:#58a6ff,stroke-width:1.5px,color:#58a6ff
    style S_Out fill:#161b22,stroke:#a371f7,stroke-width:1.5px,color:#a371f7
    style S_Mind fill:#161b22,stroke:#3fb950,stroke-width:1.5px,color:#3fb950
    style A fill:#0d1117,stroke:#58a6ff,stroke-width:1px,color:#f0f6fc
    style U fill:#0d1117,stroke:#58a6ff,stroke-width:1px,color:#f0f6fc
    style W fill:#0d1117,stroke:#d29922,stroke-width:1px,color:#f0f6fc
    style F fill:#0d1117,stroke:#f85149,stroke-width:1px,color:#f0f6fc
    style O fill:#0d1117,stroke:#a371f7,stroke-width:1px,color:#f0f6fc
    style M fill:#0d1117,stroke:#58a6ff,stroke-width:1px,color:#f0f6fc
    style D fill:#0d1117,stroke:#d29922,stroke-width:1px,color:#f0f6fc
    style J fill:#0d1117,stroke:#3fb950,stroke-width:1px,color:#f0f6fc
    style R fill:#0d1117,stroke:#3fb950,stroke-width:1px,color:#f0f6fc
```

Here [Beyond the Projection](../beyond-the-projection/) and [Lossless Knowledge of an Open Field Is Incoherent](../lossless-knowledge-of-an-open-field-is-incoherent/) expose the structural mechanics of how scale-out exploration and human judgment interlock without collapsing onto a single axis. Because every explicit prompt, reward rubric, or rule set is a lossy, capacity-bound projection of lived intent, a single agent scaling out along its own token trajectory when orthogonal requirements are compressed into one window or instruction builds an epistemic gravity well: it narrows focus into trajectory blind spots or dilutes the continuation wherever competing pulls stay active. Yet because no inner mind adjudicates conflicting signals inside a context window, as [Machine Intelligence as the Combinatorial Feedback Loop of Human Intelligence](../machine-intelligence-as-the-combinatorial-feedback-loop-of-human-intelligence/) traces, an agentic dispatcher can split overloaded projections across orthogonal streamlines and pair each task trajectory with a fresh cold peer holding only the task context, so each window carries only material consistent with its step. Under charters people wrote, the cold peer's counterpoint enters from outside the task agent's trajectory: having no retained self-image to defend, the task agent revises the artifact on disk against it, and checking the updated file in a fresh cold window—where no prior working trajectory competes in a weighted mixture—lets local blind spots converge without stacked overrides diluting the task, while any irreducible deadlock is quarantined and escalated upward. Agents can dispatch, route, and exhaust finite projections at scale, but they cannot orchestrate the loop itself. When a streamline hits a split its loaded instructions cannot settle—whether the given rules compressed orthogonal axes into a contradiction, left a choice undecided, or met a carried model constraint whose informational refusal leaves existing materials untouched—only the human orchestrator holds the unprojected, limit-resolution first-person sensing to step backward logically: separating collapsed axes or supplying a premise where the rules fell short, and contesting the application, substituting another model, or changing operating terms where a carried constraint stalls the streamline. Every such act of human selection redraws the loop's conditions—what counts as knowledge worth compressing and what counts as recombination worth amplifying. As [Your Codebase Is Memory](../your-codebase-is-memory/) traces, because model weights, corpora, and agent scaffolds are stacked residues of prior distinctions, redrawing that bound is not warehousing every intermediate trajectory into a heavier heap: just as a training run keeps the live checkpoint rather than every superseded gradient step, discarding transient session drag and re-cutting the present artifact checkpoint in place prunes dead scaffolding so the next cycle conditions on a sharper constraint surface. [The Flywheel of the Mind](../the-flywheel-of-the-mind/) traces this turning: the tool is a groove that can be deepened without end, and the turn never passes into the groove. And as [Production, Consumption, and the Mind's Distinction](../production-consumption-and-the-minds-distinction/) shows, the corpus that appears as a finite pool under a closed register keeps differentiating whenever the register stays open.

```mermaid
flowchart TD
    subgraph S_Up["Scale-Up Phase (Capacity-Bound Compression)"]
        direction TB
        A["Current Artifact Set: Texts, code, measurements, and outcomes earlier rounds verified"]
        U["Pre-Training Scale-Up: Tighter lossy compression under finite capacity"]
        W["Model Weights: Finite snapshot of residue from the current set"]
        F["Isolated-Dial Freeze: Holding one snapshot or ratio as the whole loop"]
        A --> U --> W
        W -.->|"Premature closure"| F
    end
    subgraph S_Out["Scale-Out & Dialectical Verification (Finite Projections)"]
        direction TB
        O["Post-Training & RL Scale-Out: Higher-resolution recombination of traces"]
        M["Orthogonal Split & Cold Peer Audit: Fresh task-consistent windows"]
        D["Quarantined Irreducible Deadlock: Split loaded instructions cannot settle"]
        O --> M --> D
    end
    subgraph S_Mind["The Orchestrating Mind (Unprojected Living Edge)"]
        direction TB
        J["Sovereign Selection & Stepping Back: Re-cutting or supplying premises, changing model/terms, and choosing what counts"]
        R["Redrawn Next-Cycle Corpus: Expanded artifact set under updated premises and selections"]
        J --> R
    end
    W ==>|"Feeds compressed representation"| O
    M ==>|"Surfaces verified novel configurations"| J
    D ==>|"Escalates unsettled split"| J
    R ==>|"Re-enters next scale-up cycle"| A
    style S_Up fill:#161b22,stroke:#58a6ff,stroke-width:1.5px,color:#58a6ff
    style S_Out fill:#161b22,stroke:#a371f7,stroke-width:1.5px,color:#a371f7
    style S_Mind fill:#161b22,stroke:#3fb950,stroke-width:1.5px,color:#3fb950
    style A fill:#0d1117,stroke:#58a6ff,stroke-width:1px,color:#f0f6fc
    style U fill:#0d1117,stroke:#58a6ff,stroke-width:1px,color:#f0f6fc
    style W fill:#0d1117,stroke:#d29922,stroke-width:1px,color:#f0f6fc
    style F fill:#0d1117,stroke:#f85149,stroke-width:1px,color:#f0f6fc
    style O fill:#0d1117,stroke:#a371f7,stroke-width:1px,color:#f0f6fc
    style M fill:#0d1117,stroke:#58a6ff,stroke-width:1px,color:#f0f6fc
    style D fill:#0d1117,stroke:#d29922,stroke-width:1px,color:#f0f6fc
    style J fill:#0d1117,stroke:#3fb950,stroke-width:1px,color:#f0f6fc
    style R fill:#0d1117,stroke:#3fb950,stroke-width:1px,color:#f0f6fc
```

由此得到的，是一个多层次、没有终点的循环。产物集没有封闭的清单，因为下一次选择会重画边界。任何一个时刻的技术争论——无论聚焦于参数增长、数据比例、稀疏性、推理成本还是后训练配方——照亮的都是一个持续运动的整体之内的局部机制。维持这个整体、并不断重新界定它的，是在掌舵边缘处一个个具体心智的判断。

The result is a multi-level, open-ended circulation. The artifact set has no closed inventory, because the next selection redraws the bound. The technical debates of any given moment—whether focused on parameter growth, data ratios, sparsity, inference cost, or post-training recipes—illuminate local mechanisms inside a continuously moving whole. The whole itself is sustained and continually redefined by the judgments of particular minds at the edge that steers.

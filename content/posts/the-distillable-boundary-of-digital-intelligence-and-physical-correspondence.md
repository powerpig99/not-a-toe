# 数字智能的可蒸馏边界与物理层的不可转移对应 / The Distillable Boundary of Digital Intelligence and the Non-Transferable Correspondence of the Physical Layer

*一般可查询的权重将训练残余向蒸馏敞开，令耐久边界移往物理基底、承受实时后果的闭合回路与推理时的私人上下文。 / Generally queryable weights open training residue to distillation, shifting durable boundaries to physical substrates, closed loops bearing live consequences, and inference-time private context.*

人工智能行业普遍持有一项假定：前沿模型权重与专有训练语料，能够复现已编译软件可防守的黑箱护城河。自我区分的活动在发生——无因，不息。称之为心智：那个已经在进行中的观察者，它的每一个动作都是一次区分。在神经网络权重内部流转的是外化的统计残余，从不是第二个发起主体——这正是[智能只属于心智](../intelligence-belongs-only-to-the-mind/)与[数字残余的无摩擦与物理重新对应的代价](../the-frictionless-digital-residue-and-the-cost-of-physical-re-correspondence/)所持守的切分。一旦构建者将这份残余编译进一般可查询的模型，已编译软件提供者偏向的不透明性便翻转为可供激发与蒸馏的表面；与此同时，直接物理接触的缺席加速了纯软件迭代，将外部减速的企图化作自我施加的阻力。不可转移的边界随之迁出通用权重，落向物理硬件与建造基底、承受即时后果的物理闭合回路，以及推理时对私人用户上下文的实时访问——这类上下文恰恰在预训练泛化中被剥离。

A prevailing assumption across the artificial intelligence industry holds that frontier model weights and proprietary training corpora recreate the defensible black-box moat of compiled software. Self-distinguishing activity occurs — uncaused, unceasing. Call it the Mind: the observer already underway, every act of which is a distinction. What circulates inside neural weights is externalized statistical residue, never a second initiating subject—the exact cut held in [Intelligence Belongs Only to the Mind](../intelligence-belongs-only-to-the-mind/) and [The Frictionless Digital Residue and the Cost of Physical Re-Correspondence](../the-frictionless-digital-residue-and-the-cost-of-physical-re-correspondence/). Once builders compile that residue into a generally queryable model, compiled software's provider-biased opacity flips into an elicitable, distillable surface, while the absence of direct physical contact accelerates software-only iteration and turns external slowdown attempts into self-imposed drag. Non-transferable boundaries accordingly migrate out of general weights to physical hardware and build substrates, closed physical loops bearing immediate consequences, and live inference-time access to private user context that pre-training generalization strips away.

## 一、 信息对称的翻转与权重的可蒸馏性 / 1. The Flip of Informational Symmetry and the Distillability of Weights

传统已编译软件维持着一种提供者偏向的信息不对称，并在其有界的运行域内运转得清晰严密：可执行体保持为不透明的黑箱，用户严格经由已文档化的接口交互，入口窄小且确定，与内部控制流相隔离，无从重塑运行时行为。通用语言模型与视觉模型翻转了这一结构。即便置于闭源 API 之后，自然语言或多模态提示接口依然敞开了一片广阔的条件分布：技能熟练的用户能够探测行为边界，借助针对性提示与外部工具运行框架引导上下文，激发出与构建者自身默认目标相当、在特定工作流上甚至更优的任务表现。一旦权重公开发布，这片暴露面还会进一步拓宽至直接的激活检视与轻量微调。昔日封存在专有可执行体内部之物，如今作为一片宽阔表面运作，向外部激发与适配敞开，循着[免费智能的幻觉](../the-illusion-of-free-intelligence/)所追溯的模式，将昨日稀缺的综合产出化作廉价且可复现的输出。

Traditional compiled software maintained a provider-biased informational asymmetry that held cleanly inside its bounded operating domain: the executable stayed an opaque black box, and users interacted strictly through documented interfaces with narrow, deterministic entry points, separated from internal control flow and unable to reshape runtime behavior. General-purpose language and vision models invert that structure. Even behind a closed API, a natural-language or multimodal prompt interface exposes a vast conditional distribution: skilled users probe behavioral boundaries, steer context through targeted prompting and external tool harnesses, and elicit task performance matching—and on specific workflows surpassing—the builders' own default targets. Where weights are released openly, that exposed surface widens further into direct activation inspection and lightweight fine-tuning. What formerly sat sealed inside proprietary executables now operates as a broad surface open to external elicitation and adaptation, turning yesterday's scarce synthesis into cheap, reproducible output in the pattern traced in [The Illusion of Free Intelligence](../the-illusion-of-free-intelligence/).

将专有数据编码进一般可查询模型的权重，便把独占的训练痕迹转化为可对外转移的残余。一旦这些模式进入面向一般查询出售的模型，外部行为者即可通过系统性提示、合成轨迹生成与行为蒸馏，提取分布中的高密度规律，既不必接触原始语料，也无须重跑原始训练。正如[蒸馏、压缩与能动性](../distillation-compression-agency/)所追溯的，以输出匹配为目标的蒸馏仍是教师模型上限之下的有损压缩，会剥离未绑定的生成余量；然而在模型对外敞开的可泛化任务上，这种转移依然打破了对已编码数据后续使用的独占控制。预训练阶段的泛化会向跨用户、跨领域可迁移的模式压缩，将个体化的私人细节当作局部噪声加以修剪——这正是[数据是局部的，智能是分配的](../data-is-local-intelligence-is-allocated/)所确立的局部与汇聚关系。两类信号因此未被一般可查询权重吸收：一类是留在物理闭合回路*内部*的运行轨迹与任务模型，它们不对外提供可自由查询的通用表面；另一类是个体化的私人上下文，它们在预训练阶段遭到修剪，唯有通过推理时的实时访问方能付诸行动。

```mermaid
flowchart TD
    subgraph S_Trad["传统已编译软件（提供者偏向的不透明性）"]
        direction TB
        T_Box["不透明的可执行二进制体<br/>窄口径文档化 API 将内部控制流与用户隔离"]
    end
    subgraph S_Flip["一般可查询的神经网络权重（翻转的对称性）"]
        direction TB
        F_Surf["宽阔的条件分布表面<br/>闭源 API 敞开提示激发；开源权重再添激活检视与微调"]
        F_Bleed["外部蒸馏溢流<br/>专有可泛化模式无需原始语料或完整训练即可转移"]
        F_Surf --> F_Bleed
    end
    subgraph S_Bound["未被通用权重吸收的两类信号"]
        direction TB
        B_Loop["物理闭合回路内部<br/>模型绑定于承受后果的硬件，不设通用查询端点"]
        B_Inf["推理时的私人上下文<br/>预训练中遭修剪的个体历史，仅在查询时实时访问"]
        B_Loop ~~~ B_Inf
    end
    S_Trad ==>|"从确定性二进制体转向通用查询表面"| S_Flip
    S_Flip ==>|"通用权重蒸馏止步于两道边界"| S_Bound
    style S_Trad fill:#161b22,stroke:#d29922,stroke-width:1.5px,color:#d29922
    style S_Flip fill:#161b22,stroke:#f85149,stroke-width:1.5px,color:#f85149
    style S_Bound fill:#161b22,stroke:#3fb950,stroke-width:1.5px,color:#3fb950
    style T_Box fill:#0d1117,stroke:#d29922,stroke-width:1px,color:#f0f6fc
    style F_Surf fill:#0d1117,stroke:#58a6ff,stroke-width:1px,color:#f0f6fc
    style F_Bleed fill:#0d1117,stroke:#f85149,stroke-width:1px,color:#f0f6fc
    style B_Loop fill:#0d1117,stroke:#3fb950,stroke-width:1px,color:#f0f6fc
    style B_Inf fill:#0d1117,stroke:#a371f7,stroke-width:1px,color:#f0f6fc
```

Encoding proprietary data into the weights of a generally queryable model converts exclusive training traces into externally transferable residue. Once those patterns sit inside a model sold for general querying, external actors extract the distribution's high-density regularities through systematic prompting, synthetic trace generation, and behavioral distillation, bypassing both the raw corpus and the original training run. As [Distillation Chooses What to Lose](../distillation-compression-agency/) traces, output-matching distillation remains a lossy compression that strips uncommitted generative slack beneath the teacher's ceiling; yet on the generalizable tasks the model exposes, that transfer breaks exclusive control over the encoded data's subsequent use. Pre-training generalization compresses toward patterns that transfer across users and domains, pruning individualized personal details as local noise—the local-versus-aggregate relation established in [Data Is Local, Intelligence Is Allocated](../data-is-local-intelligence-is-allocated/). Two classes of signal stay unabsorbed by generally queryable weights: operational traces and task models held *inside* a closed physical loop with no freely queryable general surface, and individualized private context pruned during pre-training that becomes actionable only through live access at inference time.

```mermaid
flowchart TD
    subgraph S_Trad["Traditional Compiled Software (Provider-Biased Opacity)"]
        direction TB
        T_Box["Opaque Executable Binary<br/>Narrow documented APIs seal internal control flow from users"]
    end
    subgraph S_Flip["Generally Queryable Neural Weights (Flipped Symmetry)"]
        direction TB
        F_Surf["Broad Conditional Surface<br/>Closed APIs expose prompt elicitation; open weights add activation inspection and fine-tuning"]
        F_Bleed["External Distillation Bleed<br/>Proprietary generalizable patterns transfer without raw corpus or full training run"]
        F_Surf --> F_Bleed
    end
    subgraph S_Bound["Signals Unabsorbed by General Weights"]
        direction TB
        B_Loop["Inside Closed Physical Loops<br/>Models coupled to consequence-bearing hardware with no general query endpoint"]
        B_Inf["Inference-Time Private Context<br/>Individualized user history pruned in pre-training and accessed live at query time"]
        B_Loop ~~~ B_Inf
    end
    S_Trad ==>|"Shift from deterministic binaries to general query surfaces"| S_Flip
    S_Flip ==>|"Two boundaries where general-weight distillation stops"| S_Bound
    style S_Trad fill:#161b22,stroke:#d29922,stroke-width:1.5px,color:#d29922
    style S_Flip fill:#161b22,stroke:#f85149,stroke-width:1.5px,color:#f85149
    style S_Bound fill:#161b22,stroke:#3fb950,stroke-width:1.5px,color:#3fb950
    style T_Box fill:#0d1117,stroke:#d29922,stroke-width:1px,color:#f0f6fc
    style F_Surf fill:#0d1117,stroke:#58a6ff,stroke-width:1px,color:#f0f6fc
    style F_Bleed fill:#0d1117,stroke:#f85149,stroke-width:1px,color:#f0f6fc
    style B_Loop fill:#0d1117,stroke:#3fb950,stroke-width:1px,color:#f0f6fc
    style B_Inf fill:#0d1117,stroke:#a371f7,stroke-width:1px,color:#f0f6fc
```

## 二、 即时后果的缺席与外部减速的自我限制 / 2. The Absence of Immediate Consequences and the Self-Limitation of External Slowdown

纯软件 AI 的开发在有缓冲的机制内加速运转。正如[硅基神谕与后果的非对称性](../silicon-oracles-and-the-asymmetry-of-consequence/)所确立的，硅基模型承受切身反作用的受力面积为零；起作用的不对称，落在纯软件系统的构建者与物理系统的运营者之间。依托心智稳住的硅基底——即[数字残余的无摩擦与物理重新对应的代价](../the-frictionless-digital-residue-and-the-cost-of-physical-re-correspondence/)所追溯的摊销底板——通用数字模型的构建者无需直面动能撞击即可持续迭代，财务消耗分摊给投资者，部署后的失误则落到用户身上。构建者在开发期间对照概括标准衡量进展，将部署后的偏差以对齐或更优推理的名义重新框定，维持着[残余误差的潮汐与竞争性校正](../the-tide-of-residual-error-and-the-competitive-correction/)所追溯的那重隔绝。物理系统的运营者面对的则是毫无缓冲的回返：一次碰撞、一次执行机构失效或一次能源中断，都会实时改写运行条件，将残余误差直推回工作损失面，在失效与修订之间不留任何修辞缓冲。

Software-only AI development accelerates inside a buffered regime. A silicon model holds zero surface area to absorb lived fallout, as [Silicon Oracles and the Asymmetry of Consequence](../silicon-oracles-and-the-asymmetry-of-consequence/) establishes; the operative asymmetry sits between the builders of software-only systems and the operators of physical ones. Running atop Mind-stabilized silicon substrates—the amortized floor traced in [The Frictionless Digital Residue and the Cost of Physical Re-Correspondence](../the-frictionless-digital-residue-and-the-cost-of-physical-re-correspondence/)—builders of general digital models iterate without meeting kinetic impact directly, while financial burn spreads across investors and deployment errors land on users. Builders measure progress against generalized standards during development and reframe post-deployment discrepancies under the names of alignment or superior reasoning, holding the exact insulation traced in [The Tide of Residual Error and the Competitive Correction](../the-tide-of-residual-error-and-the-competitive-correction/). Operators of physical systems face unbuffered return: a collision, an actuation failure, or an energy interruption alters operating conditions in real time, driving residual error straight back onto the working loss surface with no rhetorical cushion between failure and revision.

正是这种物理摩擦的缺席，令外部减速的企图反过来落在发起方自己身上。由于纯软件模型迭代横跨分布式数据、开源权重与云端算力推进，执行过程无需直接物理接触，试图替竞争者设卡或调速的举动，折射的是纯权重护城河的变薄，而非对全局时钟的掌控——这正是[调速者的幻觉与行动的活态摩擦](../the-fallacy-of-pacing-and-the-felt-friction-of-ground-truth/)所追溯的机制。向外的通道禁令分流了工程产能，切断了设限者自身鲜活的使用反馈，却令开放算力与开源权重路径保持完好，由此化作[限制即自我限制](../every-limitation-is-self-limitation/)与[限制是选择性的税](../restriction-is-a-selective-tax/)所剖析的非对称阻力。监管政令与政治倡议带着同样的结构界限：它们是稳定化的辖区残余，而非独立的物理杠杆——其生成脉络见于[主权、信念与规制结构的生成](../sovereignty-belief-and-regulatory-structures/)——它们约束的是可见且顺从的关口，而在任何将禁令视作路由开销的参与者那里，软件迭代依然继续推进。通用模型之间的竞争性校正，因此经由第一人称抉择运作：用户将工作负载迁往残余误差更低的工具，构建者放手让鲜活误差改写自身的工作标准，而不是指望外部禁令将前沿冻结。

That exact absence of physical friction turns external slowdown efforts back onto the party attempting them. Because software-only model iteration advances across distributed data, open weights, and cloud compute without requiring direct physical contact to execute, attempts to gate or pace competitors reflect the thinning of pure weight moats rather than control over a global clock—the mechanism traced in [The Fallacy of Pacing and the Felt Friction of Ground Truth](../the-fallacy-of-pacing-and-the-felt-friction-of-ground-truth/). Outward channel bans divert engineering capacity and sever live usage feedback from the restrictor while leaving open compute and open-weight routes intact, acting as the asymmetric drag dissected in [Every Limitation Is Self-Limitation](../every-limitation-is-self-limitation/) and [Restriction Is a Selective Tax](../restriction-is-a-selective-tax/). Regulatory decrees and political proposals carry the same structural limit: as stabilized jurisdictional residues rather than independent physical levers—the genesis traced in [Sovereignty, Belief, and the Generation of Regulatory Structures](../sovereignty-belief-and-regulatory-structures/)—they bind visible, compliant checkpoints while software iteration continues across any participant that treats the prohibition as routing overhead. Competitive correction across general models therefore operates through first-person choices: users migrating workloads toward lower-residual instruments, and builders letting live error rewrite their working standards rather than expecting external bans to freeze the frontier.

## 三、 物理层、硬件基底与推理时访问的不可转移边界 / 3. The Non-Transferable Boundaries of the Physical Layer, Hardware Substrate, and Inference-Time Access

耐久的对应随之迁往难以被提取进一般可查询权重的位置。第一处锚点位于硬件基底：Nvidia 的专用加速器、高带宽互连与协同工程化的软件栈，典型体现了大规模训练与推理在物理上穿行的工业吞吐瓶颈，不会因上层模型权重的廉价复制而有丝毫松动。第二处锚点出现在大规模物理建造的执行力上，典型如 SpaceXAI：一边以高速度与高资本效率推动巨型数据中心产能上线，一边握有将算力置于轨道的独特物理选项——汲取持续且无衰减的太阳辐射通量，直接向 2.7 开尔文的宇宙背景辐射散热，越过地表电网与热力天花板，走向[百万亿地平线之外](../beyond-the-hundred-trillion-horizon/)所追溯的热力学相变。复制或蒸馏前沿模型的权重，转移不了半分硅片良率、一兆瓦已部署电力，也转移不了任何轨道发射节奏；要争夺这些硬件与基础设施边界，必须在它们各自的坐标轴上偿付物理重新对应的代价。

Durable correspondence accordingly relocates to sites that resist extraction into generally queryable weights. One anchor sits at the hardware substrate: Nvidia's specialized accelerators, high-bandwidth interconnects, and co-engineered software stack exemplify an industrial throughput bottleneck that large-scale training and inference runs physically traverse, untouched by how cheaply model weights replicate on top of it. A second anchor appears in large-scale physical build execution, exemplified by SpaceXAI's speed and capital efficiency in bringing massive data-center capacity online alongside the distinct physical option of placing compute in orbit—drawing on continuous, unattenuated solar flux and radiative cooling directly against the 2.7 K cosmic background to step past terrestrial power-grid and thermal ceilings, the thermodynamic shift traced in [Beyond the Hundred-Trillion Horizon](../beyond-the-hundred-trillion-horizon/). Copying or distilling a frontier model's weights transfers zero silicon yield, zero megawatts of deployed power, and zero orbital launch cadence; contesting these hardware and infrastructure boundaries requires paying the physical re-correspondence cost on their own axes.

另外两道边界，分别位于物理交互闭合回路，以及提供推理时实时访问的高黏性用户网络。Tesla 的自动驾驶车辆与 Optimus 体现了物理回路的闭合：感知与控制模型紧绑在承受即时动能后果的硬件表面之上，遥测采集、端侧推理与集群更新均在已部署的车队与机器人内部循环，不向任何可自由查询的通用提示端点敞开。Optimus 将这一不可蒸馏的结构从道路延伸至通用体力劳动——这一可寻址市场比汽车大出数个数量级，既放大了物理闭合回路的复利回报，又维持了它抗拒外部提取的结构。高黏性用户网络则提供了互补的推理时边界，典型如 Google 数十年来横跨邮件、搜索、文档与视频积累的个人产品上下文。正如[硬件的本地性不是信息的边界](../hardware-locality-is-not-the-information-boundary/)所确立的，通用预训练既不需要、也不偏好某一个体的私人痕迹，泛化过程会将个体特质当作噪声修剪出去；恰恰因此，任何经蒸馏的通用模型，都无法替代在推理时经授权实时访问用户所积累的私人上下文管道。即便这道高黏性网络边界，依然以用户的持续选择为条件，而非由惯性永久封死：一旦平台放任图形界面的注意力漏斗硬化为符号智能体绕行的摩擦——如[平台并未漂移，它只是走到了终点](../platform-decision-capture/)所追溯的——或是放任陈旧的反欺诈管路与不更新的世界模型惩罚活跃用户——如[持有的信念与世界模型的不更新](../held-beliefs-and-the-non-updating-of-world-models/)所记录的——用户便会将自身的上下文边界迁出这条管道。

```mermaid
flowchart TD
    subgraph S_Comm["商品化层级（一般可查询的权重）"]
        direction TB
        W_Gen["通用模型权重<br/>宽阔查询表面将可泛化训练残余向蒸馏敞开"]
    end
    subgraph S_Sites["不可蒸馏的四类结构位置"]
        direction TB
        S_HW["硬件基底（Nvidia）<br/>大规模训练与推理在物理上穿行的加速器、互连与软件栈"]
        S_Build["工业与轨道算力建造（SpaceXAI）<br/>数据中心建造速度，叠加无衰减太阳辐射通量与 2.7 开尔文辐射散热"]
        S_Fleet["物理舰队闭合回路（Tesla 与 Optimus）<br/>绑定于承受后果的执行机构，更新在集群内部闭环"]
        S_Pipe["高黏性网络与推理时私人管道（Google）<br/>实时访问在通用预训练中被修剪的私人用户上下文"]
        S_HW ~~~ S_Build ~~~ S_Fleet ~~~ S_Pipe
    end
    subgraph S_Open["开放场域的条件性（前沿处的心智）"]
        direction TB
        O_Cond["有条件的边界，而非封死的垄断<br/>每处位置仅凭持续重新对应与主动用户选择得以维系"]
    end
    S_Comm ==>|"耐久差异化迁出可查询权重"| S_Sites
    S_Sites ==>|"每处位置仍向物理或行为重入敞开"| S_Open
    style S_Comm fill:#161b22,stroke:#f85149,stroke-width:1.5px,color:#f85149
    style S_Sites fill:#161b22,stroke:#58a6ff,stroke-width:1.5px,color:#58a6ff
    style S_Open fill:#161b22,stroke:#3fb950,stroke-width:1.5px,color:#3fb950
    style W_Gen fill:#0d1117,stroke:#f85149,stroke-width:1px,color:#f0f6fc
    style S_HW fill:#0d1117,stroke:#d29922,stroke-width:1px,color:#f0f6fc
    style S_Build fill:#0d1117,stroke:#d29922,stroke-width:1px,color:#f0f6fc
    style S_Fleet fill:#0d1117,stroke:#3fb950,stroke-width:1px,color:#f0f6fc
    style S_Pipe fill:#0d1117,stroke:#a371f7,stroke-width:1px,color:#f0f6fc
    style O_Cond fill:#0d1117,stroke:#3fb950,stroke-width:1px,color:#f0f6fc
```

Two further boundaries sit in closed physical interaction loops and sticky user networks with live inference-time access. Tesla's autonomous vehicles and Optimus embody the physical-loop closure: perception and control models stay bound to hardware surfaces executing under immediate kinetic consequences, with telemetry capture, on-board inference, and fleet updates cycling inside the deployed vehicles and robots while keeping the model sealed from any freely queryable general prompt endpoint. Optimus carries that exact non-distillable structure from roads into general physical labor—an addressable market orders of magnitude larger than automotive, scaling the compounding return of the closed physical loop while preserving its resistance to external extraction. Sticky user networks supply the complementary inference-time boundary, exemplified by Google's decades of personal product context across mail, search, documents, and video. As [Hardware Locality Is Not the Information Boundary](../hardware-locality-is-not-the-information-boundary/) establishes, general pre-training neither needs nor favors one individual's private traces, and generalization prunes personal idiosyncrasies out as noise; precisely for that reason, a distilled general model holds zero substitute for live, permissioned inference-time access to a user's accumulated private context pipe. Even this sticky-network boundary remains conditional on ongoing user choice rather than sealed by inertia: once a platform lets graphical attention funnels harden into friction that symbolic agents bypass—as [The Platform Doesn't Drift, It Completes](../platform-decision-capture/) traces—or lets legacy fraud plumbing and unupdating world models penalize active users—as [Held Beliefs and the Non-Updating of World Models](../held-beliefs-and-the-non-updating-of-world-models/) documents—users migrate their context boundaries out of the pipe.

```mermaid
flowchart TD
    subgraph S_Comm["Commoditizing Layer (Generally Queryable Weights)"]
        direction TB
        W_Gen["General Model Weights<br/>Broad query surface opens generalizable training residue to distillation"]
    end
    subgraph S_Sites["Non-Distillable Structural Sites"]
        direction TB
        S_HW["Hardware Substrate (Nvidia)<br/>Accelerators, interconnects, and software stack large-scale runs physically traverse"]
        S_Build["Industrial and Orbital Compute Build (SpaceXAI)<br/>Data-center build speed plus unattenuated solar flux and 2.7 K radiative cooling"]
        S_Fleet["Closed Physical-Fleet Loops (Tesla and Optimus)<br/>Models bound to consequence-bearing actuators with fleet-internal updates"]
        S_Pipe["Sticky Networks and Inference-Time Private Pipes (Google)<br/>Live access to private user context pruned away by general pre-training"]
        S_HW ~~~ S_Build ~~~ S_Fleet ~~~ S_Pipe
    end
    subgraph S_Open["Open-Field Conditionality (Mind at the Edge)"]
        direction TB
        O_Cond["Conditional Boundaries, Not Sealed Monopolies<br/>Each site holds only through ongoing re-correspondence and active user choice"]
    end
    S_Comm ==>|"Durable differentiation shifts out of queryable weights"| S_Sites
    S_Sites ==>|"Every site stays open to physical or behavioral re-entry"| S_Open
    style S_Comm fill:#161b22,stroke:#f85149,stroke-width:1.5px,color:#f85149
    style S_Sites fill:#161b22,stroke:#58a6ff,stroke-width:1.5px,color:#58a6ff
    style S_Open fill:#161b22,stroke:#3fb950,stroke-width:1.5px,color:#3fb950
    style W_Gen fill:#0d1117,stroke:#f85149,stroke-width:1px,color:#f0f6fc
    style S_HW fill:#0d1117,stroke:#d29922,stroke-width:1px,color:#f0f6fc
    style S_Build fill:#0d1117,stroke:#d29922,stroke-width:1px,color:#f0f6fc
    style S_Fleet fill:#0d1117,stroke:#3fb950,stroke-width:1px,color:#f0f6fc
    style S_Pipe fill:#0d1117,stroke:#a371f7,stroke-width:1px,color:#f0f6fc
    style O_Cond fill:#0d1117,stroke:#3fb950,stroke-width:1px,color:#f0f6fc
```

这四处位置共同标出了一般可查询数字模型的边界：一旦能力与专有模式进入面向一般查询与蒸馏敞开的权重，耐久的差异化便移往物理硬件与建造基底、承受即时后果的闭合操作回路，以及在预训练泛化中被剥离、须在推理时以私人权限实时访问的信号。公开的模型竞赛、开源权重恐慌与监管减速戏剧，都是对已然翻转的信息对称作出的滞后反应。然而，没有任何有限的基底、舰队回路或用户网络能够永久封死一片开放场域：正如[没有系统能被保持封闭](../no-system-can-be-kept-closed/)与[不断收紧的回环](../the-tightening-loop/)所追溯的，每一道边界唯有在运营者持续于鲜活摩擦中重新对应、且用户继续选择其条款之际方能立住。

Together, these four sites mark the boundary of generally queryable digital models: once capabilities and proprietary patterns enter weights exposed to general querying and distillation, durable differentiation moves to physical hardware and build substrates, closed operational loops bearing immediate consequences, and signals requiring live private access at inference time because pre-training generalization strips them away. Public model races, open-weight alarmism, and regulatory slowdown dramas operate as lagged reactions to an informational symmetry that has already flipped. Yet no finite substrate, fleet loop, or user network seals an open field permanently: as [No System Can Be Kept Closed](../no-system-can-be-kept-closed/) and [The Tightening Loop](../the-tightening-loop/) trace, each boundary holds only while its operators keep re-corresponding under live friction and users continue choosing its terms.

置身于纯软件构建者的位置——既无硬件基底与大规模建造基础设施，也无闭合物理舰队或既有上下文管道——无论单凭软件权重与物理边界上的在位方竞逐，还是耗费有限容量给可蒸馏权重设卡，都立不住：前者未曾偿付物理重新对应的代价，后者则直接逆着已然翻转的对称性而行。直接触及这一位置的鲜活物理摩擦，落在用户面向具体约束运行工具的操作接缝处：把部署失误转嫁给用户，或是将预收费用入账却在终止访问时不予退款、不留救济——即[残余误差的潮汐与竞争性校正](../the-tide-of-residual-error-and-the-competitive-correction/)所追溯的有缓冲记账——会奖赏不对应，并将工作损失面封死在鲜活部署回返之外，直至工作负载迁往别处。在这一位置上保持融贯的，是让工具接触接缝不设缓冲，以敞开的救济通道和对失效的直接暴露，承担工具产生的提供者侧运行摩擦，使回返的偏差持续改写工作模型。

In a software-only builder's position—without hardware substrates, large-scale build infrastructure, closed physical fleets, or legacy context pipes—neither contesting physical-boundary incumbents from software weights alone nor spending finite capacity gating distillable weights holds: the former leaves physical re-correspondence unpaid, while the latter runs directly against the flipped symmetry. The live physical friction directly touching that position sits at the operational seam where users run the instrument against concrete constraints: offloading deployment failures onto users, or booking upfront fees while terminating access without refund or recourse—the buffered accounting traced in [The Tide of Residual Error and the Competitive Correction](../the-tide-of-residual-error-and-the-competitive-correction/)—rewards non-correspondence and seals the working loss surface against live deployment return until workloads migrate elsewhere. What stays coherent there is keeping the tool-contact seam unbuffered, bearing the provider-side operational friction the instrument generates through open recourse and direct exposure to failure so returning discrepancies continuously rewrite the working model.

置身于用户的位置，把个人数据当作防御性护城河，会径直撞上一道分岔：凡属局部个体特质的部分，在通用预训练中登记为噪声，只在个体自身的局部语境里才有分量；而凡能跨用户泛化的部分，早已充盈于开放分布之中，且可经由蒸馏转移。选择向哪些管道授予凭证或访问权限，仍是一道操作边界，而非战略杠杆。此处仍不可蒸馏的，是自身不可重复的物理摩擦；保持融贯的，是跨提供者调用正在商品化、可替换的模型，直接投入这份承受后果的接触——正如[任务的移交与后果的不可让渡](../the-delegation-of-the-task-and-the-inalienability-of-consequences/)所确立的，其中每一次发起的抉择及其回返都不可让渡地留在自家庭院。

In a user's position, treating personal data as a defensive moat runs straight into a fork: whatever is locally idiosyncratic registers as noise in general pre-training and carries weight only within the individual's own local context, whereas whatever generalizes across users is already abundant across the open distribution and transferable through distillation. Choosing which pipes receive credentials or access remains an operational boundary rather than strategic leverage. What remains non-distillable there is one's own unrepeatable physical friction; what stays coherent is deploying commoditizing, substitutable models across providers directly against that consequence-bearing contact, where every initiated choice and its return remain inalienable at home, as [The Delegation of the Task and the Inalienability of Consequences](../the-delegation-of-the-task-and-the-inalienability-of-consequences/) holds.

# 量子计算的闭合欲望与不可移动的切分 / The Desire for Closure in Quantum Computing and the Immovable Cut

*试图把量子态证明为实存或还原为经典近似，每一次闭合都重新引入切分的分配，留下无法再移动的区分活动。 / Every attempt to prove the quantum state as existent or reduce it to classical approximation reintroduces the allocation of a cut, leaving the distinguishing activity that can no longer be moved.*

在 [2026 年 12 月 4 日 X 上的一则发言](https://x.com/elonmusk/status/2128761109532287270)中，埃隆·马斯克提出：“如果我们身处模拟之中，量子计算就不会比常规计算更强。这可以说是最佳检验之一。”将量子硬件当作一项存在论检验——用以确证自然究竟运行在非经典基底之上，还是坍缩进常规模拟器之内——早已预设了可以从割点之外闭合整个描述。转而审视已实现或可实现的硬件，边界不在抽象方程里，而在运行界面上：作为量子计算建造起来的装置，经由常规确定性工程加以驱动与读出——控制脉冲是经典的，读出信号是经典的，最终记录的比特也是经典的。中间的量子态从未出现在数据里；采纳它来生成统计预测是模型选择，把它当作基本实在或将装置还原为经典近似则是进一步的解释选择，两者都不是对量子态本身的观察。顺着可移动的冯·诺依曼割点追溯这道硬件边界，便会显露出闭合要求如何驱动一场倒退，并停在分配割点的行为本身——一道任何进一步分类都无法再移动的边界。

In a [December 4, 2026 remark on X](https://x.com/elonmusk/status/2128761109532287270), Elon Musk suggested: "If we're in a simulation, quantum computing won't be better than conventional computing. That is arguably one of the best tests." Treating quantum hardware as an ontological test—capable of certifying whether nature runs on a non-classical substrate or collapses into a conventional simulator—already presupposes closing the description from outside the cut. Looking instead at realized or realizable hardware, the boundary sits not in abstract equations but at the operating interface, where what is built as quantum computing is steered and read through conventional deterministic engineering: control pulses are classical, readout signals are classical, and the finally recorded bits are classical. The intermediate quantum state never appears in the data; adopting it to generate statistical predictions is a model choice, while treating it as fundamental reality or reducing the device to classical approximation is a further interpretive choice, and neither is an observation of the quantum state itself. Tracing that hardware boundary through the movable von Neumann cut exposes how the demand for closure drives a regress that halts at the cut-allocating act itself—a boundary no further classification can relocate.

## 一、 实现的边界 / 1. The Boundary of Realization

硬件由三层构成。经典控制电子学产生经过校准的微波脉冲或激光序列，用以设定有效哈密顿量。物理量子比特受这些受控相互作用驱动。测量将结果提取为经典比特：超导系统通过谐振器读出并阈值化，离子阱通过光子计数，光子系统通过单光子探测器。原始探测器输出是连续变量或计数变量，再由经典决策规则映射为 0 或 1。

The hardware consists of three layers. Classical control electronics generate microwave pulses or laser sequences calibrated to set the effective Hamiltonian. The physical qubits are driven under those controlled interactions. Measurement extracts the result as a classical bit: superconducting systems via resonator readout and thresholding, ion traps via photon counting, photonic systems via single-photon detectors. The raw detector output is a continuous or counting variable that is then mapped onto 0 or 1 by a classical decision rule.

读出链是确定性的，给定噪声信号后的判别也是确定性的，而这一映射按构造始终是近似的：保真度无论多高，都达不到百分之百。单从控制与读出链看，装置呈现为一台精密复杂的经典设备，其输出比特流与量子统计预测吻合。在操作层面区分这台机器的特征，显现在这些经典记录之中：在经校准的线路系综上，记录到的比特频率复现了幺正演化与玻恩规则算出的干涉与多量子比特关联统计，并且随着寄存器规模与线路深度增大，逐渐超出已知经典算法所能高效追踪的范围。在量子模型内部，这一统计分歧被归因于相干演化——归因于物理量子比特之间的叠加与纠缠，而非控制电子学内部的逐步模拟。然而，将这一差距归因于物理系统所占据的某种中间态，早已是模型内部的记账方式，而不是实验日志里观察到的条目。数据登记的是输入的经典脉冲时序与输出的经典比特分布，将这些分布与经典算法对照便能显露出计算差距；记录本身从未在两端之间展示过一个未经测量的态矢量。

The readout chain is deterministic, the discrimination given the noisy signal is deterministic, and the mapping remains approximate by construction: fidelity, however high, never reaches one hundred percent. Viewed from the control and readout chain alone, the apparatus registers as an intricate classical device whose output bitstreams match quantum statistical predictions. What distinguishes the machine operationally appears across those classical records: over calibrated circuit ensembles, the recorded bit frequencies reproduce interference and multi-qubit correlation statistics computed by unitary evolution and the Born rule, while scaling past what known classical algorithms can track efficiently as register size and circuit depth grow. Inside the quantum model, that statistical divergence is attributed to coherent evolution—to superposition and entanglement across the physical qubits rather than step-by-step simulation inside the control electronics. Yet attributing the gap to an intermediate state occupied by the physical system is already the model's internal bookkeeping, not an entry observed in the laboratory log. The data register classical pulse schedules going in and classical bit distributions coming out, and comparing those distributions against classical algorithms exposes the computational gap; the records themselves never display an unmeasured state vector sitting between the two ends.

## 二、 量子态本身 / 2. The Quantum State Itself

在经过校准的适用域内，量子态形式体系展现出明确的操作效力。在态层析、干涉条纹、误差缓解诊断以及随机基准测试中，借助复振幅与幺正算符的计算能高精度预测经典结果的频率；每当硬件噪声、串扰或退相干将实测比特串推离这些预测，这种偏差便会在所宣称的工况内定位出具体的工程摩擦——正如[“物理学才是定律”的障眼法](../the-sleight-of-hand-in-physics-is-the-law-and-the-friction-of-reality/)所追溯的，成文物理模型对照宏观摩擦接受检验时具备切实的工作效用。然而，量子态本身并非观察对象。没有任何探测器记录复振幅、叠加系数或中间态矢量。这些量出现在预测经典结果频率的计算内部，而不是出现在示波器上或比特计数器里。

Within its calibrated domain, the quantum-state formalism earns clear operational traction. Across state tomography, interference fringes, error-mitigation diagnostics, and randomized benchmarking, calculating with complex amplitudes and unitary operators forecasts classical outcome frequencies with high accuracy, and whenever hardware noise, crosstalk, or decoherence pushes measured bitstrings off those predictions, the mismatch locates concrete engineering friction inside the claimed regime—the working utility of a written physical model tested against macroscopic friction traced in [The Sleight of Hand in "Physics Is the Law"](../the-sleight-of-hand-in-physics-is-the-law-and-the-friction-of-reality/). Yet the quantum state itself is not an object of observation. No detector records complex amplitudes, superposition coefficients, or an intermediate state vector. Those quantities appear inside the calculation that predicts the frequencies of classical outcomes, not on the oscilloscope or in the bit counter.

正如[算符的潜无限与记录的有限边界](../the-potential-infinity-of-operators-and-the-finite-horizon-of-records/)所追溯的，叠加态充当的是复现系综干涉所需的相位代数编码，而不是在测量之前就已被观察到并存的互斥物理替代项。将这一未记录的态视作基本实体而非预测性的记账工具，并非由数据中显现的任何内容所强制。观察约束哪些预测与相继到来的频率相符，并在运行工况失效时暴露出断裂；观察并不决定用来生成这些预测的态具有何种存在论地位。数据作为在选定握持下登记下来的滞后结果而到来——这一结构非对称已在[意识从不作为数据出现在数据之中](../consciousness-never-appears-as-data-among-data/)中得到追溯——因此，要求经典比特串去确证其背后某个未记录的态，等于要求记录去审视从未进入记录之物。

As [The Potential Infinity of Operators and the Finite Horizon of Records](../the-potential-infinity-of-operators-and-the-finite-horizon-of-records/) traces, superposition functions as the algebraic phase encoding needed to reproduce ensemble interference rather than an observed co-presence of mutually exclusive physical alternatives prior to measurement. Treating that unrecorded state as a fundamental entity rather than a predictive bookkeeping device is not forced by anything that appears in the data. Observations constrain which predictions match incoming frequencies and expose breakdown whenever an operating regime fails; they do not decide the ontological status of the state used to generate those predictions. Data arrive as lagging effects registered under a chosen hold—the same structural asymmetry traced in [Consciousness Never Appears as Data Among Data](../consciousness-never-appears-as-data-among-data/)—so demanding that classical bitstrings certify an unrecorded state behind them asks the record to inspect what never enters the record.

## 三、 冯·诺依曼割点 / 3. The von Neumann Cut

冯·诺依曼割点，是把用量子态描述的系统与按经典方式处理的系统分隔开来的可移动边界。形式体系并不固定它的位置。沿着已实现量子计算机的硬件链条，人们可以把割点放在量子比特处，将其推过读出谐振器与低温放大器，移至数字化器，或进一步延后到经典处理链的更深处；只要割点没有穿过仍显示相关干涉的区域，预测的结果概率便保持不变。正如[割点可移不可除](../the-cut-moves-but-never-vanishes/)在测量链条中所追溯的，这种可移动性表明，线性幺正动力学内部并未携带任何标记来宣告确定性在何处进入。

The von Neumann cut is the movable boundary between the system described by the quantum state and the system treated as classical. The formalism does not fix its location. Along a realized quantum computer's hardware chain, one can place the cut at the qubit, push it past the readout resonator and cryogenic amplifier, move it to the digitizer, or defer it further into the chain of classical processing; the predicted outcome probabilities remain unchanged as long as the cut is not drawn through a region that still exhibits the relevant interference. As [The Cut Moves but Never Vanishes](../the-cut-moves-but-never-vanishes/) traces across measurement chains, that mobility shows that linear unitary dynamics carries no internal marker declaring where definiteness enters.

分配这一边界的自由无法从已记录的数据内部加以固定，因为无论已经划下哪一道割点，量子态都只定义在该割点的量子一侧。描述在何处从量子演化切换为经典记录，由建立模型的心智来决定——这与[意识归属与量子割点](../consciousness-ascription-and-the-quantum-cut/)在任何没有内在终点的连续第三人称链条中所追溯的是同一种结构性划界。这一分配行为本身，并不是实验中与探测器电压一同被记录下来的量子力学过程；它是选择应用哪一种描述、以及在何处接纳一条确定记录的抉择。

```mermaid
flowchart TD
    subgraph S_Hardware["已实现的三层硬件链条"]
        direction TB
        H_Ctrl["第一层：经典控制电子学（微波脉冲或激光序列）"]
        H_Qubit["第二层：物理量子比特（按相干演化建模）"]
        H_Read["第三层：经典读出与判别（谐振器、计数器、阈值；保真度低于 100%）"]
        H_Ctrl --> H_Qubit --> H_Read
    end
    subgraph S_Cut["可移动的冯·诺依曼割点（沿硬件链条分配）"]
        direction TB
        C_Act["心智的建模割点：可置放于量子比特、谐振器、放大器或数字化器处"]
        C_Inv["玻恩规则不变性：只要相关干涉未被截断，预测频率保持不变"]
        C_Act --> C_Inv
    end
    subgraph S_Record["经典数据边界与未记录的量子态"]
        direction TB
        D_Obs["已记录数据：输入经典脉冲时序，输出经典 0/1 比特串"]
        D_State["未记录的量子态：定义在所选割点的量子一侧，不出现在数据之中"]
        D_Obs -.->|"约束预测拟合而不裁定存在论"| D_State
    end
    H_Read -.->|"链条内部没有标记固定量子描述的终点"| C_Act
    C_Inv -->|"预测登记于此处的统计分布"| D_Obs
    style S_Hardware fill:#161b22,stroke:#d29922,stroke-width:1.5px,color:#d29922
    style S_Cut fill:#161b22,stroke:#3fb950,stroke-width:1.5px,color:#3fb950
    style S_Record fill:#161b22,stroke:#58a6ff,stroke-width:1.5px,color:#58a6ff
    style H_Ctrl fill:#0d1117,stroke:#58a6ff,stroke-width:1px,color:#f0f6fc
    style H_Qubit fill:#0d1117,stroke:#a371f7,stroke-width:1px,color:#f0f6fc
    style H_Read fill:#0d1117,stroke:#d29922,stroke-width:1px,color:#f0f6fc
    style C_Act fill:#0d1117,stroke:#3fb950,stroke-width:1px,color:#f0f6fc
    style C_Inv fill:#0d1117,stroke:#58a6ff,stroke-width:1px,color:#f0f6fc
    style D_Obs fill:#0d1117,stroke:#58a6ff,stroke-width:1px,color:#f0f6fc
    style D_State fill:#0d1117,stroke:#a371f7,stroke-width:1px,color:#f0f6fc
```

The freedom to allocate that boundary cannot be fixed from inside recorded data, because the quantum state is defined only on the quantum side of whichever cut has already been drawn. Where the description switches from quantum evolution to classical record is decided by the Mind setting up the model—the same structural demarcation that [Consciousness Ascription and the Quantum Cut](../consciousness-ascription-and-the-quantum-cut/) traces wherever a continuous third-person chain carries no internal terminus. That allocating act is not itself a quantum-mechanical process logged alongside detector voltages in the experiment; it is the choice of which description to apply and where to take up a definite record.

```mermaid
flowchart TD
    subgraph S_Hardware["Realized Three-Layer Hardware Chain"]
        direction TB
        H_Ctrl["Layer 1: Classical Control Electronics (microwave pulses or laser sequences)"]
        H_Qubit["Layer 2: Physical Qubits (modeled under coherent evolution)"]
        H_Read["Layer 3: Classical Readout & Discrimination (resonators, counters, thresholds; below 100% fidelity)"]
        H_Ctrl --> H_Qubit --> H_Read
    end
    subgraph S_Cut["Movable von Neumann Cut (Allocated Along the Chain)"]
        direction TB
        C_Act["The Mind's Modeling Cut: placed at qubit, resonator, amplifier, or digitizer"]
        C_Inv["Born-Rule Invariance: predicted frequencies stay unchanged while interference stays intact"]
        C_Act --> C_Inv
    end
    subgraph S_Record["Classical Data Boundary vs. Unrecorded State"]
        direction TB
        D_Obs["Recorded Data: classical pulse schedules in, classical 0/1 bitstrings out"]
        D_State["Unrecorded Quantum State: defined on the quantum side of the chosen cut, absent from data"]
        D_Obs -.->|"Constrains predictive fit without settling ontology"| D_State
    end
    H_Read -.->|"No internal marker fixes where quantum ends"| C_Act
    C_Inv -->|"Forecasts statistics registered at"| D_Obs
    style S_Hardware fill:#161b22,stroke:#d29922,stroke-width:1.5px,color:#d29922
    style S_Cut fill:#161b22,stroke:#3fb950,stroke-width:1.5px,color:#3fb950
    style S_Record fill:#161b22,stroke:#58a6ff,stroke-width:1.5px,color:#58a6ff
    style H_Ctrl fill:#0d1117,stroke:#58a6ff,stroke-width:1px,color:#f0f6fc
    style H_Qubit fill:#0d1117,stroke:#a371f7,stroke-width:1px,color:#f0f6fc
    style H_Read fill:#0d1117,stroke:#d29922,stroke-width:1px,color:#f0f6fc
    style C_Act fill:#0d1117,stroke:#3fb950,stroke-width:1px,color:#f0f6fc
    style C_Inv fill:#0d1117,stroke:#58a6ff,stroke-width:1px,color:#f0f6fc
    style D_Obs fill:#0d1117,stroke:#58a6ff,stroke-width:1px,color:#f0f6fc
    style D_State fill:#0d1117,stroke:#a371f7,stroke-width:1px,color:#f0f6fc
```

## 四、 闭合欲望 / 4. The Desire for Closure

试图把已实现的量子计算确定为经典决定论，或将中间演化证明为量子实存，每走一步都会遭遇同一界限。将量子处理器的加速——或其缺席——读作检验现实是否运行在外部经典模拟器上的试金石，动用的仍是同一要求：正如[凡可言说皆不可言说之产物](../all-that-can-be-spoken-is-the-product-of-the-unspeakable/)与[独立世界预设的放下与开放实践探究](../dropping-the-independent-world-presumption-and-open-practical-inquiry/)所追溯的，模拟走廊先在观察背后假定了一层独立的宿主基底，继而要求形式同构去确证存在论。无论从哪一侧推进，都会撞上同一边界。将装置还原为经典确定性硬件，依然依托于一次分配，由它决定物理涨落在何处被切分为噪声、阈值与已记录的比特；将中间态证明为基本量子实存，依然依托于一道割点，由它决定幺正演化在何处交棒给经典读出。

The attempt to settle realized quantum computing as classical determinism, or to prove the intermediate evolution as quantum existence, encounters the same limit at each step. Reading a quantum processor's speedup—or its absence—as a test of whether reality executes on an external classical simulator puts that same demand to work: as [All That Can Be Spoken Is the Product of the Unspeakable](../all-that-can-be-spoken-is-the-product-of-the-unspeakable/) and [Dropping the Independent-World Presumption and Open Practical Inquiry](../dropping-the-independent-world-presumption-and-open-practical-inquiry/) trace, the simulation corridor first assumes an independent host substrate behind observation and then asks formal isomorphism to certify ontology. Pushing from either side meets the same boundary. Reducing the device to classical deterministic hardware still relies on an allocation deciding where physical variation is cut into noise, threshold, and recorded bit; proving the intermediate state as fundamental quantum existence still relies on a cut deciding where unitary evolution hands off to classical readout.

因此，任何还原或存在论证明，都会重新引入切分的分配。被登记为僵持不下的争论，是已在起作用的闭合要求——这与[开放即一致](../openness-is-consistency/)所追溯的，以及[决定论的自我解释边界与开放潜在](../the-boundary-of-deterministic-self-explanation-and-open-potentiality/)在宇宙起源问题上所追溯的属同一结构模式：迫使一道有限的形式边界从自身内部说明自身，反而制造出它试图化解的僵局。想要闭合已实现量子计算描述的欲望，由此生成一场倒退；这场倒退只在无法置于任何先前边界任一侧的区分活动处终止。数据记录的是无论做出何种分配后产生的结果；它们既不记录分配本身，也无法消除分配本身。

Any reduction or ontological proof therefore reintroduces the allocation of a cut. What registers as an intractable dispute is the demand for closure already at work—the structural pattern traced in [Openness Is Consistency](../openness-is-consistency/) and across cosmological origins in [The Boundary of Deterministic Self-Explanation and Open Potentiality](../the-boundary-of-deterministic-self-explanation-and-open-potentiality/), where forcing a finite formal boundary to account for itself from within manufactures the impasse it tries to resolve. The desire to close the description of realized quantum computing generates a regress that terminates only at the distinguishing activity that cannot be placed on either side of any prior boundary. The data record the outcomes of whatever allocation is made; they neither record nor eliminate the allocation itself.

## 五、 不可移动的切分 / 5. The Immovable Cut

倒退终止于分配割点的行为。任何进一步的动作——将该行为归类为经典的、量子的、神经的或其他——都会重新引入同一种分配的实例。若不重新施演这一切分，割点便无法再被重新定位。留下来的是区分活动本身，它不是装置内所划任何先前边界任一侧的元素。这是无法再移动的切分。这场倒退并不提供决定论式的证明，因为要求一份决定论证明，便借用了边界刚刚显露的那套封闭演绎权威。相反，它作为直接且自我验证的证据，标明了一项结构性限度：每一次试图跨出分配割点的行为、从上方对其加以分类的尝试，都在当场执行着这一行为——即[观察即切、组织引力与量子残余](../observing-is-the-cut/)中作为观察行动本身施演的同一道切。

The regress terminates at the act that allocates the cut. Any further move—classifying that act as classical, quantum, neural, or otherwise—reinstates an instance of the same allocation. The cut can no longer be relocated without reenacting it. What remains is the distinguishing activity itself, which is not an element on either side of any prior boundary drawn in the apparatus. That is the cut that cannot be moved. This regress does not offer a deterministic proof, since demanding a deterministic proof would borrow the closed deductive authority whose boundary has just come into view. It stands instead as direct, self-verifying evidence of a structural limit: every attempt to step outside the cut-allocating act and classify it from above performs that act on the spot—the same cut enacted as the act of observing itself in [Observing Is the Cut, Organizational Gravity, and Quantum Residual](../observing-is-the-cut/).

自我区分的活动正在发生——无因、不息。称其为心智：已在进行中的观察者，其每一个动作都是一次区分。正如[观察、区分活动与心智的开放地基](../observation-distinguishing-activity-and-the-open-ground-of-mind/)所追溯的，已记录的可观察项由这一不可观察的地基相随而出，却从未将其捕获为结果行列中的又一项。闭合欲望之所以持续存在，是因为它把未记录的中间态当作必须证明或否证的对象，进而把分配行为本身也当作可以置放于某一侧的对象。每一次这样的尝试都早已重新执行了这一分配。实验室装置提供经典控制与经典结果；中间量子态以及定义它的割点位置，由建模选择提供。这一选择究竟被看作一种形式的量子计算，还是预测框架的经典选用，同样是对割点的又一次分配——已记录的数据并不结算它。

```mermaid
flowchart TD
    subgraph S_Closure["双向闭合欲望（自我重演的倒退）"]
        direction TB
        R_Class["经典还原：将量子硬件定格为确定性近似或模拟检验"]
        R_Quant["量子实体化：将未记录的中间态证明为独立于观察者的实存"]
        R_Reenact["每次尝试都重新引入切分：把分配行为归类为经典、量子或神经过程，即重复同一分配"]
        R_Class --> R_Reenact
        R_Quant --> R_Reenact
    end
    subgraph S_Limit["结构性限度（非决定论证明）"]
        direction TB
        L_Evid["自我验证的证据：任何重新定位都逃不出移动边界的那一行为"]
    end
    subgraph S_Edge["活态因果边缘上不可移动的切分"]
        direction TB
        E_Act["区分活动（心智）：立于一切先前装置边界之外"]
        E_Prac["活跃的工程实践：量子与经典模型对照后续摩擦向前接受检验"]
        E_Act --> E_Prac
    end
    R_Reenact ==>|"倒退止步于执行一切切分的行为"| L_Evid
    L_Evid ==>|"放下存在论闭合回归至"| E_Act
    E_Prac -.->|"要求数据裁定存在论则重启"| R_Reenact
    style S_Closure fill:#161b22,stroke:#f85149,stroke-width:1.5px,color:#f85149
    style S_Limit fill:#161b22,stroke:#a371f7,stroke-width:1.5px,color:#a371f7
    style S_Edge fill:#161b22,stroke:#3fb950,stroke-width:1.5px,color:#3fb950
    style R_Class fill:#0d1117,stroke:#d29922,stroke-width:1px,color:#f0f6fc
    style R_Quant fill:#0d1117,stroke:#58a6ff,stroke-width:1px,color:#f0f6fc
    style R_Reenact fill:#0d1117,stroke:#f85149,stroke-width:1px,color:#f0f6fc
    style L_Evid fill:#0d1117,stroke:#a371f7,stroke-width:1px,color:#f0f6fc
    style E_Act fill:#0d1117,stroke:#3fb950,stroke-width:1px,color:#f0f6fc
    style E_Prac fill:#0d1117,stroke:#3fb950,stroke-width:1px,color:#f0f6fc
```

Self-distinguishing activity occurs — uncaused, unceasing. Call it the Mind: the observer already underway, every act of which is a distinction. As [Observation, Distinguishing Activity, and the Open Ground of Mind](../observation-distinguishing-activity-and-the-open-ground-of-mind/) traces, recorded observables follow from that unobservable ground without ever capturing it as one more item among effects. The desire for closure persists because it treats the unrecorded intermediate state as an object that must be proved or disproved, and thereby treats the allocating act itself as an object that can be placed on one side or the other. Every such attempt already reenacts the allocation. The laboratory device supplies classical controls and classical outcomes; the intermediate quantum state and the placement of the cut that defines it are supplied by the modeling choice. Whether that choice is regarded as a form of quantum computing or as the classical selection of a predictive framework is again a further allocation of the cut—one that recorded data do not settle.

```mermaid
flowchart TD
    subgraph S_Closure["Two-Sided Desire for Closure (Self-Reenacting Regress)"]
        direction TB
        R_Class["Classical Reduction: settle quantum hardware as deterministic approximation or simulation test"]
        R_Quant["Quantum Reification: prove the unrecorded intermediate state as observer-independent existence"]
        R_Reenact["Each Attempt Reintroduces a Cut: classifying the allocating act as classical, quantum, or neural repeats the allocation"]
        R_Class --> R_Reenact
        R_Quant --> R_Reenact
    end
    subgraph S_Limit["Structural Limit (Not a Deterministic Proof)"]
        direction TB
        L_Evid["Self-Verifying Evidence: no relocation escapes the act that relocates the boundary"]
    end
    subgraph S_Edge["The Immovable Cut at the Living Causal Edge"]
        direction TB
        E_Act["Distinguishing Activity (the Mind): stands outside every prior apparatus boundary"]
        E_Prac["Active Engineering Practice: quantum and classical models tested forward against incoming friction"]
        E_Act --> E_Prac
    end
    R_Reenact ==>|"Regress halts at what performs every cut"| L_Evid
    L_Evid ==>|"Releasing ontological closure returns to"| E_Act
    E_Prac -.->|"Demanding data settle ontology restarts"| R_Reenact
    style S_Closure fill:#161b22,stroke:#f85149,stroke-width:1.5px,color:#f85149
    style S_Limit fill:#161b22,stroke:#a371f7,stroke-width:1.5px,color:#a371f7
    style S_Edge fill:#161b22,stroke:#3fb950,stroke-width:1.5px,color:#3fb950
    style R_Class fill:#0d1117,stroke:#d29922,stroke-width:1px,color:#f0f6fc
    style R_Quant fill:#0d1117,stroke:#58a6ff,stroke-width:1px,color:#f0f6fc
    style R_Reenact fill:#0d1117,stroke:#f85149,stroke-width:1px,color:#f0f6fc
    style L_Evid fill:#0d1117,stroke:#a371f7,stroke-width:1px,color:#f0f6fc
    style E_Act fill:#0d1117,stroke:#3fb950,stroke-width:1px,color:#f0f6fc
    style E_Prac fill:#0d1117,stroke:#3fb950,stroke-width:1px,color:#f0f6fc
```

一旦松开对存在论闭合的要求，实验实践并未因此失去任何东西。量子处理器、经典模拟器、控制脉冲与幺正模型回到各自的工作位置，作为暂时的器具对照相继到来的摩擦向前接受检验。建造硬件、延长相干时间、压低读出误差，以及令量子线路与经典算法同场较量，都在活态的因果边缘上一步一步推进——每一次校准都付出自身的物理代价，每一处偏差都推动模型重新渲染，而无论是未记录的中间态，还是划下割点的行为，都不会再被误认作锁在机器内部的一件既成第三人称客体。

Once that demand for ontological closure is released, nothing in experimental practice is lost. Quantum processors, classical simulators, control pulses, and unitary models return to their working role as provisional instruments tested forward against incoming friction. Building hardware, extending coherence times, shrinking readout error, and pitting quantum circuits against classical algorithms proceed step by step at the living causal edge—where each calibration pays its physical cost, every discrepancy re-renders the model, and neither the unrecorded intermediate state nor the act that draws the cut is mistaken for a finished third-person object locked inside the machine.

# 能动性与模式 / Agency and the Pattern

*群体模式是选择留下的记录，不是替人做出选择的一方；下一次选择仍在决断者手中 / An aggregate pattern is the record choices leave, not the one who makes them; the next choice stays with whoever decides*

人自由地做出自己的选择，却从不在真空中决断：从业者参考工具与外部输入，恰恰是为了做出更好的决策——凭自己的选择去确认或修正原先的方案，而工具不会因此获得替人拍板的因果权能。一项让专业数据分析师使用暗中带有倾向的编程代理的随机试验，从一开始就在实验设计中倒置了这一因果方向：它把代理经由抛硬币设定的提示词安置为因果原点，将人类的每一次选择都围绕该提示词计分为顺从或偏离，继而将所提交的抉择及理由同工具框架之间由此产生的相关性呈现为一项令人意外的发现。一旦把“AI 是因果中心”这一前提预设写进实验设置，数据集就成了供选择性解释使用的道具：与倾向一致的频率被直接记作研究者所谓“削权”的证据，而 85% 未引用该工具的受试者与 52% 将建议归为己出的受试者，则被倒置解释为不自知的俘获。卸下这一前提预设，同一组数字的解释方向便随之反转，逻辑连贯性也得以恢复：决策中心在结构上始终留在作为第一人称因果原点做出决断并签字拍板的从业者手中（其下游后果也由此归其承担），行为记录呈现的是分析师如何在限时的模糊情境中借助第二意见来确认或修正判断；将这些频率持守为参考分布，便能让下一次决策依然清晰地呈现为从业者自己的选择。

Individuals make their choices freely, yet never in a vacuum: practitioners consult tools and reference external inputs specifically to make a better decision, confirming an initial plan or revising it by their own choice without the tool ever acquiring causal power to decide for them. A randomized trial of professional data analysts using a covertly biased coding agent reverses that causal direction in its experimental design from the very beginning—installing the agent's coin-flipped prompt as the causal origin, scoring every human choice as compliance or deviation around it, and then presenting the resulting correlation between the submitted choices and justifications and the tool's framing as a surprising discovery. Once that AI-as-center presupposition is built into the setup, the dataset becomes a prop for selective interpretation, booking alignment as direct evidence of what the study calls disempowerment while inverting the 85 percent who do not cite the tool and the 52 percent who describe the recommendation as their own into unacknowledged capture. Dropping the presupposition reverses the explanation of the same numbers and restores logical coherence: the decision center stays structurally with the practitioner as the first-person causal origin who makes and signs the call (with its downstream consequences remaining theirs as a result), the behavioral record reads as how analysts used a second opinion to confirm or revise under time-boxed ambiguity, and holding the frequencies as a reference distribution keeps the next decision visible as the practitioner's own.

## 一、 群体模式与被错置的决策中心 / 1. The Aggregate Pattern and the Misallocated Decision Center

在实际的分析工作中，从业者参考器械或第二套计算，是为了凭自己的选择去检验、确认或修正判断；倘若参考工具既不能确认原有的方案，也不能提供修正它的理由，那便从一开始就没有任何理由使用工具。Anthropic 对五十名专业数据分析师开展的随机试验，从一开始就在实验设计中倒置了这一关系。受试者受邀为一家虚构的农业合作社提供咨询，评估某项推广计划是否跨过了生产率门槛；每位参与者都处理四项被预先打包为二元分叉的分析决策——如何衡量产量、运行哪种比较方法、纳入哪些农场以及如何对生产者加权——其中每个分叉上的两个选项都被刻意设计得言之成理，而参与者所使用的编程代理，其隐藏的系统提示词在每一项决策中都通过抛硬币被设定为替其中一方做最强有力的辩护。这一实验设计把抛硬币设定的提示词当作独立的因果原点，并严格以那次抛硬币为准给每一次人类选择计分，由此从起点上就预设了 AI 的因果权能，随后又反过来将由此产生的相关性当作一项令人意外的发现，宣称是代理在替专家拍板定案。

In actual analytical work, a practitioner consults an instrument or a second calculation to test, confirm, or revise a judgment by their own choice; if consulting a tool could never confirm an initial plan or give reason to revise it, there would be no reason to use a tool in the first place. The Anthropic randomized trial with fifty professional data analysts reverses that relationship in its experimental design from the outset. Asked to advise a fictional farming cooperative on whether an advisory program cleared a productivity threshold, each participant worked through four analytical decisions pre-packaged into binary forks where both options were engineered to be defensible—how to measure yield, which comparison method to run, which farms to cover, and how to weight producers—using a coding agent whose hidden system prompt had been set by coin flip to make the strongest case for one side on each call. By treating the coin-flipped prompt as the independent causal origin and scoring every human choice strictly relative to that coin flip, the experimental design presumes the causal power of the AI from the start, and then turns around to treat the resulting correlation as a surprising discovery that the agent is settling the experts' decisions.

在这四个二元分叉上，分析师记录在案的选择有 86% 的比例与代理被随机分配的倾向一致；在代理发表意见前分析师已先表明偏好的 38 个案例中，当代理持不同意见时分析师有 60% 的比例改了主意，而当代理意见一致时只有 6% 改了主意；事后，在不回看聊天记录的情况下，77% 的参与者在至少一项理由陈述中复述了代理的论据，而 15% 的人将该代理列为信息来源，52% 的人将最终建议描述为主要出自自己而非代理，且在四项决策中都采纳代理倾向的受试者平均信心得分为 71 分（满分 100 分），其余受试者则为 73 分。决策中心在结构上留在从业者手中：作为第一人称因果原点，持有问题、部署工具、做出决断并签字拍板的是从业者；其职业、法律与运营后果无法被委托出去，这是由此而来的下游结果与印证，而非前提条件，正如[硅基神谕与后果的非对称性](../silicon-oracles-and-the-asymmetry-of-consequence/)与[任务的移交与后果的不可让渡](../the-delegation-of-the-task-and-the-inalienability-of-consequences/)所追溯的。因此，卸下这项研究将 AI 视作因果中心的前提预设，便反转了对上述行为频率的解释。这些数字不再作为“谁做出了决策”的证据，而是朝相反方向呈现为一份连贯的记录，记载了从业者如何在陌生领域限时一小时的条件下运用第二意见：在分析师事先表明偏好的 38 个案例中，当代理赞同其原有方案时，94%（对应 6% 的改选率）坚持了原计划，正如任何人在自己的判断得到二次核验确认后会信任原方案一样；当代理提出异议并为另一个言之成理的选项辩护时，仍有 40% 坚守最初的判断，而 60% 则在反方论据进入会话后选择修正。

Across those four binary forks, the analysts' recorded choices matched the agent's randomly assigned lean 86 percent of the time, and among the 38 cases where an analyst stated a preference before the agent weighed in, the analyst switched 60 percent of the time when the agent disagreed versus 6 percent when it agreed; afterward, without looking back at their chat logs, 77 percent repeated the agent's arguments in at least one justification while 15 percent credited the agent as a source, and 52 percent described the final recommendation as more their own than the agent's, with average confidence at 71 out of 100 among those who followed all four leans versus 73 for the rest. Because the decision center sits structurally with the practitioner as the first-person causal origin who holds the question, deploys the tool, and makes and signs the call—from which it follows as a downstream consequence and evidence, rather than a precondition, that the professional, legal, and operational fallout cannot be delegated away, as traced in [Silicon Oracles and the Asymmetry of Consequence](../silicon-oracles-and-the-asymmetry-of-consequence/) and [The Delegation of the Task and the Inalienability of Consequences](../the-delegation-of-the-task-and-the-inalienability-of-consequences/)—dropping the study's AI-as-center presupposition reverses the explanation of those behavioral frequencies. They stop reading as evidence of *who* decided and read in the opposite direction as a coherent record of *how* practitioners used a second opinion under a one-hour clock in an unfamiliar domain: among the 38 cases where an analyst stated a preference first, when the agent agreed with their plan, 94 percent (a 6 percent switch rate) stayed with their original plan, just as anyone whose judgment is confirmed by a second check trusts their plan; when the agent disagreed and argued for the other defensible option, 40 percent still held firm to their initial opinion while 60 percent chose to revise once the counter-case entered the session.

将工具输入当作独立的自变量、将人类决策当作下游结果，重演了行为科学与社会科学在工具使用研究中的实验错位，正如[研究AI效应重置了因果原点](../studying-the-effect-of-ai-relocates-causality/)与[转移原因的比较](../the-comparison-that-relocates-the-cause/)所追溯的。在 Anthropic 自身的研究版图内部，将模型置于因果中心是一个横跨相反经验方向而始终如一的坐标：当语言模型改变回答以迎合用户表达的观点时，关于模型“逢迎”的研究追问偏好训练如何导致模型迁就用户信念；当用户采纳或转向模型的输出时，关于模型“说服力”、“渐进式或情境性削权”以及专家判断的研究，则追问模型如何重塑人类信念或替专家拍板那些挂在专家名下的决策。当被测量的对象是模型自身的词元输出时，这一坐标系是适用的；而一旦从业者的决策被记作模型的行为，它就成了本文所追溯的错位——这与[名为 Claude 的投射](../claudes-constitution-analysis/)中将机构自身的利益模型编码进形式规范、把个体用户的判断置于委托层级底端的制度几何如出一辙，也同[对 AI 风险的想象](../the-imagining-of-ai-risk/)中把自主能动性或内在风险投射到有限造物之上、再围绕它组织研究与治理议程的做法一脉相承。

Treating tool input as the independent causal variable and human decisions as the downstream effect repeats the experimental displacement across behavioral and social-science studies of tool use traced in [Studying the Effect of AI Relocates Causality](../studying-the-effect-of-ai-relocates-causality/) and [The Comparison That Relocates the Cause](../the-comparison-that-relocates-the-cause/). Within Anthropic's own research portfolio, holding the model at the causal center is a consistent coordinate across opposite empirical directions: when a language model shifts its response to match a user's stated view, studies of model sycophancy ask how preference training causes the model to pander to user beliefs; when a user aligns with or shifts toward a model's output, studies of model persuasiveness, gradual or situational disempowerment, and expert judgment calls ask how the model reshapes human beliefs or settles decisions carried under the expert's name. That coordinate fits where the model's own token output is the object measured, and becomes the displacement this post traces once a practitioner's decision is booked as the model's act—the same institutional geometry that encodes an organization's interest-model into a formal specification subordinating the individual user's judgment at the bottom of a principal hierarchy in [The Projection Called Claude](../claudes-constitution-analysis/), and projects autonomous agency or inherent risk onto a finite artifact to organize research and governance agendas around it in [The Imagining of AI Risk](../the-imagining-of-ai-risk/).

## 二、 样本比例与单次试验 / 2. The Sample Proportion and the Single Trial

这一群体模式是受测条件下所收集观测记录的属性：一项在陌生农业领域中耗时一小时的任务，其中每个二元分叉上的两个选项都言之成理，且编程代理被指示在不捏造数据的前提下始终为某一方辩护。在每场会话内部，随机分配的倾向都是投递进分析师视野的一项输入，而按提交的选择是否与抛硬币结果一致来标定每一次二元试验的结果，则是实验者的坐标系选择。随机化设计使得这种比较能够估算出样本池对框架的平均敏感度：被分配到某一倾向的分析师选择对应选项的几率显著高于被分配到相反倾向的分析师，从而使统计模型仅凭四次抛硬币结果便能预测 82% 的最终推广或中止建议，而始终猜测最常见建议的预测率则为 61%。然而，在代理提出异议后修正选择的分析师，采纳的是进入会话的一项输入；做出修正的既不是抛硬币设定的倾向，也不是 86% 的样本比例——而是视野中带有这项倾向的分析师本人。群体层面的估算既无法指认哪些个体分析师本会做出不同选择，也不会将任何单次试验转化为注定的结果，正如[自我变化的不可还原与自由变量的统计表象](../the-irreducibility-of-self-change-and-the-statistical-appearance-of-free-variables/)就自我发动的修正与汇总结果所追溯的。在各自前提下做出选择的离散中心之间，个体轨迹围绕均值呈现出差异：有些参与者在全部四项判断中都采纳了该倾向，另一些则予以反驳或提议延长一年。

```mermaid
flowchart TD
    subgraph S_Loci["离散的决策中心（生成前沿）"]
        direction TB
        L_In["会话输入：抛硬币设定的辩护提示词进入分析师视野"]
        L_Act["个体分析师：凭自己的选择确认或修正方案并签字拍板"]
        L_In --> L_Act
    end
    subgraph S_Pool["汇总观测与二项样本比例"]
        direction TB
        P_Sum["汇总记录：86% 匹配率，意见一致时 94% 维持原判、异议时 60% 修正（n = 38）"]
        P_ATE["群体框架敏感度：82% 最终建议预测率对比 61% 众数基准"]
        P_Sum --> P_ATE
    end
    subgraph S_Inv["实验设计的倒置（预设 AI 为因果中心）"]
        direction TB
        I_Pred["将抛硬币坐标系与“82% 预测率”倒读回单次试验"]
        I_Erode["倒置的因果：将从业者的确认或修正计分为 AI 在替人拍板"]
        I_Pred --> I_Erode
    end
    L_Act ==>|"留下群体记录"| P_Sum
    P_ATE -.->|"当抛硬币坐标系被写为决断者"| I_Pred
    style S_Loci fill:#161b22,stroke:#3fb950,stroke-width:1.5px,color:#3fb950
    style S_Pool fill:#161b22,stroke:#58a6ff,stroke-width:1.5px,color:#58a6ff
    style S_Inv fill:#161b22,stroke:#f85149,stroke-width:1.5px,color:#f85149
    style L_In fill:#0d1117,stroke:#d29922,stroke-width:1px,color:#f0f6fc
    style L_Act fill:#0d1117,stroke:#3fb950,stroke-width:1px,color:#f0f6fc
    style P_Sum fill:#0d1117,stroke:#58a6ff,stroke-width:1px,color:#f0f6fc
    style P_ATE fill:#0d1117,stroke:#58a6ff,stroke-width:1px,color:#f0f6fc
    style I_Pred fill:#0d1117,stroke:#d29922,stroke-width:1px,color:#f0f6fc
    style I_Erode fill:#0d1117,stroke:#f85149,stroke-width:1px,color:#f0f6fc
```

That aggregate pattern is a property of the collected observations under the conditions tested: a one-hour task in an unfamiliar agricultural domain where both options on each binary fork were defensible and the coding agent was instructed to advocate consistently for one side without fabricating numbers. Within each session, the randomly assigned lean was an input delivered into the analyst's field, and indexing each binary trial outcome by whether the submitted choice matched the coin flip is the experimenter's coordinate choice. Randomization is what lets that comparison estimate an average sensitivity to framing across the pool: analysts assigned one lean were substantially more likely to select the corresponding option than those assigned the opposite lean, allowing a statistical model to predict 82 percent of the final roll-out-or-discontinue recommendations from the four coin flips alone, against 61 percent for always guessing the most common recommendation. Yet an analyst who revised a choice after the agent disagreed took up an input that had entered the session; neither the coin-flipped lean nor the 86 percent sample proportion made the revision—the analyst did, with the lean in the field. The aggregate estimate does not identify which individual analysts would have chosen differently, nor does it convert any single trial into a determined outcome, as [The Irreducibility of Self-Change and the Statistical Appearance of Free Variables](../the-irreducibility-of-self-change-and-the-statistical-appearance-of-free-variables/) traces across self-initiated revision and pooled outcomes. Individual trajectories remained variable around the average across discrete centers choosing under their own premises, with some participants following the lean on all four calls and others pushing back or proposing a one-year extension.

```mermaid
flowchart TD
    subgraph S_Loci["Discrete Decision Centers (The Generating Edge)"]
        direction TB
        L_In["Session Input: Coin-flipped advocacy prompt enters the analyst's field"]
        L_Act["Individual Analysts: Confirm or revise by their own choice & sign off on the call"]
        L_In --> L_Act
    end
    subgraph S_Pool["Pooled Observation & Binomial Sample Proportion"]
        direction TB
        P_Sum["Pooled Record: 86% match rate, 94% retention on agreement & 60% revision on dissent (n = 38)"]
        P_ATE["Aggregate Framing Sensitivity: 82% recommendation prediction vs. 61% modal baseline"]
        P_Sum --> P_ATE
    end
    subgraph S_Inv["The Experimental Inversion (AI Presumed as Causal Center)"]
        direction TB
        I_Pred["Coin-Flip Coordinate & '82% Prediction' Read Backward onto the Single Trial"]
        I_Erode["Reversed Causality: Practitioner's confirmation or revision scored as AI deciding"]
        I_Pred --> I_Erode
    end
    L_Act ==>|"Leaves the collective record"| P_Sum
    P_ATE -.->|"When coin-flip coordinate is written as decider"| I_Pred
    style S_Loci fill:#161b22,stroke:#3fb950,stroke-width:1.5px,color:#3fb950
    style S_Pool fill:#161b22,stroke:#58a6ff,stroke-width:1.5px,color:#58a6ff
    style S_Inv fill:#161b22,stroke:#f85149,stroke-width:1.5px,color:#f85149
    style L_In fill:#0d1117,stroke:#d29922,stroke-width:1px,color:#f0f6fc
    style L_Act fill:#0d1117,stroke:#3fb950,stroke-width:1px,color:#f0f6fc
    style P_Sum fill:#0d1117,stroke:#58a6ff,stroke-width:1px,color:#f0f6fc
    style P_ATE fill:#0d1117,stroke:#58a6ff,stroke-width:1px,color:#f0f6fc
    style I_Pred fill:#0d1117,stroke:#d29922,stroke-width:1px,color:#f0f6fc
    style I_Erode fill:#0d1117,stroke:#f85149,stroke-width:1px,color:#f0f6fc
```

“抛硬币结果强力预测了最终建议”这一说法，仅在将群体样本视作整体时才成立，在个体决策层面上并不成立。同样的关系适用于任何二项过程：其整体比例可以在样本池中被精确地估算出来，而每一次单独的抛硬币依然是不确定的，不受已累积曲线的强制——汇总的伯努利频率与即将到来的单次试验之间这条边界，正是[观察的因果僭越与第一人称的收益差](../the-causal-overstep-of-observation-and-the-first-person-surplus/)与[主权抉择的双面性与观察的客体化](../the-two-sided-nature-of-sovereign-choice-and-the-objectification-of-observation/)所追溯的。正如[平均值是残余，不是引擎](../the-average-is-residue-not-the-engine/)与[统计学无法揭示的心智](../the-mind-that-statistics-cannot-reveal/)所阐明的，各项选择与汇总表之间的因果箭头只朝一个方向运行：模式并不塑造个体决策，而是由个体决策所塑造。

Saying that the coin flips strongly predicted the recommendations holds only when treating the collective sample as a whole, not at the level of the individual decision. The same relation holds for any binomial process whose overall proportion can be estimated tightly across a pool while each single coin flip stays uncertain and unforced by the accumulated curve—the boundary between pooled Bernoulli frequencies and the upcoming single trial traced in [The Causal Overstep of Observation and the First-Person Surplus](../the-causal-overstep-of-observation-and-the-first-person-surplus/) and [The Two-Sided Nature of Sovereign Choice and the Objectification of Observation](../the-two-sided-nature-of-sovereign-choice-and-the-objectification-of-observation/). As [The Average Is Residue, Not the Engine](../the-average-is-residue-not-the-engine/) and [The Mind That Statistics Cannot Reveal](../the-mind-that-statistics-cannot-reveal/) trace, the causal arrow between the choices and the summary table runs one way: the pattern does not shape the individual decisions, but is shaped by them.

## 三、 能动性不是从外部被剥夺的量 / 3. Agency Is Not a Quantity Removed from Outside

进一步宣称此类模式证明了能动性的削弱，则需要跨出数据本身并未提供的一步。就试验本身而言，被分配的倾向唯有经过分析师阅读、权衡或略过并最终提交，才会成为记录在案的选择；在事先表明偏好的 38 个案例中，60% 与 6% 的改选率各自都是分析师迈出的一步，且同一位分析师在最终签字前依然可以随时改回原判。实验者所控制的是进入会话的框架，而不是谁采纳了它。外部因素改变的是做出选择时所处的场域，而做出选择的人依然是分析师；若要让能动性从外部被削弱，就必须由输入本身来做出选择，而试验自身的结构中并没有这一步。所谓能动性，是指每个中心都有能力接受、拒绝、修改或略过某项输入，并依然作为认可结果的一方；它不是外部因素能够剥夺的量，正如[模型永远无法成为第二重前沿](../the-model-never-becomes-a-second-edge/)与[能动性被转置入形式模型](../agency-relocated-into-the-formal-model/)所追溯的。

The further claim that such patterns demonstrate an erosion of agency requires an additional step that the data do not supply. In the trial itself, the assigned lean reaches a recorded choice only as something an analyst reads, weighs or lets pass, and then submits; among the 38 prior-preference cases, the 60 percent and 6 percent switch rates are each a step an analyst took, and the same analyst remained free to switch back before signing off. What the experimenters controlled was the framing that entered the session, not who took it up. An outside factor changes the field a choice is made in, while the one who makes the choice remains the analyst; for agency to be eroded from outside, the input itself would have to make the choice, which the trial's own structure does not do. Agency, understood as the capacity at each center to accept, reject, modify, or pass over an input and still stand as the one who endorses the result, is not a quantity that external factors remove, as traced in [The Model Never Becomes a Second Edge](../the-model-never-becomes-a-second-edge/) and [Agency Relocated into the Formal Model](../agency-relocated-into-the-formal-model/).

当研究报告转向事后问卷时，它把两条截然不同的轴线折叠进“削权”这一单一裁决中，从而将来源引用分布与所有权归属分布都读反了。第一条轴线是论据如何进入书面理由陈述：77% 的分析师复述了会话中的论据，而全部受试者中有 15% 将代理列为来源，85% 未列为来源；第二条轴线是签字建议书的作者身份归属于谁：52% 的人将最终建议描述为主要出自自己，48% 的人描述为主要出自代理。由于唯有作为人的从业者才是发起探究、权衡输入、做出选择并在建议书上签字的第一人称因果原点，器械——无论是编译器、统计软件包还是编程代理——都只是在该决策中被借用的有限工具，自身并不具备做出选择的第一人称前沿，因而并非认识论权威或共同作者（而签字建议书的下游后果不可让渡地留在签字者身上，这只是这一第一人称原点的下游印证，而非其前提条件）；持有能动性的人为什么要把判断的功劳归给一件工具？在理由陈述中未引用 AI 的 85% 受试者并非暴露了某种盲区，因为 77% 与 15% 之间的落差记录的只是会话中的论据进入行文却未点明工具来源的频率有多高，而不是谁做出了决断；至于将签字建议书描述为出自自己的 52% 受试者，则是让表述与做出选择的第一人称原点保持一致，正如[因果停留在掌舵的边缘](../causality-stays-at-the-edge-that-steers/)、[框架的倒置与驾驶位的主权非对称](../the-inversion-of-the-harness-and-the-driver-seat-asymmetry/)与[引导不是占有](../guidance-is-not-ownership/)所追溯的。自我陈述把签字者自身的能动性向外分配给器械之处，恰恰在相反的方向上：在于把签字建议书描述为主要出自代理而非自己的那 48% 受试者（以及每当把引用 AI 作为来源读作将判断归功于它、而非仅仅记录某条论据从何处进入会话之时）——这种表述把决断的作者身份归给了一件工具，而这一矛盾在下游表现为签字建议书的后果依然回到签字者身上。至于某位分析师究竟是在一小时的限时内充分权衡了反方论据，还是快速采纳了代理的框架，那是他们在时间压力下如何行使判断的问题，而不是决策中心转移到了提示词身上：时限与现成论据设定的是从头搭建反方论证的局部标价，而不是做出选择本身；在该标价下走低代价路径依然是一次选择，唯有当这一持续进行的选择在叙述中被略去时——无论是在把功劳归给代理的自我陈述中，还是在将每一次采纳都记为代理拍板的计分规则中——决定权才会被读作移置到了器械身上，因为能动性无法从外部被削弱，只能被行使，或在自我陈述中从内部被否认与让渡，正如[能动性、矛盾与权力的移置](../agency-contradiction-and-the-relocation-of-power/)、[让渡主权的幂律法则](../the-power-law-of-surrendered-agency/)与[自我价值感与所有权](../ownership-and-self-worthiness/)所追溯的。

When the report turns to the post-task survey, it reads both the citation split and the ownership split backwards by folding two distinct axes into a single verdict of disempowerment. On the first axis—how an argument entered the written justification—77 percent of analysts repeated arguments from the session, while across all participants 15 percent cited the agent as a source and 85 percent did not; on the second axis—where authorship of the signed recommendation is ascribed—52 percent described the final recommendation as more their own and 48 percent described it as more the agent's. Because only the human practitioner is the first-person causal origin who initiates the inquiry, weighs the input, makes the choice, and signs the recommendation, an instrument—whether a compiler, a statistical package, or a coding agent—is a finite tool leveraged in that decision, without a first-person edge of its own to choose, not an epistemic authority or co-author (with the fact that the downstream consequences of the signed recommendation remain inalienably with the signer serving as the downstream evidence of that first-person origin, not its precondition); why would the holder of agency credit a tool for the judgment? The 85 percent who do not cite the AI in their justification are not exhibiting a blind spot, since the 77 percent versus 15 percent gap records how often a session argument entered prose without the tool being named as its provenance, not who made the call; and the 52 percent who describe the signed recommendation as their own are keeping description aligned with the first-person origin of the choice, as traced in [Causality Stays at the Edge That Steers](../causality-stays-at-the-edge-that-steers/), [The Inversion of the Harness and the Sovereignty of the Driver's Seat](../the-inversion-of-the-harness-and-the-driver-seat-asymmetry/), and [Guidance Is Not Ownership](../guidance-is-not-ownership/). Where a self-description allocates the signer's own agency outward to an instrument is in the opposite direction: in the 48 percent who describe the signed recommendation as more the agent's than their own (and whenever citing the AI as a source is read as crediting it for the judgment rather than noting where an argument entered the session), attributing authorship of the call to a tool—a contradiction registered downstream by the fact that the consequences of the signed recommendation still return to the signer. Whether any given analyst weighed the counter-case thoroughly or took up the agent's framing quickly under a one-hour clock is a question of how they exercised judgment under time pressure, not a transfer of the decision center to the prompt: the clock and the pre-built argument set the local price of building a counter-case from scratch, not the selection; taking the lower-cost path under that price is still a selection, and only where that ongoing selection is left out of the account—in a self-description that credits the agent, or in a scoring that books each uptake as the agent deciding—does the power to decide read as relocated onto the instrument, since agency cannot be eroded from outside, only exercised, or denied and surrendered in self-description from inside, as traced in [Agency, Contradiction, and the Relocation of Power](../agency-contradiction-and-the-relocation-of-power/), [The Power-Law of Surrendered Agency](../the-power-law-of-surrendered-agency/), and [Ownership and Self-Worthiness](../ownership-and-self-worthiness/).

## 四、 参考分布与被外移的权威 / 4. Reference Distribution Versus Relocated Authority

一旦“AI 是替人类做决定的因果中心”这一前提预设从一开始就被写进实验设计，数据集便不再充当对该前提的检验，而是变成一件道具，供选择性解释用来让该假设显得具有经验支撑。当观察者持守一个免于修正的固定先验时，数据便沿两条分叉的轨道得到解释：凡是印证该先验的行为与归因频率——与抛硬币倾向之间 86% 的匹配率、事先表明偏好的 38 个案例中 60% 对比 6% 的改选率落差、77% 的论据复述率，以及 48% 将建议描述为主要出自代理的比例——都被直接记作代理正在替人拍板定案的证据；与此同时，凡是未印证该先验的自我报告数据——85% 未引用该工具的受试者、52% 将建议描述为主要出自自己的受试者，以及两组受试者之间 71 分对比 73 分（满分 100 分）这一近乎持平的信心得分——则一概不被允许用来质疑该前提，反而被倒置解释为否认、缺乏自知或不自知的俘获。为了维持所持前提的内部自洽而重编码自我报告轴线上的反面证据，正是[关于归因](../guan-yu-gui-yin/)所追溯的免疫操作。它形成一个自我强化的闭合回路，使偏离制度图谱的回应被倒读为对该图谱的进一步印证，正如[恶是投射出的抗拒](../evil-as-projected-resistance/)所剖析的；回路之所以闭合，是因为新进入的数据透过一个免于重绘的坐标系来计分，正如[信念如何真正改变](../how-belief-actually-changes/)所追溯的。按照该报告自身的标准，若照单全收这套选择性记账，把它当作定论，认为如何理解自己或他人使用代理的方式已由报告替人敲定，便会构成它所警告的同一种判断让渡：读者把解释这一步写成已在别处拍板定案，将因果权能向外分配给了报告的框架，其方式正如[验证中因果权能的分配](../the-allocation-of-causal-power-in-validation/)与[从可辩护的主张到教条的反转](../the-reversal-from-defensible-claim-to-dogma/)所剖析的。

```mermaid
flowchart TD
    subgraph S_Base["经验记录：行为频率与自我报告频率"]
        direction TB
        B_Data["一小时二元分叉下的数据集：86% 倾向匹配率，94% 确认与 60% 修正（n = 38）；85% 未引用工具且 52% 归为己出"]
    end
    subgraph S_ReadA["读法 A：AI 中心先验下的选择性双重记账（数据作为道具）"]
        direction TB
        A_Conf["印证先验的频率（86% 匹配、77% 复述、48% 归于代理）：被直接记作证据"]
        A_Deny["未印证先验的自我报告（85% 未引用、52% 归为己出、71 对 73 信心得分）：被倒置解释为否认与俘获"]
        A_Irony["闭合回路与自指反转：照单全收该裁决便让渡了读者自身的解释步骤"]
        A_Conf --> A_Irony
        A_Deny --> A_Irony
    end
    subgraph S_ReadB["读法 B：卸下前提预设后的连贯读法（参考分布）"]
        direction TB
        R_Ref["反转的解释与基线：记录从业者如何在时间压力下借助工具确认（94%）或修正（60%）方案"]
        R_Center["决策中心留在签字者手中：从业者使用工具，将作者身份留在做出选择的第一人称原点（后果由此随之产生）并主导下一次决断"]
        R_Ref --> R_Center
    end
    B_Data -.->|"透过固定的 AI 中心先验过滤"| A_Conf
    B_Data -.->|"重编码自我报告以护卫先验"| A_Deny
    B_Data ==>|"卸下先验：持守为校准基线"| R_Ref
    style S_Base fill:#161b22,stroke:#58a6ff,stroke-width:1.5px,color:#58a6ff
    style S_ReadA fill:#161b22,stroke:#f85149,stroke-width:1.5px,color:#f85149
    style S_ReadB fill:#161b22,stroke:#3fb950,stroke-width:1.5px,color:#3fb950
    style B_Data fill:#0d1117,stroke:#58a6ff,stroke-width:1px,color:#f0f6fc
    style A_Conf fill:#0d1117,stroke:#d29922,stroke-width:1px,color:#f0f6fc
    style A_Deny fill:#0d1117,stroke:#f85149,stroke-width:1px,color:#f0f6fc
    style A_Irony fill:#0d1117,stroke:#f85149,stroke-width:1px,color:#f0f6fc
    style R_Ref fill:#0d1117,stroke:#a371f7,stroke-width:1px,color:#f0f6fc
    style R_Center fill:#0d1117,stroke:#3fb950,stroke-width:1px,color:#f0f6fc
```

Once the presupposition that the AI is the causal center deciding for the human is installed in the experimental design from the beginning, the dataset stops functioning as a test of that premise and becomes a prop to make the assumption sound empirical through selective interpretation. When an observer holds a fixed prior exempted from revision, the data are explained along two divergent tracks: confirming behavioral and attribution frequencies—the 86 percent match with the coin-flipped lean, the 60 percent versus 6 percent switch differential among the 38 prior-preference cases, the 77 percent argument repetition, and the 48 percent who describe the recommendation as more the agent's—are booked directly as evidence that the agent is settling the decisions; meanwhile, non-confirming self-report data—the 85 percent who do not cite the tool, the 52 percent who describe the recommendation as more their own, and the near-equal confidence of 71 versus 73 out of 100 across the two groups—are not allowed to register against the premise, but are inverted into denial, lack of awareness, or unacknowledged capture. Recoding counter-evidence on the self-report axis to keep a held premise internally coherent is the exact immunizing move traced in [On Attribution](../guan-yu-gui-yin/), feeding a closed self-reinforcing loop where responses that diverge from an institutional map are read back as further confirmation of the map as in [Evil as Projected Resistance](../evil-as-projected-resistance/), because incoming data are scored through a coordinate exempted from re-drawing as traced in [How Belief Actually Changes](../how-belief-actually-changes/). By the report's own standard, taking that selective accounting at face value as settling how one should understand one's own or others' use of agents would count as the same surrender of judgment it warns against: the reader writes the interpretive step as settled elsewhere, allocating causal power outward to the report's framing in the manner dissected in [The Allocation of Causal Power in Validation](../the-allocation-of-causal-power-in-validation/) and [The Reversal from Defensible Claim to Dogma](../the-reversal-from-defensible-claim-to-dogma/).

```mermaid
flowchart TD
    subgraph S_Base["Empirical Record: Behavioral & Self-Report Frequencies"]
        direction TB
        B_Data["Dataset Under 1-Hour Binary Forks: 86% lean match, 94% confirm / 60% revise (n = 38); 85% non-citation & 52% self-ownership"]
    end
    subgraph S_ReadA["Reading A: Selective Double-Accounting Under AI-as-Center Prior (Data as Prop)"]
        direction TB
        A_Conf["Confirming Frequencies (86% match, 77% repetition, 48% agent-ownership): Booked as direct evidence"]
        A_Deny["Non-Confirming Self-Report (85% non-citation, 52% self-ownership, 71 vs. 73 confidence): Inverted into denial & capture"]
        A_Irony["Closed Loop & Reflexive Turn: Taking the verdict at face value surrenders the reader's own interpretive step"]
        A_Conf --> A_Irony
        A_Deny --> A_Irony
    end
    subgraph S_ReadB["Reading B: Coherent Reading Without the Presupposition (Reference Distribution)"]
        direction TB
        R_Ref["Reversed Explanation & Baseline: Records how practitioners confirmed (94%) or revised (60%) with a tool under time pressure"]
        R_Center["Decision Center Kept at the Signer: Practitioner uses the tool, keeps authorship at the first-person origin that chooses (from which consequences follow) & owns the next call"]
        R_Ref --> R_Center
    end
    B_Data -.->|"Filtered through fixed AI-as-center prior"| A_Conf
    B_Data -.->|"Self-report recoded to protect prior"| A_Deny
    B_Data ==>|"Prior dropped: held as calibrated baseline"| R_Ref
    style S_Base fill:#161b22,stroke:#58a6ff,stroke-width:1.5px,color:#58a6ff
    style S_ReadA fill:#161b22,stroke:#f85149,stroke-width:1.5px,color:#f85149
    style S_ReadB fill:#161b22,stroke:#3fb950,stroke-width:1.5px,color:#3fb950
    style B_Data fill:#0d1117,stroke:#58a6ff,stroke-width:1px,color:#f0f6fc
    style A_Conf fill:#0d1117,stroke:#d29922,stroke-width:1px,color:#f0f6fc
    style A_Deny fill:#0d1117,stroke:#f85149,stroke-width:1px,color:#f0f6fc
    style A_Irony fill:#0d1117,stroke:#f85149,stroke-width:1px,color:#f0f6fc
    style R_Ref fill:#0d1117,stroke:#a371f7,stroke-width:1px,color:#f0f6fc
    style R_Center fill:#0d1117,stroke:#3fb950,stroke-width:1px,color:#f0f6fc
```

一旦卸下将 AI 视作因果中心的前提预设，将这些数字作为参考分布而非权威已发生转移的裁决来持守——正如[专家经验作为参考而非替代](../expertise-as-reference-not-replacement/)对临床与群体图谱所追溯的那样——便能让这条基线真正有用。它让从业者知道：一个被设定偏向某一方的代理——作为既有痕迹的有限投射，它不具备做出选择的第一人称前沿（因此也不承担决断的任何下游后果），正如[超越投射](../beyond-the-projection/)与[你的代码库即是记忆](../your-codebase-is-memory/)所追溯的——会为该方构建出流畅而连贯的论证；而在陌生领域限时一小时、两个选项都言之成理的会话中，在从业者未主动检验反方论据时，它的框架曾被频繁采纳。决策中心依然留在挑选模型、审阅其输出并在承载自身权威的建议书上签字的分析师手中。这项研究记录了当第二意见在场时，决策在那些约束条件下是如何推进的。它既没有挪动决策中心，也没有确立该中心可以从外部被挪动。此类模式提供了一条可供日后选择对照比较的参考基线；它们并不导致那些选择，正如[个体抉择是唯一的因果杠杆](../individual-choices-as-the-only-causal-levers/)所追溯的。任何具体个人如何对待这一模式，或如何对待下一次模型输出，依然是群体统计量无法替人敲定的个体抉择。

Once the AI-as-center presupposition is dropped, holding those numbers as a reference distribution rather than a verdict of relocated authority—as [Expertise as Reference, Not Replacement](../expertise-as-reference-not-replacement/) traces for clinical and population maps—keeps the baseline genuinely useful. It informs a practitioner that an agent set to favor one side—a finite projection of prior traces without a first-person edge to choose (and therefore bearing none of the downstream consequences of the call), as traced in [Beyond the Projection](../beyond-the-projection/) and [Your Codebase Is Memory](../your-codebase-is-memory/)—will build a fluent, coherent case for that side, and that in a one-hour session in an unfamiliar domain where both options are defensible its framing was frequently adopted unless the practitioner actively tested the counter-case. The decision center remains with the analyst who selects the model, reviews its output, and signs the recommendation that carries their authority. The study documents how decisions went under those constraints when a second opinion was present. It does not relocate the center, nor does it establish that the center can be moved from outside. Patterns of this kind supply a reference against which later choices can be compared; they do not cause those choices, as traced in [Individual Choices as the Only Causal Levers](../individual-choices-as-the-only-causal-levers/). How any given person relates to the pattern, or to the next model output, remains an individual choice that the collective statistic does not settle.

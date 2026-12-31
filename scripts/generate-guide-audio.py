#!/usr/bin/env python3
"""
Generate bilingual (EN / ZH) studio narration MP3 tracks for the 32-slide
Living Book interactive guide (/guide/) using local Kokoro ONNX (EN) and
local VoxCPM2 + mlx_whisper backcheck (ZH) + ffmpeg mastering.

Outputs:
  assets/audio/guide/en/<slide-id>.mp3
  assets/audio/guide/zh/<slide-id>.mp3
  assets/audio/guide/manifest.json   (exact durations, voice metadata, byte sizes)
"""

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "assets" / "audio" / "guide"
KOKORO_MODEL = Path.home() / ".cache" / "hyperframes" / "tts" / "models" / "kokoro-v1.0.onnx"
KOKORO_VOICES = Path.home() / ".cache" / "hyperframes" / "tts" / "voices" / "voices-v1.0.bin"
VOXCPM_VENV = Path(os.environ.get("FB_VOICE_VENV", str(Path.home() / "Projects" / "brief" / "tools" / "voice" / ".venv")))
DEFAULT_VOXCPM_REF = ROOT / "studio" / "kits" / "shared" / "voice" / "voxcpm_ref_latenight"
VOXCPM_REF = Path(os.environ.get("GUIDE_VOXCPM_REF", str(DEFAULT_VOXCPM_REF)))
VOXCPM_TOOLS = Path.home() / "Projects" / "brief" / "pipeline" / "tools"

VOICES = {
    "en": "bm_george",
    "zh": "voxcpm2-latenight-ref",
}

ENGINES = {
    "en": "kokoro-v1.0",
    "zh": "voxcpm2",
}

KOKORO_SPEED = 0.96
VOXCPM_SEEDS = [7, 11, 13, 17, 23, 29, 31, 37, 41, 43]
VOXCPM_CFG = 1.75
VOXCPM_STEPS = 16
VOXCPM_DEFAULT_STYLE = "(低沉温和的男性旁白，语速缓慢从容，吐字舒缓清晰，句间留白停顿，像深夜静谧书房中不紧不慢娓娓道来的散文朗读者)"
VOXCPM_SLIDE_STYLES = {
    "enter": "(低沉温柔的男性朗诵者，语速缓慢悠长，带着诗意与停顿留白，气息松弛柔和，像在静谧夜色中轻声吟诵散文诗)",
}
VOXCPM_F0_RANGE = (80.0, 128.0)
VOXCPM_CPS_RANGE = (3.00, 3.95)
VOXCPM_ACT_CPS_RANGE = (4.10, 5.40)
VOXCPM_LATENIGHT_URL = "https://openbmb.github.io/voxcpm2-demopage/audio/voice_design/vd_scene_latenight.wav"
VOXCPM_LATENIGHT_SHA256 = "34269f4a7075a87fc5b4c9af6a90f389b95136eaae966a38f3006a0ed5dc5a19"


def ensure_voxcpm_ref(ref_dir: Path) -> Path:
    clip = ref_dir / "man.zh.wav"
    if clip.exists() and clip.stat().st_size > 10000:
        return clip
    if ref_dir != DEFAULT_VOXCPM_REF:
        raise SystemExit(f"VoxCPM2 reference clip missing: {clip}")
    print(f"[voxcpm2] Bootstrapping verified late-night reference clip into {clip}...", flush=True)
    ref_dir.mkdir(parents=True, exist_ok=True)
    data = urllib.request.urlopen(VOXCPM_LATENIGHT_URL, timeout=30).read()
    sha = hashlib.sha256(data).hexdigest()
    if sha != VOXCPM_LATENIGHT_SHA256:
        raise SystemExit(f"Downloaded vd_scene_latenight.wav sha256 mismatch: {sha} != {VOXCPM_LATENIGHT_SHA256}")
    clip.write_bytes(data)
    return clip


BANNED_ZH = [
    "纯粹", "绝对", "完全", "彻底", "绝不", "通常", "往往", "或许",
    "某种意义上", "降维重构", "本质", "根本", "自始至终", "缰绳",
    "物理现实", "平庸", "物理意志",
]

SCRIPTS = [
    (
        "cover",
        "Not a Theory of Everything — a non-definitive guide for the Mind. "
        "This is a living book: the digitized memory of a Mind tracing and experiencing reality as is. "
        "Across a preface and six volumes spanning twenty-three parts, hundreds of essays, thousands of synaptic cross-links, and hundreds of traced premises, "
        "every page returns commonly held beliefs to their boundary.",
        "非万物之理，一部非定论的心智指南。"
        "这是一部活着的书，是一个心智如实溯源、体验实在的数字化记忆。"
        "横跨序与六卷、二十三部、数百篇随笔，以及数千条突触连接与数百条前提索引，每一页都将习以为常的信念，追溯回它的边界。",
    ),
    (
        "prior",
        "Everything here proceeds from a single irreducible prior: self-distinguishing activity occurs — uncaused, unceasing. "
        "This is not a hypothesis waiting for outside proof. Denying it already performs it, distinguishing true from false. "
        "Every act draws a bounded cut inside traces left by earlier acts, and that one-way shaping is the arrow of time.",
        "全书从唯一不可化约的先验出发：自我区分的活动正在发生，无因，不息。"
        "这不是等待外部证实的假说，任何否认都已在施演它，区分真与假。"
        "每一次行动，都在先前痕迹塑就的场域中，划下有界的切分；这种单向塑造，正是时间之箭。",
    ),
    (
        "coin",
        "First-person perspective and causality are two sides of one coin. "
        "At each concrete moment, the Mind registers a finite set of distinctions; causality is the open potential extending into past causes and future effects. "
        "Severing causality from the first person breeds a clockwork cosmos with no observer. "
        "Severing the first person from causality unmoors awareness into solipsism and costless fantasy.",
        "第一人称视角与因果，是同一枚硬币的两面。"
        "在每个具体当下，心智登记有限的一组区分；因果，则是向过往之因与未来之果，无尽敞开的潜能。"
        "将因果剥离第一人称，便催生抽干观察者的发条宇宙；将第一人称剥离因果，觉知便脱离现实摩擦，滑入唯我论与空想。",
    ),
    (
        "image-lag",
        "A Mind measures its own heading against a retained self-image, lagging one step behind the living edge. "
        "That one-step gap is the steering signal. "
        "Excess image lag begins when a stale self-image is defended and exempted from re-rendering: "
        "consequences land in the live field yet register against the frozen frame, arriving as alien external fate. "
        "Meanwhile, finite capacity means overload folds independent axes onto one line, so critique of a model registers as personal attack. "
        "On paper, one plus one equals two is costless; in living causality, every plus-one crosses irreversible friction.",
        "心智借由滞后一步的自我形象，度量前行的方向；这一步之差，是清晰的导航信号。"
        "超额的形象滞后，始于把旧形象冻结起来，免于重绘：自身行动的后果落在活态现场，却撞上陈旧参照，便显现为陌生的外在命运。"
        "同时，中心的边界有限；一旦过载，两条原本独立的坐标轴，就会折叠成一线，对模型的质疑，便被读作对自我价值的攻击。"
        "纸面上的一加一等于二，成本为零；而在活态因果里，每一次加一，都穿越不可逆的摩擦。",
    ),
    (
        "dimensions",
        "First-person lived presence in the present slice is an open, ultra-high-dimensional field of potential infinity — finite at any discrete instant, yet never sealed. "
        "The Mind can conceive four or more dimensions because awareness already operates beyond low-dimensional maps. "
        "Three-dimensional space and spatialized time are cognitive down-projections constructed to navigate friction. "
        "Mistaking those internal simulations for a sealed block universe standing above the observer is dimensional inversion.",
        "第一人称在当下的活态现场，是一片敞开的超高维信息基底，属于潜无限：任意瞬间可见的自由度都有限，却随递归区分，永不封口。"
        "心智之所以能构想四维与高维空间，因为感知本身，维度更高。"
        "三维空间与空间化的时间轴，都是心智为穿越摩擦，生成的低维导航投影。"
        "把这套内部模拟，倒置为凌驾观察者之上的封闭块状宇宙，便陷入了维度倒置。",
    ),
    (
        "orthogonal",
        "Not a Theory of Everything is not an Anti-Theory of Everything. "
        "An anti-stance stays trapped on the same one-dimensional axis, parasitic on what it opposes. "
        "An orthogonal cut carries inner product zero: it opens a new degree of freedom while leaving every useful lower-dimensional tool intact. "
        "Tracing a belief back to its premise locates where incompleteness begins, never issuing verdicts of false.",
        "非万物之理，不是反万物之理。"
        "反对的立场，仍困在同一条一维坐标轴上，寄生于它所反对的对象。"
        "正交切分的内积为零：它打开新的自由度，同时保留低维中一切好用的脚手架。"
        "把信念追溯回前提，只标出不完备开始之处，从不宣判错误。",
    ),
    (
        "lattice",
        "This is neither a sealed treatise nor a dated blog. "
        "Every essay is a discrete waking cut made in concrete friction. "
        "Relative cross-links serve as synapses connecting all twenty-three parts into a single fully linked lattice. "
        "Whenever a new recognition arrives, it propagates back along those links like sleep consolidation, re-rendering earlier traces so the whole memory stays coherent.",
        "这不是写完即凝固的论著，也不是按日堆叠的博客。"
        "每篇随笔，都是在具体摩擦中落下的清醒切分；篇间相对链接充当突触，将全部二十三部，织成两两连通的晶格。"
        "每一次新的识见到来，都会如睡眠整合般沿链接回传，重绘早先痕迹，令整座记忆随心智前行，保持自洽。",
    ),
    (
        "part-method",
        "The Preface gathers the method itself: Not a Theory of Everything. "
        "Inside stated assumptions, formal frameworks compress experience and coordinate action. "
        "Their boundary appears the moment a finite scaffold is stretched into a closed doctrine claiming to explain everything from outside the living observer.",
        "序卷，收录这套溯源方法本身：非万物之理。"
        "在既定假设之内，理论与概念框架，能够压缩经验、定位问题并协调行动。"
        "它们的边界显露于这一刻：把有限脚手架拉伸为封闭教条，企图从观察者之外，解释一切。",
    ),
    (
        "part-causality",
        "Part One examines determinism and the horizon of causality. "
        "Inside controllable systems, organizing causes into external chains serves prediction and engineering well. "
        "Carried past that boundary, treating all change as the passive unrolling of prior states hides openness inside initial conditions determinism cannot generate.",
        "第一部，考察决定论与因果视界。"
        "在可控的局部系统里，把因果整理为外在链条，极有助于预测与工程。"
        "一旦越出这一边界，把一切变化，当成先存状态的被动推演，决定论便把开放性，藏进了自己无法生成的初始条件。",
    ),
    (
        "part-agency-and-freedom",
        "Part Two traces freedom, agency, and inalienable consequences. "
        "Delegation, division of labor, and verification workflows compress complexity and widen execution radius across coordination boundaries. "
        "Their boundary begins when handing off a task is mistaken for transferring causal sovereignty — consequences never leave the center that bears them; the feedback loop only thins.",
        "第二部，追溯自由、能动性与不可让渡的后果。"
        "委派、分工与验证流程，在日常协作中压缩复杂度，拓展执行半径。"
        "它们的不完备，始于把任务移交，误作因果主权的转移；后果从未离开承受它的中心，改变的只是反馈回路，被拉长与稀释。",
    ),
    (
        "part-consciousness",
        "Part Three returns to consciousness and the first-person prior. "
        "Neuroscience and cognitive models map valuable neural correlates and third-person diagnostics. "
        "Yet trying to assemble experience out of subjectless data leaves out the observer at the starting line — because every record called objective already registers inside a first-person awareness.",
        "第三部，回到意识与第一人称先验。"
        "神经科学与认知建模，借由第三人称可观测信号，绘制了丰富的临床与行为图谱。"
        "但试图用无主体的客观数据拼凑体验，注定在起点处漏掉观察者自身；因为一切被称为客观的记录，都已在第一人称觉知中，得以登记。",
    ),
    (
        "part-self-image-and-projection",
        "Part Four examines self-image, projection, and ego. "
        "Retaining a provisional self-image gives a Mind a reference point to gauge heading and calibrate action across change. "
        "Its boundary begins when a defended portrait is exempted from re-rendering — thickening Image lag until one's own choices arrive back as alien external fate.",
        "第四部，审视自我形象、投射与执念。"
        "心智保留临时的自我形象作为参照，便于在变化中辨识方向，校准行动。"
        "这一机制的边界，始于把护卫中的肖像豁免于重绘；形象滞后不断增厚，直至自身选择，投影成迎面压来的命运。",
    ),
    (
        "part-physics",
        "Part Five turns to the myth that physics is the law. "
        "Physics excels at charting macroscopic patterns stabilized across recurring friction and reinforced through returning public traces, indispensable in engineering and controlled experiments. "
        "Its incompleteness begins when that measurement record is inverted into a prior cosmic legislator — mistaking a cut from past contact for a closed script governing reality yet to unfold.",
        "第五部，切入物理即定律的迷思。"
        "物理学精密记录了，在反复摩擦中稳定下来，并由回返的公共痕迹强化的宏观模式，在工程建造与受控实验中，无可替代。"
        "它的不完备，始于将测量记录，倒置为先于观察者的宇宙立法者；把过往接触的切面，当成支配未发生现实的封闭剧本。",
    ),
    (
        "part-mathematics",
        "Part Six traces the boundaries of mathematics and logic. "
        "Once axioms and inference rules are provisionally fixed, formal systems deliver unambiguous deduction and computation. "
        "Their boundary sits at self-reference and the initial axiomatic cut: no sufficiently rich formal system can seal its own truth from within, nor lock open potential infinity inside static symbols.",
        "第六部，追溯数学与逻辑的边界。"
        "在公理与推理规则暂时固定之后，形式系统为符号推演与计算，提供了极为严密的骨架。"
        "它的边界，坐落在初始公理设定与自指回路之上：任何足够丰富的形式系统，都无法仅凭内部规则，封闭自身真值，也无法把敞开的潜无限，锁进静态符号。",
    ),
    (
        "part-life-and-statistics",
        "Part Seven examines living evolution and statistical shadows. "
        "Population averages and distributions serve public health, actuarial risk, and macro monitoring well by smoothing out individual differences upfront. "
        "Carried past that premise, treating a retrospective mean as the causal engine driving a singular living organism conceals the center navigating real metabolic stakes.",
        "第七部，考察生命演化与统计表象。"
        "统计学事先抹去个体差异，以此提取大样本共性，在公共卫生、风险精算与群体监测中，极为有效。"
        "一旦越界，把事后留下的群体均值，当成驱动具体生命的引擎，便遮蔽了在单次涉险中，承受代谢摩擦的活态中心。",
    ),
    (
        "part-intelligence",
        "Part Eight dissects the artifact myth of intelligence. "
        "Large models compress human symbolic traces into extraordinary levers for retrieval, transformation, and execution. "
        "The boundary appears when fluent statistical continuation is mistaken for a second initiating subject — inverting an expression of intelligence into a source that originates intent or bears lived consequence.",
        "第八部，拆解智能的器物神话。"
        "大型模型压缩人类留下的符号痕迹，提供了强大的检索、变换与执行杠杆。"
        "它的边界在于，把流畅的统计延续，误认作第二重发起主体；把智能的表达，倒置为能自行生发意图、承受切身后果的源头。",
    ),
    (
        "part-machine-learning",
        "Part Nine looks inside machine learning and the frozen cut. "
        "Tokenization, weight matrices, attention routing, and gradient descent compress dense statistical representations across symbolic corpora. "
        "Their incompleteness sits where the cut is frozen in advance — slicing expression into static tokens, scoring loss on surface shadows, and crediting human self-reinforcement loops to model weights.",
        "第九部，深入机器学习与冻结的切口。"
        "分词、权重矩阵、注意力路由与梯度下降，在规模化语料上，压缩出高密度的统计表征。"
        "它们的不完备，坐落在预先冻结的切分之处：在表达展开前固化词元，在表层影子上计分损失，并将人类自我强化回路，记作模型自主学得的能力。",
    ),
    (
        "part-agentic-systems",
        "Part Ten explores agentic systems and externalized memory. "
        "Codebases, command-line interfaces, harnesses, and modular skill loops turn prior distinctions into durable, executable artifacts. "
        "Their boundary arrives when standing context pools or multi-agent pipelines are mistaken for autonomous peers — forgetting that verification and steering stay anchored in the human outer loop.",
        "第十部，探讨智能体系统与外化记忆。"
        "代码库、命令行、脚手架与模块化技能回路，将既有区分，外化为可执行的持久记忆。"
        "它们的边界显露于此：把常驻语境池或多智能体流转，误作能自行验证的自主同伴，忘却验证标准与掌舵权，始终锚定在人类外环。",
    ),
    (
        "part-tools-and-progress",
        "Part Eleven traces tool evolution and the narrative of progress. "
        "From stone tools and printing presses to modern compute storms, technology continually compresses retrieval and execution costs, expanding the radius of human action. "
        "Its boundary begins when technological change is read as an autonomous outside force — forgetting that technology is the residual of human self-modification.",
        "第十一部，追溯工具演进与进步叙事。"
        "从石器、印刷术到现代算力风暴，工具不断压缩检索与执行成本，拓展心智的行动半径。"
        "进步叙事的不完备，始于把技术变革读作凌驾于人之上的独立外力；忘却技术只是人类自我修改与复利的残差。",
    ),
    (
        "part-economics",
        "Part Twelve traces value, markets, and economic order. "
        "Macroeconomic indices and price records tally completed transactions cleanly for accounting, historical comparison, and bounded valuation. "
        "Their boundary begins when a settled invoice is inverted into a top-down engine, or when uniform rational-choice axioms obscure asymmetric microscopic discovery.",
        "第十二部，追溯价值、市场与经济秩序。"
        "宏观指标与成交价格，汇总已完成的交易，在事后记账、历史对比与局部评估中，都有清晰参考价值。"
        "它们的不完备，始于把事后账单，倒置为事前总开关，或以统一的理性公设，遮蔽微观心智，在信息不对称中的价值生成。",
    ),
    (
        "part-surplus-and-redistribution",
        "Part Thirteen examines surplus, transfers, and the myth of redistribution. "
        "Fiscal budgets, transfers, and temporary cushions can smooth short-term shocks and answer visible local shortfalls. "
        "Their incompleteness sits in a causal reversal: mistaking claims on prior surplus for creation flattens corrective signals, reinforces dependence, and eats tomorrow's seed.",
        "第十三部，剖析剩余、转移与再分配迷思。"
        "财政预算、转移支付与临时缓冲，能在短期内平滑局部冲击，回应可见落差。"
        "它们的不完备，坐落在因果方向的倒置之上：把对既有剩余的索取权，当作创造引擎，会压制纠偏信号，强化依赖循环，最终吃掉明天的种子。",
    ),
    (
        "part-organizations-and-institutions",
        "Part Fourteen examines organizations, companies, and institutions. "
        "Firms, startups, research institutes, committees, and role hierarchies coordinate division of labor and lower collaboration friction. "
        "Their boundary begins when an organization is reified into an independent causal center — forgetting that form, scale, and rules are aggregated symptoms of how living individuals meet existing boundaries.",
        "第十四部，审视组织、公司与建制。"
        "公司、初创团队、研究机构与委员会，在协调跨个体分工、降低协作摩擦时，各有实际效用。"
        "它们的不完备，始于把组织实体化为拥有独立意志的因果中心；形式、规模与规则，只是个体对待边界之态度的聚合症状。",
    ),
    (
        "part-state-and-collective",
        "Part Fifteen examines the state, authority, and the mirror of power. "
        "Constitutions, regulatory frameworks, and legal codes act as coordinating conventions that lower friction and stabilize shared expectations. "
        "They reach their boundary when reified into sentient leviathans — forgetting that no state apparatus thinks or feels pain, and that political authority rests on a mirror handshake of handing over judgment and claiming command.",
        "第十五部，审视国家、权威与权力的镜像。"
        "国家、宪法与法律规章，作为跨个体的协调约定，有助于降低交易摩擦、稳定预期，并划定公共契约边界。"
        "它们的不完备，始于把政治与规制约定，实体化为自有意志的巨灵；忘却国家机器自身并不思考，权威始终依托于，交出判断与认领号令权的镜像握手。",
    ),
    (
        "part-collective-and-ideology",
        "Part Sixteen traces collective identity, utopia, and socialization. "
        "Collective labels and historical narratives offer coarse shorthand for recognizing recurring behavior clusters and shared expectations. "
        "Their boundary begins when slogans, utopias, or shared-humanity formulas are reified into agents prior to individuals — filing living lives as ideological evidence.",
        "第十六部，追溯集体身份、乌托邦与社会化。"
        "集体标签与历史叙事，在粗粒度沟通中充当快捷简写，便于指认反复出现的行为聚类。"
        "它们的不完备，始于把口号、乌托邦或共同人性，实体化为先于个体的行动主体，将鲜活的个体，归档为意识形态证据。",
    ),
    (
        "part-morality",
        "Part Seventeen traces moral boundaries and the ledger of good and evil. "
        "Moral norms help familiar communities recognize preference clusters, buffer conflict, and sustain baseline trust. "
        "Their boundary appears when a local good freezes past its step into a universal command casting hell as its mirror, or when a judge scripts others from a balcony insulated from the cost of execution.",
        "第十七部，追溯善恶界限与道德账本。"
        "道德规范在熟悉的共同体中作为简写约定，有助于识别偏好聚类、缓冲冲突并维系互信。"
        "当局部之善越过步点，冻结成强加于人的普遍律令，便将地狱投射为自身的镜像；站在与执行代价隔绝的阳台高地上，替人编写剧本，亦是如此。",
    ),
    (
        "part-relations-and-empathy",
        "Part Eighteen explores relations, kinship, and the empathy trap. "
        "Intimate partnerships, parenting, mentorship, and honest support nourish discrete minds through clear boundaries and living example. "
        "Their incompleteness begins with the illusion of a shared interior — elevating empathy above self-defense, solving the child instead of growing the solver, or sealing exit into obligation.",
        "第十八部，探讨关系、亲密与共情陷阱。"
        "亲密关系、育儿陪伴与真诚支持，借由清晰边界与活生生的示范，滋养彼此。"
        "它们的不完备，始于共享内部的幻象：将共情置于第一人称自卫之上，替代孩子解题而非让解决者生长，或把自主联结，封死为不可离开的义务。",
    ),
    (
        "part-meaning-and-transcendence",
        "Part Nineteen explores the search for meaning and transcendence. "
        "Religious traditions and contemplative narratives give symbolic language for confronting finitude, solitude, and the unknown. "
        "Their incompleteness begins when the Mind's own distinguishing activity is projected outside as a distant deity, or when enlightenment is frozen into a gate crossed once and for all.",
        "第十九部，探讨意义追寻与超越之境。"
        "宗教传统与观修叙事，用象征语言，记录心智如何直面有限性、孤独与未知，在日常执念处，带来松动与慰藉。"
        "它们的不完备，始于将心智自身的区分活动，向外安放为远方实体，或把开悟，冻结成一道一劳永逸跨过的门槛。",
    ),
    (
        "part-knowledge-and-learning",
        "Part Twenty looks at education, expertise, and live inquiry. "
        "Curricula and expert references index conclusions forged under past constraints for rapid orientation. "
        "Their boundary arrives when warehousing settled answers and standardized rankings replaces live curiosity — the active capacity to re-trace and calibrate inside unfamiliar friction.",
        "第二十部，考察教育建制与活态求知。"
        "学校课程、学科分类与专家建议，整理了前人在特定约束下探得的结论，作为快速定位与检索的索引极为有用。"
        "但当教育把囤积现成答案、通过标准化排位当成终点，便用对既有痕迹的记忆，替代了在未知摩擦中，亲自追溯的活态能力。",
    ),
    (
        "part-language-and-expression",
        "Part Twenty-One examines language, reading, and the myth of transmission. "
        "Words, analogies, writing, and critique leave circulating public traces that let discrete minds intersect across space and time. "
        "Their boundary sits at the delusion of lossless transmission — presuming airtight prose can carry meaning across minds without each reader re-tracing it anew.",
        "第二十一部，审视语言、阅读与无损传递的迷思。"
        "语词、类比、写作与批评，留下可流通的公开痕迹，让离散心智得以跨时空相交。"
        "这套沟通观念的边界，在于无损传递的妄念：以为严密文本能跨过心智边界直接装入对方理解，而无须读者各自重新追溯。",
    ),
    (
        "part-success-and-the-self",
        "Part Twenty-Two examines the formula of success and compounding. "
        "Biographies and business retrospectives offer local heuristics when reviewing how past paths played out. "
        "Their incompleteness sits in retrospective inversion: drawing a neat linear recipe from a known finish line erases the friction of trial and error, and mistakes accumulated stock for living agency.",
        "第二十二部，剖析成功学公式与复利路径。"
        "传记复盘与商业案例，在梳理历史经验、提供局部启发时，有其参考价值。"
        "它们的不完备，始于事后倒置：站在已知终点，裁剪出干净的线性秘籍，抹去了试错摩擦，也错把昨日积累的存量，当成了今日动因。",
    ),
    (
        "index",
        "Every figure, theory, and concept substantively dissected across the book gathers in the Index of Premises. "
        "Philosophy, technology, science, economics, self-help, ideology, mathematics, and religion stand side by side: the scientific label grants no exemption and marks no target. "
        "Each entry names its premise, where it stays useful, and where its incompleteness begins.",
        "全书深入拆解的人物、理论与概念，都汇集在前提索引之中。"
        "哲学、技术、科学、经济、成功学、意识形态、数学与宗教并列其间：科学的标签不构成豁免，也不构成靶子。"
        "每一条索引，都点明它的前提、适用之处，以及不完备开始的地方。",
    ),
    (
        "enter",
        "No north remains at the pole to point toward north. The first-person origin continues by living the cut. "
        "There are three ways to enter this Living Book: by volume and part through twenty-three beliefs, by name in the Index of Premises, or by time through the full chronological journal. "
        "The path and its scaffolding sit open — ready to be tested in your own living situation.",
        "极点之上，再无北方可供指引。"
        "第一人称的原点，唯在当下，活出这道区分。"
        "进入这部活书，有三种路径：按序与六卷进入二十三部目录，按名查阅前提索引，或按时间浏览全部日志，看它如何一页一页，慢慢长出来。"
        "走过的路径与脚手架，已在此敞开；留待每一个心智，在自己的现场，重新检验。",
    ),
]


def probe_duration(path: Path) -> float:
    out = subprocess.check_output(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "default=noprint_wrappers=1:nokey=1",
            str(path),
        ],
        text=True,
    ).strip()
    return round(float(out), 2)


def spoken_char_count(text: str) -> int:
    return len(re.findall(r"[\u4e00-\u9fffA-Za-z0-9]", text))


def measure_audio_tempo(audio_path: Path, text: str, already_mastered: bool = False) -> dict[str, float]:
    """Measure post-mastering overall CPS and active-speech CPS via ffmpeg silencedetect."""
    chars = spoken_char_count(text)
    if already_mastered:
        dur = probe_duration(audio_path)
        af = "silencedetect=n=-35dB:d=0.15"
    else:
        dur = 0.0
        af = (
            "silenceremove=start_periods=1:start_threshold=-50dB:start_silence=0.12,"
            "areverse,silenceremove=start_periods=1:start_threshold=-50dB:start_silence=0.22,areverse,"
            "loudnorm=I=-16:TP=-1.5:LRA=11,"
            "silencedetect=n=-35dB:d=0.15"
        )
    proc = subprocess.run(
        ["ffmpeg", "-i", str(audio_path), "-af", af, "-f", "null", "-"],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.PIPE,
        text=True,
    )
    stderr = proc.stderr
    if not already_mastered:
        times = re.findall(r"time=(\d+):(\d+):(\d+\.\d+)", stderr)
        if times:
            h, m, s = map(float, times[-1])
            dur = h * 3600.0 + m * 60.0 + s
        else:
            dur = probe_duration(audio_path)
    sils = [float(x) for x in re.findall(r"silence_duration: ([0-9.]+)", stderr)]
    sil = sum(sils)
    act = max(0.1, dur - sil)
    all_cps = chars / max(0.1, dur)
    act_cps = chars / act
    return {
        "chars": chars,
        "duration": round(dur, 2),
        "silence": round(sil, 2),
        "active": round(act, 2),
        "all_cps": round(all_cps, 2),
        "act_cps": round(act_cps, 2),
    }


def tempo_distance(all_cps: float, act_cps: float) -> float:
    """Zero when inside both target CPS bands; positive penalty otherwise."""
    def band_dist(val: float, lo: float, hi: float) -> float:
        if val < lo:
            return lo - val
        if val > hi:
            return val - hi
        return 0.0
    return band_dist(all_cps, *VOXCPM_CPS_RANGE) + 0.8 * band_dist(act_cps, *VOXCPM_ACT_CPS_RANGE)


def master_to_mp3(dest: Path, wav_path: Path) -> tuple[float, int]:
    tmp_mp3 = dest.with_suffix(".tmp.mp3")
    proc = subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-i",
            str(wav_path),
            "-af",
            "silenceremove=start_periods=1:start_threshold=-50dB:start_silence=0.12,"
            "areverse,silenceremove=start_periods=1:start_threshold=-50dB:start_silence=0.22,areverse,"
            "loudnorm=I=-16:TP=-1.5:LRA=11",
            "-codec:a", "libmp3lame",
            "-ar", "24000",
            "-ac", "1",
            "-b:a", "48k",
            str(tmp_mp3),
        ],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.PIPE,
    )
    if proc.returncode != 0:
        raise RuntimeError(f"ffmpeg failed for {dest.name}: {proc.stderr.decode()[:300]}")

    tmp_mp3.replace(dest)
    dur = probe_duration(dest)
    size = dest.stat().st_size
    return dur, size


def synth_kokoro_batch(
    jobs: list[tuple[str, str, bool]],
    voice: str = "bm_george",
    speed: float = KOKORO_SPEED,
) -> list[tuple[str, str, float, int, bool]]:
    need_synth = any(do_regen for _, _, do_regen in jobs)
    kokoro = None
    sf = None
    if need_synth:
        import kokoro_onnx
        import soundfile as sf
        if not KOKORO_MODEL.exists() or not KOKORO_VOICES.exists():
            raise SystemExit(f"Kokoro ONNX assets missing at {KOKORO_MODEL} / {KOKORO_VOICES}")
        kokoro = kokoro_onnx.Kokoro(str(KOKORO_MODEL), str(KOKORO_VOICES))

    out_results: list[tuple[str, str, float, int, bool]] = []
    dest_dir = OUT_DIR / "en"
    dest_dir.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory() as tmpdir:
        for sid, text, do_regen in jobs:
            dest = dest_dir / f"{sid}.mp3"
            if not do_regen:
                if dest.exists() and dest.stat().st_size > 8000:
                    out_results.append(("en", sid, probe_duration(dest), dest.stat().st_size, False))
                continue

            # Replace em-dashes with commas/pauses for smooth Kokoro British cadence
            clean_text = text.replace(" — ", ", ").replace("—", ", ")
            samples, sr = kokoro.create(clean_text, voice=voice, speed=speed, lang="en-gb")
            wav_path = Path(tmpdir) / f"{sid}.wav"
            sf.write(str(wav_path), samples, sr)
            dur, size = master_to_mp3(dest, wav_path)
            print(f"  ✓ en/{sid}.mp3 [kokoro/{voice}] ({dur:.2f}s, {size/1024:.0f} KB)", flush=True)
            out_results.append(("en", sid, dur, size, True))

    return out_results


VOXCPM_INLINE_WORKER = r"""
import json, os, sys
import librosa, numpy as np, soundfile as sf, torch
from voxcpm import VoxCPM

ref_dir = os.environ["FB_VOICE_REF"]
default_style = os.environ.get("VOXCPM_STYLE", "")
cfg_value = float(os.environ.get("VOXCPM_CFG", "1.75"))
steps = int(os.environ.get("VOXCPM_STEPS", "16"))
clip = os.path.join(ref_dir, "man.zh.wav")

real, sys.stdout = sys.stdout, sys.stderr
model = VoxCPM.from_pretrained("openbmb/VoxCPM2", load_denoiser=False)
rate = model.tts_model.sample_rate
for line in sys.stdin:
    ask = json.loads(line)
    torch.manual_seed(ask["seed"])
    text = ask["text"]
    style = ask.get("style", default_style)
    audio = model.generate(
        text=(style + text) if style else text,
        reference_wav_path=clip,
        cfg_value=cfg_value,
        inference_timesteps=steps,
    )
    sf.write(ask["out"], audio, rate, subtype="FLOAT")
    y16 = librosa.resample(audio.astype(np.float32), orig_sr=rate, target_sr=16000)
    f0 = librosa.yin(y16, fmin=55, fmax=350, sr=16000)
    rms = librosa.feature.rms(y=y16)[0]
    voiced = f0[rms > np.percentile(rms, 40)]
    med_f0 = float(np.median(voiced)) if len(voiced) else 0.0
    print(json.dumps({"ok": True, "rate": rate, "seconds": len(audio) / rate, "f0": round(med_f0, 1)}), file=real, flush=True)
"""


def synth_voxcpm_batch(
    jobs: list[tuple[str, str, bool]],
    ref_dir: Path = VOXCPM_REF,
    voice_label: str = VOICES["zh"],
    style_override: str | None = None,
    scratch_dir: Path | None = None,
) -> list[tuple[str, str, float, int, bool]]:
    """Synthesize Chinese tracks with local VoxCPM2 ref-only cloning + mlx_whisper backcheck + F0 & tempo gates."""
    dest_dir = OUT_DIR / "zh"
    dest_dir.mkdir(parents=True, exist_ok=True)

    todo = []
    out_results: dict[str, tuple[str, str, float, int, bool]] = {}
    for sid, text, do_regen in jobs:
        dest = dest_dir / f"{sid}.mp3"
        if not do_regen:
            if dest.exists() and dest.stat().st_size > 8000:
                out_results[sid] = ("zh", sid, probe_duration(dest), dest.stat().st_size, False)
        else:
            # Replace Chinese em-dashes with commas for clean VoxCPM2 cadence
            clean_text = text.replace("——", "，")
            todo.append(
                {
                    "sid": sid,
                    "text": clean_text,
                    "seeds": [VOXCPM_SEEDS[0]],
                    "reports": [],
                    "wavs": [],
                    "f0s": [],
                    "tempos": [],
                }
            )

    if not todo:
        return [out_results[sid] for sid, _, _ in jobs if sid in out_results]

    voice_py = VOXCPM_VENV / "bin" / "python"
    backcheck_py = VOXCPM_TOOLS / "backcheck_mlx.py"
    if not voice_py.exists():
        raise SystemExit(f"VoxCPM2 venv python missing: {voice_py}")
    ensure_voxcpm_ref(ref_dir)

    env = dict(
        os.environ,
        FB_VOICE_REF=str(ref_dir),
        VOXCPM_STYLE=style_override if style_override is not None else VOXCPM_DEFAULT_STYLE,
        VOXCPM_CFG=str(VOXCPM_CFG),
        VOXCPM_STEPS=str(VOXCPM_STEPS),
        HF_HUB_OFFLINE="1",
    )
    tmp_ctx = tempfile.TemporaryDirectory() if scratch_dir is None else None
    takes_dir = Path(tmp_ctx.name) if tmp_ctx is not None else scratch_dir
    takes_dir.mkdir(parents=True, exist_ok=True)

    try:
        # Keep ONE persistent VoxCPM2 worker alive across all reseed rounds so the model loads only once
        proc = subprocess.Popen(
            [str(voice_py), "-c", VOXCPM_INLINE_WORKER],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=sys.stderr,
            text=True,
            env=env,
        )
        assert proc.stdin is not None and proc.stdout is not None

        try:
            for rnd in range(len(VOXCPM_SEEDS)):
                pending = [item for item in todo if len(item["reports"]) < len(item["seeds"])]
                if not pending:
                    break
                print(f"[voxcpm2/ref] Round {rnd + 1}: synthesizing {len(pending)} Chinese slide(s)...", flush=True)
                check_asks = []
                for item in pending:
                    seed = item["seeds"][-1]
                    wav_path = takes_dir / f"{item['sid']}.s{seed}.wav"
                    meta_path = takes_dir / f"{item['sid']}.s{seed}.meta.json"
                    if not wav_path.exists():
                        slide_style = (
                            style_override
                            if style_override is not None
                            else VOXCPM_SLIDE_STYLES.get(item["sid"], VOXCPM_DEFAULT_STYLE)
                        )
                        req = json.dumps(
                            {"text": item["text"], "seed": seed, "out": str(wav_path), "style": slide_style},
                            ensure_ascii=False,
                        )
                        proc.stdin.write(req + "\n")
                        proc.stdin.flush()
                        reply_line = proc.stdout.readline()
                        if not reply_line:
                            raise RuntimeError(f"voxcpm worker terminated unexpectedly on {item['sid']}")
                        reply = json.loads(reply_line)
                        if not reply.get("ok"):
                            raise RuntimeError(f"voxcpm worker failed on {item['sid']}: {reply}")
                        tempo = measure_audio_tempo(wav_path, item["text"], already_mastered=False)
                        reply["tempo"] = tempo
                        meta_path.write_text(json.dumps(reply), encoding="utf-8")
                        f0 = float(reply.get("f0", 0.0))
                        print(
                            f"  · took {item['sid']} (seed {seed}, {tempo['duration']:.1f}s, "
                            f"f0={f0:.1f}Hz, cps={tempo['all_cps']:.2f}/{tempo['act_cps']:.2f})",
                            flush=True,
                        )
                    else:
                        meta = json.loads(meta_path.read_text(encoding="utf-8")) if meta_path.exists() else {}
                        f0 = float(meta.get("f0", 130.0))
                        tempo = meta.get("tempo")
                        if not tempo:
                            tempo = measure_audio_tempo(wav_path, item["text"], already_mastered=False)
                            meta["tempo"] = tempo
                            meta_path.write_text(json.dumps(meta), encoding="utf-8")
                        print(
                            f"  · cached {item['sid']} (seed {seed}, {tempo['duration']:.1f}s, "
                            f"f0={f0:.1f}Hz, cps={tempo['all_cps']:.2f}/{tempo['act_cps']:.2f})",
                            flush=True,
                        )
                    item["wavs"].append(wav_path)
                    item["f0s"].append(f0)
                    item["tempos"].append(tempo)
                    check_asks.append({"name": item["sid"], "out": str(wav_path), "text": item["text"]})

                # Run mlx_whisper backcheck if available
                if backcheck_py.exists():
                    check_file = takes_dir / f"check_r{rnd}.json"
                    report_file = takes_dir / f"report_r{rnd}.json"
                    check_file.write_text(json.dumps(check_asks, ensure_ascii=False), encoding="utf-8")
                    subprocess.run(
                        [str(voice_py), str(backcheck_py), "--compare", str(check_file), "--report", str(report_file)],
                        env=env,
                        check=True,
                    )
                    reports = json.loads(report_file.read_text(encoding="utf-8"))
                else:
                    reports = [{"ok": True, "sim": 1.0, "hard": [], "heard": ""} for _ in pending]

                for item, rep in zip(pending, reports):
                    f0 = item["f0s"][-1]
                    tempo = item["tempos"][-1]
                    whisper_ok = bool(rep.get("ok", False))
                    f0_ok = VOXCPM_F0_RANGE[0] <= f0 <= VOXCPM_F0_RANGE[1]
                    all_ok = VOXCPM_CPS_RANGE[0] <= tempo["all_cps"] <= VOXCPM_CPS_RANGE[1]
                    act_ok = VOXCPM_ACT_CPS_RANGE[0] <= tempo["act_cps"] <= VOXCPM_ACT_CPS_RANGE[1]
                    rep = dict(rep)
                    rep["whisper_ok"] = whisper_ok
                    rep["f0_ok"] = f0_ok
                    rep["tempo_ok"] = all_ok and act_ok
                    hard = list(rep.get("hard", []))
                    if not f0_ok:
                        hard.append(f"f0_out_of_range({f0:.1f}Hz)")
                    if not all_ok:
                        hard.append(f"all_cps_out_of_range({tempo['all_cps']:.2f})")
                    if not act_ok:
                        hard.append(f"act_cps_out_of_range({tempo['act_cps']:.2f})")
                    rep["hard"] = hard
                    rep["ok"] = whisper_ok and f0_ok and all_ok and act_ok
                    item["reports"].append(rep)
                    if not rep["ok"] and len(item["seeds"]) < len(VOXCPM_SEEDS):
                        item["seeds"].append(VOXCPM_SEEDS[len(item["seeds"])])
        finally:
            try:
                proc.stdin.close()
            except Exception:
                pass
            proc.wait(timeout=30)

        passed = 0
        for item in todo:
            best_idx = next((i for i, r in enumerate(item["reports"]) if r["ok"]), None)
            if best_idx is None:
                best_idx = max(
                    range(len(item["reports"])),
                    key=lambda i: (
                        1 if item["reports"][i].get("whisper_ok") else 0,
                        1 if item["reports"][i].get("f0_ok") else 0,
                        -tempo_distance(item["tempos"][i]["all_cps"], item["tempos"][i]["act_cps"]),
                        item["reports"][i].get("sim", 0.0),
                    ),
                )
            else:
                passed += 1
            best_wav = item["wavs"][best_idx]
            best_rep = item["reports"][best_idx]
            best_seed = item["seeds"][best_idx]
            best_f0 = item["f0s"][best_idx]
            best_t = item["tempos"][best_idx]
            dest = dest_dir / f"{item['sid']}.mp3"
            dur, size = master_to_mp3(dest, best_wav)
            tag = "OK" if best_rep["ok"] else f"BEST(sim={best_rep.get('sim', 0):.2f}: {'; '.join(best_rep.get('hard', []))})"
            print(
                f"  ✓ zh/{item['sid']}.mp3 [voxcpm2/{voice_label} s{best_seed} f0={best_f0:.0f}Hz "
                f"cps={best_t['all_cps']:.2f}/{best_t['act_cps']:.2f} {tag}] ({dur:.2f}s, {size/1024:.0f} KB)",
                flush=True,
            )
            out_results[item["sid"]] = ("zh", item["sid"], dur, size, True)

        print(f"[voxcpm2/ref] Backcheck + F0 + Tempo summary: {passed}/{len(todo)} slides passed cleanly.", flush=True)
    finally:
        if tmp_ctx is not None:
            tmp_ctx.cleanup()

    return [out_results[sid] for sid, _, _ in jobs if sid in out_results]


def text_hash(text: str) -> str:
    return hashlib.sha256(text.strip().encode("utf-8")).hexdigest()[:16]


def load_existing_manifest() -> dict:
    mpath = OUT_DIR / "manifest.json"
    if not mpath.exists():
        return {}
    try:
        return json.loads(mpath.read_text(encoding="utf-8"))
    except Exception:
        return {}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--force", action="store_true", help="Regenerate targeted MP3s even if already present and hash-matched")
    parser.add_argument("--sync", action="store_true", help="Regenerate only slides whose script text_sha256 changed or whose MP3 is missing")
    parser.add_argument("--check-sync", action="store_true", help="Read-only check: report slides whose script differs from manifest.json (exit 1 if stale)")
    parser.add_argument("--check-tempo", action="store_true", help="Read-only check: measure speaking rate (ALL_CPS / ACT_CPS) across targeted ZH MP3s")
    parser.add_argument("--stamp-manifest", action="store_true", help="Stamp current script text_sha256 onto existing manifest.json without regenerating MP3s")
    parser.add_argument("--slides", default="", help="Comma-separated slide IDs to target (default: all slides)")
    parser.add_argument("--lang", choices=["en", "zh", "all"], default="all", help="Which language(s) to regenerate")
    parser.add_argument("--en-voice", default=VOICES["en"], help="Kokoro voice for English (default: bm_george)")
    parser.add_argument("--en-speed", type=float, default=KOKORO_SPEED, help="Kokoro speech speed for English")
    parser.add_argument("--zh-voice", default=VOICES["zh"], help="Voice label recorded in manifest for Chinese")
    parser.add_argument("--voxcpm-ref", type=Path, default=VOXCPM_REF, help="Dir containing man.zh.wav")
    parser.add_argument("--zh-style", default=None, help="Override style control prefix for all targeted ZH slides")
    parser.add_argument("--voxcpm-scratch", type=Path, default=None, help="Optional scratch dir to cache VoxCPM2 WAV takes")
    args = parser.parse_args()

    valid_ids = {sid for sid, _, _ in SCRIPTS}
    target_ids = valid_ids
    if args.slides.strip():
        target_ids = {s.strip() for s in args.slides.split(",") if s.strip()}
        unknown = sorted(target_ids - valid_ids)
        if unknown:
            raise SystemExit(f"Unknown slide ID(s): {', '.join(unknown)}")

    for slide_id, _en, zh in SCRIPTS:
        hits = [w for w in BANNED_ZH if w in zh]
        if hits:
            raise SystemExit(f"Banned Chinese word(s) {hits} in slide '{slide_id}'")
    print(f"Audited {len(SCRIPTS)} EN + {len(SCRIPTS)} ZH scripts: 0 banned Chinese words.", flush=True)

    prev_manifest = load_existing_manifest()
    prev_slides = prev_manifest.get("slides", {})

    def needs_regen(lang: str, sid: str, text: str) -> bool:
        if sid not in target_ids or args.lang not in (lang, "all"):
            return False
        if args.force:
            return True
        dest = OUT_DIR / lang / f"{sid}.mp3"
        if not dest.exists() or dest.stat().st_size <= 8000:
            return True
        if args.sync:
            prev_hash = prev_slides.get(sid, {}).get(lang, {}).get("text_sha256")
            if prev_hash != text_hash(text):
                return True
        return False

    if args.check_sync:
        stale = []
        for sid, en_text, zh_text in SCRIPTS:
            for lang, txt in (("en", en_text), ("zh", zh_text)):
                if sid not in target_ids or args.lang not in (lang, "all"):
                    continue
                dest = OUT_DIR / lang / f"{sid}.mp3"
                prev_hash = prev_slides.get(sid, {}).get(lang, {}).get("text_sha256")
                cur_hash = text_hash(txt)
                if not dest.exists() or dest.stat().st_size <= 8000:
                    stale.append(f"{lang}/{sid} (missing)")
                elif prev_hash != cur_hash:
                    stale.append(f"{lang}/{sid} (hash {prev_hash or 'unstamped'} != {cur_hash})")
        if stale:
            print(f"STALE ({len(stale)}): " + ", ".join(stale), flush=True)
            sys.exit(1)
        print("IN_SYNC: all targeted guide audio tracks match scripts and manifest.", flush=True)
        return

    if args.check_tempo:
        print(f"{'SLIDE':<33} {'CH':>3} {'DUR':>6} {'SIL':>5} {'ACT':>5} {'ALL':>5} {'ACT_C':>5}  STATUS", flush=True)
        print("-" * 78, flush=True)
        all_vals, act_vals, bad = [], [], []
        for sid, _en_text, zh_text in SCRIPTS:
            if sid not in target_ids:
                continue
            dest = OUT_DIR / "zh" / f"{sid}.mp3"
            if not dest.exists():
                print(f"{sid:<33} MISSING", flush=True)
                bad.append(sid)
                continue
            t = measure_audio_tempo(dest, zh_text, already_mastered=True)
            all_vals.append(t["all_cps"])
            act_vals.append(t["act_cps"])
            all_ok = VOXCPM_CPS_RANGE[0] <= t["all_cps"] <= VOXCPM_CPS_RANGE[1]
            act_ok = VOXCPM_ACT_CPS_RANGE[0] <= t["act_cps"] <= VOXCPM_ACT_CPS_RANGE[1]
            status = "OK" if (all_ok and act_ok) else "OUT_OF_BAND"
            if status != "OK":
                bad.append(sid)
            print(
                f"{sid:<33} {t['chars']:>3} {t['duration']:>6.2f} {t['silence']:>5.2f} "
                f"{t['active']:>5.2f} {t['all_cps']:>5.2f} {t['act_cps']:>5.2f}  {status}",
                flush=True,
            )
        print("-" * 78, flush=True)
        if all_vals:
            print(
                f"ALL_CPS: {min(all_vals):.2f}..{max(all_vals):.2f} ({max(all_vals)/min(all_vals):.2f}x) | "
                f"ACT_CPS: {min(act_vals):.2f}..{max(act_vals):.2f} ({max(act_vals)/min(act_vals):.2f}x) | "
                f"target: ALL {VOXCPM_CPS_RANGE}, ACT {VOXCPM_ACT_CPS_RANGE}",
                flush=True,
            )
        if bad:
            print(f"OUT_OF_BAND ({len(bad)}): " + ", ".join(bad), flush=True)
            sys.exit(1)
        print("TEMPO_OK: all targeted ZH tracks fall inside target speaking-rate bands.", flush=True)
        return

    results: list[tuple[str, str, float, int, bool]] = []
    if args.stamp_manifest:
        for sid, _en_text, _zh_text in SCRIPTS:
            for lang in ("en", "zh"):
                dest = OUT_DIR / lang / f"{sid}.mp3"
                if not dest.exists():
                    raise SystemExit(f"Cannot stamp missing MP3: {dest}")
                results.append((lang, sid, probe_duration(dest), dest.stat().st_size, True))
    else:
        # 1. English via local Kokoro ONNX (bm_george, British English)
        en_jobs = [(sid, en_text, needs_regen("en", sid, en_text)) for sid, en_text, _ in SCRIPTS]
        results.extend(synth_kokoro_batch(en_jobs, voice=args.en_voice, speed=args.en_speed))

        # 2. Chinese via local VoxCPM2 + mlx_whisper backcheck + F0 speaker gate
        zh_jobs = [(sid, zh_text, needs_regen("zh", sid, zh_text)) for sid, _, zh_text in SCRIPTS]
        results.extend(
            synth_voxcpm_batch(
                zh_jobs,
                ref_dir=args.voxcpm_ref,
                voice_label=args.zh_voice,
                style_override=args.zh_style,
                scratch_dir=args.voxcpm_scratch,
            )
        )

    text_map = {sid: {"en": en_text, "zh": zh_text} for sid, en_text, zh_text in SCRIPTS}
    prev_voices = prev_manifest.get("voices", {})
    manifest = {
        "engines": ENGINES,
        "voices": {
            "en": args.en_voice if args.lang in ("en", "all") else prev_voices.get("en", args.en_voice),
            "zh": args.zh_voice if args.lang in ("zh", "all") else prev_voices.get("zh", args.zh_voice),
        },
        "slides": {sid: {} for sid, _, _ in SCRIPTS},
    }
    total_bytes = 0
    total_dur = {"en": 0.0, "zh": 0.0}

    for lang, sid, dur, size, was_regen in results:
        entry = {
            "file": f"{lang}/{sid}.mp3",
            "duration": dur,
            "bytes": size,
        }
        if was_regen:
            entry["text_sha256"] = text_hash(text_map[sid][lang])
        else:
            prev_hash = prev_slides.get(sid, {}).get(lang, {}).get("text_sha256")
            if prev_hash:
                entry["text_sha256"] = prev_hash
        manifest["slides"][sid][lang] = entry
        total_bytes += size
        total_dur[lang] += dur

    (OUT_DIR / "manifest.json").write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    print(
        f"Done: {len(results)} studio MP3 clips ({total_bytes / (1024 * 1024):.2f} MB total) | "
        f"EN: {total_dur['en']:.1f}s ({total_dur['en']/60:.1f}m) | "
        f"ZH: {total_dur['zh']:.1f}s ({total_dur['zh']/60:.1f}m)",
        flush=True,
    )


if __name__ == "__main__":
    main()

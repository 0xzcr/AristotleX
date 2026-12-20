# Lesson 26: Alignment: RLHF, DPO, Constitutional AI, RL with verifiable rewards

> Modules: M19 · Roadmap: Phase 6 (DPO on strong vs. weak rebuttals); route F's RL stage (Lesson 27)

SFT teaches a model to *imitate* good responses. Preference methods teach it to *tell better from worse*, which is what you need for
"argue to win, not just to sound right".

---

## 1. RLHF: the classic pipeline

1. **SFT** a base model (Lesson 25).
2. **Collect preferences:** for a prompt, sample two responses, and a human picks the better one.
3. **Train a reward model** $r_\phi(x, y)$ with the **Bradley–Terry** model of pairwise preference:

$$
P(y_w \succ y_l \mid x) = \sigma\big(r_\phi(x,y_w) - r_\phi(x,y_l)\big)
$$

4. **RL (PPO):** optimize the policy to maximize reward while staying close to the SFT model:

$$
\max_\pi\; \mathbb{E}\big[r_\phi(x,y)\big] - \beta\, \mathrm{KL}\big(\pi(\cdot\mid x)\,\|\,\pi_{ref}(\cdot\mid x)\big)
$$

The KL term stops the policy from drifting into gibberish that happens to fool the reward model.

## 2. Reward hacking

The reward model is an imperfect proxy (Goodhart's law: optimize a measure hard enough and it stops measuring what you wanted). Policies learn to exploit
proxy flaws: longer answers, flattery, confident tone. Reward overoptimization has been measured: the true quality first rises, then *falls*, as optimization pressure
against a fixed reward model grows. For AristotleX, imagine a reward for "cites passages": the model learns to cite everything, relevant or not.

## 3. DPO: preferences without RL

DPO shows that the RLHF objective can be optimized **directly on preference pairs**, with no separate reward model and no PPO:

$$
\mathcal{L}_{DPO} = -\log\sigma\!\left(\beta\log\frac{\pi_\theta(y_w\mid x)}{\pi_{ref}(y_w\mid x)} - \beta\log\frac{\pi_\theta(y_l\mid x)}{\pi_{ref}(y_l\mid x)}\right)
$$

Intuition: raise the probability of the preferred response *relative to the reference model* more than the rejected one. It's simple, stable, and runs with TRL on a LoRA setup.
**This is AristotleX's Phase 6 preference method:** pairs of (strong rebuttal, weak or sycophantic rebuttal) to the same challenge.

## 4. RLAIF and Constitutional AI

Human preference labels are slow and expensive. **Constitutional AI**: write down principles (a constitution), have the model critique and revise its own outputs against them
(the supervised phase), then train on AI-generated preferences judged against the constitution (the RL phase, RLAIF).

**An "Aristotelian constitution"** might include: never assert a contradiction; concede only to better arguments; define terms before disputing them; ground textual claims in the texts;
seek the mean between dogmatism and capitulation. Those principles become the judge's rubric for generating preference pairs at scale.

## 5. RL with verifiable rewards (RLVR)

Where correctness can be **checked by a program**, no reward model is needed: math answers, unit tests, and for us:
- **citation correctness:** does the cited locator exist and support the claim? (checkable against the corpus)
- **formal validity:** does `check_syllogism` accept the argument's form?
- **consistency:** no contradiction against the commitment store

**GRPO** (from DeepSeekMath): for each prompt, sample a *group* of G responses, score them, and use each response's advantage relative to the group, $(r_i - \bar r)/\sigma_r$,
with no value network. Reasoning models like DeepSeek-R1 were trained largely this way.

Philosophy is only *partly* verifiable. A realistic reward combines verifiable checks with a calibrated judge for argument quality, and guards against hacking
(e.g. a penalty for citations that don't support their claims, and length normalization).

## 6. Preference data for AristotleX

Sources of (better, worse) pairs:
- **Self-play debates (Lesson 23):** replies that held up vs. replies that broke.
- **Sycophancy pairs:** a reply that caved under empty pushback (worse) vs. one that held its position with reasons (better).
- **Judge-ranked samples:** sample 4 replies, rank them with the constitution-based judge, and take the best vs. the worst.

## In AristotleX

Phase 6: DPO on strong vs. weak rebuttals, on top of the LoRA SFT model. Route F (Lesson 27) adds RL with verifiable rewards (citation + validity + consistency) as its final stage.

## Trade-offs

- **DPO vs. PPO:** simple and stable vs. more flexible (online sampling, arbitrary rewards). DPO is the right first step.
- **Human vs. AI preferences:** ground truth vs. scale. AI preferences inherit the judge's biases, so calibrate the judge first (Lesson 10).

## Beyond our scope

- **Online/iterative DPO variants**, KTO, ORPO, SimPO.
- **Process reward models** that score each reasoning step, not just the final answer.
- **Scalable oversight** for tasks humans can't judge directly.

## Read

1. Christiano et al., 2017, *Deep Reinforcement Learning from Human Preferences*, arXiv:1706.03741.
2. Ouyang et al., 2022, *Training Language Models to Follow Instructions with Human Feedback* (InstructGPT), arXiv:2203.02155.
3. Schulman et al., 2017, *Proximal Policy Optimization Algorithms*, arXiv:1707.06347.
4. Rafailov et al., 2023, *Direct Preference Optimization: Your Language Model is Secretly a Reward Model*, arXiv:2305.18290.
5. Bai et al., 2022, *Constitutional AI: Harmlessness from AI Feedback*, arXiv:2212.08073.
6. Gao, Schulman & Hilton, 2022, *Scaling Laws for Reward Model Overoptimization*, arXiv:2210.10760.
7. Shao et al., 2024, *DeepSeekMath* (introduces GRPO), arXiv:2402.03300.
8. DeepSeek-AI, 2025, *DeepSeek-R1: Incentivizing Reasoning Capability in LLMs via Reinforcement Learning*, arXiv:2501.12948.
9. Nathan Lambert, *RLHF Book* (rlhfbook.com): a free, up-to-date overview.

## Assessment

**Concepts**
1. What does the KL term in RLHF prevent? What happens if β is too small or too large?
2. Explain DPO's loss in words. Why doesn't it need a reward model?
3. Give two ways a "cites passages" reward could be hacked, and a guard for each.
4. Which parts of good philosophical argument are verifiable by a program, and which aren't?

**Code**: Write `learning/exercises/ex26_dpo.py` with `dpo_loss(logp_w, logp_l, ref_logp_w, ref_logp_l, beta)` for batches (numpy), and `grpo_advantages(rewards)` for one group.
Tests: the loss is log 2 when policy = reference; the loss falls when the policy raises $y_w$ relative to the reference; advantages have mean 0 (and handle zero variance).

**Design**: Write a 6-principle Aristotelian constitution, and describe how you'd turn it into preference pairs at scale, including how you'd check the AI judge against your own judgments.

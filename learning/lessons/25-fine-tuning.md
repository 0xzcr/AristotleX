# Lesson 25: Fine-tuning: SFT, LoRA, QLoRA, synthetic data

> Modules: M18 · Roadmap: Phase 6 (SFT dataset, LoRA/QLoRA fine-tune vs. the frontier baseline) · Route E in Lesson 27

Fine-tuning changes the model's **weights**. Rule of thumb from Lesson 00: **RAG for knowledge, fine-tuning for behavior** (voice, format, method, robustness).

---

## 1. When to fine-tune (and when not to)

Fine-tune when:
- prompting has hit a ceiling for **style or behavior** (Aristotle's voice, dialectical structure, persistence under pressure);
- you need a **smaller, cheaper or local** model to behave like a big prompted one (distillation);
- the output format is complex and must be reliable without long prompts.

Don't fine-tune to teach **facts you need cited**: weights store them lossily (Lesson 00). Keep RAG for that.

## 2. The kinds of training

| Kind | Data | Changes |
|---|---|---|
| **Continued pretraining** | raw domain text | vocabulary, domain knowledge, style (Lesson 27) |
| **SFT** (supervised fine-tuning) | (prompt, ideal response) pairs | behavior and format |
| **Preference tuning** (DPO etc.) | (prompt, better, worse) triples | judgment, what "better" means (Lesson 26) |

## 3. SFT mechanics

Format each example with the model's **chat template** (its special tokens for system/user/assistant). Train with next-token cross-entropy, but **mask
the loss on prompt tokens**, so the model learns to produce responses, not to predict user messages. `tinyagent/` has a `loss_mask`: same idea.

Quality beats quantity: LIMA showed about 1,000 carefully curated examples can produce strong instruction-following. For AristotleX, a few thousand
excellent dialectical exchanges beat 100k mediocre ones.

## 4. Full fine-tuning is expensive

Training with AdamW in mixed precision needs roughly **16 bytes per parameter** (fp16 weights 2 + gradients 2 + fp32 master weights 4 + two Adam moments 8),
before activations. An 8B model is therefore about **128 GB**: multiple large GPUs.

## 5. LoRA: train a small update

Freeze the pretrained weight $W \in \mathbb{R}^{d\times k}$ and learn a **low-rank update**:

$$
W' = W + \frac{\alpha}{r}\,BA, \qquad B\in\mathbb{R}^{d\times r},\; A\in\mathbb{R}^{r\times k},\; r \ll \min(d,k)
$$

$B$ starts at zero, so training starts exactly from the base model. For $d = k = 4096$ and $r = 16$: full matrix = 16.8M parameters, LoRA = $2\cdot4096\cdot16$ ≈ **131k (0.8%)**.
Benefits: far less memory (no optimizer state for frozen weights), small adapter files (MBs), swappable adapters on one base model, and less forgetting.

Typical settings: $r$ = 8–64, applied to the attention and MLP projections, learning rate ~1e-4–2e-4 (higher than full fine-tuning), 1–3 epochs.

## 6. QLoRA: LoRA on a 4-bit base

Quantize the frozen base model to **4-bit NF4** and train LoRA adapters in higher precision on top. It also uses double quantization and paged optimizers.
An 8B model's weights drop to about 5 GB, so you can fine-tune on a single consumer GPU or a high-memory Mac. Quality is close to 16-bit LoRA.

## 7. Synthetic data and distillation

Where does a few thousand perfect Aristotle dialogues come from?
1. **From the agent itself (Route D → E):** the Phase 4–5 agent (frontier model + RAG + tools) produces debate transcripts. Keep the ones the judge scores highly. That's distillation: the small model learns to imitate the big system.
2. **Self-Instruct-style generation:** seed tasks → a model generates many new tasks and answers → filter for quality and diversity.
3. **Textbook-quality synthetic data** (the Phi models): well-structured, grounded explanations work as dense training signal.

**Check the model provider's terms** about using outputs to train other models before you do this. Ground the synthetic dialogues in real passages, or you'll distill hallucinations.

## 8. Doing it without fooling yourself

- **Hold out an eval set** that never touches training data (dedup across splits, Lesson 12).
- **Evaluate before and after on *everything*:** the persona eval, the faithfulness eval, *and* general ability (to catch catastrophic forgetting).
- **Watch the loss curves:** train loss falling while validation loss rises means overfitting, so stop earlier.
- **Compare against the prompted baseline.** A fine-tune that doesn't beat a good prompt isn't worth maintaining.

## 9. Tools

Hugging Face **Transformers + PEFT + TRL** (the standard stack), **Unsloth** (fast single-GPU LoRA), **Axolotl** (config-driven), **MLX-LM** (fine-tuning on Apple Silicon, so it runs on your Mac).

## In AristotleX

Phase 6: build an SFT dataset of Aristotle-style dialectic from the corpus and the eval traces → LoRA/QLoRA fine-tune of a small open model → evaluate against the Claude baseline on our evals → (Lesson 26) DPO → (Lesson 28) serve it locally.

## Trade-offs

- **LoRA vs. full fine-tuning:** cheap, safe and swappable vs. a slightly higher ceiling for large behavior changes.
- **Distillation vs. human-written data:** scale vs. originality. The student inherits the teacher's blind spots.

## Beyond our scope

- **Model merging** (combining fine-tuned weights, e.g. TIES, task arithmetic).
- **Other parameter-efficient methods:** prefix tuning, adapters, DoRA.
- **Multi-GPU training:** FSDP, DeepSpeed ZeRO.

## Read

1. Hu et al., 2021, *LoRA: Low-Rank Adaptation of Large Language Models*, arXiv:2106.09685.
2. Dettmers et al., 2023, *QLoRA: Efficient Finetuning of Quantized LLMs*, arXiv:2305.14314.
3. Zhou et al., 2023, *LIMA: Less Is More for Alignment*, arXiv:2305.11206.
4. Wang et al., 2022, *Self-Instruct: Aligning Language Models with Self-Generated Instructions*, arXiv:2212.10560.
5. Gunasekar et al., 2023, *Textbooks Are All You Need*, arXiv:2306.11644.
6. Shao et al., 2023, *Character-LLM: A Trainable Agent for Role-Playing*, arXiv:2310.10158.
7. Hugging Face TRL documentation: *SFTTrainer*.

## Assessment

**Concepts**
1. Why mask the loss on prompt tokens during SFT?
2. Compute the LoRA parameter count for one 4096×11008 MLP matrix at r = 32. What fraction of the full matrix is it?
3. Why does LoRA reduce memory far more than its parameter fraction alone suggests? (Hint: optimizer state.)
4. Your fine-tuned Aristotle has a better voice but worse citation accuracy than the prompted baseline. What happened, and what do you do?

**Code**: Write `learning/exercises/ex25_lora.py`: a numpy `LoRALinear` with frozen `W`, trainable `A`, `B` (B initialized to zero) and `forward(x)`. Train only A and B with
gradient descent to fit a target $W + \Delta$ where $\Delta$ has rank 2. Tests: the output at step 0 equals the base model's; the loss decreases; the learned $BA$ approaches $\Delta$ (r ≥ 2).

**Design**: Plan the Phase 6 SFT dataset: size, sources (agent transcripts? hand-written?), filtering criteria, the held-out eval, and the three metrics that decide whether the fine-tune ships.

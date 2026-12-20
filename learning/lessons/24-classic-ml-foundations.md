# Lesson 24: Classic ML foundations every AI engineer is expected to know

> Modules: M24 · Roadmap: needed before fine-tuning (Lesson 25) and the philosophy-quality classifier (Lesson 27)

LLM work sits on top of ordinary machine learning. Interviews, debugging training runs, building classifiers, and calibrating judges all assume you know this material.

---

## 1. Supervised learning in one paragraph

You have examples $(x_i, y_i)$. Choose a model $f_\theta$, a **loss** $\mathcal{L}(f_\theta(x), y)$ measuring how wrong it is, and adjust $\theta$ to minimize the average loss
on training data, hoping it **generalizes** to data you haven't seen.

## 2. Gradient descent and backpropagation

$$
\theta \leftarrow \theta - \eta \, \nabla_\theta \mathcal{L}
$$

- $\eta$ is the **learning rate**. Too high diverges, too low crawls. Schedules (warmup, then cosine decay) are standard. `tinyagent/` has `lr_at`.
- **Stochastic** gradient descent uses mini-batches, which are noisy but fast. **Adam/AdamW** adapt the step size per parameter and are the default for transformers.
- **Backpropagation** is the chain rule applied backwards through the computation graph, giving every parameter's gradient in one pass. Karpathy's *micrograd* builds it in about 100 lines.

## 3. Logistic regression: the classifier to know cold

$$
p(y=1\mid x) = \sigma(w^\top x + b) = \frac{1}{1+e^{-(w^\top x+b)}}
\qquad
\mathcal{L} = -\big[y\log p + (1-y)\log(1-p)\big]
$$

Fast, interpretable, and a strong baseline on top of good features (TF-IDF or **embeddings**). An "is this substantive philosophy?" classifier can simply be
**embeddings + logistic regression**. Try it before anything fancier.

## 4. Generalization

- **Train / validation / test:** fit on train, tune choices on validation, report on test **once**.
- **Overfitting:** great on train, poor on validation. Remedies: more data, regularization (L2 / weight decay, dropout), simpler models, early stopping.
- **Bias–variance:** too simple → underfits (high bias). Too flexible → overfits (high variance).
- **Cross-validation:** rotate the validation fold when data is scarce.
- **Data leakage:** information from validation or test reaches training (duplicates across splits, features computed on the full dataset). Results look great and fail in reality. Dedup (Lesson 12) *before* splitting.

## 5. Metrics for classifiers

| Metric | Formula / meaning | Use when |
|---|---|---|
| Accuracy | correct / all | balanced classes only |
| **Precision** | TP / (TP + FP) | false positives are costly (indexing junk) |
| **Recall** | TP / (TP + FN) | misses are costly (losing real philosophy) |
| **F1** | harmonic mean of P and R | one number balancing both |
| ROC-AUC | ranking quality across thresholds | balanced-ish data |
| **PR-AUC** | precision–recall curve area | **imbalanced** data (philosophy is a tiny fraction of the web) |

**The threshold is a product decision.** For mining philosophy from a web crawl, choose the precision/recall trade-off deliberately, and look at examples near the threshold.

## 6. Calibration

A calibrated model's "0.8" is right about 80% of the time. Check it with a reliability diagram. Fix it with temperature scaling or isotonic regression.
It matters whenever scores drive decisions (filter thresholds, "retrieval looks weak" triggers, judge confidence).

## 7. Class imbalance

When 1% of documents are positive: use PR-AUC, class weights or resampling, and stratified splits. Never trust accuracy (99% by predicting "no" every time).

## 8. Where this shows up in AristotleX

| Place | Concept |
|---|---|
| philosophy-quality classifier for mining (Lesson 27) | logistic regression, PR-AUC, thresholds, imbalance |
| LLM-judge calibration (Lesson 10) | agreement, κ, calibration |
| fine-tuning (Lesson 25) | loss curves, overfitting, learning-rate schedules, validation sets |
| gold set splits (Lesson 08) | train/validation/test discipline, leakage |

## Beyond our scope

- **Trees and ensembles** (random forests, gradient boosting, XGBoost/LightGBM): the default for tabular data in industry.
- **Unsupervised learning:** k-means (used in IVF, Lesson 13), PCA, clustering.
- **Probabilistic modeling and Bayesian methods.**

## Read

1. Andrej Karpathy, *Neural Networks: Zero to Hero* (YouTube): start with micrograd.
2. Goodfellow, Bengio & Courville, *Deep Learning* (free at deeplearningbook.org): ch. 5 (ML basics), ch. 6 (feedforward networks), ch. 8 (optimization).
3. Hastie, Tibshirani & Friedman, *The Elements of Statistical Learning* (free PDF): ch. 2, 4, 7.
4. scikit-learn user guide: *Model evaluation* and *Probability calibration*.
5. Andrew Ng, *Machine Learning Yearning* (free): practical advice on splits and error analysis.

## Assessment

**Concepts**
1. Explain the learning rate's effect with a sketch of the loss over steps for too high, too low and just right.
2. A philosophy classifier gets 99% accuracy on web data. Why is that probably meaningless? Which metric would you report?
3. Give two concrete ways leakage could happen when splitting AristotleX's gold set or classifier data.
4. Why would you use **embeddings + logistic regression** before fine-tuning a transformer classifier?

**Code**: Write `learning/exercises/ex24_logreg.py`: logistic regression with gradient descent in numpy (no sklearn), with L2 regularization. Train it on a synthetic
2-D dataset and report precision, recall and F1 at thresholds 0.3/0.5/0.7. Tests: loss decreases; at least 95% accuracy on linearly separable data; higher threshold → precision non-decreasing (on the test fixture).

**Design**: Plan the training data for a "substantive philosophy" classifier: where the positives and negatives come from, how many you need, how to avoid a Western-canon bias, and which metric and threshold you'd use for mining.

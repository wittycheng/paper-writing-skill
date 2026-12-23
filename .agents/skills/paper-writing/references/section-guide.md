# Section-by-Section Paper Guide

This reference encodes the core section structure, narrative patterns, and exemplars for ML/CS research papers.

---

## 1. Title

- Make the title interesting so people want to read the paper (avoid dry, generic phrasing when a sharp, memorable title accurately conveys the work).

---

## 2. Abstract

Follow the **ABT (And–But–Therefore)** framework:

1. **And (Why it matters)**: This topic is important because … AND … AND … *(You do not need to literally use the word "and"—just establish why the area matters.)*
2. **But (The challenge / gap)**: BUT it is nontrivial to study because … / Challenges arise because … / However, there is an issue … *(You do not need to literally use the word "but"—just state the core problem.)*
3. **Therefore (Our contribution)**: THEREFORE in this work we …
4. **Impact**: And it is going to help the world because …

This structure is also known as the "fairytale" arc:
> *The kingdom was great because … AND … AND …*
> *BUT something was amiss in the kingdom …*
> *THEREFORE we slayed the dragon and all was restored in the kingdom.*

### Exemplar 1: SEV Paper Abstract

> Sparsity is a central aspect of interpretability in machine learning. Typically, sparsity is measured in terms of the size of a model globally, such as the number of variables it uses. However, this notion of sparsity is not particularly relevant for decision making; someone subjected to a decision does not care about variables that do not contribute to the decision. In this work, we dramatically expand a notion of decision sparsity called the Sparse Explanation Value (SEV) so that its explanations are more meaningful. SEV considers movement along a hypercube towards a reference point. By allowing flexibility in that reference and by considering how distances along the hypercube translate to distances in feature space, we can derive sparser and more meaningful explanations for various types of function classes. We present cluster-based SEV and its variant tree-based SEV, introduce a method that improves credibility of explanations, and propose algorithms that optimize decision sparsity in machine learning models.

**ABT breakdown**:
- **And**: Sentences 1–2 (sparsity is central to interpretability; standard global measure).
- **But**: Sentence 3 ("However, this notion of sparsity is not particularly relevant for decision making…").
- **Therefore**: Sentences 4–7 (expand SEV, explain core mechanism, list concrete methods/algorithms).

### Exemplar 2: SMoLK Paper Abstract

> Rapid, reliable, and accurate interpretation of medical time-series signals is crucial for high-stakes clinical decision-making. Deep learning methods offered unprecedented performance in medical signal processing but at a cost: they were compute-intensive and lacked interpretability. We propose Sparse Mixture of Learned Kernels (SMoLK), an interpretable architecture for medical time series processing. SMoLK learns a set of lightweight flexible kernels that form a single-layer sparse neural network, providing not only interpretability, but also efficiency, robustness, and generalization to unseen data distributions. We introduce a parameter reduction techniques to reduce the size of SMoLK's networks while maintaining performance. We test SMoLK on two important tasks common to many consumer wearables: photoplethysmography (PPG) artifact detection and atrial fibrillation detection from single-lead electrocardiograms (ECGs). We find that SMoLK matches the performance of models orders of magnitude larger. It is particularly suited for real-time applications using low-power devices, and its interpretability benefits high-stakes situations.

**ABT breakdown**:
- **And**: Sentence 1 (importance of medical time-series interpretation for clinical decisions).
- **But**: Sentence 2 (deep learning has high performance "but at a cost": compute-intensive and uninterpretable).
- **Therefore**: Sentences 3–7 (propose SMoLK, mechanism, parameter reduction, evaluation on PPG & ECG, matching much larger models).
- **Impact**: Sentence 8 (real-time low-power devices and high-stakes interpretability).

---

## 3. Introduction

- Follow the **ABT framework again**, expanding each part with the depth, context, and motivation the paper needs.
- Consider placing an **appealing figure or diagram** in the Introduction if possible (an overview diagram or illustrative visual helps orient readers immediately).
- Optionally state the **novel elements / contributions** of the work explicitly at the end of the Introduction.

---

## 4. Related Work

- **Timing (critical)**: **Do the related work early.** Doing it early prevents missing important baselines until it is too late to run them.
- **Placement**: Flexible depending on story flow:
  - Standard early section (after Introduction), or
  - Moved after Experiments, or
  - Combined with the Introduction if most related work is tightly integrated into the Introduction's narrative.
- **Structure**: **One paragraph per subfield**, making sure every relevant subfield is covered.
- **Paragraph template**:
  > **Subfield 1**: Work on X includes … None of this work addresses the problem we address here. The closest work to ours is … which we compare with in Section 4.

When auditing Related Work, check:
- Is every adjacent subfield represented by its own focused paragraph?
- Does each paragraph make clear why prior work does not solve the paper's problem?
- Are the closest competing methods explicitly named and linked to the baseline comparisons in Experiments?

---

## 5. Methodology

- Often start with a **motivating theorem** that demonstrates why the technique is needed and draws the audience in.
- Make use of **figures** wherever they clarify the algorithm, architecture, or geometric/statistical intuition.

---

## 6. Experiments

See [experiments-figures.md](./experiments-figures.md) for the complete question-driven experiment layout, OSRT exemplar, four standard methods-paper evaluations, appendix triage, and figure/table rules.

---

## 7. Conclusion

- **Remind readers of something they might have forgotten or missed** that is important for appreciating the work.
- **Remind them how useful the work can be** in practice or for the field.
- Optionally **suggest interesting extensions** that you do not plan to pursue yourself but that others might find worthwhile.
- **Make sure the last sentence is strong.**

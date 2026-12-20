# Representations

[TOC]


## Representation?

What is a representation? It's hard to give a precise definition. It's also hard to pass normative judgement on what exactly constitutes a *good* representation since we typically only care about representations insofar as they make downstream tasks easier.

Given data $x \in \R^d$, a representation is a transformation on $x$ by some function $f(x) \in \R^k$ typically where $k < d$. Then, we can apply some new function $g \circ f(x)$ where $g$ might be a classification task or a generation task.

Frequently $f$ may have learnable parameters $\theta$. In this case, we may call $f_{\theta}$ an *encoder network*.

A core difficulty in representation learning is that it is *unsupervised*. We do not have a target representation which we wish to learn. Representation learning alone does not typically have a clear objective and whichever objective we do select is typically far-removed from the downstream objective.

### Representation... Priors?

Even without knowing what a good representation looks like *a priori*, researchers have proposed several characteristics of good representations. From Bengio survey,

- **Compactness**: A good representation typically exists in a lower-dimensional space. Ideally, the representation ignores noise and redundancy. This is in-line with the *manifold hypothesis* which states that for many "natural" datasets, most of the data "lives on" a lower-dimensional manifold within the ambient space.

- **Disentanglement**: The data-generating process typically has many factors of variation. A good representation ideally disentangles or at least recovers most of these factors of variation. It is still an open question whether or not deep neural networks learn disentangled representations. Ref: https://transformer-circuits.pub/2023/toy-double-descent/index.html, https://www.goodfire.com/research/neurons-as-an-interpretable-basis/paper.pdf, https://arxiv.org/abs/2505.11581

- **Information Preservation**: Ideally, the representation does not discard so much information as to prevent recovery or reasoning about the original data.

- **Utility**: Almost by definition, representations should be useful for downstream tasks.

- **Transferability**: Typically, we would like our representations to be useful for many downstream tasks. Generally, a representation *must* be transferable from the objective which produced the representation to various other independent / downstream objectives.

The original Bengio survey propopses many more criteria - smoothness (requiring $f_{\theta}$ to be Lipschitz-continuous), temporal and spatial coherence, simplicity of factor dependence, and expressivity. On expressiveness, most traditional clustering algorithms like Gaussian mixtures, nearest-neighbors, SVMs and decision trees use $O(N)$ parameters to distinguish $O(N)$ input regions. However, deep nerual networks learn distributed representations (encoding the input as a vector) and are able to represent $O(2^k)$ input regions using only $O(N)$ parameters where $k$ is the dimensionality of the representation.


!!! quote "Important: Manifold Hypothesis"
    Why might we use the manifold hypothesis as a guiding heuristic? It's unlikely that data actually conforms to a strict mathematical manifold. But it's intuitively clear that high-dimensional datasets frequently have correlations across dimensions. For examples, pixels in images often exhibit local correlations. Images of faces frequently exhibit vertical symmetries.

    Even if the task is facial recognition of cats, humans don't reason about every pixel but rather specific features - ears, noses, whiskers, etc. It is generally believed that we are able to describe the data using far fewer features than is present in recorded form.

## References

- Uelwer, T., Robine, J., Wagner, S. S., Höftmann, M., Upschulte, E., Konietzny, S., Behrendt, M., & Harmeling, S. (2023). *A Survey on Self-Supervised Representation Learning*. arXiv:2308.11455. https://arxiv.org/abs/2308.11455 — primary source for notation and structure of this section.
- Bengio, Y., Courville, A., & Vincent, P. (2013). *Representation Learning: A Review and New Perspectives*. IEEE TPAMI. arXiv:1206.5538. https://arxiv.org/abs/1206.5538
- MIT 6.390 Introduction to Machine Learning — Representation Learning notes. https://introml.mit.edu/notes/representation.html
- Balestriero, R., Ibrahim, M., Sobal, V., et al. (2023). *A Cookbook of Self-Supervised Learning*. arXiv:2304.12210. https://arxiv.org/abs/2304.12210 — practical companion survey (training tricks, collapse, projectors).

On disentanglement / superposition:

- Anthropic (2023). *Superposition, Memorization, and Double Descent*. https://transformer-circuits.pub/2023/toy-double-descent/index.html
- Goodfire. *Neurons as an Interpretable Basis*. https://www.goodfire.com/research/neurons-as-an-interpretable-basis/paper.pdf
- Kumar, A., Clune, J., Lehman, J., & Stanley, K. O. (2025). *Questioning Representational Optimism in Deep Learning: The Fractured Entangled Representation Hypothesis*. arXiv:2505.11581. https://arxiv.org/abs/2505.11581

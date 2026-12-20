# Contrastive Representation Learning

[TOC]

Contrastive methods prevent collapse by *decreasing* similarity between representations of unrelated data points. Given an *anchor point* $x^*$, define
the conditional distributions $p(x^+ \mid x^*)$ and $p(x^- \mid x^*)$ - positive and negative distributions. Here, positive data-points should
retain information about the anchor (i.e. positive samples might be transformations of the anchor while negatives are transformations of other images).

Let $y^* = f_{\theta}(x^*), y^+ = f_{\theta}(x^+), y^- = f_{\theta}(x^-)$. The task of contrastive representation learning is to maximize $p(y^+ \mid y^*)$ and minimize
$p(y^- \mid y^*)$.

## Noise Contrastive Estimation

Noise Contrastive Estimation **NCE** formulates contrastive representation learning as a supervised classification problem - it assumes the negatives are independent of the anchor
i.e. $p(x^- \mid x^*) = p(x^-)$. The negatives are called *noise*.

## InfoNCE

For each anchor $x^*$, generate one positive sample $p(x^+ \mid x^*)$ and $n - 1$ negative samples from $p(x^-)$. Let $X = [x_1, \dots, x_n]$ be those samples where $x_c$ is the positive one, $c \in \{1, \dots, n\}$. In representation learning, we compute representations using an encoder $f_{\theta}$ and obtain the set $Y = [y_1, \dots, y_n]$.

InfoNCE defines a supervised learning task - the input is $(y^*, Y)$ and the class label is the index of the positive $c$. A classifier $p_{\phi}(c \mid Y, y^*)$ is trained to match $p_{\text{data}}(c \mid Y, y^*)$. A common supervised learning objective is to minimize cross-entropy between data and model distribution:

$$
\min_{\phi, \theta} \E_{Y, y^*} \left [ H(p_{\text{data}}, p_{\phi}) \right ] = \min_{\phi, \theta} \E_{Y, y^*} \left [ \E_{c \mid Y, y^*} [ - \log p_{\phi}(c \mid Y, y^*) ] \right ]
$$

This called an *anticausal prediction problem* - the underlying cause (label) is predicted from its effect (input). We know the underlying mechanism (we generate the labels) so we can derive the classifier via Bayes:

$$
p_{\text{data}}(Y \mid c, y^*) = \prod_{i = 1}^n p_{\text{data}}(y_i \mid c, y^*) = \prod_{i = 1}^n \mathbb{1}_{[i = c]} p_{\text{pos}}(y_i \mid y^*) + (1 - \mathbb{1}_{[i = c]}) p_{\text{neg}}(y_i)
$$

$$
= p_{\text{pos}}(y_i \mid y^*) \prod_{i \neq c} p_{\text{neg}}(y_i) = \frac{p_{\text{pos}}(y_i \mid y^*)}{p_{\text{neg}}(y_i)} \prod_{i = 1}^n p_{\text{neg}}(y_i)
$$

We assume labels are drawn uniformly, $p_{\text{data}} = \frac{1}{n}$. By Bayes Rule,

$$
p_{\text{data}}(c \mid Y, y^*) = \frac{p_{\text{data}}(Y \mid c, y^*) p_{\text{data}}(c)}{\sum_{c' = 1}^n p_{\text{data}}(Y \mid c', y^*) p_{\text{data}}(c')}
$$

The probability over labels and product of negatives also goes away.

$$
= \frac{\frac{p_{\text{pos}}(y_c \mid y^*)}{p_{\text{neg}}(y_c)}}{ \sum_{c' = 1}^n \frac{p_{\text{pos}}(y_{c'} \mid y^*)}{p_{\text{neg}}(y_{c'})}}
$$

An optimal classifier with zero cross-entropy would match this distribution. Thus, the InfoNCE classifier is defined as:

$$
p_{\phi}(c \mid Y, y^*) = \frac{s_{\phi}(y^*, y_c)}{\sum_{c' = 1}^n s_{\phi}(y^*, y_c')}
$$

Minimizing the cross-entropy against the data distribution eensuring that $s_{\phi}(y^*, y) \approx p_{\text{pos}}(y \mid y^*) / p_{\text{neg}}(y)$ (only needs to
be proportional to the density ratio). The density ratio is high for positive samples and close to $0$ for negative samples so the encoder is encouraged to push embedddings for positive samples close together and embeddings negative samples far apart from the anchor.

This objective maximizes the mutual information between $y^*, y^+$ which is a lower bound on the MI between $x^*, x^+$. So:

$$
\text{InfoNCE}_{s_{\phi}}(y^*, Y, c) = - \log \left ( \frac{s_{\phi}(y^*, y_c)}{\sum_{c' = 1}^n s_{\phi}(y^*, y_{c'})}\right )
$$

We can also write in terms of exponentials and re-writing $c$ as either being positive $y^+$ and negatives being in $\bar{Y}$ as:

$$
\text{InfoNCE}_{s_{\phi}}(y^*, y^+, \hat{Y}) = - \log \left ( \frac{\exp(s_{\phi}(y^*, y^+))}{\exp(s_{\phi}(y^*, y^+)) + \sum_{\bar{y} \in \bar{Y}} \exp(s_{\phi}(y^*, \bar{y}))} \right )
$$


## Contrastive Predictive Coding

A model tries to predict future outcomes given the past context. The learned representation should incorporate all information needed for prediction while denoising.

CPC naturally operates on sequential data (natural for audio) but can be applied to vision by splitting images into sequences of patches. Given a batch of images $X$,
consider a single image $x_i$. Split it into $m$ patches $[x_i^{(1)}, \dots, x_i^{(m)}]$. The patches are overlapping and an additional image augmentation is applied to each patch.

A Siamese encoder $f_{\theta}$ converts each patch into a represnetation $y_i^{(j)} = f_{\theta}(x_i^{(j)})$. The *context* of a patch are all the patches in the same row and above rows. Let $C_i^{(j)}$ index those patches. A projector $g_{\phi}$ computes a context representation $z_i^{(j)} = g_{\phi}([y_i^{(k)}: k \in C_i^{(j)}])$ for each patch (using PixelCNN).

The predictive coding task of CPC is to predict representations of future representations (patches of the column below the patch). Let $F_i^{(j)} = [k_{i, 1}^{(j)}, \dots, k_{i, K}^{(j)}]$ index those patches. The prediction task is solved by minimize InfoNCE for each future representation.

For the $l$'th future representation with patch index $k$, a separate predictor $q_{\varphi_t}$ computes the anchor $\hat{y}_i^{(k)} = q_{\varphi_t}(z_i^{(j)})$ from the context representation and the positives are future representations $y_i^{(k)}$. The negatives can be any unrelated representations (all patches outside the context / future and patches from other images in $X$). Let the negatives be $\bar{Y}_i^{(j)}$. Then, the loss-function accumulatives InfoNCE losses across contexts and futures over the batch i.e.,

$$
\mathcal{L}_{\theta, \phi, \varphi}^{\text{CPC}} = \frac{1}{nm} \sum_{i = 1}^n \sum_{j = 1}^m \sum_{k \in F_i^{(j)}} \text{InfoNCE}_{s}(\hat{y}_i^{(k)}, y_i^{(k)}, \bar{Y}_i^{(j)})
$$

![](../../../images/cpc.png)

There are several other contrastive learning methods (SimCLR, MoCo, PIRL) but most of them are just applying InfoNCE in different settings.

## References

- Uelwer, T., Robine, J., Wagner, S. S., Höftmann, M., Upschulte, E., Konietzny, S., Behrendt, M., & Harmeling, S. (2023). *A Survey on Self-Supervised Representation Learning*. arXiv:2308.11455. https://arxiv.org/abs/2308.11455 — primary source for notation and structure of this section.
- Gutmann, M., & Hyvärinen, A. (2010). *Noise-Contrastive Estimation: A New Estimation Principle for Unnormalized Statistical Models*. AISTATS. https://proceedings.mlr.press/v9/gutmann10a.html
- van den Oord, A., Li, Y., & Vinyals, O. (2018). *Representation Learning with Contrastive Predictive Coding* (CPC / InfoNCE). arXiv:1807.03748. https://arxiv.org/abs/1807.03748
- Hénaff, O. J., Srinivas, A., De Fauw, J., et al. (2020). *Data-Efficient Image Recognition with Contrastive Predictive Coding* (CPC v2, patch-based vision setup). ICML. arXiv:1905.09272. https://arxiv.org/abs/1905.09272
- Poole, B., Ozair, S., van den Oord, A., Alemi, A. A., & Tucker, G. (2019). *On Variational Bounds of Mutual Information*. ICML. arXiv:1905.06922. https://arxiv.org/abs/1905.06922 — InfoNCE as an MI lower bound.
- Chen, T., Kornblith, S., Norouzi, M., & Hinton, G. (2020). *A Simple Framework for Contrastive Learning of Visual Representations* (SimCLR). ICML. arXiv:2002.05709. https://arxiv.org/abs/2002.05709
- He, K., Fan, H., Wu, Y., Xie, S., & Girshick, R. (2020). *Momentum Contrast for Unsupervised Visual Representation Learning* (MoCo). CVPR. arXiv:1911.05722. https://arxiv.org/abs/1911.05722
- Misra, I., & van der Maaten, L. (2020). *Self-Supervised Learning of Pretext-Invariant Representations* (PIRL). CVPR. arXiv:1912.01991. https://arxiv.org/abs/1912.01991
- Weng, L. (2021). *Contrastive Representation Learning*. Lil'Log. https://lilianweng.github.io/posts/2021-05-31-contrastive/

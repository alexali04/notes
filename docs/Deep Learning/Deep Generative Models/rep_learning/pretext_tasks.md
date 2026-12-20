# Pretext Tasks

[TOC]

Can we convert representation learning into a supervised learning problem? This is broadly what **self-supervised learning** attempts to do.

Broadly, SSL creates a target $t$ for each input $x$ and then teaches the encoder $f_{\theta}$ to map $x$ to $t$. The targets $t$ aren't even necessarily stationary as they may change throughout training.

**Pretext tasks** are tasks which predominantly exist to learn representations. This is almost an inverse of the purpose of representation learning. Whereas representations exist for downstream tasks, pretext tasks exist for the purpose of representation learning. Typically, most pretext tasks involve *reconstruction* of the original input somehow.

## Bottleneck AutoEncoder

The classic example of a pretext task is the **AutoEncoder** reviewed briefly in the section on VAEs. AutoEncoders are bottleneck neural networks - they explicitly encode the input $x$ using encoder $f_{\theta}(x)$ into a much lower-dimension. They are also typically trained on reconstruction loss (where a decoder $q_{\phi} \circ f_{\theta}(x)$ attempts to reconstruct $x$).

AutoEncoders can be viewed as an early instance of self-supervised learning - the target is the original input itself $x$ and the objective encourages learning *compact*, *information-preserving* representations.

## Masked AutoEncoder

## Denoising AutoEncoder



## Contractive AutoEncoder


## RotNet



## Jigsaw Solver

## References

- Uelwer, T., Robine, J., Wagner, S. S., Höftmann, M., Upschulte, E., Konietzny, S., Behrendt, M., & Harmeling, S. (2023). *A Survey on Self-Supervised Representation Learning*. arXiv:2308.11455. https://arxiv.org/abs/2308.11455 — primary source for notation and structure of this section.
- Hinton, G. E., & Salakhutdinov, R. R. (2006). *Reducing the Dimensionality of Data with Neural Networks*. Science 313(5786). — bottleneck autoencoders.
- He, K., Chen, X., Xie, S., Li, Y., Dollár, P., & Girshick, R. (2022). *Masked Autoencoders Are Scalable Vision Learners*. CVPR. arXiv:2111.06377. https://arxiv.org/abs/2111.06377
- Vincent, P., Larochelle, H., Bengio, Y., & Manzagol, P.-A. (2008). *Extracting and Composing Robust Features with Denoising Autoencoders*. ICML.
- Rifai, S., Vincent, P., Muller, X., Glorot, X., & Bengio, Y. (2011). *Contractive Auto-Encoders: Explicit Invariance During Feature Extraction*. ICML.
- Gidaris, S., Singh, P., & Komodakis, N. (2018). *Unsupervised Representation Learning by Predicting Image Rotations* (RotNet). ICLR. arXiv:1803.07728. https://arxiv.org/abs/1803.07728
- Noroozi, M., & Favaro, P. (2016). *Unsupervised Learning of Visual Representations by Solving Jigsaw Puzzles*. ECCV. arXiv:1603.09246. https://arxiv.org/abs/1603.09246

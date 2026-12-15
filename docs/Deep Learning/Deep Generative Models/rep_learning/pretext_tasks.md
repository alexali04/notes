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
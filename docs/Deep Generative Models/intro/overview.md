# Overview

These are my notes from self-studying [CSE6243, "Advanced Topics in Machine Learning"](https://bo-dai.github.io/CSE6243-fall2024/logistics/). There are $4$ modules in the course but we focus on $3$.

- Background: We cover the different core aspects of the machine learning pipeline for generative modeling:

    - Convex optimization acts as a *solver* for machine learning.

    - Density parameterization acts as a *modeler*.

    - Random sampling is the method for generating data from a learned distribution.

- Deep Generative Models: We focus on how different generative models deal with the intractable normalizing constant $Z_{\theta}$.

    - **EBMs** ignore them completely, choosing to only specify unnormalized probabilities called *energies* and learn via approximate MLE / score-matching.

    - **Latent variable generative models** like VAEs, Diffusion Models and Normalizing Flows all learn to translate some easy-to-sample latent distribution $p(z)$ into a data distribution.

    - **GANs** discard this framing and solve a minimax problem but the GAN objective can be recast as an energy-based model.

- Representation Learning: While generative models can learn useful representations of the data, we also study explicit methods for learning representations.

    - **Contrastive Learning** seeks to learn an embedding space which maximally distinguishes between positive and negative samples.

    - **Teacher-Student** methods.

    - **Information-Maximization** methods.

There's an additional module on reinforcement learning but we will skip this in favor of a more focused Deep RL course later.
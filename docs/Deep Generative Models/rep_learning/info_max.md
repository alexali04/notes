# Information Maximization

[TOC]

## Representation Collapse

An (arguably) desirable property of representations is that invariance under a certain class of transformations of the input. For example:

- In digit classification, translating the digit in any given direction should not change my classification.

- In object classification, reflections around the $y$-axis typically does not change the object (a car is still a car if it is pointing left or right).

Generally, given some data $x$, suppose we apply $T_0, T_1$ to $x$ where $T_0, T_1$ are belong to some class of transformations $T$. It's possible that $T_0$ is the identity transformation. An encoder which learns representations invariant under $T$ should possess the property that:

$$
f_{\theta}(T_0(x)) \approx f_{\theta}(T_1(x))
$$

We can even directly train the encoder on a loss which encodes this property (i.e. punish the network for learning varying representations under $T$). In other words, we want to push the embeddings (read: representations) of these different views close to one another. Let's call this loss the *similarity loss*.

While this may seem intuitive, this naive approach exhibits the failure mode known as **representational collapse**.

The encoder can simply cheat by mapping both inputs to $0$ or some constant. This trivially solves the problem of being invariant under $T$ by *being invariant to the input*. We have a total loss of variance / information given by the data. There are also more subtle forms of collapse where most of the dimensions of the representation have collapsed although some are still being used.

Collapse is so pervasive that we can broadly organize the approaches to representation learning via how they deal with representational collapse.

- **Pretext methods** have a stable target - AutoEncoders, RotNet, Jigsaw are all trying to predict the original data given some corrupted version of it. The loss is just reconstruction loss so naturally the encoder cannot achieve low loss when discarding variance in the data.

- **Information Maximization** methods seek to regularize the similarity loss by maximizing the information content of the learned embeddings.

- **Teacher-Student Methods** do something I haven't figured out yet.

- **Contrastive Representation Learning** push representations of positive and negative examples away from one another, requiring that the representations at least be able to recognize whether data points belong to a positive or negative class.

Often times, fairly minute training details are actually key to prevent collapse. In this section, we consider information maximization methods.

## Barlow Twins




## VICReg



## WMSE




## JEPA



### LeJEPA

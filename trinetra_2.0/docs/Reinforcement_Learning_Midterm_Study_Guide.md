# Reinforcement Learning Midterm Exam Study Guide

## Table of Contents
1. [Introduction to Reinforcement Learning](#1-introduction-to-reinforcement-learning)
2. [Basic RL Setup/Framework](#2-basic-rl-setupframework)
3. [Mathematical Formulation - MDPs](#3-mathematical-formulation---mdps)
4. [Value Functions and Policy](#4-value-functions-and-policy)
5. [Solving MDPs using Dynamic Programming](#5-solving-mdps-using-dynamic-programming)
6. [Deep Q-Learning](#6-deep-q-learning)
7. [Policy Gradient Methods](#7-policy-gradient-methods)
8. [Actor-Critic Algorithms](#8-actor-critic-algorithms)
9. [Graph Convolutional Neural Networks](#9-graph-convolutional-neural-networks)
10. [Practice Questions](#10-practice-questions)

---

## 1. Introduction to Reinforcement Learning

### Learning Paradigms

**Supervised Learning:**
- **Definition:** Learning from labeled examples (input-output pairs)
- **Example:** Image classification, spam detection
- **Real-life Application:** Email spam filters, facial recognition systems

**Unsupervised Learning:**
- **Definition:** Finding patterns in data without labels
- **Example:** Clustering, dimensionality reduction
- **Real-life Application:** Customer segmentation, recommendation systems

**Reinforcement Learning:**
- **Definition:** Learning through interaction with environment to maximize cumulative reward
- **Key Characteristics:** Trial and error, delayed rewards, exploration vs exploitation
- **Real-life Applications:** Game playing (AlphaGo, Dota 2), robotics, autonomous vehicles

### Exploration-Based Learning
- **Concept:** Agent must explore environment to discover optimal actions
- **Methods:** ε-greedy, UCB (Upper Confidence Bound), Thompson Sampling
- **Example:** A child learning to ride a bicycle tries different approaches

---

## 2. Basic RL Setup/Framework

### Agent-Environment Interaction
```
Environment → State → Agent → Action → Environment → Reward
```

**Components:**
- **Agent:** The learner/decision maker
- **Environment:** The world the agent interacts with
- **State:** Current situation of the environment
- **Action:** What the agent can do
- **Reward:** Feedback from environment

### Episodic Training
- **Definition:** Learning happens in episodes with clear start and end
- **Example:** Game levels, robot navigation tasks
- **Advantage:** Clear evaluation of performance

### Real-life Examples

**Cart Pole:**
- **State:** Position, velocity, angle, angular velocity
- **Action:** Move left or right
- **Reward:** +1 for each step pole stays upright
- **Application:** Balancing systems, inverted pendulum control

**Atari Game Playing:**
- **State:** Screen pixels
- **Action:** Game controls (up, down, left, right, fire)
- **Reward:** Game score
- **Application:** Game AI, entertainment systems

---

## 3. Mathematical Formulation - MDPs

### Markov Decision Processes (MDP)

**Definition:** Mathematical framework for modeling decision-making in stochastic environments

**MDP Tuple: (S, A, P, R, γ)**
- **S:** Set of states
- **A:** Set of actions
- **P:** State transition probability function P(s'|s,a)
- **R:** Reward function R(s,a,s')
- **γ:** Discount factor (0 ≤ γ ≤ 1)

### Markov Property
- **Definition:** Future depends only on current state, not history
- **Mathematical:** P(s_{t+1}|s_t, a_t, s_{t-1}, a_{t-1}, ...) = P(s_{t+1}|s_t, a_t)
- **Example:** Weather prediction - tomorrow's weather depends only on today's weather

### Grid World MDP Example
```
[Start] [ ] [ ] [Goal]
[ ] [Wall] [ ] [ ]
[ ] [ ] [ ] [ ]
```
- **States:** Grid positions
- **Actions:** Up, Down, Left, Right
- **Rewards:** +1 for goal, -1 for wall, 0 otherwise
- **Application:** Robot navigation, path planning

---

## 4. Value Functions and Policy

### Policy
**Deterministic Policy:** π(s) = a (always choose same action in state s)
**Stochastic Policy:** π(a|s) = probability of choosing action a in state s

**Example:** Traffic light control
- **Deterministic:** Always green for 30 seconds
- **Stochastic:** Green for 25-35 seconds based on traffic

### Value Function V(s)
**Definition:** Expected cumulative reward starting from state s following policy π
**Formula:** V^π(s) = E[Σ γ^t * r_t | s_0 = s, π]

**Example:** In a maze, V(s) represents how good it is to be at position s

### Q-value Function Q(s,a)
**Definition:** Expected cumulative reward taking action a in state s, then following policy π
**Formula:** Q^π(s,a) = E[Σ γ^t * r_t | s_0 = s, a_0 = a, π]

**Example:** Q(s,a) tells you how good it is to move left from current position

### Bellman Equations
**Value Function:** V^π(s) = Σ π(a|s) * Σ P(s'|s,a) * [R(s,a,s') + γV^π(s')]
**Q-Function:** Q^π(s,a) = Σ P(s'|s,a) * [R(s,a,s') + γ Σ π(a'|s') * Q^π(s',a')]

### Optimal Policy & Optimal Value Functions
**Optimal Policy:** π*(s) = argmax_a Q*(s,a)
**Optimal Value Function:** V*(s) = max_a Q*(s,a)

---

## 5. Solving MDPs using Dynamic Programming

### Policy Evaluation
**Goal:** Compute V^π for given policy π
**Algorithm:** Iterative application of Bellman equation
```
V_{k+1}(s) = Σ π(a|s) * Σ P(s'|s,a) * [R(s,a,s') + γV_k(s')]
```

### Policy Improvement
**Goal:** Find better policy π' given V^π
**Formula:** π'(s) = argmax_a Σ P(s'|s,a) * [R(s,a,s') + γV^π(s')]

### Policy Iteration
1. Initialize random policy π
2. Policy Evaluation: Compute V^π
3. Policy Improvement: π' = greedy(V^π)
4. If π' ≠ π, set π = π' and go to step 2
5. Return optimal policy π

### Value Iteration
**Goal:** Find optimal value function directly
**Algorithm:** V_{k+1}(s) = max_a Σ P(s'|s,a) * [R(s,a,s') + γV_k(s')]

**Example:** Finding shortest path in a graph

---

## 6. Deep Q-Learning

### Scalability Issues with DP
- **Problem:** DP requires complete model of environment
- **Solution:** Use function approximation (neural networks)
- **Real-life Application:** Large state spaces like video games

### Q-function Approximation
**Architecture:** Neural network that takes state as input, outputs Q-values for all actions
**Loss Function:** L = (r + γ max_a' Q(s',a') - Q(s,a))²

### Experience Replay
**Concept:** Store experiences (s,a,r,s') in buffer, sample randomly for training
**Benefits:** Breaks correlation, improves sample efficiency
**Example:** Learning from past mistakes

### Target Network
**Concept:** Separate network for computing target Q-values
**Purpose:** Stabilize training by reducing moving target problem
**Update:** Target network updated less frequently

### Training Loop of DQN
1. Initialize Q-network and target network
2. For each episode:
   - For each step:
     - Choose action using ε-greedy policy
     - Execute action, observe reward and next state
     - Store experience in replay buffer
     - Sample batch from replay buffer
     - Update Q-network using gradient descent
   - Update target network every N steps

### Sample Efficiency & Stability Improvements
- **Double DQN:** Reduces overestimation bias
- **Dueling DQN:** Separates value and advantage functions
- **Prioritized Experience Replay:** Sample important experiences more frequently

---

## 7. Policy Gradient Methods

### Motivation
**Problem:** Q-learning struggles with continuous action spaces
**Solution:** Learn policy directly instead of Q-function
**Advantage:** Can handle continuous actions, better convergence

### Policy Parameterization
**Concept:** Represent policy as parameterized function π_θ(a|s)
**Example:** Neural network with softmax output for discrete actions

### REINFORCE Algorithm
**Loss Function:** L(θ) = -E[log π_θ(a|s) * R]
**Gradient:** ∇_θ L = -E[∇_θ log π_θ(a|s) * R]

**Algorithm:**
1. Sample trajectory using current policy
2. Compute returns R_t for each step
3. Update policy: θ ← θ + α * Σ ∇_θ log π_θ(a_t|s_t) * R_t

**Issues:**
- **High Variance:** Due to random sampling
- **Credit Assignment:** Hard to attribute reward to specific actions

### Policy Gradient with Baseline
**Baseline:** Subtract baseline from reward to reduce variance
**Common Baseline:** Value function V(s)
**Advantage Function:** A(s,a) = Q(s,a) - V(s)

---

## 8. Actor-Critic Algorithms

### Concept
**Actor:** Policy network (decides actions)
**Critic:** Value network (evaluates states)
**Combination:** Uses critic to reduce variance in actor updates

### Advantage Estimation
**TD Error:** δ_t = r_t + γV(s_{t+1}) - V(s_t)
**Advantage:** A(s_t,a_t) ≈ δ_t

### Algorithmic Flow
1. Actor selects action based on current policy
2. Environment returns reward and next state
3. Critic computes TD error
4. Actor updates using advantage
5. Critic updates using TD error

**Benefits:**
- **Sample Efficient:** Updates every step, not every episode
- **Lower Variance:** Than pure policy gradient
- **Better Convergence:** Than Q-learning for continuous actions

---

## 9. Graph Convolutional Neural Networks

### Introduction to Graphs
**Definition:** Irregular data structure with nodes and edges
**Components:**
- **Nodes:** Entities (users, documents, molecules)
- **Edges:** Relationships between entities
- **Adjacency Matrix:** A[i,j] = 1 if edge exists between nodes i and j

**Real-life Applications:**
- Social networks (Facebook friends)
- Molecular structures (drug discovery)
- Knowledge graphs (Google Knowledge Graph)

### Graph Convolutional Networks (GCNs)
**Concept:** Learn representations of nodes using neighborhood information
**Types:**
- **Spectral GCNs:** Based on graph Fourier transform
- **Spatial GCNs:** Based on neighborhood aggregation

### Input Representation
**Adjacency Matrix A:** n×n matrix representing graph structure
**Node Feature Matrix X:** n×d matrix of node features

### GCN Architecture and Propagation
**Layer-wise Propagation Rule:**
H^{(l+1)} = σ(D̃^(-1/2) Ã D̃^(-1/2) H^{(l)} W^{(l)})

Where:
- Ã = A + I (add self-loops)
- D̃ = degree matrix of Ã
- H^{(l)} = node features at layer l
- W^{(l)} = learnable weights

### Aggregation and Normalization
**Neighborhood Aggregation:** Combine features from neighboring nodes
**Self-loops:** Add identity matrix to include node's own features
**Degree Normalization:** Prevent features from growing with node degree

**Symmetric Normalization:**
D̃^(-1/2) Ã D̃^(-1/2)

### GCN Update Rules
**Basic Rule:** h_i^{(l+1)} = σ(Σ_{j∈N(i)} (1/√(d_i * d_j)) * h_j^{(l)} * W^{(l)})
**Activation:** ReLU applied after transformation

### Aggregation Functions
**SUM Rule:** Direct summation of neighbor features
**MEAN Rule:** Average over neighbor features
**Weighted Sum:** Use degree-based weights

---

## 10. Practice Questions

### Subjective Questions (50)

**Section A: Introduction to RL**

1. **Q:** Explain the difference between supervised, unsupervised, and reinforcement learning with examples.
   **A:** Supervised learning uses labeled data (email classification), unsupervised finds patterns without labels (customer clustering), RL learns through environment interaction (game playing).

2. **Q:** What is exploration-based learning and why is it important in RL?
   **A:** Exploration-based learning involves trying different actions to discover optimal strategies. It's crucial because the agent doesn't know the environment initially and must balance exploration with exploitation.

3. **Q:** Describe the agent-environment interaction loop in reinforcement learning.
   **A:** Environment provides state → Agent selects action → Environment returns reward and new state → Process repeats.

**Section B: Basic RL Setup**

4. **Q:** Define states, actions, and rewards in the context of RL.
   **A:** States are environment observations, actions are agent's decisions, rewards are numerical feedback from environment.

5. **Q:** Explain episodic training with an example.
   **A:** Episodic training has clear start/end points. Example: A robot navigating from start to goal - each navigation attempt is an episode.

6. **Q:** How does the Cart Pole environment work? Describe its components.
   **A:** Cart Pole has 4 states (position, velocity, angle, angular velocity), 2 actions (left/right), and +1 reward for each step the pole stays upright.

**Section C: Mathematical Formulation**

7. **Q:** What is the Markov Property and why is it important?
   **A:** Markov Property states that future depends only on current state, not history. It simplifies calculations and enables efficient algorithms.

8. **Q:** Define the components of an MDP tuple (S, A, P, R, γ).
   **A:** S=states, A=actions, P=transition probabilities, R=reward function, γ=discount factor.

9. **Q:** Explain the discount factor γ and its purpose.
   **A:** Discount factor (0≤γ≤1) makes future rewards less valuable than immediate ones, ensuring convergence and modeling time preference.

10. **Q:** Create a simple Grid World MDP and solve it step by step.
    **A:** 2×2 grid with start at (0,0), goal at (1,1), walls at (0,1). Use value iteration to find optimal path.

**Section D: Value Functions and Policy**

11. **Q:** What is the difference between deterministic and stochastic policies?
    **A:** Deterministic policies always choose the same action in a state, while stochastic policies assign probabilities to actions.

12. **Q:** Derive the Bellman equation for value functions.
    **A:** V^π(s) = Σ π(a|s) * Σ P(s'|s,a) * [R(s,a,s') + γV^π(s')]

13. **Q:** Explain the relationship between Q-functions and value functions.
    **A:** V^π(s) = Σ π(a|s) * Q^π(s,a) - value function is expectation of Q-function over policy.

14. **Q:** What is an optimal policy and how is it related to optimal value functions?
    **A:** Optimal policy maximizes expected cumulative reward. π*(s) = argmax_a Q*(s,a).

15. **Q:** Prove that greedy policy improvement works.
    **A:** Show that V^π'(s) ≥ V^π(s) for all s when π' is greedy with respect to V^π.

**Section E: Dynamic Programming**

16. **Q:** Explain the policy evaluation algorithm step by step.
    **A:** Iteratively apply Bellman equation until convergence: V_{k+1}(s) = Σ π(a|s) * Σ P(s'|s,a) * [R(s,a,s') + γV_k(s')]

17. **Q:** What is policy improvement and how does it work?
    **A:** Policy improvement finds better policy by being greedy with respect to current value function.

18. **Q:** Describe the policy iteration algorithm.
    **A:** Alternate between policy evaluation and policy improvement until convergence.

19. **Q:** Explain value iteration and its convergence properties.
    **A:** Value iteration directly computes optimal value function using V_{k+1}(s) = max_a Σ P(s'|s,a) * [R(s,a,s') + γV_k(s')]

20. **Q:** Compare policy iteration vs value iteration in terms of efficiency.
    **A:** Policy iteration often converges in fewer iterations but each iteration is more expensive.

**Section F: Deep Q-Learning**

21. **Q:** Why do we need function approximation in RL?
    **A:** For large state spaces, tabular methods become infeasible. Function approximation allows generalization.

22. **Q:** Explain the loss function used in Deep Q-Learning.
    **A:** L = (r + γ max_a' Q(s',a') - Q(s,a))² - squared difference between target and predicted Q-values.

23. **Q:** What is experience replay and why is it important?
    **A:** Experience replay stores past experiences and samples them randomly for training, breaking correlations and improving sample efficiency.

24. **Q:** Explain the role of target networks in DQN.
    **A:** Target networks provide stable targets for Q-learning, reducing the moving target problem by updating less frequently.

25. **Q:** What is the ε-greedy exploration strategy?
    **A:** With probability ε, choose random action; with probability 1-ε, choose best action according to Q-function.

**Section G: Policy Gradient Methods**

26. **Q:** What is the motivation behind policy gradient methods?
    **A:** Q-learning struggles with continuous actions and large action spaces. Policy gradients can handle these cases better.

27. **Q:** Derive the policy gradient theorem.
    **A:** ∇_θ J(θ) = E[∇_θ log π_θ(a|s) * Q^π(s,a)]

28. **Q:** Explain the REINFORCE algorithm.
    **A:** Sample trajectories, compute returns, update policy using gradient ascent on log probability times return.

29. **Q:** What are the main issues with vanilla REINFORCE?
    **A:** High variance due to random sampling, poor credit assignment, sample inefficiency.

30. **Q:** How does adding a baseline reduce variance in policy gradients?
    **A:** Baseline reduces variance without changing expected gradient. Common choice is value function V(s).

**Section H: Actor-Critic Methods**

31. **Q:** Explain the actor-critic architecture.
    **A:** Actor (policy network) decides actions, Critic (value network) evaluates states. Critic provides baseline for actor updates.

32. **Q:** What is the advantage function and how is it estimated?
    **A:** A(s,a) = Q(s,a) - V(s). Estimated using TD error: A(s,a) ≈ r + γV(s') - V(s).

33. **Q:** Compare actor-critic with pure policy gradient methods.
    **A:** Actor-critic is more sample efficient (updates every step vs every episode) and has lower variance.

34. **Q:** Explain the TD error in actor-critic methods.
    **A:** δ = r + γV(s') - V(s) - difference between predicted and actual value.

35. **Q:** What are the benefits of actor-critic over Q-learning for continuous actions?
    **A:** Can handle continuous actions naturally, better convergence properties, more stable training.

**Section I: Graph Convolutional Networks**

36. **Q:** What are graphs and why are they important in machine learning?
    **A:** Graphs represent relationships between entities. Important for social networks, molecular structures, knowledge graphs.

37. **Q:** Explain the adjacency matrix representation of graphs.
    **A:** A[i,j] = 1 if edge exists between nodes i and j, 0 otherwise.

38. **Q:** What is the difference between spectral and spatial GCNs?
    **A:** Spectral GCNs use graph Fourier transform, spatial GCNs use neighborhood aggregation directly.

39. **Q:** Derive the GCN propagation rule.
    **A:** H^{(l+1)} = σ(D̃^(-1/2) Ã D̃^(-1/2) H^{(l)} W^{(l)})

40. **Q:** Why do we add self-loops in GCNs?
    **A:** Self-loops allow nodes to include their own features in aggregation, preventing information loss.

41. **Q:** Explain the symmetric normalization in GCNs.
    **A:** D̃^(-1/2) Ã D̃^(-1/2) prevents features from growing with node degree and ensures stable training.

42. **Q:** What are the different aggregation functions in GCNs?
    **A:** SUM (direct summation), MEAN (average), weighted sum based on node degrees.

43. **Q:** How do GCNs handle nodes with different degrees?
    **A:** Through normalization - divide by square root of degree to prevent high-degree nodes from dominating.

44. **Q:** Explain the concept of neighborhood aggregation in GCNs.
    **A:** Each node combines features from its neighboring nodes to create new representation.

45. **Q:** What are the limitations of GCNs?
    **A:** Limited to shallow architectures, over-smoothing with many layers, assumes homophily.

**Section J: Applications and Problem Solving**

46. **Q:** Design an RL system for autonomous vehicle navigation.
    **A:** States: sensor readings, Actions: steering/acceleration, Rewards: distance to goal, safety penalties.

47. **Q:** How would you apply GCNs to social network analysis?
    **A:** Nodes: users, Edges: friendships, Features: user profiles, Tasks: link prediction, node classification.

48. **Q:** Solve a simple MDP using value iteration.
    **A:** 3-state MDP with given transition probabilities and rewards, iterate until convergence.

49. **Q:** Implement ε-greedy exploration for a bandit problem.
    **A:** Choose random action with probability ε, best action with probability 1-ε, decay ε over time.

50. **Q:** Explain how to handle continuous action spaces in policy gradient methods.
    **A:** Use continuous probability distributions (Gaussian) and reparameterization trick for gradient estimation.

### Multiple Choice Questions (50)

**Section A: Introduction to RL**

1. **Q:** Which learning paradigm learns through trial and error with delayed rewards?
   a) Supervised Learning
   b) Unsupervised Learning
   c) Reinforcement Learning
   d) Semi-supervised Learning
   **A:** c) Reinforcement Learning

2. **Q:** What is the main challenge in exploration-based learning?
   a) Finding labeled data
   b) Balancing exploration vs exploitation
   c) Computing gradients
   d) Memory management
   **A:** b) Balancing exploration vs exploitation

3. **Q:** In the agent-environment interaction loop, what does the agent receive from the environment?
   a) Only rewards
   b) Only states
   c) States and rewards
   d) Actions and rewards
   **A:** c) States and rewards

**Section B: Basic RL Setup**

4. **Q:** What is a state in reinforcement learning?
   a) The action taken by the agent
   b) The reward received from the environment
   c) The current observation of the environment
   d) The policy of the agent
   **A:** c) The current observation of the environment

5. **Q:** In episodic training, what defines the end of an episode?
   a) A fixed number of steps
   b) A terminal state or goal achievement
   c) When the agent runs out of energy
   d) When the environment resets
   **A:** b) A terminal state or goal achievement

6. **Q:** How many actions are available in the Cart Pole environment?
   a) 1
   b) 2
   c) 4
   d) 8
   **A:** b) 2

**Section C: Mathematical Formulation**

7. **Q:** What does the Markov Property state?
   a) Future depends on entire history
   b) Future depends only on current state
   c) Past depends on future
   d) States are independent
   **A:** b) Future depends only on current state

8. **Q:** In an MDP tuple (S, A, P, R, γ), what does γ represent?
   a) States
   b) Actions
   c) Discount factor
   d) Reward function
   **A:** c) Discount factor

9. **Q:** What is the range of the discount factor γ?
   a) 0 ≤ γ ≤ 1
   b) -1 ≤ γ ≤ 1
   c) 0 ≤ γ ≤ ∞
   d) -∞ ≤ γ ≤ ∞
   **A:** a) 0 ≤ γ ≤ 1

10. **Q:** What does P(s'|s,a) represent in an MDP?
    a) Reward function
    b) State transition probability
    c) Policy function
    d) Value function
    **A:** b) State transition probability

**Section D: Value Functions and Policy**

11. **Q:** What is a deterministic policy?
    a) A policy that always chooses random actions
    b) A policy that always chooses the same action in a given state
    c) A policy that changes over time
    d) A policy that depends on rewards
    **A:** b) A policy that always chooses the same action in a given state

12. **Q:** What does V^π(s) represent?
    a) The value of action a in state s
    b) The expected cumulative reward starting from state s following policy π
    c) The probability of taking action a in state s
    d) The immediate reward in state s
    **A:** b) The expected cumulative reward starting from state s following policy π

13. **Q:** What is the relationship between Q^π(s,a) and V^π(s)?
    a) Q^π(s,a) = V^π(s)
    b) V^π(s) = max_a Q^π(s,a)
    c) Q^π(s,a) = V^π(s) + R(s,a)
    d) V^π(s) = Σ π(a|s) Q^π(s,a)
    **A:** d) V^π(s) = Σ π(a|s) Q^π(s,a)

14. **Q:** What is the Bellman equation for value functions?
    a) V(s) = R(s)
    b) V(s) = max_a Q(s,a)
    c) V^π(s) = Σ π(a|s) Σ P(s'|s,a) [R(s,a,s') + γV^π(s')]
    d) V(s) = γV(s')
    **A:** c) V^π(s) = Σ π(a|s) Σ P(s'|s,a) [R(s,a,s') + γV^π(s')]

15. **Q:** What is an optimal policy?
    a) A policy that maximizes immediate reward
    b) A policy that maximizes expected cumulative reward
    c) A policy that minimizes actions
    d) A policy that maximizes exploration
    **A:** b) A policy that maximizes expected cumulative reward

**Section E: Dynamic Programming**

16. **Q:** What is the goal of policy evaluation?
    a) To find the optimal policy
    b) To compute V^π for a given policy π
    c) To improve the policy
    d) To find the optimal value function
    **A:** b) To compute V^π for a given policy π

17. **Q:** In policy improvement, how is the new policy chosen?
    a) Randomly
    b) Greedy with respect to current value function
    c) Based on previous policy
    d) Using a neural network
    **A:** b) Greedy with respect to current value function

18. **Q:** What is the main difference between policy iteration and value iteration?
    a) Policy iteration is faster
    b) Value iteration doesn't use policies
    c) Policy iteration alternates between evaluation and improvement
    d) Value iteration uses neural networks
    **A:** c) Policy iteration alternates between evaluation and improvement

19. **Q:** What is the update rule for value iteration?
    a) V_{k+1}(s) = V_k(s)
    b) V_{k+1}(s) = max_a Σ P(s'|s,a) [R(s,a,s') + γV_k(s')]
    c) V_{k+1}(s) = Σ π(a|s) V_k(s)
    d) V_{k+1}(s) = R(s)
    **A:** b) V_{k+1}(s) = max_a Σ P(s'|s,a) [R(s,a,s') + γV_k(s')]

20. **Q:** When does value iteration converge?
    a) After one iteration
    b) When V_{k+1} = V_k for all states
    c) When the policy is optimal
    d) Never
    **A:** b) When V_{k+1} = V_k for all states

**Section F: Deep Q-Learning**

21. **Q:** Why do we need function approximation in RL?
    a) To make algorithms faster
    b) To handle large state spaces
    c) To reduce memory usage
    d) To improve exploration
    **A:** b) To handle large state spaces

22. **Q:** What is the loss function in Deep Q-Learning?
    a) L = (Q(s,a) - R)²
    b) L = (r + γ max_a' Q(s',a') - Q(s,a))²
    c) L = (V(s) - Q(s,a))²
    d) L = (π(a|s) - Q(s,a))²
    **A:** b) L = (r + γ max_a' Q(s',a') - Q(s,a))²

23. **Q:** What is experience replay?
    a) Playing the same game multiple times
    b) Storing past experiences and sampling them randomly for training
    c) Repeating the same action
    d) Using the same neural network multiple times
    **A:** b) Storing past experiences and sampling them randomly for training

24. **Q:** Why do we use target networks in DQN?
    a) To reduce computation
    b) To provide stable targets and reduce moving target problem
    c) To increase exploration
    d) To store experiences
    **A:** b) To provide stable targets and reduce moving target problem

25. **Q:** What is ε-greedy exploration?
    a) Always choosing the best action
    b) Always choosing random actions
    c) Choosing random action with probability ε, best action with probability 1-ε
    d) Choosing actions based on their Q-values
    **A:** c) Choosing random action with probability ε, best action with probability 1-ε

**Section G: Policy Gradient Methods**

26. **Q:** What is the main advantage of policy gradient methods over Q-learning?
    a) They are faster
    b) They can handle continuous action spaces
    c) They use less memory
    d) They are easier to implement
    **A:** b) They can handle continuous action spaces

27. **Q:** What is the policy gradient theorem?
    a) ∇_θ J(θ) = E[∇_θ log π_θ(a|s) * Q^π(s,a)]
    b) ∇_θ J(θ) = E[π_θ(a|s) * R]
    c) ∇_θ J(θ) = E[V^π(s)]
    d) ∇_θ J(θ) = E[Q^π(s,a)]
    **A:** a) ∇_θ J(θ) = E[∇_θ log π_θ(a|s) * Q^π(s,a)]

28. **Q:** What is the REINFORCE algorithm?
    a) A Q-learning algorithm
    b) A policy gradient algorithm that uses episode returns
    c) A value iteration algorithm
    d) A dynamic programming algorithm
    **A:** b) A policy gradient algorithm that uses episode returns

29. **Q:** What is the main issue with vanilla REINFORCE?
    a) It's too slow
    b) High variance in gradient estimates
    c) It doesn't converge
    d) It uses too much memory
    **A:** b) High variance in gradient estimates

30. **Q:** How does adding a baseline reduce variance in policy gradients?
    a) It doesn't change the expected gradient
    b) It increases the expected gradient
    c) It changes the policy
    d) It reduces the number of samples needed
    **A:** a) It doesn't change the expected gradient

**Section H: Actor-Critic Methods**

31. **Q:** What are the two components of actor-critic methods?
    a) Policy network and value network
    b) Q-network and target network
    c) Actor network and critic network
    d) Policy network and Q-network
    **A:** a) Policy network and value network

32. **Q:** What is the advantage function?
    a) A(s,a) = Q(s,a) - V(s)
    b) A(s,a) = V(s) - Q(s,a)
    c) A(s,a) = Q(s,a) + V(s)
    d) A(s,a) = Q(s,a) * V(s)
    **A:** a) A(s,a) = Q(s,a) - V(s)

33. **Q:** How is the advantage function estimated in actor-critic methods?
    a) Using TD error: A(s,a) ≈ r + γV(s') - V(s)
    b) Using Q-function: A(s,a) = Q(s,a)
    c) Using policy: A(s,a) = π(a|s)
    d) Using reward: A(s,a) = R(s,a)
    **A:** a) Using TD error: A(s,a) ≈ r + γV(s') - V(s)

34. **Q:** What is TD error in actor-critic methods?
    a) δ = r + γV(s') - V(s)
    b) δ = r - V(s)
    c) δ = V(s') - V(s)
    d) δ = Q(s,a) - V(s)
    **A:** a) δ = r + γV(s') - V(s)

35. **Q:** What is the main advantage of actor-critic over pure policy gradient?
    a) Lower variance
    b) Higher variance
    c) More exploration
    d) Less computation
    **A:** a) Lower variance

**Section I: Graph Convolutional Networks**

36. **Q:** What is a graph in the context of machine learning?
    a) A plot of data points
    b) A data structure with nodes and edges
    c) A neural network architecture
    d) A mathematical function
    **A:** b) A data structure with nodes and edges

37. **Q:** What does the adjacency matrix represent?
    a) Node features
    b) Edge weights
    c) Connections between nodes
    d) Node degrees
    **A:** c) Connections between nodes

38. **Q:** What is the main idea behind Graph Convolutional Networks?
    a) To learn node representations using neighborhood information
    b) To classify graphs
    c) To predict edge weights
    d) To find shortest paths
    **A:** a) To learn node representations using neighborhood information

39. **Q:** What is the GCN propagation rule?
    a) H^{(l+1)} = σ(A H^{(l)} W^{(l)})
    b) H^{(l+1)} = σ(D̃^(-1/2) Ã D̃^(-1/2) H^{(l)} W^{(l)})
    c) H^{(l+1)} = σ(H^{(l)} W^{(l)})
    d) H^{(l+1)} = A H^{(l)}
    **A:** b) H^{(l+1)} = σ(D̃^(-1/2) Ã D̃^(-1/2) H^{(l)} W^{(l)})

40. **Q:** Why do we add self-loops in GCNs?
    a) To increase the number of parameters
    b) To include node's own features in aggregation
    c) To make the graph connected
    d) To reduce computation
    **A:** b) To include node's own features in aggregation

41. **Q:** What is symmetric normalization in GCNs?
    a) D̃^(-1/2) Ã D̃^(-1/2)
    b) Ã D̃^(-1)
    c) D̃^(-1) Ã
    d) Ã
    **A:** a) D̃^(-1/2) Ã D̃^(-1/2)

42. **Q:** What is the purpose of normalization in GCNs?
    a) To prevent features from growing with node degree
    b) To increase the number of parameters
    c) To make training faster
    d) To reduce memory usage
    **A:** a) To prevent features from growing with node degree

43. **Q:** What are the main aggregation functions in GCNs?
    a) SUM, MEAN, MAX
    b) ADD, MULTIPLY, DIVIDE
    c) CONCAT, SPLIT, MERGE
    d) NONE, ALL, SOME
    **A:** a) SUM, MEAN, MAX

44. **Q:** What is neighborhood aggregation in GCNs?
    a) Combining features from neighboring nodes
    b) Finding the shortest path
    c) Computing node degrees
    d) Creating new edges
    **A:** a) Combining features from neighboring nodes

45. **Q:** What is a limitation of GCNs?
    a) They can only handle small graphs
    b) They are limited to shallow architectures
    c) They require labeled data
    d) They are too slow
    **A:** b) They are limited to shallow architectures

**Section J: Applications and Problem Solving**

46. **Q:** Which of the following is NOT a real-life application of RL?
    a) Game playing (AlphaGo)
    b) Autonomous vehicles
    c) Image classification
    d) Robot control
    **A:** c) Image classification

47. **Q:** What type of data structure would you use to represent a social network?
    a) Array
    b) Graph
    c) Tree
    d) Stack
    **A:** b) Graph

48. **Q:** In a Grid World MDP, what represents the states?
    a) Grid positions
    b) Actions
    c) Rewards
    d) Policies
    **A:** a) Grid positions

49. **Q:** What is the main challenge in applying RL to real-world problems?
    a) Computing power
    b) Sample efficiency
    c) Memory usage
    d) Algorithm complexity
    **A:** b) Sample efficiency

50. **Q:** Which algorithm would you use for a problem with continuous action spaces?
    a) Q-learning
    b) Policy gradient
    c) Value iteration
    d) Dynamic programming
    **A:** b) Policy gradient

---

## Study Tips for Maximum Marks

### 1. Understanding Concepts
- **Focus on intuition:** Don't just memorize formulas, understand why they work
- **Draw diagrams:** Visualize agent-environment interactions, MDPs, and GCNs
- **Use examples:** Apply concepts to real-world scenarios

### 2. Mathematical Foundation
- **Practice derivations:** Be able to derive Bellman equations, policy gradient theorem
- **Understand notation:** Know what each symbol represents
- **Work through examples:** Solve simple MDPs step by step

### 3. Algorithm Implementation
- **Pseudocode:** Be able to write pseudocode for key algorithms
- **Step-by-step execution:** Trace through algorithms with simple examples
- **Compare algorithms:** Understand trade-offs between different methods

### 4. Problem Solving Strategy
- **Identify the problem type:** MDP, policy gradient, GCN, etc.
- **Choose appropriate method:** Know when to use each algorithm
- **Check assumptions:** Verify if problem meets algorithm requirements

### 5. Practice Questions
- **Work through all questions:** Both subjective and multiple choice
- **Time yourself:** Practice under exam conditions
- **Review mistakes:** Understand why you got questions wrong

### 6. Key Formulas to Memorize
- Bellman equations for value and Q-functions
- Policy gradient theorem
- GCN propagation rule
- MDP tuple components
- Advantage function definition

### 7. Common Pitfalls to Avoid
- Confusing value functions with Q-functions
- Forgetting discount factor in calculations
- Not considering exploration vs exploitation
- Ignoring normalization in GCNs
- Mixing up policy evaluation and policy improvement

---

## Real-Life Applications Summary

### Reinforcement Learning
- **Game Playing:** AlphaGo, Dota 2, Atari games
- **Robotics:** Autonomous navigation, manipulation
- **Autonomous Vehicles:** Self-driving cars, drones
- **Recommendation Systems:** Netflix, YouTube
- **Trading:** Algorithmic trading strategies

### Graph Convolutional Networks
- **Social Networks:** Facebook friend recommendations
- **Drug Discovery:** Molecular property prediction
- **Knowledge Graphs:** Google Knowledge Graph
- **Computer Vision:** Scene graphs, object relationships
- **Natural Language Processing:** Dependency parsing

---

**Good luck with your exam! Remember to practice regularly and understand the underlying concepts rather than just memorizing formulas.** 
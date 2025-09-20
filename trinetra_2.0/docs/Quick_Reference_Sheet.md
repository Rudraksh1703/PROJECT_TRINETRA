# Reinforcement Learning Quick Reference Sheet

## Key Formulas

### MDP Components
- **MDP Tuple:** (S, A, P, R, γ)
- **Markov Property:** P(s_{t+1}|s_t, a_t, s_{t-1}, a_{t-1}, ...) = P(s_{t+1}|s_t, a_t)

### Value Functions
- **Value Function:** V^π(s) = E[Σ γ^t * r_t | s_0 = s, π]
- **Q-Function:** Q^π(s,a) = E[Σ γ^t * r_t | s_0 = s, a_0 = a, π]
- **Bellman Equation (Value):** V^π(s) = Σ π(a|s) * Σ P(s'|s,a) * [R(s,a,s') + γV^π(s')]
- **Bellman Equation (Q):** Q^π(s,a) = Σ P(s'|s,a) * [R(s,a,s') + γ Σ π(a'|s') * Q^π(s',a')]

### Optimal Functions
- **Optimal Value Function:** V*(s) = max_a Q*(s,a)
- **Optimal Policy:** π*(s) = argmax_a Q*(s,a)

### Dynamic Programming
- **Policy Evaluation:** V_{k+1}(s) = Σ π(a|s) * Σ P(s'|s,a) * [R(s,a,s') + γV_k(s')]
- **Value Iteration:** V_{k+1}(s) = max_a Σ P(s'|s,a) * [R(s,a,s') + γV_k(s')]

### Deep Q-Learning
- **Loss Function:** L = (r + γ max_a' Q(s',a') - Q(s,a))²
- **Target Network Update:** Q_target(s,a) = r + γ max_a' Q(s',a')

### Policy Gradient
- **Policy Gradient Theorem:** ∇_θ J(θ) = E[∇_θ log π_θ(a|s) * Q^π(s,a)]
- **REINFORCE Loss:** L(θ) = -E[log π_θ(a|s) * R]

### Actor-Critic
- **Advantage Function:** A(s,a) = Q(s,a) - V(s)
- **TD Error:** δ = r + γV(s') - V(s)
- **Advantage Estimation:** A(s,a) ≈ δ

### Graph Convolutional Networks
- **GCN Propagation:** H^{(l+1)} = σ(D̃^(-1/2) Ã D̃^(-1/2) H^{(l)} W^{(l)})
- **Symmetric Normalization:** D̃^(-1/2) Ã D̃^(-1/2)
- **Self-loops:** Ã = A + I

## Key Concepts

### Learning Paradigms
- **Supervised:** Labeled data (input-output pairs)
- **Unsupervised:** Find patterns without labels
- **Reinforcement:** Learn through environment interaction

### Exploration vs Exploitation
- **ε-greedy:** Random action with probability ε, best action with 1-ε
- **UCB:** Upper Confidence Bound
- **Thompson Sampling:** Bayesian approach

### Algorithm Comparison

| Algorithm | Action Space | Sample Efficiency | Convergence |
|-----------|-------------|-------------------|-------------|
| Q-Learning | Discrete | Low | Good |
| Policy Gradient | Continuous | Low | Variable |
| Actor-Critic | Continuous | High | Good |
| DQN | Discrete | Medium | Good |

### Common Issues & Solutions

| Issue | Problem | Solution |
|-------|---------|----------|
| Moving Target | Q-values change during training | Target Networks |
| High Variance | Policy gradient estimates unstable | Baseline/Advantage |
| Sample Inefficiency | Need many samples | Experience Replay |
| Overestimation | Q-values too high | Double DQN |
| Exploration | Agent gets stuck | ε-greedy, UCB |

### Real-Life Applications

| Application | RL Method | Key Features |
|-------------|-----------|--------------|
| Game Playing | DQN, Policy Gradient | Large state space, delayed rewards |
| Robotics | Actor-Critic, Policy Gradient | Continuous actions, real-time |
| Autonomous Vehicles | Actor-Critic | Safety, continuous control |
| Recommendation Systems | Multi-armed Bandits | Exploration vs exploitation |
| Trading | Q-Learning, Policy Gradient | Risk management, delayed rewards |

### GCN Applications

| Application | Graph Type | Task |
|-------------|------------|------|
| Social Networks | User-Friend | Link prediction, node classification |
| Drug Discovery | Molecule-Atom | Property prediction |
| Knowledge Graphs | Entity-Relation | Question answering |
| Computer Vision | Object-Relation | Scene understanding |

## Exam Tips

### Problem-Solving Strategy
1. **Identify the problem type** (MDP, policy gradient, GCN)
2. **Choose appropriate method** based on action space and requirements
3. **Check assumptions** (Markov property, continuous vs discrete)
4. **Apply relevant formulas** step by step
5. **Verify your answer** makes intuitive sense

### Common Mistakes to Avoid
- Forgetting discount factor γ in calculations
- Confusing value functions with Q-functions
- Not considering exploration vs exploitation
- Ignoring normalization in GCNs
- Mixing up policy evaluation and policy improvement

### Key Questions to Ask
- Is the action space discrete or continuous?
- Do we have a model of the environment?
- What is the reward structure?
- Are there delayed rewards?
- What is the state representation?

### Memory Aids
- **MDP:** "States, Actions, Probabilities, Rewards, Gamma"
- **Bellman:** "Current value = Immediate reward + Discounted future value"
- **Policy Gradient:** "Increase probability of good actions, decrease bad ones"
- **GCN:** "Aggregate neighbor features, normalize, transform" 
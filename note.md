# AI Agent
## Core loop of an AI agent
1. Perceive - gather data (text,image,sensor,environment)
2. Decide - use reasoning/planning to take action
3. Act - perform actions in the environment (API call/movements/creation)
4. Learn - Adapt based on feedback

## Type of AI agent
1. Simple reflex agent
The system follows *predefined rules* to make decisions without considering past experience or future outcomes.
Simple if-else statement (condition-action rules)

2. Model-based agent system
introduce an internal "world model" to handle partial observability. They track how the environment changes and infer unseen aspects.
* still rule-based, but use model to infer
* cons: attacker can affect the decision by modifying the memory or model

3. Goal-based agent system
focus on desired outcomes. Use algorithm, model to predict and evaluate future states.

4. Learning agents
system adapt through experience, evolve by exploring, critiquing outcomes and refining behaviors.
- use ML techniques like reinforcement leraning
- effective in unknown or changing environments

5. Hierarchical agents
manage complexity through layers: high-level agents break tasks into sub-tasks, delegating to lower-level ones.
- mimic human organization, scaling to intricate problems
- high levels handle strategy, lower ones execute tactics

6. Multi-agent systems
multiple agents interacting - cooperating, negotiating or competing - to solve problems. No single agent could tackle alone.



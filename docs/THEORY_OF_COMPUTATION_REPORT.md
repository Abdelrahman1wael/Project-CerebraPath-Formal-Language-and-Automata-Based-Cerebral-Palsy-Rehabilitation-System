# CerebraPath — Theory of Computation Formal Report

## 1. Project Objectives
CerebraPath demonstrates how formal languages and automata theory can model, validate, and simulate structured rehabilitation session workflows for cerebral palsy education:
- Model session state transitions with Finite Automata (FA).
- Validate event sequences with Deterministic Finite Automata (DFA) and Nondeterministic Finite Automata (NFA).
- Simplify redundant workflow states via DFA Minimization.
- Validate structured activity logs, patient IDs, and session codes with Regular Expressions.
- Generate and parse rehabilitation programs using Context-Free Grammars (CFG), Parse Trees, and Ambiguity analysis.
- Validate nested therapy activity groups using Pushdown Automata (PDA).
- Simulate general workflow computation using Turing Machines (TM) and a Universal Turing Machine (UTM) mode.
- Analyze Decidability ($A_{\text{DFA}}$, $E_{\text{DFA}}$, $A_{\text{CFG}}$, $\text{HALT}_{\text{TM}}$) and Computational Complexity ($O(n)$, $O(n|Q|^2)$, $O(n^3)$).

## 2. Formal Definitions

### 2.1 Finite Automaton (Session State Machine S0–S6)
- **States:** `S0` (Patient Registration), `S1` (Initial Assessment), `S2` (Therapy Exercise Selection), `S3` (Exercise in Progress), `S4` (Rest Period), `S5` (Session Completed), `S6` (Session Cancelled).
- **Accepting state:** `{S5}`.

### 2.2 Deterministic Finite Automaton (DFA)
$$M = (Q, \Sigma, \delta, q_0, F)$$
- $Q = \{q_0, q_1, q_2, q_3, q_4, q_5\}$
- $\Sigma = \{R, A, E, P, C\}$
- $q_0 = q_0$, $F = \{q_5\}$
- Accepted example: `RAEEPEC`
- Rejected example: `REEAC` (Assessment `A` must precede Exercise `E`)

### 2.3 Nondeterministic Finite Automaton (NFA)
Represents multiple valid session paths concurrently:
1. `Assessment -> Motor Activity -> Rest -> Completion`
2. `Assessment -> Cognitive Activity -> Completion`
3. `Assessment -> Motor Activity -> Cognitive Activity -> Completion`

### 2.4 Regular Expressions
- Activity Log: `^R(A|B)(E|C)*P?F$`
- Patient ID: `^CP-[0-9]{4}$`
- Session Code: `^SES-[0-9]{3}-[A-Z]{2}$`

### 2.5 Context-Free Grammar (CFG)
$$G = (V, \Sigma, P, S)$$
```text
S -> Registration Assessment Program Completion
Program -> Activity | Activity Program
Activity -> MotorExercise | CognitiveExercise | Rest
MotorExercise -> BalanceActivity | MovementActivity
CognitiveExercise -> MemoryActivity | AttentionActivity
```
- **Ambiguity:** Replacing `Program -> Activity | Activity Program` with `Program -> Program Program | Activity` produces two distinct parse trees for 3 activities.

### 2.6 Pushdown Automaton (PDA)
- Abstract nested language: $L = \{a^n b^n \mid n \ge 0\}$ (`aaabbb` accepted, `aabbb` rejected).
- Structured nested tags: `Session`, `ExerciseGroup`, `RestGroup` pushed onto stack and popped on matching closing tags.

### 2.7 Turing Machine (TM) & Universal TM
- Tape alphabet $\Gamma = \{R, A, B, E, C, P, F, r, a, b, e, c, p, f, \_\}$
- Processes `R A E P E F` left-to-right, marking each verified symbol in lowercase and halting in `q_accept` upon reading blank `_`.
- Universal TM mode accepts an arbitrary JSON transition table $\delta(q, a) \to (q', b, D)$.

## 3. Decidability & Complexity Summary

| Problem | Classification | Complexity |
| :--- | :--- | :--- |
| $A_{\text{DFA}}$ (DFA membership) | Decidable | $O(n)$ |
| Regex matching | Decidable | $O(n)$ via DFA |
| $A_{\text{CFG}}$ (CYK membership) | Decidable | $O(n^3)$ |
| $E_{\text{DFA}}$ (DFA emptiness via BFS) | Decidable | $O(\|Q\| + \|\delta\|)$ |
| $\text{HALT}_{\text{TM}}$ (General TM halting) | Undecidable | Not computable |

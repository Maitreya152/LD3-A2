# Assignment Report: Dependency Parsing

## 1. Introduction
This report documents the implementation of a transition-based dependency parser for Hindi (evaluated on an English-UD dataset as provided in the starter code). The system implements the **Arc-Eager** transition system and a static oracle based on Goldberg & Nivre (2012). Additionally, an **Arc-Standard** system was implemented for extra credit.

## 2. Transition System Implementation
The Arc-Eager system was implemented in `transition.py`. It uses a stack and a buffer to process the sentence from left to right. The implemented transitions are:
- **Shift (SH)**: Push the buffer front onto the stack.
- **Reduce (RE)**: Pop the stack top (only if it has a head).
- **Right-Arc (RA)**: Add an arc from the stack top to the buffer front, then shift.
- **Left-Arc (LA)**: Add an arc from the buffer front to the stack top, then pop the stack top.

## 3. Oracle Implementation
The static oracle in `oracle.py` uses the gold dependency tree to decide the next transition:
- **LA** if `heads[stack[0]] == buffer[0]`.
- **RA** if `heads[buffer[0]] == stack[0]`.
- **RE** if `stack[0]` has a head and all its gold dependents are already in the arc set.
- **SH** otherwise.

## 4. Evaluation and Error Analysis
The oracle was evaluated on the provided development set (`en-ud-dev.tab`).

### Metrics:
- **UAS (Unlabeled Attachment Score)**: 0.9870
    - This measures the percentage of words that are assigned the correct head, regardless of the dependency label. It evaluates the structural accuracy of the parser.
- **LAS (Labeled Attachment Score)**: 0.9870
    - This measures the percentage of words that are assigned both the correct head and the correct dependency label. It evaluates both the structural and functional accuracy.

### Analysis of Discrepancies:
Despite using a gold oracle, the accuracy is not 100%. The discrepancies (approx 1.3%) arise because **transition-based parsers like Arc-Eager and Arc-Standard can only handle projective dependency trees**. A tree is projective if it can be drawn without any crossing dependency arcs. 

In the development set, approximately 4.9% of sentences contain non-projective components. When the oracle encounters a non-projective dependency, it cannot find a sequence of transitions that correctly attaches the tokens. This leads to tokens being left as orphans, which my implementation then attaches to the root as a fallback.

## 5. Extra Credit: Arc-Standard Transition System
I implemented the Arc-Standard system as well. Its primary difference is that it reduces the stack after adding arcs (Bottom-Up), whereas Arc-Eager can add arcs to the buffer front (Left-to-Right).
- **Arc-Standard UAS**: 0.9858
- **Arc-Standard LAS**: 0.9852

The performance is slightly lower than Arc-Eager, which is expected as Arc-Standard is generally more sensitive to projectivity and attachment order.

## 6. Conclusion
The implementation successfully models dependency parsing using transition-based systems. The high UAS/LAS scores validate the correctness of the transition and oracle logic, while the remaining errors provide a clear illustration of the limitations of projective transition systems in the face of non-projective language data.

---
**Code Repository**: [Code](https://github.com/Maitreya152/LD3-A2.git)

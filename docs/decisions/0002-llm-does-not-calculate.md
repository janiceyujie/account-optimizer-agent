# ADR-0002: Code does all the math; the model never calculates

- Status: Accepted
- Date: 2026-12-11
- Stage: All

## Context
This is a financial estimation tool. One wrong contribution limit can make a user overpay taxes or over-contribute to an account. LLMs are unreliable at multi-step arithmetic, and their mistakes are hard to spot.

## Options considered
1. Let the model answer and calculate directly: fastest to build, but impossible to verify, and answers may change between runs.
2. Let one model calculate and a second model check: doubles the cost and still does not guarantee correctness.
3. Write every calculation as a pure Python function; the model only understands the question, picks the tool, fills in the arguments and explains the result.

## Decision
Option 3.

## Rationale
Numbers can be verified with unit tests. The model's job becomes "pick the right tool with the right arguments", which is something we can evaluate.

## Trade-offs and risks
Every kind of calculation needs its own function, and rule changes must be updated by hand. The model can still pass wrong arguments, so evals must measure argument accuracy.

## When to revisit
Never. This is the foundation of the product.

## The 30-second version
"I treat the LLM as a router, not a calculator. All numbers come from testable Python functions; the model only picks tools and explains results. That lets me verify correctness with unit tests and model behavior with evals, separately."

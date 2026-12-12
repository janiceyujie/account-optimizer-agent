"""Chat agent: interprets the question, selects tools and explains results.

Talks to providers only through ``account_optimizer.llm``, never a provider SDK directly.
"""

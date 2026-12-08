# Evaluation results (2026-12-08)

- Knowledge base: public (kb/), 43 chunks
- Embedding model: `BAAI/bge-small-en-v1.5`
- Generation model: `not run (--retrieval-only)`
- **Hit rate @ 3: 8/8 = 100%** (answerable questions only)

| id | question | hit@3 | correct | top 3 retrieved |
|---|---|---|---|---|
| q01 | Who developed the Sharpe ratio, and in what year? | yes | - | wikipedia-sharpe-ratio#0 (0.743)<br>wikipedia-sharpe-ratio#2 (0.712)<br>wikipedia-sharpe-ratio#4 (0.654) |
| q02 | What kind of risk does beta measure? | yes | - | wikipedia-beta#0 (0.807)<br>wikipedia-beta#1 (0.760)<br>wikipedia-beta#5 (0.736) |
| q03 | How do I convert a daily volatility into an annual volatility? | yes | - | notes-annualising-volatility-and-gbm#0 (0.760)<br>wikipedia-volatility#1 (0.735)<br>notes-annualising-volatility-and-gbm#1 (0.720) |
| q04 | Why are log returns more convenient than simple returns for adding up returns over time? | yes | - | notes-returns-vs-log-returns#0 (0.844)<br>notes-returns-vs-log-returns#1 (0.809)<br>notes-annualising-volatility-and-gbm#1 (0.703) |
| q05 | What percentage gain is needed to recover from a 50% drawdown? | yes | - | notes-what-drawdown-tells-you#1 (0.732)<br>notes-what-drawdown-tells-you#0 (0.727)<br>wikipedia-drawdown#0 (0.712) |
| q06 | What does value at risk estimate? | yes | - | wikipedia-value-at-risk#0 (0.772)<br>wikipedia-value-at-risk#3 (0.706)<br>wikipedia-value-at-risk#4 (0.698) |
| q07 | On the security market line, what are the intercept and the slope? | yes | - | wikipedia-capm#3 (0.708)<br>wikipedia-capm#2 (0.686)<br>wikipedia-beta#1 (0.619) |
| q08 | What volatility was used to simulate SYN_HIGH in the sample price data? | yes | - | wikipedia-volatility#0 (0.735)<br>wikipedia-volatility#1 (0.731)<br>notes-annualising-volatility-and-gbm#1 (0.728) |
| q09 | What was Apple's closing share price on 3 March 2021? | n/a (no answer in KB) | - | wikipedia-drawdown#0 (0.521)<br>wikipedia-volatility#0 (0.517)<br>wikipedia-volatility#3 (0.515) |
| q10 | What is the Bank of England's current base rate? | n/a (no answer in KB) | - | wikipedia-drawdown#0 (0.559)<br>notes-what-drawdown-tells-you#0 (0.547)<br>notes-annualising-volatility-and-gbm#0 (0.546) |

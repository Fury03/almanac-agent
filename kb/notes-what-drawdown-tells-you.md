---
title: What drawdown tells you
source: own notes (this repository)
author: almanac-agent author
license: CC BY 4.0
---

# What drawdown tells you

Drawdown answers a simple question: if I had bought at the worst possible moment, how much would I be down right now? At each date it is the fall from the highest value reached so far (the running peak):

$DD_t = \frac{P_t}{\max_{s \le t} P_s} - 1$

It is zero on any day that sets a new high and negative otherwise. The maximum drawdown (MDD) is the most negative value of $DD_t$ over the whole period, which is the largest peak-to-trough loss.

## Why volatility is not enough

Volatility treats up moves and down moves the same and ignores their order. Two price paths can have exactly the same daily returns in a different order, and so the same volatility, but very different drawdowns: if the losing days are clustered together, the drawdown is deep. Investors feel drawdowns, not standard deviations, so a fund with a 15% volatility and a 45% maximum drawdown is a very different experience from one with 15% volatility and a 15% drawdown.

## Losses need bigger gains to recover

After a loss of $L$, the gain needed to get back to the old peak is $\frac{L}{1-L}$. A 10% drawdown needs an 11.1% gain to recover, a 20% drawdown needs 25%, a 50% drawdown needs a 100% gain, and a 90% drawdown needs a 900% gain. This asymmetry is why risk managers often put a hard limit on drawdown rather than only on volatility.

## Things drawdown does not tell you

- It depends on the sample. A longer history can only make the maximum drawdown worse (or leave it unchanged), so compare drawdowns over the same window.
- It is a single worst event, so it is a noisy statistic. One crash dominates it.
- It says nothing about how long recovery took. Report the drawdown duration (time from the peak to the recovery of that peak) alongside it.
- It ignores what happens after the trough.

## How the price tool reports it

The `price_stats` tool reports the maximum drawdown as a negative percentage together with the peak date and the trough date. The Calmar ratio, which is annualised return divided by the absolute value of the maximum drawdown, is one common way to combine return and drawdown in a single number.

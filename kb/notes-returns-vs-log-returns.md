---
title: Returns vs log returns
source: own notes (this repository)
author: almanac-agent author
license: CC BY 4.0
---

# Returns vs log returns

There are two ways to measure how much a price moved from one day to the next.

The simple return (also called the arithmetic or percentage return) is

$R_t = \frac{P_t - P_{t-1}}{P_{t-1}} = \frac{P_t}{P_{t-1}} - 1$

The log return (also called the continuously compounded return) is

$r_t = \ln\left(\frac{P_t}{P_{t-1}}\right) = \ln(1 + R_t)$

## When each one is the right tool

Simple returns aggregate across assets. The return of a portfolio over one period is the weighted average of the simple returns of its holdings, with the portfolio weights as the weights. Log returns do not have this property, so use simple returns when you combine assets.

Log returns aggregate across time. The log return over many periods is just the sum of the single-period log returns, because the logs of the price ratios telescope: $\ln(P_T/P_0) = \sum_t r_t$. Simple returns have to be compounded instead: $(1+R_1)(1+R_2)\cdots - 1$. So use log returns when you add up or average returns over time, and when you estimate volatility.

## How far apart are they?

For small moves the two are almost equal, since $\ln(1+R) \approx R - R^2/2$. A 1% simple return is a 0.995% log return. For large moves they differ a lot: a +100% simple return is a log return of only about 69.3%, and a -50% simple return is a log return of about -69.3%. Log returns are symmetric in this sense: going up 69.3% (log) and then down 69.3% (log) gets you back exactly where you started, while +50% followed by -50% leaves you 25% down.

A simple return can never be below -100% (you cannot lose more than everything), but a log return can go all the way down to minus infinity. That makes log returns a better fit for the normal distribution, which is one reason models such as geometric Brownian motion assume normally distributed log returns.

## Rule of thumb used in this project

The price tool computes daily log returns, $r_t = \ln(P_t/P_{t-1})$. Volatility is the standard deviation of daily log returns, annualised. Total return over the period is reported as a simple return, $P_{end}/P_{start} - 1$, because that is the number an investor actually experiences.

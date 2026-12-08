---
title: Beta (finance)
source: https://en.wikipedia.org/wiki/Beta_(finance)
revision: https://en.wikipedia.org/w/index.php?oldid=1382103567
author: Wikipedia contributors
license: CC BY-SA 4.0 (https://creativecommons.org/licenses/by-sa/4.0/)
retrieved: 2026-12-08
changes: converted to Markdown; trimmed to the lead and first sections; tables, images and references removed
---

# Beta (finance)

In finance, the beta (β or market beta or beta coefficient) is a statistic that measures the expected increase or decrease of an individual stock price in proportion to movements of the stock market as a whole. Beta can be used to indicate the contribution of an individual asset to the market risk of a portfolio when it is added in small quantity. It refers to an asset's non-diversifiable risk, systematic risk, or market risk. Beta is not a measure of idiosyncratic risk.

Beta is the hedge ratio of an investment with respect to the stock market. For example, to hedge out the market-risk of a stock with a market beta of 2.0, an investor would short $2,000 in the stock market for every $1,000 invested in the stock. Thus insured, movements of the overall stock market no longer influence the combined position on average. Beta measures the contribution of an individual investment to the risk of the market portfolio that was not reduced by diversification. It does not measure the risk when an investment is held on a stand-alone basis.

The beta of an asset is compared to the market as a whole, usually the S&P 500. By definition, the value-weighted average of all market-betas of all investable assets with respect to the value-weighted market index is 1. If an asset has a beta above 1, it indicates that its return moves more than 1-to-1 with the return of the market-portfolio, on average. In practice, few stocks have negative betas (tending to go up when the market goes down). Most stocks have betas between 0 and 3.

Most fixed income instruments and commodities tend to have low or zero betas; call options tend to have high betas; and put options and short positions and some inverse ETFs tend to have negative betas.

### Mathematical definition

The market beta $\beta_{i}$ of an asset $i$, observed on $t$ occasions, is defined by (and best obtained via) a linear regression of the rate of return $r_{i,t}$ of asset $i$ on the rate of return $r_{m,t}$ of the (typically value-weighted) stock-market index $m$:

$r_{i,t} = \alpha_{i} + \beta_{i} \cdot r_{m,t} + \varepsilon_{t}$

where $\varepsilon_{t}$ is an unbiased error term whose squared error should be minimized. The coefficient $\alpha_{i}$ is often referred to as the alpha.

The ordinary least squares solution is:

$\beta_{i} = \frac {\operatorname{Cov}(r_{i},r_{m})}{\operatorname{Var}(r_{m})},$

where $\operatorname{Cov}$ and $\operatorname{Var}$ are the covariance and variance operators. Betas with respect to different market indexes are not comparable.

### Relationship between own risk and beta risk

By using the relationship between standard deviation and variance, $\sigma \equiv \sqrt{\operatorname{Var}(r)}$ and the definition of correlation $\rho_{a,b} \equiv \frac{\operatorname{Cov}(r_{a}, r_{b})}{\sqrt{ \operatorname{Var}(r_{a}) \operatorname{Var}(r_{b}) }}$, market beta can also be written as

$\beta_{i} = \rho_{i,m}\frac{\sigma_{i}}{\sigma_{m}}$,

where $\rho_{i,m}$ is the correlation of the two returns, and $\sigma_{i}$, $\sigma_{m}$ are the respective volatilities. This equation shows that the idiosyncratic risk ($\sigma_{i}$) is related to but often very different to market beta. If the idiosyncratic risk is 0 (i.e., the stock returns do not move), so is the market-beta. The reverse is not the case: A coin toss bet has a zero beta but not zero risk.

Attempts have been made to estimate the three ingredient components separately, but this has not led to better estimates of market-betas.

### Adding an asset to the market portfolio

Suppose an investor has all his money in the market $m$ and wishes to move a small amount into asset class $i$. The new portfolio is defined by

$r_{p} = (1 - \delta) r_{m} + \delta r_{i}.$

The variance can be computed as

$\operatorname{Var}(r_{p}) = (1 - \delta)^{2} \operatorname{Var}(r_{m}) + 2 \delta (1 - \delta) \operatorname{Cov}(r_{m}, r_{i}) + \delta^{2} \operatorname{Var}(r_{i}) .$

For small values of $\delta$, the terms in $\delta^{2}$ can be ignored,

$\operatorname{Var}(r_{p}) \approx (1 - 2 \delta) \operatorname{Var}(r_{m}) + 2 \delta \operatorname{Cov}(r_{m},r_{i}).$

Using the definition of $\beta_{i} = \operatorname{Cov}(r_{m}, r_{i}) / \operatorname{Var}(r_{m}),$ this is

$\operatorname{Var}(r_{p}) / \operatorname{Var}(r_{m}) \approx 1 + 2 \delta (\beta_{i} - 1).$

This suggests that an asset with $\beta$ greater than 1 increases the portfolio variance, while an asset with $\beta$ less than 1 decreases it if added in a small amount.

### Beta as a linear operator

Market-beta can be weighted, averaged, added, etc. That is, if a portfolio consists of 80% asset A and 20% asset B, then the beta of the portfolio is 80% times the beta of asset A and 20% times the beta of asset B.

$r_{p} = w_{a} \cdot r_{a} + w_{b} \cdot r_{b} \Rightarrow \beta_{p,m} = w_{a} \cdot \beta_{a,m} + w_{b} \cdot \beta_{b,m} .$

## Financial analysis

In practice, the choice of index makes relatively little difference in the market betas of individual assets, because broad value-weighted market indexes tend to move closely together. Academics tend to prefer to work with a value-weighted market portfolio due to its attractive aggregation properties and its close link with the capital asset pricing model (CAPM). Practitioners tend to prefer to work with the S&P 500 due to its easy in-time availability and availability to hedge with stock index futures.

In the idealized CAPM, beta risk is the only kind of risk for which investors should receive an expected return higher than the risk-free rate of interest. When used within the context of the CAPM, beta becomes a measure of the appropriate expected rate of return. Due to the fact that the overall rate of return on the firm is weighted rate of return on its debt and its equity, the market-beta of the overall unlevered firm is the weighted average of the firm's debt beta (often close to 0) and its levered equity beta.

In fund management, adjusting for exposure to the market separates out the component that fund managers should have received given that they had their specific exposure to the market. For example, if the stock market went up by 20% in a given year, and a manager had a portfolio with a market-beta of 2.0, this portfolio should have returned 40% in the absence of specific stock picking skills. This is measured by the alpha in the market-model, holding beta constant.

Occasionally, other betas than market-betas are used. The arbitrage pricing theory (APT) has multiple factors in its model and thus requires multiple betas. (The CAPM has only one risk factor, namely the overall market, and thus works only with the plain beta.) For example, a beta with respect to oil price changes would sometimes be called an "oil-beta" rather than "market-beta" to clarify the difference.

Betas commonly quoted in mutual fund analyses often measure the exposure to a specific fund benchmark, rather than to the overall stock market. Such a beta would measure the risk from adding a specific fund to a holder of the mutual fund benchmark portfolio, rather than the risk of adding the fund to a portfolio of the market.

### Special cases

Utility stocks commonly show up as examples of low beta. These have some similarity to bonds, in that they tend to pay consistent dividends, and their prospects are not strongly dependent on economic cycles. They are still stocks, so the market price will be affected by overall stock market trends, even if this does not make sense.

Foreign stocks may provide some diversification. World benchmarks such as S&P Global 100 have slightly lower betas than comparable US-only benchmarks such as S&P 100. However, this effect is not as good as it used to be; the various markets are now fairly correlated, especially the US and Western Europe.

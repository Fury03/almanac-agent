---
title: Sharpe ratio
source: https://en.wikipedia.org/wiki/Sharpe_ratio
revision: https://en.wikipedia.org/w/index.php?oldid=1368876746
author: Wikipedia contributors
license: CC BY-SA 4.0 (https://creativecommons.org/licenses/by-sa/4.0/)
retrieved: 2026-12-08
changes: converted to Markdown; trimmed to the lead and first sections; tables, images and references removed
---

# Sharpe ratio

In finance, the Sharpe ratio (also known as the Sharpe index, the Sharpe measure, and the reward-to-variability ratio) measures the performance of an investment such as a security or portfolio compared to a risk-free asset, after adjusting for its risk. It is defined as the difference between the returns of the investment and the risk-free return, divided by the standard deviation of the investment returns. It represents the additional amount of return that an investor receives per unit of increase in risk.

It was named after William F. Sharpe, who developed it in 1966.

## Definition

Since its revision by the original author, William Sharpe, in 1994, the ex-ante Sharpe ratio is defined as:

$$S_a = \frac{E[R_a-R_b]}{\sigma_a} = \frac{E[R_a-R_b]}{\sqrt{\mathrm{var}[R_a-R_b]}},$$

where $R_a$ is the asset return, $R_b$ is the risk-free return (such as a U.S. Treasury security). $E[R_a-R_b]$ is the expected value of the excess of the asset return over the benchmark return, and ${\sigma_a}$ is the standard deviation of the asset excess return. The t-statistic will equal the Sharpe Ratio times the square root of T (the number of returns used for the calculation).

The ex-post Sharpe ratio uses the same equation as the one above but with realized returns of the asset and benchmark rather than expected returns; see the second example below.

The information ratio is a generalization of the Sharpe ratio that uses as benchmark some other, typically risky index rather than using risk-free returns.

## Use in finance

The Sharpe ratio seeks to characterize how well the return of an asset compensates the investor for the risk taken. When comparing two assets, the one with a higher Sharpe ratio appears to provide better return for the same risk, which is usually attractive to investors.

However, financial assets are often not normally distributed, so that standard deviation does not capture all aspects of risk. Ponzi schemes, for example, will have a high empirical Sharpe ratio until they fail. Similarly, a fund that sells low-strike put options will have a high empirical Sharpe ratio until one of those puts is exercised, creating a large loss. In both cases, the empirical standard deviation before failure gives no real indication of the size of the risk being run.

Even in less extreme cases, a reliable empirical estimate of Sharpe ratio still requires the collection of return data over sufficient period for all aspects of the strategy returns to be observed. For example, data must be taken over decades if the algorithm sells an insurance that involves a high liability payout once every 5–10 years, and a high-frequency trading algorithm may only require a week of data if each trade occurs every 50 milliseconds, with care taken toward risk from unexpected but rare results that such testing did not capture (see flash crash).

Additionally, when examining the investment performance of assets with smoothing of returns (such as with-profits funds), the Sharpe ratio should be derived from the performance of the underlying assets rather than the fund returns (Such a model would invalidate the aforementioned Ponzi scheme, as desired).

Sharpe ratios, along with Treynor ratios and Jensen's alphas, are often used to rank the performance of portfolio or mutual fund managers. Berkshire Hathaway had a Sharpe ratio of 0.79 for the period 1976 to 2017, higher than any other stock or mutual fund with a history of more than 30 years. The U.S. stock market had a Sharpe ratio of 0.49 for the same period.

## Tests

Several statistical tests of the Sharpe ratio have been proposed. These include those proposed by Jobson & Korkie and Gibbons, Ross & Shanken.

## History

In 1952, Andrew D. Roy suggested maximizing the ratio (m − d) ÷ σ, where m is expected gross return, d is some "disaster level" (a.k.a., minimum acceptable return, or MAR) and σ is standard deviation of returns. This ratio is just the Sharpe ratio, only using minimum acceptable return instead of the risk-free rate in the numerator, and using standard deviation of returns instead of standard deviation of excess returns in the denominator. Roy's ratio is also related to the Sortino ratio, which also uses MAR in the numerator, but uses a different standard deviation (semi/downside deviation) in the denominator.

In 1966, William F. Sharpe developed what is now known as the Sharpe ratio. Sharpe originally called it the "reward-to-variability" ratio before it began being called the Sharpe ratio by later academics and financial operators. The definition was:

$$S = \frac{E[R-R_f]}{\sqrt{\mathrm{var}[R]}}.$$

Sharpe's 1994 revision acknowledged that the basis of comparison should be an applicable benchmark, which changes with time. After this revision, the definition is:

$$S = \frac{E[R-R_b]}{\sqrt{\mathrm{var}[R-R_b]}}.$$

Note, if $R_f$ is a constant risk-free return throughout the period, $$\sqrt{\mathrm{var}[R-R_f]}=\sqrt{\mathrm{var}[R]}.$$

The (original) Sharpe ratio has often been challenged with regard to its appropriateness as a fund performance measure during periods of declining markets.

## Examples

Example 1

Suppose the asset has an expected return of 15% in excess of the risk free rate. We typically do not know if the asset will have this return. We estimate the risk of the asset, defined as standard deviation of the asset's excess return, as 10%. The risk-free return is constant. Then the Sharpe ratio using the old definition is $\frac{R_a-R_f}{\sigma_a}=\frac{0.15}{0.10}=1.5$.

Example 2

An investor has a portfolio with an expected return of 12% and a standard deviation of 10%. The rate of interest is 5%, and is risk-free.

The Sharpe ratio is: $\frac{0.12-0.05}{0.1} = 0.7$.

## Strengths and weaknesses

A negative Sharpe ratio means the portfolio has underperformed its benchmark. All other things being equal, an investor typically prefers a higher positive Sharpe ratio as it has either higher returns or lower volatility. However, a negative Sharpe ratio can be made higher by either increasing returns (a good thing) or increasing volatility (a bad thing). Thus, for negative values the Sharpe ratio does not correspond well to typical investor utility functions.

The Sharpe ratio is convenient because it can be calculated purely from any observed series of returns without need for additional information surrounding the source of profitability. However, this makes it vulnerable to manipulation if opportunities exist for smoothing or discretionary pricing of illiquid assets. Statistics such as the bias ratio and first order autocorrelation are sometimes used to indicate the potential presence of these problems.

While the Treynor ratio considers only the systematic risk of a portfolio, the Sharpe ratio considers both systematic and idiosyncratic risks. Which one is more relevant will depend on the portfolio context.

The returns measured can be of any frequency (i.e. daily, weekly, monthly or annually), as long as they are normally distributed, as the returns can always be annualized. Herein lies the underlying weakness of the ratio – asset returns are not normally distributed. Abnormalities like kurtosis, fatter tails and higher peaks, or skewness on the distribution can be problematic for the ratio, as standard deviation does not have the same effectiveness when these problems exist.

For Brownian motion with i.i.d. increments, Sharpe ratio $\mu/\sigma$ is a dimensional quantity with units $1/\sqrt{T}$ (where $T$ is the horizon length), because over horizon $T$ the expected excess return is $\mu T$ while the standard deviation is $\sigma\sqrt{T}$; consequently the horizon-$T$ Sharpe ratio is $S_T=(\mu/\sigma)\sqrt{T}$. Kelly criterion is a dimensionless quantity, and, indeed, Kelly fraction $\mu/\sigma^2$ is the numerical fraction of wealth suggested for the investment.

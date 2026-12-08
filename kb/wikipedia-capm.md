---
title: Capital asset pricing model
source: https://en.wikipedia.org/wiki/Capital_asset_pricing_model
revision: https://en.wikipedia.org/w/index.php?oldid=1388125523
author: Wikipedia contributors
license: CC BY-SA 4.0 (https://creativecommons.org/licenses/by-sa/4.0/)
retrieved: 2026-12-08
changes: converted to Markdown; trimmed to the lead and first sections; tables, images and references removed
---

# Capital asset pricing model

In finance, the capital asset pricing model (CAPM) is a model used to determine a theoretically appropriate required rate of return of an asset, to make decisions about adding assets to a well-diversified portfolio. The model takes into account the asset's sensitivity to non-diversifiable risk (also known as systematic risk or market risk), often represented by the quantity beta (β) in the financial industry, as well as the expected return of the market and the expected return of a theoretical risk-free asset.

CAPM assumes a particular form of utility functions (in which only first and second moments matter, that is risk is measured by variance, for example a quadratic utility) or alternatively asset returns whose probability distributions are completely described by the first two moments (for example, the normal distribution) and zero transaction costs (necessary for diversification to get rid of all idiosyncratic risk). Under these conditions, CAPM shows that the cost of equity capital is determined only by beta.

Independently developed by various researchers in the 1960s, CAPM's conceptualization was largely credited to William Sharpe and his contemporary Jack Treynor. Sharpe was later awarded the Nobel Prize in Economic Sciences in 1990 for being "the leading figure" in its development. Despite its failing numerous empirical tests, and the existence of more modern approaches to asset pricing and portfolio selection (such as arbitrage pricing theory and Merton's portfolio problem), the CAPM still remains popular due to its simplicity and utility in a variety of situations.

## Conceptualization

The CAPM was introduced by economists Jack Treynor (1961, 1962), William F. Sharpe (1964), John Lintner (1965) and Jan Mossin (1966) independently, building on the earlier work of Harry Markowitz on diversification and modern portfolio theory. Sharpe had developed the idea for CAPM in December 1961 based on results from his dissertation on security market behavior, and later submitted a paper to The Journal of Finance titled "Capital Asset Prices: A Theory of Market Equilibrium Under Conditions of Risk" in 1962. The paper was rejected by editor Harold G. Fraine after an unnamed referee gave it a negative assessment, with the latter stating that Sharpe's assumptions were "preposterous" as to render his subsequent conclusions "uninteresting". Although Sharpe attempted numerous times to submit revised versions of the paper, it would only be published two years later on September 1964 after a new editor, Lawrence Ritter, arrived at the journal.

Sharpe, Markowitz and Merton Miller jointly received the 1990 Nobel Memorial Prize in Economic Sciences for this contribution to the field of financial economics. Sharpe's development of CAPM has been credited by financial economists Andrew Lo and Stephen Foerster with doing "more than any other financial economist to make the investment process more accessible".

## Black CAPM

Fischer Black (1972) developed another version of CAPM, called Black CAPM or zero-beta CAPM, that does not assume the existence of a riskless asset. This version replaces the risk-free rate with the return of a "zero-beta portfolio"—a portfolio that has no correlation with the market. This version was found to be more robust against empirical testing, particularly in explaining why the security market line is often flatter than the standard model predicts. This version was more robust against empirical testing and was influential in the widespread adoption of the CAPM.

## Formula

The CAPM is a model for pricing an individual security or portfolio. For individual securities, it makes use of the security market line (SML) and its relation to expected return and systematic risk (beta) to show how the market must price individual securities in relation to their security risk class.

The SML enables us to calculate the reward-to-risk ratio for any security in relation to that of the overall market. Therefore, when the expected rate of return for any security is deflated by its beta coefficient, the reward-to-risk ratio for any individual security in the market is equal to the market reward-to-risk ratio, thus:

In equilibrium, all assets should plot directly on the SML. An asset located above the line is considered undervalued, as it offers a higher return for its level of systematic risk, while an asset below is overvalued. The slope of the SML represents the market risk premium, illustrating the trade-off between risk and return. By determining the position of a security relative to this line, investors can identify whether the expected return justifies the asset's market-related volatility.

## Modified betas

There has also been research into a mean-reverting beta often referred to as the adjusted beta, as well as the consumption beta. However, in empirical tests, the traditional CAPM has been found to do as well as or outperform these modified beta models. Specifically, research by Mankiw and Shapiro (1986) found that the market beta of the traditional CAPM outperformed the consumption beta in explaining the cross-section of stock returns. Furthermore, while the adjusted beta (Blume's method) improves forecast accuracy, it does not consistently resolve the underlying empirical failures of the model's predictive power over long horizons.

## Security market line

The SML graphs the results from the capital asset pricing model (CAPM) formula. The x-axis represents the risk (beta), and the y-axis represents the expected return. The market risk premium is determined from the slope of the SML.

The relationship between $\beta$ and required return is plotted on the security market line (SML), which shows expected return as a function of $\beta$. The intercept is the nominal risk-free rate available for the market, while the slope is the market premium, $E(R_m) - R_f$. The security market line can be regarded as representing a single-factor model of the asset price, where $\beta$ is the exposure to changes in the value of the Market.

$\text{SML}: E(R_i) = R_f + \beta_i (E(R_M) - R_f)$

It is a useful tool for determining if an asset being considered for a portfolio offers a reasonable expected return for its risk. Individual securities are plotted on the SML graph. If the security's expected return versus risk is plotted above the SML, it is undervalued since the investor can expect a greater return for the inherent risk. Conversely, a security plotted below the SML is overvalued since the investor would be accepting less return for the amount of risk assumed.

## Asset pricing

Once the expected/required rate of return $E(R_i)$ is calculated using CAPM, we can compare this required rate of return to the asset's estimated rate of return over a specific investment horizon to determine whether it would be an appropriate investment. To make this comparison, you need an independent estimate of the return outlook for the security based on either fundamental or technical analysis techniques, including P/E, M/B etc.

Assuming that the CAPM is correct, an asset is correctly priced when its estimated price is the same as the present value of future cash flows of the asset, discounted at the rate suggested by CAPM. If the estimated price is higher than the CAPM valuation, then the asset is overvalued (and undervalued when the estimated price is below the CAPM valuation). When the asset does not lie on the SML, this could also suggest mis-pricing. Since the expected return of the asset at time $t$ is $E(R_t)=\frac{E(P_{t+1})-P_t}{P_t}$, a higher expected return than what CAPM suggests indicates that $P_t$ is too low (the asset is currently undervalued), assuming that at time $t+1$ the asset returns to the CAPM suggested price.

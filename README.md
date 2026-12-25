# AI Cost Watch: interactive tool

A web page that follows what AI costs and whether demand carries the spending. It is for people choosing an AI plan, developers comparing model prices, and readers who follow the big spenders. Open the live page below, or open `index.html`; there is nothing to install.

Issue 7 compares AI subscriptions on price, limits and value. Its page shows two tables: ten plans of Anthropic, Google and OpenAI, and the cost of an agent's day and of 1,000 single requests on 27 models of ten companies. For the same 1,000 requests, the dearest of these models costs about 122 times as much as the cheapest.

**Live:** https://nmairesearch.github.io/cost-watch/
**Series concept DOI (always the latest issue):** [10.5281/zenodo.20541643](https://doi.org/10.5281/zenodo.20541643)

*AI disclosure: this text was drafted with AI assistance. The author directed the work and approved this version for release. The model, and the conflict it creates, are named in the Conflict of interest section of the linked issue.*

## What it does

Two views of the same data:

- **By issue**: pick an issue and read its signal status, the month's developments, the net read, and the indicators it flagged to watch next. Each issue links to its own citable Zenodo record.
- **By indicator across issues**: pick a tracked indicator (the core capex-guidance signal, the frontier-to-floor price spread, capex intensity, the token-expenditure index, PJM announced-vs-delivered power, and others) and see its readings. Not every indicator is read in every issue; the list shows the last reading.

The spine of the series is one signal: a cut in the Big Four's forward capital-expenditure guidance that the company itself puts down to weaker demand. It has not been seen in the records read for any issue so far. For Issue 7, Amazon's October call could not be opened.

## Files

- `costwatch.json`: the data, with the issues (status, developments, net read, watch list) and the tracked indicators with their per-issue readings.
- `build.py`: regenerates `index.html` from `costwatch.json` (standard library only, no dependencies). The texts on method, disclosure and conflict of interest are in this file.
- `index.html`: the self-contained, dependency-free page (data embedded verbatim). The newest issue also stands in it as plain HTML, so it can be read without scripts, for example by an AI assistant.

## Reproduce / update

```
python3 build.py
```

To add the next issue: append it to `"issues"` in `costwatch.json`, add its readings to the indicators, update `"signal_note"` and `"signal_limit"` under `"series"`, and check the conflict text in `build.py` and this README. Then run `build.py`.

## Corrections

23 December 2026. The papers stay as published. Dated notes on the page correct errors and say where two figures cannot be compared directly.

- **Price spread:** each reading names its basis. The readings are not a trend, and Issue 5 now says so.
- **Cheapest open-weight model:** the step from $0.87 to $0.28 is a change of model, not a price cut.
- **Core signal, Issue 6:** three of the four companies had reported, not all four.
- **AI spend survey, Issue 3:** the 98% are practitioners, not enterprises.
- **Issue 1:** DeepSeek's $0.87 is about 1/29th of the price of Claude Opus 4.7 ($25 per million output tokens), not 1/17th. The price spread for that issue, 17 to 34 times, starts at about 29.
- **Issue 3:** a note on the price of DeepSeek V4-Pro.
- **Issue 5:** the point on the METR trial now gives the figure behind the 39-point gap.

## Notes

Every figure is sourced in the linked paper and marked by the kind of source: vendor claims are labelled by the seller's business model, not treated as findings. Conflict of interest: the series is produced with assistance from an Anthropic model, and Anthropic is among the companies it tracks, so any reading that touches Anthropic is non-neutral and primary or vendor-independent sources are preferred. For Issue 7, models from OpenAI and Google also helped. That issue compares the subscriptions and prices of all three companies with those of others, and a Claude model measured a Claude plan and two ChatGPT plans for it. Independent analysis, not investment advice. CC BY 4.0.

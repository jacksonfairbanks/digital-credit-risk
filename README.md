# Digital Credit Risk

The code behind my video on Digital Credit risk. It puts Strive's structure (SATA and SATS, perpetual preferred equity issued against Bitcoin) through two tests:

1. **Every start day in the price history.** How often would this have left the credit investor paid, and the common equity investor more profitable than just buying Bitcoin?
2. **Bitcoin's worst crashes, from the very top.** How much Bitcoin would have to be sold to keep the dividends paid through each one?

I'm a risk analyst at Strive, the company modeled here. Please read the [limits](#limits) with the results.

## Run it

1. Click **Code**, then **Download ZIP**, and unzip it.
2. Open a terminal in that folder.
3. Run `python3 replay.py`. On Windows, run `py replay.py`.

It needs Python 3.8 or newer and nothing else. To test a different structure, change the inputs at the top of `replay.py` and run it again.

## What it prints

```text
THE STRUCTURE
Bitcoin reserve: 44,310 BTC
Cash reserve: $425,300,000, 17.2 months of dividends
Preferred: $2,120,808,000 notional
Dividends: $297,075,936 a year, 14.0077% of the preferred
Common equity: $298,442,000 (Bitcoin at $45,000 + cash - preferred)

Bitcoin price  Bitcoin reserve  Amplification  Bitcoin Coverage Years
      $45,000   $1,993,950,000         106.4%                     6.7
     $124,728   $5,526,697,680          38.4%                    18.6
$124,728 is the record close, on 2025-10-06.
$45,000 is 63.9% lower, 439 days later.


BACKTEST: hold from every start day, dividends paid monthly
Years  Amplification  Rate  Periods  Fully funded  Beat Bitcoin  Below zero
    3           106%   14%    4,468    4,468 100%   4,054 90.7%         332
    4           106%   14%    4,106    4,106 100%   3,886 94.6%          95
    5           106%   14%    3,741    3,741 100%   3,376 90.2%         269
    4           100%   14%    4,106    4,106 100%   3,886 94.6%          53
    4           120%   14%    4,106    4,106 100%   3,886 94.6%         185
    4           106%   12%    4,106    4,106 100%   3,947 96.1%          48
    4           106%   16%    4,106    4,106 100%   3,792 92.4%         171
4-year periods start from 2011-08-18 to 2022-12-16. 4,106 sold Bitcoin.

Stacked starts: an old crash on top of today's 63.9% drawdown
  Crash  Fall from the record close  Days at least 90% down
Mt. Gox                       94.5%                     304
   2018                       94.0%                     161
   2022                       91.6%                      66
The most in any of Bitcoin's actual crashes is 28 days.


WORST CRASHES: replayed from $124,728, dividends paid weekly
  Crash        Peak   Recovered   Days   Fall  Payments  Bitcoin left
   2011  2011-06-08  2013-02-19    622  92.7%        88         97.5%
Mt. Gox  2013-11-29  2017-02-23  1,182  84.9%       168         80.6%
   2018  2017-12-16  2020-11-30  1,080  83.4%       154         83.7%
   2022  2021-11-08  2024-03-04    847  76.7%       121         92.3%

Mt. Gox at today's prices
Low: $18,887, another 58.0% below $45,000
Under $45,000: 475 days, or 15.6 months
Cash pays at: $62,364 or lower, 50% below the record
Longest on cash: 64 weeks, with 95.4% of the Bitcoin left


SENSITIVITY: Bitcoin left, and percentage points from today's result
Amplification  Starting BCY        2011     Mt. Gox        2018        2022
          80%          24.7  98.1% +0.6  85.4% +4.8  87.7% +4.0  94.2% +1.9
         100%          19.8  97.6% +0.2  81.8% +1.2  84.7% +1.0  92.8% +0.5
         106%          18.6  97.5% +0.0  80.6% +0.0  83.7% +0.0  92.3% +0.0
         120%          16.5  97.2% -0.3  78.1% -2.5  81.6% -2.1  91.3% -1.0
         140%          14.1  96.7% -0.8  74.5% -6.1  78.5% -5.2  89.9% -2.4

Dividend rate  Starting BCY        2011     Mt. Gox        2018        2022
          10%          26.1  98.2% +0.7  86.2% +5.5  88.4% +4.7  94.5% +2.2
          12%          21.7  97.9% +0.4  83.4% +2.8  86.0% +2.3  93.4% +1.1
          14%          18.6  97.5% +0.0  80.6% +0.0  83.7% +0.0  92.3% +0.0
          16%          16.3  97.1% -0.4  77.9% -2.8  81.4% -2.3  91.2% -1.1
          18%          14.5  96.8% -0.7  75.1% -5.5  79.0% -4.6  90.1% -2.2
```

- **Amplification:** preferred notional divided by the value of the Bitcoin reserve.
- **Bitcoin Coverage Years (BCY):** the value of the Bitcoin reserve divided by a year of dividends.
- **Fully funded:** every dividend in the period was paid.
- **Beat Bitcoin:** the common equity ended worth more than the same starting dollars held in Bitcoin.
- **Below zero:** Bitcoin plus cash ended worth less than the preferred and its accrued dividends. Nothing was left for the common equity.
- **Stacked starts:** every period opens with Bitcoin already 63.9% below its high, so starting at an old peak puts that crash on top of today's.

## Limits

**The backtest**

- **It is hypothetical.** It runs today's structure through old prices. It is not a track record, and it does not estimate the probability of future dividend payments.
- **The periods overlap.** Only three separate 4-year periods fit in the data. These are 4,106 views of one price history, not 4,106 independent tests.
- **The common equity can lose.** It fell behind Bitcoin in 220 of the 4-year periods, all of them starting around the 2017 and 2021 tops. In 95 it ended below zero. That gets worse with amplification: 53 at 100%, 185 at 120%.
- **The 50% cash rule is favorable.** I picked it to keep things simple, and no other trigger does better in the 4-year backtest. Set `CASH_RULE` to test others:
  - `0` spends cash first. Every dividend is still funded and 93.5% of periods beat Bitcoin, but Mt. Gox leaves 73.2% of the Bitcoin instead of 80.6%.
  - `1` never spends the cash. In 55 periods the Bitcoin runs out and dividends go unpaid, 85.5% beat Bitcoin, and Mt. Gox leaves 51.3%.
- **Every crash replayed here ended in a recovery.** Without one, paying the dividends would eventually use up the Bitcoin.
- **Operating costs and new capital are left out.** At $60.54 million a year, operating costs would add about a fifth to the yearly payments. Raising capital could offset that.
- **So are** trading costs, taxes, other assets, changes in the dividend rate, board decisions and any restrictions on paying dividends.

**The data**

- **`data/bitstamp.csv`:** daily closes from one exchange, Bitstamp, August 18, 2011 to December 16, 2026. The last price was taken during the day and is not a close.
- **`data/coinmetrics-2011.csv`:** Coin Metrics daily reference prices, June 8, 2011 to February 19, 2013. Used only for the 2011 crash, which peaked before the Bitstamp data starts.
- **Missing days:** 33 Bitstamp days carry the previous price, 30 of them in 2011. They never start or end a period.
- **Rough early prices:** in late 2011, Bitstamp and Coin Metrics differ by up to 52% on the same day. Dropping every 2011 start moves the 4-year result from 94.6% to 94.5%.
- **Origin:** the Coin Metrics prices, and the Bitstamp prices through April 4, 2026, come from [an earlier repository of mine](https://github.com/jacksonfairbanks/perpetual-preferred-against-bitcoin-backtest/tree/800a54ae348ecd250368b3b08f62066e64621066/data). Later Bitstamp prices come from a daily export.

## Inputs

| Input | Value | Source |
|---|---:|---|
| Bitcoin reserve | 44,310 BTC | [December 14, 2026 8-K](https://www.sec.gov/Archives/edgar/data/1920406/000162828026078732/asst-20261214.htm), as of December 11 |
| Cash reserve | $425,300,000 | Same filing |
| SATA | 14,030,176 shares | Same filing |
| SATS | 7,177,904 shares | Same filing |
| SATA dividend rate | 13.50% of $100 a share | [December 15, 2026 8-K](https://www.sec.gov/Archives/edgar/data/1920406/000162828026079055/asst-20261215.htm), for January 2027 |
| SATS dividend rate | 15.00% of $100 a share | Same filing |
| Bitcoin price | $45,000 | Assumption |
| Cash rule | 50% below the high | Assumption |

## How it works

**Both tests**

- Every dividend is paid on schedule. Cash pays first when Bitcoin is at least 50% below its high. Otherwise, Bitcoin is sold.

**The backtest**

- A period starts on every day in the data and runs 3, 4 or 5 years. It opens with the inputs above, then follows Bitcoin's actual percentage moves.
- Dividends are paid at month-end. Dividends accrued since the last payment are deducted at the end.
- Common equity is Bitcoin plus cash, less the preferred. It is what the common equity investor holds, not the ASST share price.
- Amplification is set through the opening Bitcoin price. The preferred, cash and dividends stay the same in dollars, and so does the gap between the common equity and Bitcoin. That is why the amplification rows beat Bitcoin equally often.

**The worst crashes**

- Each crash runs from its record close until Bitcoin closes back at or above it, scaled to start at $124,728, the October 6, 2025 record close.
- One fifty-second of the annual dividends is paid every seventh day.
- In the sensitivity tables, amplification is measured at $45,000 and starting BCY at $124,728. Every case starts with the same 17.2 months of dividends in cash.

## Figures in the video

**44,350 Bitcoin**

- This is the December 18 count, from the [December 21, 2026 8-K](https://www.sec.gov/Archives/edgar/data/1920406/000162828026080533/asst-20261221.htm). The model keeps every holding on one date, December 11, when Strive held 44,310.
- Using 44,350 instead moves three cells of the sensitivity tables by 0.1, and no other model figure in the video.

**Roughly $60 million of operating expenses**

- This is net cash used in operating activities: $60.54 million in the 12 months ended September 30, 2026. That is $24.98 million (September 12 to December 31, 2025), less $13.96 million (through September 30, 2025), plus $49.52 million (first nine months of 2026).
- GAAP operating expenses for the same 12 months were $97.65 million, which includes noncash items.
- Sources: [2025 10-K](https://www.sec.gov/Archives/edgar/data/1920406/000162828026019879/asst-20251231.htm) and [September 2026 10-Q](https://www.sec.gov/Archives/edgar/data/1920406/000162828026071332/asst-20260930.htm).

**About $27 billion of ASST trading volume**

- This is common equity trading volume for the 12 months through December 18, 2026. Source: [Yahoo Finance's daily prices for ASST](https://finance.yahoo.com/quote/ASST/history/?period1=1766102400&period2=1797638400). Each day's closing price times its share volume, added up over 251 trading days, is $27.26 billion.
- 1% of that is about $270 million, against $297 million for a year of dividends.

## License

The code is under the [MIT License](LICENSE). The price data belongs to its providers. Coin Metrics data is licensed under [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/).

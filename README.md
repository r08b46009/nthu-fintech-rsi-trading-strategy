# RSI-Based Crypto Trading Strategy

A rule-based cryptocurrency trading strategy developed for the **NTHU FinTech Innovation and Applications** course midterm trading challenge. This project implements an **RSI-driven trading system** for **ETH-USDT** with:

- dual-RSI entry and exit signals
- fixed position sizing
- stop-loss based liquidation
- moving-average cross tracking for market context

This strategy was developed for a course competition hosted on the Crypto Arsenal platform and placed **5th** in the class challenge.

## Overview

This project was built for a course trading competition in which students submitted algorithmic strategies and evaluated their performance on the Crypto Arsenal platform. The strategy is designed around the idea that extreme RSI values may indicate short-term reversal opportunities:

- **Buy signal:** both short-term and longer-term RSI are in the oversold region
- **Partial sell signal:** both RSI signals are in the overbought region
- **Full liquidation:** triggered by stop-loss or overbought reversal protection

Although the code also computes a moving-average cross signal, the current implementation mainly uses **RSI and risk-control rules** for actual trading decisions.

## Strategy Logic

### Case 1: Buy
The strategy buys when both RSI windows are below the oversold threshold.

### Case 2: Partial Sell
The strategy sells part of the position when both RSI windows are above the overbought threshold.

### Case 3: Stop-Loss Liquidation
If portfolio profit drops below the stop-loss threshold, the strategy exits all holdings.

### Case 4: Overbought Reversal Protection
If RSI remains in a highly overbought region and continues rising relative to the previous step, the strategy liquidates all holdings to protect gains and reduce downside risk.

## Parameters

| Parameter | Value | Description |
|---|---:|---|
| `MA_LONG` | 15 | Long moving-average window |
| `MA_SHORT` | 5 | Short moving-average window |
| `PORTION` | 20.0 | Capital split for unit trade sizing |
| `STOP_LOSS_THRESHOLD` | -0.15 | Full liquidation threshold |
| `RSI(timeperiod=2)` | short RSI | Fast momentum signal |
| `RSI(timeperiod=6)` | long RSI | Slower momentum confirmation |

## Competition Context

This strategy was developed for the **Crypto Arsenal midterm trading competition** associated with the **NTHU FinTech Innovation and Applications** course. In that course setting, students submitted algorithmic strategies and compared performance through platform-based competition results. This repository contains my submitted rule-based strategy from that course challenge.

## Implementation Notes

- Trading pair: **ETH-USDT**
- Exchange: **Binance**
- Bar interval: **2 hours**
- Order type: **Market order**
- Position size is initialized as:

```python
unit_trade_base = initial_amount / PORTION
```

This creates a fixed base trade size relative to the starting capital.

## Current Status

This repository contains a cleaned and reorganized version of the original course competition strategy. Compared with earlier drafts, this version uses:

- clearer variable names
- more readable case-based logic
- explicit stop-loss handling
- modular order creation

## Limitations

- No transaction fee or slippage modeling is included
- The moving-average cross is currently tracked but not directly used as an active trading trigger
- Performance depends heavily on RSI thresholds and market regime

## Possible Future Improvements

- Integrate golden-cross / death-cross conditions into entry and exit rules
- Add backtesting metrics such as Sharpe ratio, max drawdown, and win rate
- Include transaction costs and slippage simulation
- Add parameter search for RSI and stop-loss thresholds
- Support multiple trading pairs

## File

- `challenge_rsi_strategy.py`: main strategy implementation

## Disclaimer

This project is for educational and research purposes only.  
It does **not** constitute financial advice.

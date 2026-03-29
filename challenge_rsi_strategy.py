import numpy as np
import talib

class Strategy:
    def __init__(self):
        # 交易設定
        self.subscribedBooks = {'Binance': {'pairs': ['ETH-USDT']}}
        self.period = 2 * 60 * 60
        self.options = {}

        # 策略參數
        self.MA_LONG = 15
        self.MA_SHORT = 5
        self.PORTION = 20.0
        self.STOP_LOSS_THRESHOLD = -0.15

        # 狀態控制
        self.close_prices = np.array([])
        self.last_cross_status = None
        self.last_action = 'sell'
        self.is_initialized = False
        self.is_stopped = False

        # 指標數值
        self.rsi_2 = -1
        self.rsi_6 = -1
        self.prev_rsi = -1

        self.initial_amount = 0
        self.unit_trade_base = 0

    def __setitem__(self, key, value):
        self.options[key] = value

    def __getitem__(self, key):
        return self.options.get(key, '')

    def update_indicators(self):
        # RSI 計算
        self.rsi_2 = talib.RSI(self.close_prices, timeperiod=2)[-1]
        self.rsi_6 = talib.RSI(self.close_prices, timeperiod=6)[-1]

        # MA 黃金/死亡交叉判斷
        ma_l = talib.SMA(self.close_prices, self.MA_LONG)[-1]
        ma_s = talib.SMA(self.close_prices, self.MA_SHORT)[-1]

        if np.isnan(ma_l) or np.isnan(ma_s):
            return None
        return "UP" if ma_s > ma_l else "DOWN"

    def trade(self, information):
        # 1. 提取資訊
        exchange = list(information['candles'].keys())[0]
        pair = list(information['candles'][exchange].keys())[0]
        target_cur, base_cur = pair.split('-')

        # 2. 資金管理與初始化
        base_amount = self['assets'][exchange][base_cur]
        target_amount = self['assets'][exchange][target_cur]
        current_close = float(information['candles'][exchange][pair][0]['close'])

        if not self.is_initialized:
            self.initial_amount = base_amount
            self.unit_trade_base = self.initial_amount / self.PORTION
            self.is_initialized = True

        # 3. 更新價格序列
        self.close_prices = np.append(self.close_prices, [current_close])[-self.MA_LONG:]
        if len(self.close_prices) < self.MA_LONG:
            return []

        # 4. 指標更新
        cur_cross = self.update_indicators()
        total_equity = base_amount + (target_amount * current_close)
        profit = (total_equity / self.initial_amount) - 1.0

        Log(f"Equity: {total_equity:.2f} USDT | Profit: {profit:.2%}")

        # 5. 核心邏輯判斷
        # 止損檢查
        if profit < self.STOP_LOSS_THRESHOLD:
            self.is_stopped = True
            Log(f"Stop-loss triggered: {profit:.2%}")

        # 重新入場檢查
        if self.is_stopped and (0 < self.rsi_6 < 20) and (self.rsi_2 < self.prev_rsi):
            self.is_stopped = False
            Log("Recovery signal detected, resuming trade.")

        # 準備訂單
        orders = []
        trade_volume = self.unit_trade_base / current_close

        # Case 1: 買入訊號 (RSI 低檔)
        if not self.is_stopped and 0 < self.rsi_2 < 20 and 0 < self.rsi_6 < 20:
            Log("Case-1: Low RSI Buy")
            self.last_action = 'buy'
            orders.append(self._create_order(exchange, pair, trade_volume))

        # Case 2: 賣出部分訊號 (RSI 高檔)
        elif not self.is_stopped and self.rsi_2 > 80 and self.rsi_6 > 80:
            Log("Case-2: High RSI Sell")
            self.last_action = 'sell'
            orders.append(self._create_order(exchange, pair, -trade_volume))

        # Case 3: stop-loss 後清倉
        elif self.is_stopped and self.last_action != 'sellall':
            Log("Case-3: Sell all due to stop-loss")
            self.last_action = 'sellall'
            orders.append(self._create_order(exchange, pair, -target_amount))

        # Case 4: 高檔反轉清倉
        elif (
            not self.is_stopped
            and self.prev_rsi > 80
            and self.rsi_2 > self.prev_rsi
        ):
            Log("Case-4: Sell all on RSI peak continuation / reversal protection")
            self.last_action = 'sellall'
            self.is_stopped = True
            orders.append(self._create_order(exchange, pair, -target_amount))

        self.prev_rsi = self.rsi_2
        self.last_cross_status = cur_cross
        return orders

    def _create_order(self, exchange, pair, amount):
        return {
            'exchange': exchange,
            'pair': pair,
            'amount': amount,
            'price': -1,
            'type': 'MARKET'
        }
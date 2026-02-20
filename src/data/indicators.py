"""技术指标计算"""
import pandas as pd
import numpy as np
from typing import List


class TechnicalIndicators:
    """技术指标计算器"""

    @staticmethod
    def ma(df: pd.DataFrame, periods: List[int] = [5, 10, 20, 30, 60]) -> pd.DataFrame:
        """
        计算移动平均线

        Args:
            df: 包含close列的DataFrame
            periods: MA周期列表

        Returns:
            添加了MA列的DataFrame
        """
        result = df.copy()
        for period in periods:
            result[f'ma{period}'] = result['close'].rolling(window=period).mean()
        return result

    @staticmethod
    def ema(df: pd.DataFrame, periods: List[int] = [12, 26]) -> pd.DataFrame:
        """计算指数移动平均线"""
        result = df.copy()
        for period in periods:
            result[f'ema{period}'] = result['close'].ewm(span=period, adjust=False).mean()
        return result

    @staticmethod
    def macd(df: pd.DataFrame, fast: int = 12, slow: int = 26, signal: int = 9) -> pd.DataFrame:
        """
        计算MACD指标

        Args:
            df: 包含close列的DataFrame
            fast: 快线周期
            slow: 慢线周期
            signal: 信号线周期

        Returns:
            添加了macd, signal, hist列的DataFrame
        """
        result = df.copy()

        # 计算EMA
        ema_fast = result['close'].ewm(span=fast, adjust=False).mean()
        ema_slow = result['close'].ewm(span=slow, adjust=False).mean()

        # DIF (MACD线)
        result['macd'] = ema_fast - ema_slow

        # DEA (信号线)
        result['macd_signal'] = result['macd'].ewm(span=signal, adjust=False).mean()

        # MACD柱状图
        result['macd_hist'] = 2 * (result['macd'] - result['macd_signal'])

        return result

    @staticmethod
    def rsi(df: pd.DataFrame, periods: List[int] = [6, 12, 24]) -> pd.DataFrame:
        """计算RSI指标"""
        result = df.copy()

        for period in periods:
            delta = result['close'].diff()
            gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
            loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()

            rs = gain / loss
            result[f'rsi{period}'] = 100 - (100 / (1 + rs))

        return result

    @staticmethod
    def kdj(df: pd.DataFrame, n: int = 9, m1: int = 3, m2: int = 3) -> pd.DataFrame:
        """
        计算KDJ指标

        Args:
            df: 包含high, low, close列的DataFrame
            n: RSV周期
            m1: K值平滑因子
            m2: D值平滑因子
        """
        result = df.copy()

        # 计算RSV
        low_n = result['low'].rolling(window=n).min()
        high_n = result['high'].rolling(window=n).max()

        rsv = (result['close'] - low_n) / (high_n - low_n) * 100
        rsv = rsv.fillna(50)

        # 计算K, D, J
        result['kdj_k'] = rsv.ewm(com=m1 - 1, adjust=False).mean()
        result['kdj_d'] = result['kdj_k'].ewm(com=m2 - 1, adjust=False).mean()
        result['kdj_j'] = 3 * result['kdj_k'] - 2 * result['kdj_d']

        return result

    @staticmethod
    def bollinger_bands(df: pd.DataFrame, period: int = 20, std_dev: float = 2.0) -> pd.DataFrame:
        """计算布林带"""
        result = df.copy()

        result['bb_middle'] = result['close'].rolling(window=period).mean()
        std = result['close'].rolling(window=period).std()
        result['bb_upper'] = result['bb_middle'] + std_dev * std
        result['bb_lower'] = result['bb_middle'] - std_dev * std

        return result

    @staticmethod
    def volume_ma(df: pd.DataFrame, periods: List[int] = [5, 10, 20]) -> pd.DataFrame:
        """计算成交量均线"""
        result = df.copy()
        for period in periods:
            result[f'vol_ma{period}'] = result['volume'].rolling(window=period).mean()
        return result

    @staticmethod
    def atr(df: pd.DataFrame, period: int = 14) -> pd.DataFrame:
        """计算ATR（平均真实波幅）"""
        result = df.copy()

        high_low = result['high'] - result['low']
        high_close = abs(result['high'] - result['close'].shift())
        low_close = abs(result['low'] - result['close'].shift())

        tr = pd.concat([high_low, high_close, low_close], axis=1).max(axis=1)
        result['atr'] = tr.rolling(window=period).mean()

        return result

    @staticmethod
    def add_all_indicators(df: pd.DataFrame) -> pd.DataFrame:
        """添加所有常用技术指标"""
        result = df.copy()

        result = TechnicalIndicators.ma(result)
        result = TechnicalIndicators.ema(result)
        result = TechnicalIndicators.macd(result)
        result = TechnicalIndicators.rsi(result)
        result = TechnicalIndicators.kdj(result)
        result = TechnicalIndicators.bollinger_bands(result)
        result = TechnicalIndicators.volume_ma(result)
        result = TechnicalIndicators.atr(result)

        return result


# 全局实例
indicators = TechnicalIndicators()

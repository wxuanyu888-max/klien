"""股票数据获取器"""
import pandas as pd
from typing import Optional, Tuple
from datetime import datetime


class StockDataFetcher:
    """股票数据获取器"""

    def __init__(self):
        self._akshare = None

    def _get_akshare(self):
        """延迟导入akshare"""
        if self._akshare is None:
            try:
                import akshare as ak
                self._akshare = ak
            except ImportError:
                raise ImportError("请安装 akshare: pip install akshare")
        return self._akshare

    def fetch_stock_daily(
        self,
        stock_code: str,
        start_date: str,
        end_date: str
    ) -> Tuple[pd.DataFrame, str]:
        """
        获取股票日K线数据

        Args:
            stock_code: 股票代码，如 000001
            start_date: 开始日期 YYYY-MM-DD
            end_date: 结束日期 YYYY-MM-DD

        Returns:
            (DataFrame, stock_name)
        """
        ak = self._get_akshare()

        # 格式化股票代码
        if stock_code.startswith("6"):
            symbol = f"{stock_code}"
        elif stock_code.startswith("0") or stock_code.startswith("3"):
            symbol = f"{stock_code}"
        else:
            symbol = stock_code

        try:
            # 尝试获取A股数据
            df = ak.stock_zh_a_hist(
                symbol=stock_code,
                period="daily",
                start_date=start_date.replace("-", ""),
                end_date=end_date.replace("-", ""),
                adjust=""
            )

            if df is None or df.empty:
                return pd.DataFrame(), ""

            # 获取股票名称
            info = ak.stock_individual_info_em(symbol=stock_code)
            name = info[info['item'] == '股票名称']['value'].values[0] if len(info[info['item'] == '股票名称']) > 0 else ""

            # 标准化列名
            df = df.rename(columns={
                '日期': 'date',
                '股票代码': 'code',
                '股票名称': 'name',
                '开盘': 'open',
                '收盘': 'close',
                '最高': 'high',
                '最低': 'low',
                '成交量': 'volume',
                '成交额': 'amount',
                '振幅': 'amplitude',
                '涨跌幅': 'pct_change',
                '涨跌额': 'change',
                '换手率': 'turnover'
            })

            # 确保日期格式
            df['date'] = pd.to_datetime(df['date']).dt.strftime('%Y-%m-%d')

            # 选择需要的列
            df = df[['date', 'open', 'high', 'low', 'close', 'volume']]
            df = df.sort_values('date').reset_index(drop=True)

            # 转换为数值类型
            for col in ['open', 'high', 'low', 'close', 'volume']:
                df[col] = pd.to_numeric(df[col], errors='coerce')

            return df, name

        except Exception as e:
            print(f"获取数据失败: {e}")
            return pd.DataFrame(), ""

    def fetch_index_daily(
        self,
        index_code: str,
        start_date: str,
        end_date: str
    ) -> pd.DataFrame:
        """
        获取指数日K线数据

        Args:
            index_code: 指数代码，如 000001（上证指数）
            start_date: 开始日期
            end_date: 结束日期

        Returns:
            DataFrame
        """
        ak = self._get_akshare()

        try:
            if index_code == "000001":
                df = ak.index_zh_a_hist(symbol="000001", period="daily")
            else:
                df = ak.index_zh_a_hist(symbol=index_code, period="daily")

            if df is None or df.empty:
                return pd.DataFrame()

            df = df.rename(columns={
                '日期': 'date',
                '开盘': 'open',
                '收盘': 'close',
                '最高': 'high',
                '最低': 'low',
                '成交量': 'volume',
                '成交额': 'amount',
                '涨跌幅': 'pct_change',
                '涨跌额': 'change',
                '振幅': 'amplitude'
            })

            df['date'] = pd.to_datetime(df['date']).dt.strftime('%Y-%m-%d')
            df = df[['date', 'open', 'high', 'low', 'close', 'volume']]
            df = df.sort_values('date').reset_index(drop=True)

            for col in ['open', 'high', 'low', 'close', 'volume']:
                df[col] = pd.to_numeric(df[col], errors='coerce')

            # 按日期过滤
            df = df[(df['date'] >= start_date) & (df['date'] <= end_date)]

            return df

        except Exception as e:
            print(f"获取指数数据失败: {e}")
            return pd.DataFrame()


# 全局实例
fetcher = StockDataFetcher()

"""回测引擎"""
import numpy as np
import pandas as pd
from typing import Dict, Any, List
import pickle

from ..data.data_fetcher import fetcher
from ..data.preprocessor import preprocessor
from ..models.factory import ModelFactory


class BacktestEngine:
    """回测引擎"""

    def __init__(self):
        pass

    def run(
        self,
        model_path: str,
        stock_code: str,
        start_date: str,
        end_date: str,
        initial_capital: float = 100000,
        commission: float = 0.001
    ) -> Dict[str, Any]:
        """
        运行回测

        Args:
            model_path: 模型路径
            stock_code: 股票代码
            start_date: 回测开始日期
            end_date: 回测结束日期
            initial_capital: 初始资金
            commission: 手续费率

        Returns:
            回测结果
        """
        # 加载模型
        with open(model_path, 'rb') as f:
            model_data = pickle.load(f)
            model = model_data['model']
            model_config = model_data['config']

        # 获取数据
        df, stock_name = fetcher.fetch_stock_daily(stock_code, start_date, end_date)

        if df.empty:
            return {'error': f'无法获取股票 {stock_code} 的数据'}

        # 准备特征数据
        lookback = model_config.get('lookback', 30)

        # 添加技术指标
        from ..data.indicators import TechnicalIndicators
        df = TechnicalIndicators.add_all_indicators(df)

        # 选择特征
        features = model_config.get('features', ['close', 'volume', 'ma5', 'ma10', 'ma20'])
        available_features = [f for f in features if f in df.columns]
        if not available_features:
            available_features = ['close', 'volume']

        # 删除NaN
        df = df.dropna().reset_index(drop=True)

        # 创建序列
        X = []
        for i in range(lookback, len(df)):
            X.append(df[available_features].iloc[i - lookback:i].values)

        X = np.array(X)

        # reshape for model
        X = X.reshape(X.shape[0], -1)

        # 预测
        predictions = model.predict_proba(X)[:, 1]

        # 回测
        dates = df['date'].iloc[lookback:].values
        closes = df['close'].iloc[lookback:].values

        equity = initial_capital
        position = 0  # 0: 空仓, 1: 持仓
        entry_price = 0

        equity_curve = []
        trades = []
        wins = 0
        losses = 0

        for i in range(len(predictions)):
            current_price = closes[i]
            date = dates[i]
            signal = predictions[i]

            # 交易信号: >0.5 买入, <0.5 卖出
            if signal > 0.5 and position == 0:
                # 买入
                shares = (equity * (1 - commission)) // current_price
                if shares > 0:
                    position = 1
                    entry_price = current_price * (1 + commission)
                    equity -= shares * entry_price

            elif signal < 0.5 and position == 1:
                # 卖出
                if equity > 0:
                    pnl = (current_price - entry_price) / entry_price
                    if pnl > 0:
                        wins += 1
                    else:
                        losses += 1
                    trades.append({
                        'date': date,
                        'entry_price': entry_price,
                        'exit_price': current_price,
                        'return': pnl
                    })

                position = 0
                entry_price = 0

            # 计算当前权益
            if position == 1:
                current_equity = equity + shares * current_price * (1 - commission)
            else:
                current_equity = equity

            equity_curve.append({
                'date': str(date),
                'equity': float(current_equity)
            })

        # 最终权益
        if position == 1:
            final_equity = equity + shares * closes[-1] * (1 - commission)
        else:
            final_equity = equity

        # 计算指标
        total_return = (final_equity - initial_capital) / initial_capital

        # 年化收益率
        days = len(dates)
        years = days / 252
        annual_return = (1 + total_return) ** (1 / years) - 1 if years > 0 else 0

        # 计算夏普比率
        returns = []
        for i in range(1, len(equity_curve)):
            ret = (equity_curve[i]['equity'] - equity_curve[i-1]['equity']) / equity_curve[i-1]['equity']
            returns.append(ret)

        returns = np.array(returns)
        sharpe_ratio = np.mean(returns) / np.std(returns) * np.sqrt(252) if len(returns) > 0 and np.std(returns) > 0 else 0

        # 最大回撤
        equity_values = [e['equity'] for e in equity_curve]
        peak = equity_values[0]
        max_drawdown = 0
        for value in equity_values:
            if value > peak:
                peak = value
            drawdown = (peak - value) / peak
            if drawdown > max_drawdown:
                max_drawdown = drawdown

        # 胜率
        total_trades = wins + losses
        win_rate = wins / total_trades if total_trades > 0 else 0

        return {
            'total_return': float(total_return),
            'annual_return': float(annual_return),
            'sharpe_ratio': float(sharpe_ratio),
            'max_drawdown': float(max_drawdown),
            'win_rate': float(win_rate),
            'trades': total_trades,
            'equity_curve': equity_curve,
            'stock_name': stock_name,
            'stock_code': stock_code
        }


# 全局实例
backtest_engine = BacktestEngine()

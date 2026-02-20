"""回测结果分析器"""
import numpy as np
from typing import Dict, Any, List
import pandas as pd


class BacktestAnalyzer:
    """回测结果分析器"""

    @staticmethod
    def analyze(result: Dict[str, Any]) -> Dict[str, Any]:
        """
        分析回测结果

        Args:
            result: 回测结果

        Returns:
            分析报告
        """
        equity_curve = result.get('equity_curve', [])
        if not equity_curve:
            return {'error': '没有权益曲线数据'}

        # 基础指标
        total_return = result.get('total_return', 0)
        annual_return = result.get('annual_return', 0)
        sharpe_ratio = result.get('sharpe_ratio', 0)
        max_drawdown = result.get('max_drawdown', 0)
        win_rate = result.get('win_rate', 0)
        trades = result.get('trades', 0)

        # 额外分析
        returns = []
        for i in range(1, len(equity_curve)):
            ret = (equity_curve[i]['equity'] - equity_curve[i-1]['equity']) / equity_curve[i-1]['equity']
            returns.append(ret)

        returns = np.array(returns)

        # 收益统计
        positive_returns = returns[returns > 0]
        negative_returns = returns[returns < 0]

        avg_win = np.mean(positive_returns) if len(positive_returns) > 0 else 0
        avg_loss = np.mean(negative_returns) if len(negative_returns) > 0 else 0

        # 盈亏比
        profit_loss_ratio = abs(avg_win / avg_loss) if avg_loss != 0 else 0

        # 连续盈亏
        max_consecutive_wins = 0
        max_consecutive_losses = 0
        current_wins = 0
        current_losses = 0

        for ret in returns:
            if ret > 0:
                current_wins += 1
                current_losses = 0
                max_consecutive_wins = max(max_consecutive_wins, current_wins)
            elif ret < 0:
                current_losses += 1
                current_wins = 0
                max_consecutive_losses = max(max_consecutive_losses, current_losses)

        return {
            'total_return': total_return,
            'annual_return': annual_return,
            'sharpe_ratio': sharpe_ratio,
            'max_drawdown': max_drawdown,
            'win_rate': win_rate,
            'trades': trades,
            'avg_win': float(avg_win),
            'avg_loss': float(avg_loss),
            'profit_loss_ratio': float(profit_loss_ratio),
            'max_consecutive_wins': max_consecutive_wins,
            'max_consecutive_losses': max_consecutive_losses,
            'total_days': len(equity_curve),
            'volatility': float(np.std(returns)) if len(returns) > 0 else 0
        }

    @staticmethod
    def generate_report(result: Dict[str, Any]) -> str:
        """生成回测报告文本"""
        analysis = BacktestAnalyzer.analyze(result)

        if 'error' in analysis:
            return analysis['error']

        report = f"""
=== 回测分析报告 ===

📈 收益指标
- 总收益率: {analysis['total_return']*100:.2f}%
- 年化收益率: {analysis['annual_return']*100:.2f}%
- 夏普比率: {analysis['sharpe_ratio']:.2f}

📉 风险指标
- 最大回撤: {analysis['max_drawdown']*100:.2f}%
- 波动率: {analysis['volatility']*100:.2f}%

📊 交易统计
- 交易次数: {analysis['trades']}
- 胜率: {analysis['win_rate']*100:.2f}%
- 平均盈利: {analysis['avg_win']*100:.2f}%
- 平均亏损: {analysis['avg_loss']*100:.2f}%
- 盈亏比: {analysis['profit_loss_ratio']:.2f}
- 最大连续盈利: {analysis['max_consecutive_wins']}次
- 最大连续亏损: {analysis['max_consecutive_losses']}次

📅 时间范围
- 回测天数: {analysis['total_days']}天
"""
        return report


# 全局实例
analyzer = BacktestAnalyzer()

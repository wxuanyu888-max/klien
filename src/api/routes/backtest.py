"""回测相关API"""
from fastapi import APIRouter, HTTPException
from typing import Dict, Any
import os

from src.core.schemas import BacktestRequest, BacktestResult
from src.backtest.engine import backtest_engine
from src.backtest.analyzer import analyzer

router = APIRouter(prefix="/backtest", tags=["回测"])


@router.post("/run")
async def run_backtest(request: BacktestRequest) -> Dict[str, Any]:
    """
    运行回测

    Args:
        request: 回测请求

    Returns:
        回测结果
    """
    # 检查模型文件是否存在
    if not os.path.exists(request.model_path):
        raise HTTPException(status_code=404, detail=f"模型文件不存在: {request.model_path}")

    try:
        result = backtest_engine.run(
            model_path=request.model_path,
            stock_code=request.code,
            start_date=request.start_date,
            end_date=request.end_date,
            initial_capital=request.initial_capital,
            commission=request.commission
        )

        if 'error' in result:
            raise HTTPException(status_code=400, detail=result['error'])

        # 添加分析报告
        result['analysis'] = analyzer.analyze(result)
        result['report'] = analyzer.generate_report(result)

        return result

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"回测失败: {str(e)}")


@router.get("/analyze")
async def analyze_result(result: Dict[str, Any]):
    """
    分析回测结果

    Args:
        result: 回测结果

    Returns:
        分析报告
    """
    analysis = analyzer.analyze(result)
    report = analyzer.generate_report(result)

    return {
        "analysis": analysis,
        "report": report
    }

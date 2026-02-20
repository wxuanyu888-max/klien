"""数据相关API"""
from fastapi import APIRouter, HTTPException
from typing import Optional

from src.data.data_fetcher import fetcher
from src.core.schemas import KLineResponse, KLineData, StockCode

router = APIRouter(prefix="/data", tags=["数据"])


@router.get("/stock/{code}", response_model=KLineResponse)
async def get_stock_kline(
    code: str,
    start_date: str = "20230101",
    end_date: str = "20231231"
):
    """
    获取股票K线数据

    Args:
        code: 股票代码
        start_date: 开始日期 YYYY-MM-DD
        end_date: 结束日期 YYYY-MM-DD

    Returns:
        K线数据
    """
    df, stock_name = fetcher.fetch_stock_daily(code, start_date, end_date)

    if df.empty:
        raise HTTPException(status_code=404, detail=f"未找到股票 {code} 的数据")

    data = []
    for _, row in df.iterrows():
        data.append(KLineData(
            date=row['date'],
            open=float(row['open']),
            high=float(row['high']),
            low=float(row['low']),
            close=float(row['close']),
            volume=float(row['volume'])
        ))

    return KLineResponse(
        code=code,
        name=stock_name,
        data=data,
        total=len(data)
    )


@router.get("/index/{code}", response_model=KLineResponse)
async def get_index_kline(
    code: str = "000001",
    start_date: str = "20230101",
    end_date: str = "20231231"
):
    """
    获取指数K线数据

    Args:
        code: 指数代码，默认 000001（上证指数）
        start_date: 开始日期
        end_date: 结束日期

    Returns:
        K线数据
    """
    df = fetcher.fetch_index_daily(code, start_date, end_date)

    if df.empty:
        raise HTTPException(status_code=404, detail=f"未找到指数 {code} 的数据")

    data = []
    for _, row in df.iterrows():
        data.append(KLineData(
            date=row['date'],
            open=float(row['open']),
            high=float(row['high']),
            low=float(row['low']),
            close=float(row['close']),
            volume=float(row['volume'])
        ))

    return KLineResponse(
        code=code,
        name="指数",
        data=data,
        total=len(data)
    )


@router.get("/search")
async def search_stock(keyword: str):
    """
    搜索股票

    Args:
        keyword: 搜索关键词

    Returns:
        股票列表
    """
    # 这里可以添加股票搜索功能
    return {
        "message": "搜索功能开发中",
        "keyword": keyword
    }

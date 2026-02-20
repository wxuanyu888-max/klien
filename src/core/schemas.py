"""Pydantic 数据模型定义"""
from datetime import datetime
from enum import Enum
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field


class ModelType(str, Enum):
    """支持的模型类型"""
    LSTM = "lstm"
    TRANSFORMER = "transformer"
    XGBOOST = "xgboost"
    LIGHTGBM = "lightgbm"


class TaskStatus(str, Enum):
    """任务状态"""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"


class StockCode(BaseModel):
    """股票代码"""
    code: str = Field(..., description="股票代码，如 000001")
    name: Optional[str] = Field(None, description="股票名称")


class KLineData(BaseModel):
    """K线数据"""
    date: str
    open: float
    high: float
    low: float
    close: float
    volume: float


class KLineResponse(BaseModel):
    """K线数据响应"""
    code: str
    name: str
    data: List[KLineData]
    total: int


class ModelConfig(BaseModel):
    """模型配置"""
    model_type: ModelType
    lookback: int = Field(30, description="回看天数")
    predict_days: int = Field(1, description="预测天数")
    features: List[str] = Field(default_factory=lambda: ["close", "volume", "ma5", "ma10", "ma20"])

    # 深度学习参数
    hidden_size: Optional[int] = Field(128, description="隐藏层大小")
    num_layers: Optional[int] = Field(2, description="LSTM层数")
    dropout: Optional[float] = Field(0.2, description="dropout比例")

    # 机器学习参数
    n_estimators: Optional[int] = Field(100, description="树的数量")
    max_depth: Optional[int] = Field(6, description="最大深度")

    # 训练参数
    train_ratio: float = Field(0.7, description="训练集比例")
    val_ratio: float = Field(0.15, description="验证集比例")
    epochs: int = Field(50, description="训练轮数")
    batch_size: int = Field(32, description="批次大小")
    learning_rate: float = Field(0.001, description="学习率")


class TrainRequest(BaseModel):
    """训练请求"""
    code: str = Field(..., description="股票代码")
    start_date: str = Field(..., description="开始日期 YYYY-MM-DD")
    end_date: str = Field(..., description="结束日期 YYYY-MM-DD")
    config: ModelConfig


class TrainResponse(BaseModel):
    """训练响应"""
    task_id: str
    status: TaskStatus
    message: str


class BacktestRequest(BaseModel):
    """回测请求"""
    model_path: str = Field(..., description="模型路径")
    code: str = Field(..., description="股票代码")
    start_date: str = Field(..., description="回测开始日期")
    end_date: str = Field(..., description="回测结束日期")
    initial_capital: float = Field(100000, description="初始资金")
    commission: float = Field(0.001, description="手续费率")


class BacktestResult(BaseModel):
    """回测结果"""
    total_return: float = Field(..., description="总收益率")
    annual_return: float = Field(..., description="年化收益率")
    sharpe_ratio: float = Field(..., description="夏普比率")
    max_drawdown: float = Field(..., description="最大回撤")
    win_rate: float = Field(..., description="胜率")
    trades: int = Field(..., description="交易次数")
    equity_curve: List[Dict[str, Any]] = Field(default_factory=list, description="权益曲线")


class TaskInfo(BaseModel):
    """任务信息"""
    task_id: str
    status: TaskStatus
    progress: float = Field(0, description="进度 0-1")
    message: str = ""
    result: Optional[Any] = None
    created_at: datetime
    updated_at: datetime

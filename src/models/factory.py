"""模型工厂"""
from typing import Dict, Any
from .base import BaseModel
from .lstm_model import LSTMModel
from .transformer_model import TransformerModel
from .xgboost_model import XGBoostModel
from .lightgbm_model import LightGBMModel


class ModelFactory:
    """模型工厂类"""

    _models = {
        'lstm': LSTMModel,
        'transformer': TransformerModel,
        'xgboost': XGBoostModel,
        'lightgbm': LightGBMModel,
    }

    @classmethod
    def create(cls, model_type: str, config: Dict[str, Any]) -> BaseModel:
        """
        创建模型实例

        Args:
            model_type: 模型类型
            config: 模型配置

        Returns:
            模型实例
        """
        model_class = cls._models.get(model_type.lower())
        if model_class is None:
            raise ValueError(f"不支持的模型类型: {model_type}，支持的类型: {list(cls._models.keys())}")

        return model_class(config)

    @classmethod
    def get_available_models(cls) -> list:
        """获取支持的模型列表"""
        return list(cls._models.keys())

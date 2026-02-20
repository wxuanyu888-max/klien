"""模型基类定义"""
from abc import ABC, abstractmethod
from typing import Any, Dict, Optional
import numpy as np
import pickle
import os


class BaseModel(ABC):
    """模型基类"""

    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.model: Optional[Any] = None
        self.is_trained = False

    @abstractmethod
    def train(self, X_train: np.ndarray, y_train: np.ndarray,
               X_val: Optional[np.ndarray] = None, y_val: Optional[np.ndarray] = None) -> Dict:
        """
        训练模型

        Args:
            X_train: 训练特征
            y_train: 训练标签
            X_val: 验证特征
            y_val: 验证标签

        Returns:
            训练历史记录
        """
        pass

    @abstractmethod
    def predict(self, X: np.ndarray) -> np.ndarray:
        """
        预测

        Args:
            X: 特征数据

        Returns:
            预测结果
        """
        pass

    def save(self, path: str) -> None:
        """保存模型"""
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, 'wb') as f:
            pickle.dump({
                'model': self.model,
                'config': self.config,
                'is_trained': self.is_trained
            }, f)

    def load(self, path: str) -> None:
        """加载模型"""
        with open(path, 'rb') as f:
            data = pickle.load(f)
            self.model = data['model']
            self.config = data['config']
            self.is_trained = data['is_trained']

    def evaluate(self, X: np.ndarray, y: np.ndarray) -> Dict[str, float]:
        """
        评估模型

        Args:
            X: 特征
            y: 真实标签

        Returns:
            评估指标
        """
        if not self.is_trained:
            raise ValueError("模型尚未训练")

        y_pred = self.predict(X)
        y_pred_class = (y_pred > 0.5).astype(int)

        accuracy = np.mean(y_pred_class == y)

        # 计算其他指标
        tp = np.sum((y_pred_class == 1) & (y == 1))
        fp = np.sum((y_pred_class == 1) & (y == 0))
        tn = np.sum((y_pred_class == 0) & (y == 0))
        fn = np.sum((y_pred_class == 0) & (y == 1))

        precision = tp / (tp + fp) if (tp + fp) > 0 else 0
        recall = tp / (tp + fn) if (tp + fn) > 0 else 0
        f1 = 2 * precision * recall / (precision + recall) if (precision + recall) > 0 else 0

        return {
            'accuracy': float(accuracy),
            'precision': float(precision),
            'recall': float(recall),
            'f1': float(f1)
        }

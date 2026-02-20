"""Transformer预测模型（使用sklearn MLP模拟）"""
import numpy as np
from typing import Dict, Any, Optional
from sklearn.neural_network import MLPClassifier
from .base import BaseModel


class TransformerModel(BaseModel):
    """Transformer分类模型（使用MLP模拟实现）"""

    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)

        self.hidden_size = config.get('hidden_size', 256)
        self.num_layers = config.get('num_layers', 4)
        self.dropout = config.get('dropout', 0.2)
        self.learning_rate = config.get('learning_rate', 0.0005)
        self.epochs = config.get('epochs', 100)

    def train(self, X_train: np.ndarray, y_train: np.ndarray,
              X_val: Optional[np.ndarray] = None, y_val: Optional[np.ndarray] = None) -> Dict:

        # 将3D数据reshape为2D
        if len(X_train.shape) == 3:
            X_train = X_train.reshape(X_train.shape[0], -1)

        if X_val is not None and len(X_val.shape) == 3:
            X_val = X_val.reshape(X_val.shape[0], -1)

        # 构建更深的MLP模型模拟Transformer
        # 使用更大的隐藏层和更多层
        hidden_layer_sizes = []
        for i in range(self.num_layers):
            hidden_layer_sizes.append(self.hidden_size // (2 ** i))

        self.model = MLPClassifier(
            hidden_layer_sizes=tuple(hidden_layer_sizes),
            activation='relu',
            solver='adam',
            alpha=self.dropout,
            learning_rate_init=self.learning_rate,
            max_iter=self.epochs,
            random_state=42,
            early_stopping=True,
            validation_fraction=0.1 if X_val is None else 0,
            n_iter_no_change=15,
            verbose=False
        )

        # 训练
        self.model.fit(X_train, y_train)

        self.is_trained = True

        # 计算训练集准确率
        train_pred = self.model.predict(X_train)
        train_acc = np.mean(train_pred == y_train)

        return {
            'train_accuracy': float(train_acc),
            'epochs': self.model.n_iter_
        }

    def predict(self, X: np.ndarray) -> np.ndarray:
        if not self.is_trained:
            raise ValueError("模型尚未训练")

        # reshape if needed
        if len(X.shape) == 3:
            X = X.reshape(X.shape[0], -1)

        # 返回预测概率
        return self.model.predict_proba(X)[:, 1]

"""LightGBM预测模型"""
import numpy as np
from typing import Dict, Any, Optional
import lightgbm as lgb
from .base import BaseModel


class LightGBMModel(BaseModel):
    """LightGBM分类模型"""

    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)

        self.n_estimators = config.get('n_estimators', 100)
        self.max_depth = config.get('max_depth', 6)
        self.learning_rate = config.get('learning_rate', 0.1)
        self.num_leaves = config.get('num_leaves', 31)
        self.subsample = config.get('subsample', 0.8)
        self.colsample_bytree = config.get('colsample_bytree', 0.8)

    def train(self, X_train: np.ndarray, y_train: np.ndarray,
              X_val: Optional[np.ndarray] = None, y_val: Optional[np.ndarray] = None) -> Dict:

        # 将3D数据reshape为2D
        if len(X_train.shape) == 3:
            X_train = X_train.reshape(X_train.shape[0], -1)

        if X_val is not None and len(X_val.shape) == 3:
            X_val = X_val.reshape(X_val.shape[0], -1)

        # 构建模型
        self.model = lgb.LGBMClassifier(
            n_estimators=self.n_estimators,
            max_depth=self.max_depth,
            learning_rate=self.learning_rate,
            num_leaves=self.num_leaves,
            subsample=self.subsample,
            colsample_bytree=self.colsample_bytree,
            random_state=42,
            verbose=-1
        )

        # 训练
        if X_val is not None and y_val is not None:
            self.model.fit(
                X_train, y_train,
                eval_set=[(X_val, y_val)],
            )
        else:
            self.model.fit(X_train, y_train)

        self.is_trained = True

        # 计算训练集准确率
        train_pred = self.model.predict(X_train)
        train_acc = np.mean(train_pred == y_train)

        return {
            'train_accuracy': float(train_acc),
            'epochs': self.n_estimators
        }

    def predict(self, X: np.ndarray) -> np.ndarray:
        if not self.is_trained:
            raise ValueError("模型尚未训练")

        # reshape if needed
        if len(X.shape) == 3:
            X = X.reshape(X.shape[0], -1)

        # 返回预测概率
        return self.model.predict_proba(X)[:, 1]

    def get_feature_importance(self) -> np.ndarray:
        """获取特征重要性"""
        if not self.is_trained:
            raise ValueError("模型尚未训练")
        return self.model.feature_importances_

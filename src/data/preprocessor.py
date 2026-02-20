"""数据预处理与特征工程"""
import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler, MinMaxScaler
from typing import Tuple, List, Optional
from .indicators import TechnicalIndicators


class DataPreprocessor:
    """数据预处理器"""

    def __init__(self):
        self.scaler: Optional[StandardScaler] = None
        self.feature_columns: List[str] = []

    def prepare_data(
        self,
        df: pd.DataFrame,
        features: List[str],
        lookback: int = 30,
        predict_days: int = 1
    ) -> Tuple[np.ndarray, np.ndarray]:
        """
        准备训练数据

        Args:
            df: 原始数据
            features: 特征列名
            lookback: 回看天数
            predict_days: 预测天数

        Returns:
            (X, y) 特征和标签
        """
        # 添加技术指标
        df = TechnicalIndicators.add_all_indicators(df)

        # 选择特征列
        available_features = [f for f in features if f in df.columns]
        if not available_features:
            available_features = ['close', 'volume']

        self.feature_columns = available_features

        # 删除包含NaN的行
        df = df.dropna()
        df = df.reset_index(drop=True)

        # 提取特征
        X = df[available_features].values

        # 创建标签（预测未来predict_days天的收盘价变化方向）
        df['future_close'] = df['close'].shift(-predict_days)
        df['return'] = (df['future_close'] - df['close']) / df['close']
        df = df.dropna()

        # 标签：1表示上涨，0表示下跌/持平
        y = (df['return'] > 0).astype(int).values

        # 构建序列数据
        X_seq, y_seq = [], []
        for i in range(lookback, len(df)):
            X_seq.append(X[i - lookback:i])
            y_seq.append(y[i])

        return np.array(X_seq), np.array(y_seq)

    def normalize(
        self,
        X_train: np.ndarray,
        X_val: Optional[np.ndarray] = None,
        X_test: Optional[np.ndarray] = None,
        method: str = "standard"
    ) -> Tuple:
        """
        标准化数据

        Args:
            X_train: 训练数据
            X_val: 验证数据
            X_test: 测试数据
            method: 标准化方法 standard/minmax

        Returns:
            标准化后的数据元组
        """
        # 将3D数据reshape为2D进行标准化
        n_samples_train = X_train.shape[0]
        original_shape = X_train.shape

        X_train_2d = X_train.reshape(-1, X_train.shape[-1])

        if method == "standard":
            self.scaler = StandardScaler()
        else:
            self.scaler = MinMaxScaler()

        X_train_scaled = self.scaler.fit_transform(X_train_2d)
        X_train_scaled = X_train_scaled.reshape(original_shape)

        result = [X_train_scaled]

        if X_val is not None:
            val_shape = X_val.shape
            X_val_2d = X_val.reshape(-1, X_val.shape[-1])
            X_val_scaled = self.scaler.transform(X_val_2d)
            X_val_scaled = X_val_scaled.reshape(val_shape)
            result.append(X_val_scaled)

        if X_test is not None:
            test_shape = X_test.shape
            X_test_2d = X_test.reshape(-1, X_test.shape[-1])
            X_test_scaled = self.scaler.transform(X_test_2d)
            X_test_scaled = X_test_scaled.reshape(test_shape)
            result.append(X_test_scaled)

        return tuple(result)

    def split_data(
        self,
        X: np.ndarray,
        y: np.ndarray,
        train_ratio: float = 0.7,
        val_ratio: float = 0.15
    ) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
        """
        划分训练集、验证集、测试集

        Args:
            X: 特征
            y: 标签
            train_ratio: 训练集比例
            val_ratio: 验证集比例

        Returns:
            (X_train, X_val, X_test, y_train, y_val, y_test)
        """
        n = len(X)
        train_end = int(n * train_ratio)
        val_end = int(n * (train_ratio + val_ratio))

        X_train = X[:train_end]
        y_train = y[:train_end]

        X_val = X[train_end:val_end]
        y_val = y[train_end:val_end]

        X_test = X[val_end:]
        y_test = y[val_end:]

        return X_train, X_val, X_test, y_train, y_val, y_test

    def create_sequences(
        self,
        data: pd.DataFrame,
        feature_cols: List[str],
        lookback: int = 30
    ) -> np.ndarray:
        """创建时间序列数据"""
        features = data[feature_cols].values
        sequences = []

        for i in range(lookback, len(features)):
            sequences.append(features[i - lookback:i])

        return np.array(sequences)


# 全局实例
preprocessor = DataPreprocessor()

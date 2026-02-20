"""模型训练器"""
import os
import uuid
from datetime import datetime
from typing import Dict, Any, Optional, Callable
import numpy as np

from .factory import ModelFactory
from ..data.data_fetcher import fetcher
from ..data.preprocessor import preprocessor


class ModelTrainer:
    """模型训练器"""

    def __init__(self, models_dir: str = "models"):
        self.models_dir = models_dir
        os.makedirs(models_dir, exist_ok=True)

    def train(
        self,
        stock_code: str,
        start_date: str,
        end_date: str,
        model_config: Dict[str, Any],
        progress_callback: Optional[Callable] = None
    ) -> Dict[str, Any]:
        """
        训练模型

        Args:
            stock_code: 股票代码
            start_date: 开始日期
            end_date: 结束日期
            model_config: 模型配置
            progress_callback: 进度回调函数

        Returns:
            训练结果
        """
        task_id = str(uuid.uuid4())

        try:
            # 1. 获取数据
            if progress_callback:
                progress_callback(0.1, "正在获取股票数据...")

            df, stock_name = fetcher.fetch_stock_daily(stock_code, start_date, end_date)

            if df.empty:
                return {
                    'task_id': task_id,
                    'status': 'failed',
                    'message': f'无法获取股票 {stock_code} 的数据'
                }

            # 2. 数据预处理
            if progress_callback:
                progress_callback(0.2, "正在预处理数据...")

            # 准备数据
            X, y = preprocessor.prepare_data(
                df,
                features=model_config.get('features', ['close', 'volume', 'ma5', 'ma10', 'ma20']),
                lookback=model_config.get('lookback', 30),
                predict_days=model_config.get('predict_days', 1)
            )

            if len(X) < 100:
                return {
                    'task_id': task_id,
                    'status': 'failed',
                    'message': f'数据量不足，需要至少100条数据，当前只有{len(X)}条'
                }

            # 划分数据集
            train_ratio = model_config.get('train_ratio', 0.7)
            val_ratio = model_config.get('val_ratio', 0.15)

            X_train, X_val, X_test, y_train, y_val, y_test = preprocessor.split_data(
                X, y, train_ratio, val_ratio
            )

            # 标准化
            X_train, X_val, X_test = preprocessor.normalize(X_train, X_val, X_test)

            # 3. 创建模型
            if progress_callback:
                progress_callback(0.3, "正在创建模型...")

            model = ModelFactory.create(model_config['model_type'], model_config)

            # 4. 训练模型
            if progress_callback:
                progress_callback(0.4, "正在训练模型...")

            history = model.train(X_train, y_train, X_val, y_val)

            # 5. 评估模型
            if progress_callback:
                progress_callback(0.8, "正在评估模型...")

            metrics = model.evaluate(X_test, y_test)

            # 6. 保存模型
            if progress_callback:
                progress_callback(0.9, "正在保存模型...")

            model_path = os.path.join(
                self.models_dir,
                f"{stock_code}_{model_config['model_type']}_{task_id[:8]}.pkl"
            )
            model.save(model_path)

            if progress_callback:
                progress_callback(1.0, "训练完成")

            return {
                'task_id': task_id,
                'status': 'completed',
                'message': '训练成功',
                'model_path': model_path,
                'stock_code': stock_code,
                'stock_name': stock_name,
                'train_samples': len(X_train),
                'test_samples': len(X_test),
                'train_accuracy': history.get('train_accuracy'),
                'test_accuracy': metrics.get('accuracy'),
                'test_precision': metrics.get('precision'),
                'test_recall': metrics.get('recall'),
                'test_f1': metrics.get('f1'),
                'created_at': datetime.now().isoformat()
            }

        except Exception as e:
            return {
                'task_id': task_id,
                'status': 'failed',
                'message': f'训练失败: {str(e)}'
            }


# 全局训练器
trainer = ModelTrainer()

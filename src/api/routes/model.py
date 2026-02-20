"""模型相关API"""
import os
from fastapi import APIRouter, HTTPException, BackgroundTasks
from typing import Dict, Any
import uuid

from src.core.schemas import TrainRequest, TrainResponse, ModelConfig, ModelType, TaskStatus, TaskInfo
from src.models.trainer import trainer
from src.models.factory import ModelFactory

router = APIRouter(prefix="/model", tags=["模型"])

# 任务存储
tasks: Dict[str, TaskInfo] = {}


def progress_callback(task_id: str, progress: float, message: str):
    """更新任务进度"""
    if task_id in tasks:
        tasks[task_id].progress = progress
        tasks[task_id].message = message
        tasks[task_id].status = TaskStatus.RUNNING if progress < 1 else TaskStatus.COMPLETED


@router.get("/types")
async def get_model_types():
    """获取支持的模型类型"""
    return {
        "types": ModelFactory.get_available_models(),
        "descriptions": {
            "lstm": "LSTM神经网络，适合时序预测",
            "transformer": "Transformer模型，适合复杂模式",
            "xgboost": "XGBoost，梯度提升树",
            "lightgbm": "LightGBM，高效梯度提升"
        }
    }


@router.post("/train", response_model=TrainResponse)
async def train_model(
    request: TrainRequest,
    background_tasks: BackgroundTasks
):
    """
    训练模型

    Args:
        request: 训练请求

    Returns:
        任务信息
    """
    task_id = str(uuid.uuid4())

    # 创建任务
    task_info = TaskInfo(
        task_id=task_id,
        status=TaskStatus.PENDING,
        progress=0,
        message="等待训练",
        created_at=None,  # 将在下面设置
        updated_at=None
    )
    tasks[task_id] = task_info

    # 在后台执行训练
    def train_task():
        def callback(progress: float, message: str):
            if task_id in tasks:
                tasks[task_id].progress = progress
                tasks[task_id].message = message
                tasks[task_id].status = TaskStatus.RUNNING

        from datetime import datetime
        tasks[task_id].created_at = datetime.now()
        tasks[task_id].updated_at = datetime.now()

        result = trainer.train(
            stock_code=request.code,
            start_date=request.start_date,
            end_date=request.end_date,
            model_config=request.config.dict(),
            progress_callback=callback
        )

        if task_id in tasks:
            if result['status'] == 'completed':
                tasks[task_id].status = TaskStatus.COMPLETED
                tasks[task_id].result = result
                tasks[task_id].message = "训练完成"
            else:
                tasks[task_id].status = TaskStatus.FAILED
                tasks[task_id].message = result.get('message', '训练失败')

            tasks[task_id].progress = 1.0
            tasks[task_id].updated_at = datetime.now()

    background_tasks.add_task(train_task)

    return TrainResponse(
        task_id=task_id,
        status=TaskStatus.PENDING,
        message="训练任务已提交"
    )


@router.get("/task/{task_id}")
async def get_task_status(task_id: str):
    """获取任务状态"""
    if task_id not in tasks:
        raise HTTPException(status_code=404, detail="任务不存在")

    task = tasks[task_id]

    return {
        "task_id": task.task_id,
        "status": task.status,
        "progress": task.progress,
        "message": task.message,
        "result": task.result
    }


@router.get("/list")
async def list_models():
    """列出已训练的模型"""
    models_dir = "models"
    if not os.path.exists(models_dir):
        return {"models": []}

    models = []
    for filename in os.listdir(models_dir):
        if filename.endswith('.pkl'):
            filepath = os.path.join(models_dir, filename)
            stat = os.stat(filepath)
            models.append({
                "name": filename,
                "path": filepath,
                "size": stat.st_size,
                "created": stat.st_ctime
            })

    return {"models": models}


@router.delete("/task/{task_id}")
async def delete_task(task_id: str):
    """删除任务记录"""
    if task_id in tasks:
        del tasks[task_id]
        return {"message": "任务已删除"}

    raise HTTPException(status_code=404, detail="任务不存在")

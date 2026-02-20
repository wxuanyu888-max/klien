import { useState, useEffect } from 'react'
import { Card, Form, Input, DatePicker, Select, Button, Progress, Space, Divider, Descriptions, Alert, message } from 'antd'
import axios from 'axios'
import dayjs from 'dayjs'

const { RangePicker } = DatePicker

interface ModelConfig {
  model_type: string
  lookback: number
  predict_days: number
  features: string[]
  hidden_size?: number
  num_layers?: number
  n_estimators?: number
  max_depth?: number
  epochs?: number
  batch_size?: number
  learning_rate: number
}

const ModelTrain = () => {
  const [form] = Form.useForm()
  const [loading, setLoading] = useState(false)
  const [taskId, setTaskId] = useState<string | null>(null)
  const [taskStatus, setTaskStatus] = useState<string>('pending')
  const [progress, setProgress] = useState(0)
  const [taskResult, setTaskResult] = useState<any>(null)
  const [modelTypes, setModelTypes] = useState<any>({})

  useEffect(() => {
    axios.get('/api/model/types').then(res => {
      setModelTypes(res.data.descriptions || {})
    })

    form.setFieldsValue({
      code: '000001',
      dateRange: [dayjs().subtract(3, 'year'), dayjs()],
      model_type: 'xgboost',
      lookback: 30,
      predict_days: 1,
      learning_rate: 0.001,
      n_estimators: 100,
      max_depth: 6
    })
  }, [])

  useEffect(() => {
    let interval: ReturnType<typeof setInterval>
    if (taskId) {
      interval = setInterval(async () => {
        try {
          const res = await axios.get(`/api/model/task/${taskId}`)
          const data = res.data
          setTaskStatus(data.status)
          setProgress(data.progress * 100)
          if (data.result) {
            setTaskResult(data.result)
          }
          if (data.status === 'completed' || data.status === 'failed') {
            clearInterval(interval)
            setLoading(false)
            if (data.status === 'completed') {
              message.success('模型训练完成！')
            } else {
              message.error(data.result?.message || '训练失败')
            }
          }
        } catch (error) {
          console.error(error)
        }
      }, 2000)
    }
    return () => clearInterval(interval)
  }, [taskId])

  const handleSubmit = async (values: any) => {
    setLoading(true)
    setTaskId(null)
    setTaskResult(null)
    setProgress(0)

    const [start_date, end_date] = values.dateRange

    const config: ModelConfig = {
      model_type: values.model_type,
      lookback: values.lookback,
      predict_days: values.predict_days,
      learning_rate: values.learning_rate,
      features: ['close', 'volume', 'ma5', 'ma10', 'ma20', 'ma30', 'macd', 'rsi6', 'rsi12']
    }

    if (values.model_type === 'xgboost' || values.model_type === 'lightgbm') {
      config.n_estimators = values.n_estimators
      config.max_depth = values.max_depth
    } else {
      config.hidden_size = values.hidden_size
      config.num_layers = values.num_layers
      config.epochs = values.epochs
    }

    try {
      const response = await axios.post('/api/model/train', {
        code: values.code,
        start_date: start_date.format('YYYY-MM-DD'),
        end_date: end_date.format('YYYY-MM-DD'),
        config: config
      })
      setTaskId(response.data.task_id)
      message.info('训练任务已提交')
    } catch (error: any) {
      message.error(error.response?.data?.detail || '提交训练任务失败')
      setLoading(false)
    }
  }

  return (
    <div className="page-container">
      <h1 className="page-title">模型训练</h1>

      <Form form={form} onFinish={handleSubmit} layout="vertical">
        <Card title="基础设置" size="small">
          <Space wrap>
            <Form.Item name="code" label="股票代码" rules={[{ required: true }]}>
              <Input placeholder="如: 000001" style={{ width: 120 }} />
            </Form.Item>
            <Form.Item name="dateRange" label="数据范围" rules={[{ required: true }]}>
              <RangePicker />
            </Form.Item>
            <Form.Item name="model_type" label="模型类型" rules={[{ required: true }]}>
              <Select style={{ width: 140 }}>
                {Object.keys(modelTypes).map(key => (
                  <Select.Option key={key} value={key}>{key.toUpperCase()}</Select.Option>
                ))}
              </Select>
            </Form.Item>
          </Space>
        </Card>

        <Card title="模型参数" size="small" style={{ marginTop: 16 }}>
          <Space wrap>
            <Form.Item name="lookback" label="回看天数" rules={[{ required: true }]}>
              <Input type="number" style={{ width: 80 }} />
            </Form.Item>
            <Form.Item name="predict_days" label="预测天数" rules={[{ required: true }]}>
              <Input type="number" style={{ width: 80 }} />
            </Form.Item>
            <Form.Item name="learning_rate" label="学习率" rules={[{ required: true }]}>
              <Input type="number" step="0.0001" style={{ width: 100 }} />
            </Form.Item>

            <Divider type="vertical" />

            <Form.Item noStyle shouldUpdate={(prev, curr) => prev.model_type !== curr.model_type}>
              {() => {
                const modelType = form.getFieldValue('model_type')
                if (modelType === 'xgboost' || modelType === 'lightgbm') {
                  return (
                    <>
                      <Form.Item name="n_estimators" label="树数量">
                        <Input type="number" style={{ width: 80 }} />
                      </Form.Item>
                      <Form.Item name="max_depth" label="最大深度">
                        <Input type="number" style={{ width: 80 }} />
                      </Form.Item>
                    </>
                  )
                } else {
                  return (
                    <>
                      <Form.Item name="hidden_size" label="隐藏层大小">
                        <Input type="number" style={{ width: 80 }} />
                      </Form.Item>
                      <Form.Item name="num_layers" label="层数">
                        <Input type="number" style={{ width: 80 }} />
                      </Form.Item>
                      <Form.Item name="epochs" label="轮数">
                        <Input type="number" style={{ width: 80 }} />
                      </Form.Item>
                    </>
                  )
                }
              }}
            </Form.Item>
          </Space>
        </Card>

        <Form.Item style={{ marginTop: 16 }}>
          <Button type="primary" htmlType="submit" loading={loading} size="large">
            开始训练
          </Button>
        </Form.Item>
      </Form>

      {taskId && (
        <Card title="训练进度" style={{ marginTop: 16 }}>
          <Progress percent={Math.round(progress)} status={taskStatus === 'failed' ? 'exception' : 'active'} />
          <p>状态: {taskStatus === 'running' ? '训练中' : taskStatus === 'completed' ? '完成' : taskStatus === 'failed' ? '失败' : '等待中'}</p>
        </Card>
      )}

      {taskResult && taskResult.status === 'completed' && (
        <Card title="训练结果" style={{ marginTop: 16 }}>
          <Descriptions bordered column={2}>
            <Descriptions.Item label="股票代码">{taskResult.stock_code}</Descriptions.Item>
            <Descriptions.Item label="股票名称">{taskResult.stock_name}</Descriptions.Item>
            <Descriptions.Item label="模型类型">{taskResult.model_path?.split('_')[1]}</Descriptions.Item>
            <Descriptions.Item label="训练样本">{taskResult.train_samples}</Descriptions.Item>
            <Descriptions.Item label="测试样本">{taskResult.test_samples}</Descriptions.Item>
            <Descriptions.Item label="训练准确率">{(taskResult.train_accuracy * 100).toFixed(2)}%</Descriptions.Item>
            <Descriptions.Item label="测试准确率">{taskResult.test_accuracy ? (taskResult.test_accuracy * 100).toFixed(2) + '%' : '-'}</Descriptions.Item>
            <Descriptions.Item label="精确率">{taskResult.test_precision ? (taskResult.test_precision * 100).toFixed(2) + '%' : '-'}</Descriptions.Item>
            <Descriptions.Item label="召回率">{taskResult.test_recall ? (taskResult.test_recall * 100).toFixed(2) + '%' : '-'}</Descriptions.Item>
            <Descriptions.Item label="F1分数">{taskResult.test_f1 ? (taskResult.test_f1 * 100).toFixed(2) + '%' : '-'}</Descriptions.Item>
          </Descriptions>
          <Alert
            message="模型保存成功"
            description={`模型路径: ${taskResult.model_path}`}
            type="success"
            showIcon
            style={{ marginTop: 16 }}
          />
        </Card>
      )}
    </div>
  )
}

export default ModelTrain

import { useState, useEffect } from 'react'
import { Card, Form, Input, DatePicker, InputNumber, Button, Space, Descriptions, message, Select } from 'antd'
import ReactECharts from 'echarts-for-react'
import axios from 'axios'
import dayjs from 'dayjs'

const { RangePicker } = DatePicker

interface BacktestResult {
  total_return: number
  annual_return: number
  sharpe_ratio: number
  max_drawdown: number
  win_rate: number
  trades: number
  equity_curve: Array<{ date: string; equity: number }>
  stock_name: string
  stock_code: string
  analysis?: any
}

const Backtest = () => {
  const [form] = Form.useForm()
  const [loading, setLoading] = useState(false)
  const [result, setResult] = useState<BacktestResult | null>(null)
  const [models, setModels] = useState<any[]>([])

  useEffect(() => {
    fetchModels()
    form.setFieldsValue({
      code: '000001',
      dateRange: [dayjs().subtract(1, 'year'), dayjs()],
      initial_capital: 100000,
      commission: 0.001
    })
  }, [])

  const fetchModels = async () => {
    try {
      const res = await axios.get('/api/model/list')
      setModels(res.data.models || [])
    } catch (error) {
      console.error(error)
    }
  }

  const handleSubmit = async (values: any) => {
    setLoading(true)
    setResult(null)

    const [start_date, end_date] = values.dateRange

    try {
      const response = await axios.post('/api/backtest/run', {
        model_path: values.model_path,
        code: values.code,
        start_date: start_date.format('YYYY-MM-DD'),
        end_date: end_date.format('YYYY-MM-DD'),
        initial_capital: values.initial_capital,
        commission: values.commission
      })
      setResult(response.data)
      message.success('回测完成')
    } catch (error: any) {
      message.error(error.response?.data?.detail || '回测失败')
    } finally {
      setLoading(false)
    }
  }

  const getEquityChartOption = () => {
    if (!result?.equity_curve?.length) return {}

    const initialCapital = form.getFieldValue('initial_capital') || 100000

    return {
      title: { text: '权益曲线' },
      tooltip: { trigger: 'axis' },
      xAxis: { type: 'category', data: result.equity_curve.map(d => d.date) },
      yAxis: { type: 'value', name: '资金' },
      series: [
        {
          type: 'line',
          data: result.equity_curve.map(d => d.equity),
          smooth: true,
          lineStyle: { width: 2 },
          itemStyle: { color: '#1890ff' },
          markLine: {
            data: [{ yAxis: initialCapital, name: '初始资金' }],
            lineStyle: { type: 'dashed', color: '#999' }
          }
        }
      ]
    }
  }

  return (
    <div className="page-container">
      <h1 className="page-title">回测</h1>

      <Form form={form} onFinish={handleSubmit} layout="vertical">
        <Card title="回测设置" size="small">
          <Space wrap>
            <Form.Item name="model_path" label="选择模型" rules={[{ required: true }]}>
              <Select style={{ width: 300 }} placeholder="请先训练模型">
                {models.map(m => (
                  <Select.Option key={m.path} value={m.path}>{m.name}</Select.Option>
                ))}
              </Select>
            </Form.Item>
            <Form.Item name="code" label="股票代码" rules={[{ required: true }]}>
              <Input placeholder="如: 000001" style={{ width: 120 }} />
            </Form.Item>
            <Form.Item name="dateRange" label="回测区间" rules={[{ required: true }]}>
              <RangePicker />
            </Form.Item>
            <Form.Item name="initial_capital" label="初始资金">
              <InputNumber style={{ width: 120 }} min={10000} />
            </Form.Item>
            <Form.Item name="commission" label="手续费率">
              <InputNumber style={{ width: 100 }} step="0.0001" min={0} max={0.01} />
            </Form.Item>
            <Form.Item>
              <Button type="primary" htmlType="submit" loading={loading}>
                开始回测
              </Button>
            </Form.Item>
          </Space>
        </Card>
      </Form>

      {result && (
        <>
          <Card title="回测结果" style={{ marginTop: 16 }}>
            <Descriptions bordered column={4}>
              <Descriptions.Item label="总收益率">
                <span style={{ color: result.total_return > 0 ? '#f5222d' : '#52c41a' }}>
                  {(result.total_return * 100).toFixed(2)}%
                </span>
              </Descriptions.Item>
              <Descriptions.Item label="年化收益率">
                <span style={{ color: result.annual_return > 0 ? '#f5222d' : '#52c41a' }}>
                  {(result.annual_return * 100).toFixed(2)}%
                </span>
              </Descriptions.Item>
              <Descriptions.Item label="夏普比率">{result.sharpe_ratio?.toFixed(2)}</Descriptions.Item>
              <Descriptions.Item label="最大回撤">
                <span style={{ color: '#f5222d' }}>{(result.max_drawdown * 100).toFixed(2)}%</span>
              </Descriptions.Item>
              <Descriptions.Item label="胜率">{(result.win_rate * 100).toFixed(2)}%</Descriptions.Item>
              <Descriptions.Item label="交易次数">{result.trades}</Descriptions.Item>
              <Descriptions.Item label="股票">{result.stock_name} ({result.stock_code})</Descriptions.Item>
            </Descriptions>
          </Card>

          <Card title="权益曲线" style={{ marginTop: 16 }}>
            <ReactECharts
              option={getEquityChartOption()}
              style={{ height: 400 }}
            />
          </Card>

          {result.analysis && (
            <Card title="详细分析" style={{ marginTop: 16 }}>
              <Descriptions bordered column={3}>
                <Descriptions.Item label="平均盈利">{(result.analysis.avg_win * 100).toFixed(2)}%</Descriptions.Item>
                <Descriptions.Item label="平均亏损">{(result.analysis.avg_loss * 100).toFixed(2)}%</Descriptions.Item>
                <Descriptions.Item label="盈亏比">{result.analysis.profit_loss_ratio?.toFixed(2)}</Descriptions.Item>
                <Descriptions.Item label="最大连续盈利">{result.analysis.max_consecutive_wins}次</Descriptions.Item>
                <Descriptions.Item label="最大连续亏损">{result.analysis.max_consecutive_losses}次</Descriptions.Item>
                <Descriptions.Item label="波动率">{(result.analysis.volatility * 100).toFixed(2)}%</Descriptions.Item>
              </Descriptions>
            </Card>
          )}
        </>
      )}
    </div>
  )
}

export default Backtest

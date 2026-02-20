import { useState, useEffect } from 'react'
import { Card, Form, Input, DatePicker, Select, Button, Table, message } from 'antd'
import ReactECharts from 'echarts-for-react'
import axios from 'axios'
import dayjs from 'dayjs'

const { RangePicker } = DatePicker

interface KLineData {
  date: string
  open: number
  high: number
  low: number
  close: number
  volume: number
}

const DataView = () => {
  const [form] = Form.useForm()
  const [loading, setLoading] = useState(false)
  const [klineData, setKlineData] = useState<KLineData[]>([])
  const [stockName, setStockName] = useState('')
  const [chartType, setChartType] = useState<'kline' | 'line'>('kline')

  const fetchData = async (values: any) => {
    setLoading(true)
    try {
      const [start_date, end_date] = values.dateRange
      const response = await axios.get(`/api/data/stock/${values.code}`, {
        params: {
          start_date: start_date.format('YYYY-MM-DD'),
          end_date: end_date.format('YYYY-MM-DD')
        }
      })
      setKlineData(response.data.data)
      setStockName(response.data.name)
      message.success(`成功获取 ${response.data.total} 条数据`)
    } catch (error: any) {
      message.error(error.response?.data?.detail || '获取数据失败')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    form.setFieldsValue({
      code: '000001',
      dateRange: [dayjs().subtract(1, 'year'), dayjs()]
    })
  }, [])

  const getChartOption = () => {
    if (!klineData.length) return {}

    if (chartType === 'kline') {
      return {
        title: { text: `${stockName} K线走势` },
        tooltip: { trigger: 'axis', axisPointer: { type: 'cross' } },
        xAxis: { type: 'category', data: klineData.map(d => d.date) },
        yAxis: { scale: true, position: 'right' },
        dataZoom: [{ type: 'inside', start: 50, end: 100 }],
        series: [
          {
            type: 'candlestick',
            name: 'K线',
            data: klineData.map(d => [d.open, d.close, d.low, d.high]),
            itemStyle: {
              color: '#ef232a',
              color0: '#14ca84',
              borderColor: '#ef232a',
              borderColor0: '#14ca84'
            }
          }
        ]
      }
    } else {
      return {
        title: { text: `${stockName} 收盘价走势` },
        tooltip: { trigger: 'axis' },
        xAxis: { type: 'category', data: klineData.map(d => d.date) },
        yAxis: { scale: true, position: 'right' },
        dataZoom: [{ type: 'inside', start: 50, end: 100 }],
        series: [
          {
            type: 'line',
            name: '收盘价',
            data: klineData.map(d => d.close),
            smooth: true,
            lineStyle: { width: 2 },
            itemStyle: { color: '#1890ff' }
          }
        ]
      }
    }
  }

  const columns = [
    { title: '日期', dataIndex: 'date', key: 'date', width: 120 },
    { title: '开盘', dataIndex: 'open', key: 'open', render: (v: number) => v?.toFixed(2) },
    { title: '收盘', dataIndex: 'close', key: 'close', render: (v: number) => v?.toFixed(2) },
    { title: '最高', dataIndex: 'high', key: 'high', render: (v: number) => v?.toFixed(2) },
    { title: '最低', dataIndex: 'low', key: 'low', render: (v: number) => v?.toFixed(2) },
    { title: '成交量', dataIndex: 'volume', key: 'volume', render: (v: number) => v?.toLocaleString() },
  ]

  return (
    <div className="page-container">
      <h1 className="page-title">数据查看</h1>

      <Card>
        <Form
          form={form}
          layout="inline"
          onFinish={fetchData}
          style={{ marginBottom: 16 }}
        >
          <Form.Item name="code" label="股票代码" rules={[{ required: true }]}>
            <Input placeholder="如: 000001" style={{ width: 120 }} />
          </Form.Item>
          <Form.Item name="dateRange" label="日期范围" rules={[{ required: true }]}>
            <RangePicker />
          </Form.Item>
          <Form.Item name="chartType" label="图表类型" initialValue="kline">
            <Select style={{ width: 100 }} onChange={(v) => setChartType(v)}>
              <Select.Option value="kline">K线</Select.Option>
              <Select.Option value="line">折线</Select.Option>
            </Select>
          </Form.Item>
          <Form.Item>
            <Button type="primary" htmlType="submit" loading={loading}>
              查询
            </Button>
          </Form.Item>
        </Form>

        {klineData.length > 0 && (
          <ReactECharts
            option={getChartOption()}
            style={{ height: 500, marginBottom: 16 }}
          />
        )}

        <Table
          dataSource={klineData}
          columns={columns}
          rowKey="date"
          pagination={{ pageSize: 10 }}
          size="small"
          loading={loading}
        />
      </Card>
    </div>
  )
}

export default DataView

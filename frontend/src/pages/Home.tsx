import { Card, Row, Col, Statistic, Typography } from 'antd'
import { LineChartOutlined, ExperimentOutlined, PlayCircleOutlined } from '@ant-design/icons'
import { useNavigate } from 'react-router-dom'

const { Title, Paragraph } = Typography

const Home = () => {
  const navigate = useNavigate()

  const features = [
    {
      title: '数据查看',
      description: '查看股票/指数的历史K线数据和技术指标',
      icon: <LineChartOutlined style={{ fontSize: 48, color: '#1890ff' }} />,
      path: '/data'
    },
    {
      title: '模型训练',
      description: '使用机器学习/深度学习模型训练K线预测模型',
      icon: <ExperimentOutlined style={{ fontSize: 48, color: '#52c41a' }} />,
      path: '/train'
    },
    {
      title: '回测',
      description: '对训练好的模型进行历史回测，评估策略效果',
      icon: <PlayCircleOutlined style={{ fontSize: 48, color: '#faad14' }} />,
      path: '/backtest'
    }
  ]

  return (
    <div className="page-container">
      <div style={{ textAlign: 'center', marginBottom: 48 }}>
        <Title level={2}>欢迎使用K线预测平台</Title>
        <Paragraph style={{ fontSize: 16, color: '#666' }}>
          基于机器学习和深度学习的股票K线预测模型训练与回测平台
        </Paragraph>
      </div>

      <Row gutter={[24, 24]}>
        {features.map((feature, index) => (
          <Col xs={24} md={8} key={index}>
            <Card
              hoverable
              style={{ height: '100%', textAlign: 'center', cursor: 'pointer' }}
              onClick={() => navigate(feature.path)}
            >
              <div style={{ padding: '24px 0' }}>
                {feature.icon}
                <Title level={4} style={{ marginTop: 16 }}>{feature.title}</Title>
                <Paragraph type="secondary">{feature.description}</Paragraph>
              </div>
            </Card>
          </Col>
        ))}
      </Row>

      <Card style={{ marginTop: 24 }}>
        <Title level={4}>支持的模型</Title>
        <Row gutter={[16, 16]} style={{ marginTop: 16 }}>
          <Col xs={12} md={6}>
            <Statistic title="LSTM" value="长短期记忆网络" />
          </Col>
          <Col xs={12} md={6}>
            <Statistic title="Transformer" value="Transformer模型" />
          </Col>
          <Col xs={12} md={6}>
            <Statistic title="XGBoost" value="梯度提升树" />
          </Col>
          <Col xs={12} md={6}>
            <Statistic title="LightGBM" value="轻量级梯度提升" />
          </Col>
        </Row>
      </Card>

      <Card style={{ marginTop: 24 }}>
        <Title level={4}>快速开始</Title>
        <Paragraph>
          1. 进入<strong>数据查看</strong>页面，查看股票的K线数据和技术指标<br/>
          2. 进入<strong>模型训练</strong>页面，选择模型类型和参数，训练预测模型<br/>
          3. 进入<strong>回测</strong>页面，使用训练好的模型进行历史回测
        </Paragraph>
      </Card>
    </div>
  )
}

export default Home

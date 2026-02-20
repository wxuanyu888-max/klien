import { Routes, Route, Navigate } from 'react-router-dom'
import { Layout, Menu } from 'antd'
import {
  LineChartOutlined,
  ExperimentOutlined,
  PlayCircleOutlined,
  HomeOutlined
} from '@ant-design/icons'
import { useNavigate, useLocation } from 'react-router-dom'
import Home from './pages/Home'
import DataView from './pages/DataView'
import ModelTrain from './pages/ModelTrain'
import Backtest from './pages/Backtest'

const { Header, Content, Sider } = Layout

function App() {
  const navigate = useNavigate()
  const location = useLocation()

  const menuItems = [
    { key: '/', icon: <HomeOutlined />, label: '首页' },
    { key: '/data', icon: <LineChartOutlined />, label: '数据查看' },
    { key: '/train', icon: <ExperimentOutlined />, label: '模型训练' },
    { key: '/backtest', icon: <PlayCircleOutlined />, label: '回测' },
  ]

  return (
    <Layout style={{ minHeight: '100vh' }}>
      <Header style={{ background: '#001529', padding: '0 24px', display: 'flex', alignItems: 'center' }}>
        <div style={{ color: '#fff', fontSize: '20px', fontWeight: 'bold' }}>
          K线预测平台
        </div>
      </Header>
      <Layout>
        <Sider width={200} style={{ background: '#fff' }}>
          <Menu
            mode="inline"
            selectedKeys={[location.pathname]}
            style={{ height: '100%', borderRight: 0 }}
            items={menuItems}
            onClick={({ key }) => navigate(key)}
          />
        </Sider>
        <Layout style={{ padding: '0' }}>
          <Content style={{ background: '#f5f5f5', minHeight: '100vh' }}>
            <Routes>
              <Route path="/" element={<Home />} />
              <Route path="/data" element={<DataView />} />
              <Route path="/train" element={<ModelTrain />} />
              <Route path="/backtest" element={<Backtest />} />
              <Route path="*" element={<Navigate to="/" replace />} />
            </Routes>
          </Content>
        </Layout>
      </Layout>
    </Layout>
  )
}

export default App

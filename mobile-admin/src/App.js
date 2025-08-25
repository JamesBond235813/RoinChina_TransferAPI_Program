import React from 'react';
import { TabBar } from 'antd-mobile';
import { AppOutline, UserOutline, FileOutline } from 'antd-mobile-icons';
import Dashboard from './pages/Dashboard';
import Customers from './pages/Customers';
import Settlements from './pages/Settlements';

function App() {
  const [activeKey, setActiveKey] = React.useState('dashboard');
  return (
    <TabBar activeKey={activeKey} onChange={setActiveKey}>
      <TabBar.Item key="dashboard" icon={<AppOutline />} title="统计">
        <Dashboard />
      </TabBar.Item>
      <TabBar.Item key="customers" icon={<UserOutline />} title="客户">
        <Customers />
      </TabBar.Item>
      <TabBar.Item key="settlements" icon={<FileOutline />} title="结算">
        <Settlements />
      </TabBar.Item>
    </TabBar>
  );
}

export default App;

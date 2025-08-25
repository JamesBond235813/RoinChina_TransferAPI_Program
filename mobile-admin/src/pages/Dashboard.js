import React, { useEffect, useState } from 'react';
import { Card, Toast } from 'antd-mobile';
import axios from 'axios';

function Dashboard() {
  const [summary, setSummary] = useState({ total_count: 0, total_amount: 0 });
  useEffect(() => {
    axios.get('/api/v1/dashboard/summary').then(res => {
      setSummary(res.data);
    }).catch(() => {
      Toast.show({ content: '统计数据获取失败', position: 'bottom' });
    });
  }, []);
  return (
    <div style={{ padding: 12 }}>
      <Card title="分发统计">
        <div>分发总量：{summary.total_count}</div>
        <div>结算总金额：{summary.total_amount}</div>
      </Card>
    </div>
  );
}
export default Dashboard;

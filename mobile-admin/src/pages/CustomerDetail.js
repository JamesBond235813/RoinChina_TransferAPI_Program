import React, { useEffect, useState } from 'react';
import { Card, List, Toast } from 'antd-mobile';
import axios from 'axios';

function CustomerDetail({ customerId }) {
  const [customer, setCustomer] = useState(null);
  const [settlements, setSettlements] = useState([]);
  useEffect(() => {
    axios.get(`/api/v1/customers`).then(res => {
      const found = res.data.find(c => c.id === customerId);
      setCustomer(found);
    });
    axios.get(`/api/v1/settlements?customer_id=${customerId}`).then(res => {
      setSettlements(res.data);
    }).catch(() => {
      Toast.show({ content: '结算单获取失败', position: 'bottom' });
    });
  }, [customerId]);
  if (!customer) return <div>加载中...</div>;
  return (
    <div style={{ padding: 12 }}>
      <Card title="客户信息">
        <div>名称：{customer.name}</div>
        <div>状态：{customer.status}</div>
        <div>回调地址：{customer.callback_url}</div>
      </Card>
      <List header="结算单">
        {settlements.map(item => (
          <List.Item key={item.id}>
            金额: {item.total_amount} | 状态: {item.status}
          </List.Item>
        ))}
      </List>
    </div>
  );
}
export default CustomerDetail;

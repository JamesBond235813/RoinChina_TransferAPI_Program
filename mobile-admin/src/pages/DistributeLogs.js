import React, { useEffect, useState } from 'react';
import { List, Toast } from 'antd-mobile';
import axios from 'axios';

function DistributeLogs({ customerId }) {
  const [logs, setLogs] = useState([]);
  useEffect(() => {
    axios.get(`/api/v1/distribute/logs?customer_id=${customerId || ''}`).then(res => {
      setLogs(res.data);
    }).catch(() => {
      Toast.show({ content: '分发日志获取失败', position: 'bottom' });
    });
  }, [customerId]);
  return (
    <List header="分发日志">
      {logs.map(item => (
        <List.Item key={item.id}>
          数据ID: {item.data_id} | 状态: {item.status} | 价格: {item.price}
        </List.Item>
      ))}
    </List>
  );
}
export default DistributeLogs;

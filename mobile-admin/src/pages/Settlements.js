import React, { useEffect, useState } from 'react';
import { List, Toast } from 'antd-mobile';
import axios from 'axios';

function Settlements() {
  const [list, setList] = useState([]);
  useEffect(() => {
    axios.get('/api/v1/settlements').then(res => {
      setList(res.data);
    }).catch(() => {
      Toast.show({ content: '结算单获取失败', position: 'bottom' });
    });
  }, []);
  return (
    <List header="结算单">
      {list.map(item => (
        <List.Item key={item.id}>
          客户ID: {item.customer_id} | 金额: {item.total_amount} | 状态: {item.status}
        </List.Item>
      ))}
    </List>
  );
}
export default Settlements;

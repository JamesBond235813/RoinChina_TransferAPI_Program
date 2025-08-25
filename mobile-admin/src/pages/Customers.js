import React, { useEffect, useState } from 'react';
import { List, Toast } from 'antd-mobile';
import axios from 'axios';

function Customers() {
  const [list, setList] = useState([]);
  useEffect(() => {
  axios.get('/api/manage/customers').then(res => {
      setList(res.data);
    }).catch(() => {
      Toast.show({ content: '客户数据获取失败', position: 'bottom' });
    });
  }, []);
  return (
    <List header="客户列表">
      {list.map(item => (
        <List.Item key={item.id}>{item.name}（{item.status}）</List.Item>
      ))}
    </List>
  );
}
export default Customers;

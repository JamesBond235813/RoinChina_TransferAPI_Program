import React, { useEffect, useState } from 'react';
import { List, Card, InfiniteScroll, DotLoading } from 'antd-mobile';
import axios from 'axios';
import { handleApiError } from '../components/ErrorHandler';

const PAGE_SIZE = 20;

const DataRecords = () => {
  const [list, setList] = useState([]);
  const [loading, setLoading] = useState(false);
  const [hasMore, setHasMore] = useState(true);
  const [currentPage, setCurrentPage] = useState(0);

  const loadData = async (page = 0) => {
    try {
      setLoading(true);
      const skip = page * PAGE_SIZE;
      const response = await axios.get(`/api/v1/data/list?skip=${skip}&limit=${PAGE_SIZE}`);
      const newData = response.data || [];
      
      if (page === 0) {
        setList(newData);
      } else {
        setList(list => [...list, ...newData]);
      }
      
      setHasMore(newData.length === PAGE_SIZE);
      setCurrentPage(page);
    } catch (error) {
      handleApiError(error, () => loadData(page));
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadData();
  }, []);
  return (
    <div>
      <h3>推送数据列表</h3>
      <List>
        {list.map(item => (
          <List.Item key={item.id}>
            <Card title={item.name || '无姓名'}>
              <div>手机号：{item.mobile}</div>
              <div>车牌号：{item.plate_no}</div>
              <div>省份：{item.province}</div>
              <div>城市：{item.city}</div>
              <div>状态：{item.status}</div>
              <div>入库时间：{item.received_at}</div>
              <div>业务详情：{item.data_json ? JSON.stringify(item.data_json) : '无'}</div>
              <div>request_id：{item.request_id}</div>
            </Card>
          </List.Item>
        ))}
      </List>
      <InfiniteScroll
        loadMore={async () => {
          await loadData(currentPage + 1);
        }}
        hasMore={hasMore}
      >
        {loading ? (
          <div style={{ textAlign: 'center', padding: '12px' }}>
            <span>加载中</span>
            <DotLoading />
          </div>
        ) : null}
      </InfiniteScroll>
    </div>
  );
};

export default DataRecords;

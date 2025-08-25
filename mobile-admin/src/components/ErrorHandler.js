import { Toast } from 'antd-mobile';

export const handleApiError = (error, retryFn = null) => {
  const errorMessage = error.response?.data?.detail || error.message || '操作失败';
  
  Toast.show({
    content: (
      <div>
        <div>{errorMessage}</div>
        {retryFn && (
          <button
            onClick={() => {
              Toast.clear();
              retryFn();
            }}
            style={{ 
              marginTop: '8px',
              padding: '4px 12px',
              backgroundColor: '#fff',
              border: '1px solid #ddd',
              borderRadius: '4px'
            }}
          >
            重试
          </button>
        )}
      </div>
    ),
    position: 'bottom',
    duration: retryFn ? 5000 : 3000,
  });
};

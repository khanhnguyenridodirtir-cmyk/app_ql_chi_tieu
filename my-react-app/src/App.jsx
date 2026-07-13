import React, { useState } from 'react';

function App() {
  const [decimal, setDecimal] = useState('');
  const [binary, setBinary] = useState('');

  const handleConvert = (e) => {
    e.preventDefault();
    const num = parseInt(decimal, 10);

    if (isNaN(num)) {
      alert('Vui lòng nhập một số thập phân hợp lệ!');
      return;
    }

    setBinary(num.toString(2));
  };

  return (
    // bg-slate-100: Màu nền xám nhạt | h-screen: Full chiều cao màn hình | flex...: Căn giữa mọi thứ
    <div className="flex justify-center items-center h-screen bg-slate-100 font-sans">
      
      {/* bg-white: Nền trắng | p-8: Khoảng đệm dày | rounded-2xl: Bo góc siêu mượt | shadow-xl: Đổ bóng xịn sò */}
      <div className="bg-white p-8 rounded-2xl shadow-xl w-full max-w-sm text-center">
        
        <h2 className="text-xl font-bold text-slate-800 mb-6">
          Chuyển Đổi Thập Phân → Nhị Phân
        </h2>
        
        <form onSubmit={handleConvert} className="flex flex-col gap-4 text-left">
          <div>
            <label className="block text-sm font-semibold text-slate-600 mb-2">
              Nhập số thập phân:
            </label>
            {/* border: Tạo viền | focus:ring-2...: Khi click vào ô sẽ có viền xanh sáng lên cực đẹp */}
            <input 
              type="number" 
              placeholder="Ví dụ: 10, 25, 100..."
              value={decimal}
              onChange={(e) => setDecimal(e.target.value)}
              className="w-full p-3 border border-slate-300 rounded-lg text-lg focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
            />
          </div>
          
          {/* bg-blue-600: Nút màu xanh | hover:bg-blue-700: Rê chuột vào sẽ đậm màu lên | transition: Hiệu ứng mượt */}
          <button 
            type="submit" 
            className="w-full p-3 bg-blue-600 hover:bg-blue-700 text-white font-bold rounded-lg transition duration-200 shadow-md"
          >
            Chuyển đổi
          </button>
        </form>

        {/* Nơi hiển thị kết quả */}
        {binary && (
          <div className="mt-6 p-4 bg-blue-50 border border-blue-200 rounded-xl animate-fade-in">
            <p className="text-sm font-medium text-blue-700">Kết quả nhị phân:</p>
            <div className="text-3xl font-extrabold text-blue-600 tracking-wider mt-2 break-all">
              {binary}
            </div>
          </div>
        )}
      </div>
    </div>
  );
}

export default App;
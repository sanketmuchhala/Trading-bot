import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts';
import { Activity, Settings, TrendingUp, DollarSign, History } from 'lucide-react';

export default function App() {
  const [data, setData] = useState(null);
  const [chartData, setChartData] = useState([]);
  const [loading, setLoading] = useState(true);
  const [showSettings, setShowSettings] = useState(false);

  useEffect(() => {
    fetchData();
    const interval = setInterval(fetchData, 5000); // Poll every 5s
    return () => clearInterval(interval);
  }, []);

  const fetchData = async () => {
    try {
      const res = await axios.get('/api/dashboard');
      setData(res.data);
      if (res.data.settings) {
         fetchChartData(res.data.settings.symbol);
      }
      setLoading(false);
    } catch (error) {
      console.error("Error fetching data", error);
      setLoading(false); // Ensure loading state is cleared even on error
    }
  };

  const fetchChartData = async (symbol) => {
    try {
      const res = await axios.get(`/api/chart/${symbol}`);
      setChartData(res.data);
    } catch (error) {
      console.error("Error fetching chart", error);
    }
  };

  const updateSettings = async (e) => {
    e.preventDefault();
    const formData = new FormData(e.target);
    const updatedSettings = Object.fromEntries(formData.entries());

    // Convert types
    updatedSettings.bot_active = updatedSettings.bot_active === 'on';
    updatedSettings.trade_amount = parseFloat(updatedSettings.trade_amount);
    updatedSettings.rsi_period = parseInt(updatedSettings.rsi_period);
    updatedSettings.rsi_overbought = parseInt(updatedSettings.rsi_overbought);
    updatedSettings.rsi_oversold = parseInt(updatedSettings.rsi_oversold);
    updatedSettings.sma_fast = parseInt(updatedSettings.sma_fast);
    updatedSettings.sma_slow = parseInt(updatedSettings.sma_slow);
    updatedSettings.bollinger_period = parseInt(updatedSettings.bollinger_period);
    updatedSettings.bollinger_std = parseFloat(updatedSettings.bollinger_std);

    try {
      await axios.put('/api/settings', updatedSettings);
      setShowSettings(false);
      fetchData();
    } catch (error) {
      console.error("Error updating settings", error);
    }
  };

  if (loading) return <div className="flex items-center justify-center h-screen text-xl text-gray-500">Loading State of the Art Trading Bot...</div>;

  return (
    <div className="min-h-screen bg-gray-900 text-gray-100 font-sans p-6">
      <header className="flex justify-between items-center mb-8">
        <div className="flex items-center space-x-3">
          <Activity className="text-green-500 w-8 h-8" />
          <h1 className="text-3xl font-bold bg-clip-text text-transparent bg-gradient-to-r from-green-400 to-blue-500">AlgoTrader Pro</h1>
        </div>
        <div className="flex space-x-4">
          <div className="px-4 py-2 bg-gray-800 rounded-lg flex items-center space-x-2 border border-gray-700">
            <DollarSign className="w-5 h-5 text-yellow-500" />
            <span className="font-semibold text-xl text-white">${data.account.balance.toFixed(2)}</span>
            <span className="text-xs text-gray-400 ml-2">Paper Money</span>
          </div>
          <button onClick={() => setShowSettings(!showSettings)} className="px-4 py-2 bg-blue-600 hover:bg-blue-700 rounded-lg flex items-center space-x-2 transition-colors">
            <Settings className="w-5 h-5" />
            <span>Settings</span>
          </button>
        </div>
      </header>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">

        {/* Main Chart Area */}
        <div className="lg:col-span-2 space-y-6">
          <div className="bg-gray-800 p-6 rounded-xl border border-gray-700 shadow-xl">
            <div className="flex justify-between items-center mb-6">
              <h2 className="text-xl font-semibold flex items-center space-x-2">
                <TrendingUp className="text-blue-400 w-5 h-5" />
                <span>Live Chart: {data.settings.symbol}</span>
              </h2>
              <div className="flex items-center space-x-2">
                 <span className={`px-3 py-1 rounded-full text-xs font-bold ${data.settings.bot_active ? 'bg-green-500/20 text-green-400' : 'bg-red-500/20 text-red-400'}`}>
                    Bot: {data.settings.bot_active ? 'ACTIVE' : 'INACTIVE'}
                 </span>
                 <span className="px-3 py-1 rounded-full text-xs font-bold bg-gray-700 text-gray-300">
                    Strategy: {data.settings.strategy.toUpperCase()}
                 </span>
              </div>
            </div>
            <div className="h-[400px]">
              <ResponsiveContainer width="100%" height="100%">
                <LineChart data={chartData}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#374151" />
                  <XAxis dataKey="date" stroke="#9CA3AF" tick={{fill: '#9CA3AF', fontSize: 12}} />
                  <YAxis domain={['auto', 'auto']} stroke="#9CA3AF" tick={{fill: '#9CA3AF'}} />
                  <Tooltip
                    contentStyle={{ backgroundColor: '#1F2937', border: '1px solid #374151' }}
                    itemStyle={{ color: '#10B981' }}
                  />
                  <Line type="monotone" dataKey="price" stroke="#10B981" strokeWidth={2} dot={false} />
                </LineChart>
              </ResponsiveContainer>
            </div>
          </div>

          {/* Active Positions */}
          <div className="bg-gray-800 p-6 rounded-xl border border-gray-700 shadow-xl">
             <h2 className="text-xl font-semibold mb-4">Active Positions</h2>
             {data.positions.length === 0 ? (
               <p className="text-gray-400 text-sm">No active positions.</p>
             ) : (
               <div className="overflow-x-auto">
                 <table className="w-full text-left border-collapse">
                    <thead>
                      <tr className="border-b border-gray-700 text-gray-400 text-sm">
                        <th className="pb-2 font-medium">Symbol</th>
                        <th className="pb-2 font-medium">Shares</th>
                        <th className="pb-2 font-medium">Entry Price</th>
                        <th className="pb-2 font-medium">Current Price</th>
                        <th className="pb-2 font-medium">Unrealized P&L</th>
                      </tr>
                    </thead>
                    <tbody>
                      {data.positions.map((p) => {
                        const pnl = (p.current_price - p.entry_price) * p.shares;
                        return (
                        <tr key={p.id} className="border-b border-gray-700/50">
                          <td className="py-3 font-semibold">{p.symbol}</td>
                          <td className="py-3">{p.shares.toFixed(4)}</td>
                          <td className="py-3">${p.entry_price.toFixed(2)}</td>
                          <td className="py-3">${p.current_price.toFixed(2)}</td>
                          <td className={`py-3 font-bold ${pnl >= 0 ? 'text-green-500' : 'text-red-500'}`}>
                            ${pnl.toFixed(2)}
                          </td>
                        </tr>
                      )})}
                    </tbody>
                 </table>
               </div>
             )}
          </div>
        </div>

        {/* Sidebar */}
        <div className="space-y-6">

           {/* Settings Panel */}
           {showSettings && (
             <div className="bg-gray-800 p-6 rounded-xl border border-gray-700 shadow-xl animate-in fade-in slide-in-from-top-4">
                <h2 className="text-xl font-semibold mb-4 flex items-center space-x-2">
                  <Settings className="w-5 h-5 text-gray-400" />
                  <span>Bot Settings</span>
                </h2>
                <form onSubmit={updateSettings} className="space-y-4 text-sm">

                   <div>
                     <label className="block text-gray-400 mb-1">Trading Symbol</label>
                     <input name="symbol" defaultValue={data.settings.symbol} className="w-full bg-gray-900 border border-gray-700 rounded px-3 py-2 text-white" />
                     <p className="text-xs text-gray-500 mt-1">e.g. AAPL, TSLA, RELIANCE.NS</p>
                   </div>

                   <div>
                     <label className="block text-gray-400 mb-1">Strategy</label>
                     <select name="strategy" defaultValue={data.settings.strategy} className="w-full bg-gray-900 border border-gray-700 rounded px-3 py-2 text-white">
                        <option value="rsi">RSI</option>
                        <option value="sma_crossover">Moving Average Crossover</option>
                        <option value="mean_reversion">Mean Reversion (Bollinger)</option>
                     </select>
                   </div>

                   <div>
                     <label className="block text-gray-400 mb-1">Trade Amount ($)</label>
                     <input type="number" step="0.01" name="trade_amount" defaultValue={data.settings.trade_amount} className="w-full bg-gray-900 border border-gray-700 rounded px-3 py-2 text-white" />
                   </div>

                   <div className="p-4 bg-gray-900 rounded-lg border border-gray-800 space-y-3">
                      <h3 className="font-semibold text-gray-300">Strategy Tuning</h3>
                      <div className="grid grid-cols-2 gap-2">
                         <div>
                           <label className="block text-gray-500 text-xs">RSI Period</label>
                           <input type="number" name="rsi_period" defaultValue={data.settings.rsi_period} className="w-full bg-gray-800 border border-gray-700 rounded px-2 py-1 text-white text-xs" />
                         </div>
                         <div>
                           <label className="block text-gray-500 text-xs">RSI Overbought</label>
                           <input type="number" name="rsi_overbought" defaultValue={data.settings.rsi_overbought} className="w-full bg-gray-800 border border-gray-700 rounded px-2 py-1 text-white text-xs" />
                         </div>
                         <div>
                           <label className="block text-gray-500 text-xs">RSI Oversold</label>
                           <input type="number" name="rsi_oversold" defaultValue={data.settings.rsi_oversold} className="w-full bg-gray-800 border border-gray-700 rounded px-2 py-1 text-white text-xs" />
                         </div>
                         <div>
                           <label className="block text-gray-500 text-xs">SMA Fast</label>
                           <input type="number" name="sma_fast" defaultValue={data.settings.sma_fast} className="w-full bg-gray-800 border border-gray-700 rounded px-2 py-1 text-white text-xs" />
                         </div>
                         <div>
                           <label className="block text-gray-500 text-xs">SMA Slow</label>
                           <input type="number" name="sma_slow" defaultValue={data.settings.sma_slow} className="w-full bg-gray-800 border border-gray-700 rounded px-2 py-1 text-white text-xs" />
                         </div>
                         <div>
                           <label className="block text-gray-500 text-xs">Bollinger Period</label>
                           <input type="number" name="bollinger_period" defaultValue={data.settings.bollinger_period} className="w-full bg-gray-800 border border-gray-700 rounded px-2 py-1 text-white text-xs" />
                         </div>
                      </div>
                   </div>

                   <div className="flex items-center space-x-2 pt-2">
                     <input type="checkbox" name="bot_active" id="bot_active" defaultChecked={data.settings.bot_active} className="w-4 h-4 text-blue-600 bg-gray-800 border-gray-700 rounded focus:ring-blue-500 focus:ring-2" />
                     <label htmlFor="bot_active" className="text-gray-300 font-medium">Activate Trading Bot</label>
                   </div>

                   <button type="submit" className="w-full py-2 bg-green-600 hover:bg-green-700 rounded-lg font-semibold transition-colors mt-4">
                     Save Settings
                   </button>
                </form>
             </div>
           )}

           {/* Trade History */}
           <div className="bg-gray-800 p-6 rounded-xl border border-gray-700 shadow-xl flex-1">
              <h2 className="text-xl font-semibold mb-4 flex items-center space-x-2">
                <History className="w-5 h-5 text-gray-400" />
                <span>Trade History</span>
              </h2>
              {data.history.length === 0 ? (
                <p className="text-gray-400 text-sm">No trades executed yet.</p>
              ) : (
                <div className="space-y-3 max-h-[500px] overflow-y-auto pr-2 custom-scrollbar">
                   {data.history.map(trade => (
                     <div key={trade.id} className="bg-gray-900 p-3 rounded-lg border border-gray-700">
                        <div className="flex justify-between items-center mb-1">
                           <span className={`font-bold text-sm ${trade.action === 'BUY' ? 'text-green-400' : 'text-red-400'}`}>
                             {trade.action} {trade.symbol}
                           </span>
                           <span className="text-xs text-gray-500">{new Date(trade.timestamp).toLocaleString()}</span>
                        </div>
                        <div className="flex justify-between text-xs text-gray-400">
                           <span>{trade.shares.toFixed(4)} @ ${trade.price.toFixed(2)}</span>
                           <span>{trade.strategy}</span>
                        </div>
                        {trade.pnl !== null && (
                           <div className={`text-xs font-semibold text-right mt-1 ${trade.pnl >= 0 ? 'text-green-500' : 'text-red-500'}`}>
                              P&L: ${trade.pnl.toFixed(2)}
                           </div>
                        )}
                     </div>
                   ))}
                </div>
              )}
           </div>

        </div>
      </div>
    </div>
  );
}

import React, { useEffect, useState } from "react";
import { Line } from "react-chartjs-2";
import { Chart as ChartJS, CategoryScale, LinearScale, PointElement, LineElement, Title, Tooltip, Legend } from "chart.js";
import { useAuth } from "@/contexts/AuthContext";
import adminAPI from "@/services/adminAPI";

ChartJS.register(CategoryScale, LinearScale, PointElement, LineElement, Title, Tooltip, Legend);

function AdminReports() {
  const { token } = useAuth();
  const [reportType, setReportType] = useState("revenue");
  const [startDate, setStartDate] = useState("");
  const [endDate, setEndDate] = useState("");
  const [reportData, setReportData] = useState({});
  const [summary, setSummary] = useState({});
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  // Format date to YYYY-MM-DD
  const formatDate = (date) => {
    return date.toISOString().split("T")[0];
  };

  // Set default dates on mount
  useEffect(() => {
    const end = new Date();
    const start = new Date();
    start.setDate(end.getDate() - 30);
    setStartDate(formatDate(start));
    setEndDate(formatDate(end));
  }, []);

  // Automatically fetch report when dates or type change
  useEffect(() => {
    if (startDate && endDate) {
      generateReport();
    }
  }, [startDate, endDate, reportType]);

  const generateReport = async () => {
    setLoading(true);
    setError("");
    try {
      const data = await adminAPI.getReports(reportType, startDate, endDate, token);
      setReportData(data.data);
      setSummary(data.summary || {});
    } catch (err) {
      console.error("Error fetching report:", err);
      setError("Failed to generate report. Please try again.");
    } finally {
      setLoading(false);
    }
  };

  const prepareChartData = () => {
    if (!reportData) return null;

    let labels = [];
    let values = [];

    if (reportType === "revenue" && Array.isArray(reportData.data)) {
      labels = reportData.data.map(item => item.date);
      values = reportData.data.map(item => item.total_revenue);
    } else if (reportType === "refunds" && Array.isArray(reportData.data)) {
      labels = reportData.data.map(item => item.date);
      values = reportData.data.map(item => item.total_refunds);
    } else if (reportType === "chat" && Array.isArray(reportData.messages)) {
      labels = reportData.messages.map(item => item.date);
      values = reportData.messages.map(item => item.total_messages);
    }

    return {
      labels,
      datasets: [
        {
          label: reportType === "revenue" ? "Total Revenue" :
                 reportType === "refunds" ? "Total Refunds" : "Messages Sent",
          data: values,
          borderColor: "rgb(75, 192, 192)",
          backgroundColor: "rgba(75, 192, 192, 0.2)",
        }
      ]
    };
  };

  return (
    <div className="p-6">
      <h2 className="text-3xl font-bold mb-6">Admin Reports</h2>

      {/* Filters */}
      <div className="flex flex-wrap gap-4 mb-6">
        <select value={reportType} onChange={(e) => setReportType(e.target.value)} className="border p-2 rounded">
          <option value="revenue">Revenue</option>
          <option value="refunds">Refunds</option>
          <option value="chat">Chat Activity</option>
        </select>
        <input type="date" value={startDate} onChange={(e) => setStartDate(e.target.value)} className="border p-2 rounded" />
        <input type="date" value={endDate} onChange={(e) => setEndDate(e.target.value)} className="border p-2 rounded" />
        <button onClick={generateReport} className="bg-blue-600 text-white px-4 py-2 rounded hover:bg-blue-700">Generate</button>
      </div>

      {error && <p className="text-red-600 mb-4">{error}</p>}
      {loading ? <p>Loading...</p> : (
        <>
          {/* Summary */}
          <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-6">
            {reportType === "revenue" && (
              <>
                <div className="bg-white p-4 rounded shadow">
                  <h3 className="text-lg font-semibold">Total Revenue</h3>
                  <p className="text-2xl font-bold">${summary.total_revenue?.toFixed(2) ?? "0.00"}</p>
                </div>
                <div className="bg-white p-4 rounded shadow">
                  <h3 className="text-lg font-semibold">Unique Customers</h3>
                  <p className="text-2xl font-bold">{summary.unique_customers ?? 0}</p>
                </div>
              </>
            )}

            {reportType === "refunds" && (
              <>
                <div className="bg-white p-4 rounded shadow">
                  <h3 className="text-lg font-semibold">Total Refunds</h3>
                  <p className="text-2xl font-bold">${summary.total_refunds?.toFixed(2) ?? "0.00"}</p>
                </div>
                <div className="bg-white p-4 rounded shadow">
                  <h3 className="text-lg font-semibold">Refund Count</h3>
                  <p className="text-2xl font-bold">{summary.refund_count ?? 0}</p>
                </div>
              </>
            )}

            {reportType === "chat" && (
              <>
                <div className="bg-white p-4 rounded shadow">
                  <h3 className="text-lg font-semibold">Total Messages</h3>
                  <p className="text-2xl font-bold">{summary.total_messages ?? 0}</p>
                </div>
                <div className="bg-white p-4 rounded shadow">
                  <h3 className="text-lg font-semibold">Unique Users</h3>
                  <p className="text-2xl font-bold">{summary.unique_users ?? 0}</p>
                </div>
              </>
            )}
          </div>

          {/* Chart */}
          {prepareChartData() ? (
            <div className="bg-white p-4 rounded shadow mb-6">
              <Line data={prepareChartData()} />
            </div>
          ) : (
            <p>No chart data available.</p>
          )}

          {/* Breakdowns */}
          <div className="bg-white p-4 rounded shadow mb-6">
            <h3 className="text-lg font-semibold mb-2">Breakdowns</h3>
            {reportType === "revenue" && Array.isArray(reportData?.breakdowns?.by_status) && (
              <ul className="list-disc pl-5">
                {reportData.breakdowns.by_status.map((item, idx) => (
                  <li key={idx}>{item.status}: ${item.amount?.toFixed(2) ?? "0.00"}</li>
                ))}
              </ul>
            )}
            {reportType === "chat" && Array.isArray(reportData?.breakdowns?.by_channel) && (
              <ul className="list-disc pl-5">
                {reportData.breakdowns.by_channel.map((item, idx) => (
                  <li key={idx}>{item.channel}: {item.messages} messages</li>
                ))}
              </ul>
            )}
          </div>
        </>
      )}
    </div>
  );
}

export default AdminReports;

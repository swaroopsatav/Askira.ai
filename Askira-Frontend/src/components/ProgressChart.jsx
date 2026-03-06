import React, { useEffect, useRef } from 'react';
import Chart from 'chart.js/auto';

/**
 * Component for displaying a weekly progress chart
 * 
 * @param {Object} props
 * @param {Array} props.data - Array of daily stats objects with date, day_name, and minutes properties
 * @param {string} props.title - Chart title
 */
const ProgressChart = ({ data, title = 'Weekly Progress' }) => {
  const chartRef = useRef(null);
  const chartInstance = useRef(null);

  useEffect(() => {
    // If no data is provided, don't render the chart
    if (!data || data.length === 0) return;

    // Clean up previous chart instance if it exists
    if (chartInstance.current) {
      chartInstance.current.destroy();
    }

    // Get the canvas context
    const ctx = chartRef.current.getContext('2d');

    // Prepare data for the chart
    const labels = data.map(day => day.day_name);
    const minutes = data.map(day => day.minutes);
    const hours = minutes.map(min => +(min / 60).toFixed(1)); // Convert minutes to hours with 1 decimal place

    // Create the chart
    chartInstance.current = new Chart(ctx, {
      type: 'bar',
      data: {
        labels: labels,
        datasets: [
          {
            label: 'Study Hours',
            data: hours,
            backgroundColor: [
              'rgba(54, 162, 235, 0.6)',
              'rgba(75, 192, 192, 0.6)',
              'rgba(153, 102, 255, 0.6)',
              'rgba(255, 159, 64, 0.6)',
              'rgba(255, 99, 132, 0.6)',
              'rgba(255, 206, 86, 0.6)',
              'rgba(75, 192, 192, 0.6)',
            ],
            borderColor: [
              'rgba(54, 162, 235, 1)',
              'rgba(75, 192, 192, 1)',
              'rgba(153, 102, 255, 1)',
              'rgba(255, 159, 64, 1)',
              'rgba(255, 99, 132, 1)',
              'rgba(255, 206, 86, 1)',
              'rgba(75, 192, 192, 1)',
            ],
            borderWidth: 1,
          },
        ],
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
          legend: {
            position: 'top',
          },
          title: {
            display: true,
            text: title,
            font: {
              size: 16,
            },
          },
          tooltip: {
            callbacks: {
              label: function(context) {
                const value = context.raw;
                return `${value} hours`;
              }
            }
          }
        },
        scales: {
          y: {
            beginAtZero: true,
            title: {
              display: true,
              text: 'Hours',
            },
            ticks: {
              callback: function(value) {
                return value + ' hrs';
              }
            }
          },
          x: {
            title: {
              display: true,
              text: 'Day of Week',
            }
          }
        },
      },
    });

    // Clean up function
    return () => {
      if (chartInstance.current) {
        chartInstance.current.destroy();
      }
    };
  }, [data, title]);

  return (
    <div className="w-full h-full">
      {data && data.length > 0 ? (
        <canvas ref={chartRef} className="w-full h-full"></canvas>
      ) : (
        <div className="flex items-center justify-center h-full bg-gray-100 rounded">
          <p className="text-gray-500">No data available for the chart</p>
        </div>
      )}
    </div>
  );
};

export default ProgressChart;
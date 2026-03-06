import React, { useState } from 'react';
import Button from './Button';
import LoadingIndicator from './LoadingIndicator';
import progressAPI from '../services/progressAPI';
import { useNotification } from '../contexts/NotificationContext';

/**
 * Component for displaying a list of study reports
 * 
 * @param {Object} props
 * @param {Array} props.reports - Array of report objects
 * @param {Function} props.onGenerateReport - Function to call when generating a report
 * @param {Function} props.onEmailReport - Function to call when emailing a report
 * @param {Function} props.onDeleteReport - Function to call when deleting a report
 * @param {Boolean} props.isLoading - Whether the reports are currently loading
 */
const ReportList = ({ reports, onGenerateReport, onEmailReport, onDeleteReport, isLoading }) => {
  const [loadingId, setLoadingId] = useState(null);
  const { notify } = useNotification();

  // Format dates
  console.log('Reports:', reports);
  const formatDate = (dateString) => {
    const options = { year: 'numeric', month: 'short', day: 'numeric' };
    return new Date(dateString).toLocaleDateString(undefined, options);
  };

  // Get report type badge color
  const getReportTypeColor = (reportType) => {
    switch (reportType) {
      case 'daily':
        return 'bg-blue-100 text-blue-800';
      case 'weekly':
        return 'bg-green-100 text-green-800';
      case 'monthly':
        return 'bg-purple-100 text-purple-800';
      case 'challenge':
        return 'bg-orange-100 text-orange-800';
      default:
        return 'bg-gray-100 text-gray-800';
    }
  };

  // Get format badge color
  const getFormatColor = (format) => {
    switch (format) {
      case 'pdf':
        return 'bg-red-100 text-red-800';
      case 'docx':
        return 'bg-blue-100 text-blue-800';
      default:
        return 'bg-gray-100 text-gray-800';
    }
  };

  // Replace onGenerateReport, onEmailReport, onDeleteReport with wrappers
  const handleGenerate = async (id) => {
    setLoadingId(id);
    try {
      await onGenerateReport(id);
      notify('Report generated successfully', 'success');
    } catch (err) {
      notify(err.message || 'Failed to generate report', 'error');
    } finally {
      setLoadingId(null);
    }
  };
  const handleEmail = async (id) => {
    setLoadingId(id);
    try {
      await onEmailReport(id);
      notify('Report emailed successfully', 'success');
    } catch (err) {
      notify(err.message || 'Failed to email report', 'error');
    } finally {
      setLoadingId(null);
    }
  };
  const handleDelete = async (id) => {
    setLoadingId(id);
    try {
      await onDeleteReport(id);
      notify('Report deleted', 'success');
    } catch (err) {
      notify(err.message || 'Failed to delete report', 'error');
    } finally {
      setLoadingId(null);
    }
  };

  // Show loading indicator if isLoading is true
  if (isLoading) {
    return (
      <div className="flex justify-center py-4">
        <LoadingIndicator size="md" />
      </div>
    );
  }

  return (
    <div className="overflow-x-auto">
      <table className="min-w-full divide-y divide-gray-200">
        <thead className="bg-gray-50">
          <tr>
            <th scope="col" className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
              Report
            </th>
            <th scope="col" className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
              Period
            </th>
            <th scope="col" className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
              Type
            </th>
            <th scope="col" className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
              Format
            </th>
            <th scope="col" className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
              Status
            </th>
            <th scope="col" className="px-6 py-3 text-right text-xs font-medium text-gray-500 uppercase tracking-wider">
              Actions
            </th>
          </tr>
        </thead>
        <tbody className="bg-white divide-y divide-gray-200">
          {reports.map((report) => (
            <tr key={report.id}>
              <td className="px-6 py-4 whitespace-nowrap">
                <div className="text-sm font-medium text-gray-900">{report.title}</div>
                <div className="text-sm text-gray-500">Created: {formatDate(report.created_at)}</div>
              </td>
              <td className="px-6 py-4 whitespace-nowrap">
                <div className="text-sm text-gray-900">
                  {formatDate(report.start_date)} - {formatDate(report.end_date)}
                </div>
              </td>
              <td className="px-6 py-4 whitespace-nowrap">
                <span className={`px-2 py-1 inline-flex text-xs leading-5 font-semibold rounded-full ${getReportTypeColor(report.report_type)}`}>
                  {report.report_type_display || report.report_type}
                </span>
              </td>
              <td className="px-6 py-4 whitespace-nowrap">
                <span className={`px-2 py-1 inline-flex text-xs leading-5 font-semibold rounded-full ${getFormatColor(report.format)}`}>
                  {report.format.toUpperCase()}
                </span>
              </td>
              <td className="px-6 py-4 whitespace-nowrap">
                <span className={`inline-flex items-center text-sm ${report.file ? 'text-green-600' : 'text-yellow-600'}`}>
                  {report.file ? (
                    <>
                      <svg className="mr-1.5 h-2 w-2 text-green-500" fill="currentColor" viewBox="0 0 8 8">
                        <circle cx="4" cy="4" r="3" />
                      </svg>
                      Generated
                    </>
                  ) : (
                    <>
                      <svg className="mr-1.5 h-2 w-2 text-yellow-500" fill="currentColor" viewBox="0 0 8 8">
                        <circle cx="4" cy="4" r="3" />
                      </svg>
                      Pending
                    </>
                  )}
                </span>
              </td>
              <td className="px-6 py-4 whitespace-nowrap text-right text-sm font-medium">
                <div className="flex justify-end space-x-2">
                  {!report.file && (
                    <Button
                      onClick={() => handleGenerate(report.id)}
                      className="bg-blue-500 hover:bg-blue-600 text-white text-xs py-1 px-2"
                      disabled={loadingId === report.id}
                    >
                      {loadingId === report.id ? 'Generating...' : 'Generate'}
                    </Button>
                  )}

                  {report.file && (
                    <>
                      <a
                        href={progressAPI.getReportDownloadUrl(report.id)}
                        target="_blank"
                        rel="noopener noreferrer"
                        className="bg-green-500 hover:bg-green-600 text-white text-xs py-1 px-2 rounded"
                      >
                        Download
                      </a>

                      <Button
                        onClick={() => handleEmail(report.id)}
                        className="bg-purple-500 hover:bg-purple-600 text-white text-xs py-1 px-2"
                        disabled={report.is_emailed || loadingId === report.id}
                      >
                        {loadingId === report.id ? 'Emailing...' : (report.is_emailed ? 'Emailed' : 'Email')}
                      </Button>
                    </>
                  )}

                  <Button
                    onClick={() => handleDelete(report.id)}
                    className="bg-red-500 hover:bg-red-600 text-white text-xs py-1 px-2"
                    disabled={loadingId === report.id}
                  >
                    {loadingId === report.id ? 'Deleting...' : 'Delete'}
                  </Button>
                </div>
              </td>
            </tr>
          ))}
        </tbody>
      </table>

      {reports.length === 0 && (
        <div className="text-center py-4">
          <p className="text-gray-500">No reports available. Create one to track your progress!</p>
        </div>
      )}
    </div>
  );
};

export default ReportList;

import React from 'react';
import { useNotification } from '../contexts/NotificationContext';
import { FaCheckCircle, FaInfoCircle, FaExclamationTriangle, FaTimesCircle, FaTimes } from 'react-icons/fa';
import { motion, AnimatePresence } from 'framer-motion';

const Notifications = () => {
  const { notifications, removeNotification } = useNotification();

  // If there are no notifications, don't render anything
  if (notifications.length === 0) return null;

  return (
    <div className="fixed top-4 right-4 z-50 w-80 space-y-2">
      <AnimatePresence>
        {notifications.map((notification) => (
          <motion.div
            key={notification.id}
            initial={{ opacity: 0, y: -20, scale: 0.9 }}
            animate={{ opacity: 1, y: 0, scale: 1 }}
            exit={{ opacity: 0, scale: 0.9, transition: { duration: 0.2 } }}
            className={`flex items-start p-4 rounded-lg shadow-lg ${getNotificationStyles(notification.type)}`}
          >
            <div className="flex-shrink-0 mr-3">
              {getNotificationIcon(notification.type)}
            </div>
            <div className="flex-1 mr-2">
              {notification.title && (
                <h4 className="font-semibold mb-1">{notification.title}</h4>
              )}
              <p className="text-sm">{notification.message}</p>
            </div>
            <button
              onClick={() => removeNotification(notification.id)}
              className="flex-shrink-0 text-gray-500 hover:text-gray-700 focus:outline-none"
              aria-label="Close"
            >
              <FaTimes />
            </button>
          </motion.div>
        ))}
      </AnimatePresence>
    </div>
  );
};

// Helper function to get the appropriate styles based on notification type
const getNotificationStyles = (type) => {
  switch (type) {
    case 'success':
      return 'bg-green-50 text-green-800 border-l-4 border-green-500';
    case 'error':
      return 'bg-red-50 text-red-800 border-l-4 border-red-500';
    case 'warning':
      return 'bg-yellow-50 text-yellow-800 border-l-4 border-yellow-500';
    case 'info':
    default:
      return 'bg-blue-50 text-blue-800 border-l-4 border-blue-500';
  }
};

// Helper function to get the appropriate icon based on notification type
const getNotificationIcon = (type) => {
  switch (type) {
    case 'success':
      return <FaCheckCircle className="text-green-500" />;
    case 'error':
      return <FaTimesCircle className="text-red-500" />;
    case 'warning':
      return <FaExclamationTriangle className="text-yellow-500" />;
    case 'info':
    default:
      return <FaInfoCircle className="text-blue-500" />;
  }
};

export default Notifications;
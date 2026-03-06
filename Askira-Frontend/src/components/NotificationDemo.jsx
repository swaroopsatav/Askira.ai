import React from 'react';
import { useNotification } from '../contexts/NotificationContext';
import Button from './Button';

const NotificationDemo = () => {
  const { success, error, info, warning } = useNotification();

  const handleSuccessClick = () => {
    success('This is a success notification!', { 
      title: 'Success',
      duration: 3000 // 3 seconds
    });
  };

  const handleErrorClick = () => {
    error('This is an error notification!', { 
      title: 'Error',
      duration: 3000
    });
  };

  const handleInfoClick = () => {
    info('This is an info notification!', { 
      title: 'Information',
      duration: 3000
    });
  };

  const handleWarningClick = () => {
    warning('This is a warning notification!', { 
      title: 'Warning',
      duration: 3000
    });
  };

  const handlePersistentClick = () => {
    success('This notification will stay until dismissed.', { 
      title: 'Persistent Notification',
      duration: 0 // 0 means it won't auto-dismiss
    });
  };

  return (
    <div className="p-6 bg-white rounded-lg shadow-md">
      <h2 className="text-2xl font-bold mb-4">Notification System Demo</h2>
      <p className="mb-4">Click the buttons below to test different types of notifications:</p>
      
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        <Button 
          onClick={handleSuccessClick}
          className="bg-green-500 hover:bg-green-600"
        >
          Success Notification
        </Button>
        
        <Button 
          onClick={handleErrorClick}
          className="bg-red-500 hover:bg-red-600"
        >
          Error Notification
        </Button>
        
        <Button 
          onClick={handleInfoClick}
          className="bg-blue-500 hover:bg-blue-600"
        >
          Info Notification
        </Button>
        
        <Button 
          onClick={handleWarningClick}
          className="bg-yellow-500 hover:bg-yellow-600"
        >
          Warning Notification
        </Button>
        
        <Button 
          onClick={handlePersistentClick}
          className="bg-purple-500 hover:bg-purple-600"
        >
          Persistent Notification
        </Button>
      </div>
      
      <div className="mt-6 p-4 bg-gray-100 rounded-lg">
        <h3 className="text-lg font-semibold mb-2">How to Use Notifications</h3>
        <pre className="bg-gray-800 text-white p-4 rounded overflow-x-auto">
          {`// Import the hook
import { useNotification } from '../contexts/NotificationContext';

// Use the hook in your component
const { success, error, info, warning } = useNotification();

// Show a success notification
success('Your message here', { 
  title: 'Optional Title',
  duration: 3000 // Duration in milliseconds (0 for persistent)
});`}
        </pre>
      </div>
    </div>
  );
};

export default NotificationDemo;
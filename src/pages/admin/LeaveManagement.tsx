import React from 'react';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Calendar } from 'lucide-react';

const LeaveManagement: React.FC = () => {
  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold text-gray-900">Leave Management</h1>
        <p className="text-gray-600 mt-1">
          Review and approve employee leave requests.
        </p>
      </div>

      <Card>
        <CardHeader>
          <CardTitle className="flex items-center space-x-2">
            <Calendar className="h-5 w-5" />
            <span>Leave Requests</span>
          </CardTitle>
          <CardDescription>
            This feature is coming soon. You'll be able to approve/reject leave requests here.
          </CardDescription>
        </CardHeader>
        <CardContent>
          <div className="text-center py-8 text-gray-500">
            Leave management features will be implemented here.
          </div>
        </CardContent>
      </Card>
    </div>
  );
};

export default LeaveManagement;

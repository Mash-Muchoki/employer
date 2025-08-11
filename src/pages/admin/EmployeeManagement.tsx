import React from 'react';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Users } from 'lucide-react';

const EmployeeManagement: React.FC = () => {
  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold text-gray-900">Employee Management</h1>
        <p className="text-gray-600 mt-1">
          Manage employee accounts, profiles, and permissions.
        </p>
      </div>

      <Card>
        <CardHeader>
          <CardTitle className="flex items-center space-x-2">
            <Users className="h-5 w-5" />
            <span>Employee Management</span>
          </CardTitle>
          <CardDescription>
            This feature is coming soon. You'll be able to manage all employee accounts here.
          </CardDescription>
        </CardHeader>
        <CardContent>
          <div className="text-center py-8 text-gray-500">
            Employee management features will be implemented here.
          </div>
        </CardContent>
      </Card>
    </div>
  );
};

export default EmployeeManagement;

import React from 'react';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { FileText } from 'lucide-react';

const InvoiceManagement: React.FC = () => {
  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold text-gray-900">Invoice Management</h1>
        <p className="text-gray-600 mt-1">
          Create, manage, and track invoices with automatic letterhead generation.
        </p>
      </div>

      <Card>
        <CardHeader>
          <CardTitle className="flex items-center space-x-2">
            <FileText className="h-5 w-5" />
            <span>Invoices</span>
          </CardTitle>
          <CardDescription>
            This feature is coming soon. You'll be able to create and manage invoices here.
          </CardDescription>
        </CardHeader>
        <CardContent>
          <div className="text-center py-8 text-gray-500">
            Invoice management features will be implemented here.
          </div>
        </CardContent>
      </Card>
    </div>
  );
};

export default InvoiceManagement;

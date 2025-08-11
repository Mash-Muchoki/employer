import React from 'react';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Calculator } from 'lucide-react';

const QuotationManagement: React.FC = () => {
  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold text-gray-900">Quotation Management</h1>
        <p className="text-gray-600 mt-1">
          Create quotations with automatic PAYE calculations and letterhead generation.
        </p>
      </div>

      <Card>
        <CardHeader>
          <CardTitle className="flex items-center space-x-2">
            <Calculator className="h-5 w-5" />
            <span>Quotations</span>
          </CardTitle>
          <CardDescription>
            This feature is coming soon. You'll be able to create and manage quotations here.
          </CardDescription>
        </CardHeader>
        <CardContent>
          <div className="text-center py-8 text-gray-500">
            Quotation management features with PAYE calculations will be implemented here.
          </div>
        </CardContent>
      </Card>
    </div>
  );
};

export default QuotationManagement;

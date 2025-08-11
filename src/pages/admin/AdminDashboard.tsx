import React from 'react';
import { Routes, Route, Navigate } from 'react-router-dom';
import { useAuth } from '@/contexts/AuthContext';
import AdminLayout from '@/components/layout/AdminLayout';
import AdminOverview from './AdminOverview';
import EmployeeManagement from './EmployeeManagement';
import LeaveManagement from './LeaveManagement';
import InvoiceManagement from './InvoiceManagement';
import QuotationManagement from './QuotationManagement';
import PayrollManagement from './PayrollManagement';

const AdminDashboard: React.FC = () => {
  const { user } = useAuth();

  if (!user || user.role !== 'admin') {
    return <Navigate to="/login" replace />;
  }

  return (
    <AdminLayout>
      <Routes>
        <Route path="/" element={<AdminOverview />} />
        <Route path="/employees" element={<EmployeeManagement />} />
        <Route path="/leaves" element={<LeaveManagement />} />
        <Route path="/invoices" element={<InvoiceManagement />} />
        <Route path="/quotations" element={<QuotationManagement />} />
        <Route path="/payroll" element={<PayrollManagement />} />
        <Route path="*" element={<Navigate to="/admin" replace />} />
      </Routes>
    </AdminLayout>
  );
};

export default AdminDashboard;

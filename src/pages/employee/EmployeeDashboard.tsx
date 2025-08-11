import React from 'react';
import { Routes, Route, Navigate } from 'react-router-dom';
import { useAuth } from '@/contexts/AuthContext';
import EmployeeLayout from '@/components/layout/EmployeeLayout';
import EmployeeOverview from './EmployeeOverview';
import EmployeeProfile from './EmployeeProfile';
import EmployeeLeaves from './EmployeeLeaves';

const EmployeeDashboard: React.FC = () => {
  const { user } = useAuth();

  if (!user) {
    return <Navigate to="/login" replace />;
  }

  return (
    <EmployeeLayout>
      <Routes>
        <Route path="/" element={<EmployeeOverview />} />
        <Route path="/profile" element={<EmployeeProfile />} />
        <Route path="/leaves" element={<EmployeeLeaves />} />
        <Route path="*" element={<Navigate to="/employee" replace />} />
      </Routes>
    </EmployeeLayout>
  );
};

export default EmployeeDashboard;

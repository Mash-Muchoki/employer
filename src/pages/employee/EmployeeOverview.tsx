import React, { useState, useEffect } from 'react';
import { useAuth } from '@/contexts/AuthContext';
import { employeeAPI } from '@/lib/api';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { Button } from '@/components/ui/button';
import { Alert, AlertDescription } from '@/components/ui/alert';
import {
  Calendar,
  Clock,
  CheckCircle,
  XCircle,
  User,
  AlertCircle,
  Plus
} from 'lucide-react';
import { Link } from 'react-router-dom';
import LoadingSpinner from '@/components/LoadingSpinner';
import toast from 'react-hot-toast';

interface DashboardData {
  leave_summary: {
    total: number;
    pending: number;
    approved: number;
  };
  recent_leaves: Array<{
    id: number;
    start_date: string;
    end_date: string;
    reason: string;
    status: string;
    created_at: string;
  }>;
  profile_complete: boolean;
}

const EmployeeOverview: React.FC = () => {
  const { user } = useAuth();
  const [dashboardData, setDashboardData] = useState<DashboardData | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchDashboardData();
  }, []);

  const fetchDashboardData = async () => {
    try {
      setLoading(true);
      const response = await employeeAPI.getDashboard();
      setDashboardData(response.data.dashboard);
    } catch (error: any) {
      toast.error(error.response?.data?.error || 'Failed to load dashboard');
    } finally {
      setLoading(false);
    }
  };

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'approved':
        return 'bg-green-100 text-green-800 border-green-200';
      case 'rejected':
        return 'bg-red-100 text-red-800 border-red-200';
      case 'pending':
        return 'bg-yellow-100 text-yellow-800 border-yellow-200';
      default:
        return 'bg-gray-100 text-gray-800 border-gray-200';
    }
  };

  const getStatusIcon = (status: string) => {
    switch (status) {
      case 'approved':
        return <CheckCircle className="h-4 w-4" />;
      case 'rejected':
        return <XCircle className="h-4 w-4" />;
      case 'pending':
        return <Clock className="h-4 w-4" />;
      default:
        return <AlertCircle className="h-4 w-4" />;
    }
  };

  const formatDate = (dateString: string) => {
    return new Date(dateString).toLocaleDateString();
  };

  if (loading) {
    return <LoadingSpinner />;
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div>
        <h1 className="text-3xl font-bold text-gray-900">Welcome back!</h1>
        <p className="text-gray-600 mt-1">
          Here's what's happening with your account today.
        </p>
      </div>

      {/* Profile Completion Alert */}
      {dashboardData && !dashboardData.profile_complete && (
        <Alert>
          <User className="h-4 w-4" />
          <AlertDescription>
            Your profile is incomplete. Please{' '}
            <Link to="/employee/profile" className="font-medium text-blue-600 hover:text-blue-500">
              complete your profile
            </Link>{' '}
            to access all features.
          </AlertDescription>
        </Alert>
      )}

      {/* Stats Cards */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Total Leave Requests</CardTitle>
            <Calendar className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{dashboardData?.leave_summary.total || 0}</div>
            <p className="text-xs text-muted-foreground">All time requests</p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Pending Requests</CardTitle>
            <Clock className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold text-yellow-600">
              {dashboardData?.leave_summary.pending || 0}
            </div>
            <p className="text-xs text-muted-foreground">Awaiting approval</p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Approved Requests</CardTitle>
            <CheckCircle className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold text-green-600">
              {dashboardData?.leave_summary.approved || 0}
            </div>
            <p className="text-xs text-muted-foreground">This year</p>
          </CardContent>
        </Card>
      </div>

      {/* Recent Leave Requests */}
      <Card>
        <CardHeader>
          <div className="flex items-center justify-between">
            <div>
              <CardTitle>Recent Leave Requests</CardTitle>
              <CardDescription>
                Your latest leave requests and their status
              </CardDescription>
            </div>
            <Button asChild>
              <Link to="/employee/leaves">
                <Plus className="h-4 w-4 mr-2" />
                New Request
              </Link>
            </Button>
          </div>
        </CardHeader>
        <CardContent>
          {dashboardData?.recent_leaves && dashboardData.recent_leaves.length > 0 ? (
            <div className="space-y-4">
              {dashboardData.recent_leaves.map((leave) => (
                <div key={leave.id} className="flex items-center justify-between p-4 border rounded-lg">
                  <div className="flex-1">
                    <div className="flex items-center space-x-2 mb-1">
                      <span className="font-medium">
                        {formatDate(leave.start_date)} - {formatDate(leave.end_date)}
                      </span>
                      <Badge
                        variant="outline"
                        className={`flex items-center space-x-1 ${getStatusColor(leave.status)}`}
                      >
                        {getStatusIcon(leave.status)}
                        <span className="capitalize">{leave.status}</span>
                      </Badge>
                    </div>
                    <p className="text-sm text-gray-600">{leave.reason}</p>
                    <p className="text-xs text-gray-400">
                      Requested on {formatDate(leave.created_at)}
                    </p>
                  </div>
                </div>
              ))}
            </div>
          ) : (
            <div className="text-center py-8">
              <Calendar className="h-12 w-12 text-gray-400 mx-auto mb-4" />
              <h3 className="text-lg font-medium text-gray-900 mb-2">No leave requests yet</h3>
              <p className="text-gray-600 mb-4">You haven't submitted any leave requests.</p>
              <Button asChild>
                <Link to="/employee/leaves">
                  <Plus className="h-4 w-4 mr-2" />
                  Create Your First Request
                </Link>
              </Button>
            </div>
          )}
        </CardContent>
      </Card>

      {/* Quick Actions */}
      <Card>
        <CardHeader>
          <CardTitle>Quick Actions</CardTitle>
          <CardDescription>Common tasks you might want to perform</CardDescription>
        </CardHeader>
        <CardContent>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <Button variant="outline" asChild className="h-auto p-4">
              <Link to="/employee/profile" className="flex flex-col items-center space-y-2">
                <User className="h-6 w-6" />
                <span>Update Profile</span>
              </Link>
            </Button>
            <Button variant="outline" asChild className="h-auto p-4">
              <Link to="/employee/leaves" className="flex flex-col items-center space-y-2">
                <Calendar className="h-6 w-6" />
                <span>Request Leave</span>
              </Link>
            </Button>
          </div>
        </CardContent>
      </Card>
    </div>
  );
};

export default EmployeeOverview;

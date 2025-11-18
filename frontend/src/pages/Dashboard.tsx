import { useQuery } from '@tanstack/react-query';
import { analyticsApi, accountsApi, workflowsApi } from '../services/api';
import { useAccountStore } from '../store/accountStore';
import {
  BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer,
  LineChart, Line
} from 'recharts';
import { Mail, Image, Clock, Building2, TrendingUp, Activity } from 'lucide-react';

export default function Dashboard() {
  const setAccounts = useAccountStore((state) => state.setAccounts);

  const { data: metrics, isLoading: metricsLoading } = useQuery({
    queryKey: ['dashboard-metrics'],
    queryFn: analyticsApi.getDashboard,
  });

  const { data: accounts } = useQuery({
    queryKey: ['accounts'],
    queryFn: accountsApi.list,
    onSuccess: (data) => setAccounts(data),
  });

  const { data: pendingApprovals } = useQuery({
    queryKey: ['pending-approvals-count'],
    queryFn: workflowsApi.getPendingCount,
  });

  if (metricsLoading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-primary-600"></div>
      </div>
    );
  }

  const statCards = [
    {
      name: 'Total Messages',
      value: metrics?.total_messages || 0,
      icon: Mail,
      color: 'bg-blue-500',
    },
    {
      name: 'Total Assets',
      value: metrics?.total_assets || 0,
      icon: Image,
      color: 'bg-green-500',
    },
    {
      name: 'Pending Approvals',
      value: pendingApprovals?.pending_count || 0,
      icon: Clock,
      color: 'bg-yellow-500',
    },
    {
      name: 'Active Accounts',
      value: metrics?.active_accounts || 0,
      icon: Building2,
      color: 'bg-purple-500',
    },
  ];

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-gray-900">Dashboard</h1>
        <p className="text-gray-600">Overview of all your accounts</p>
      </div>

      {/* Stats Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        {statCards.map((stat) => (
          <div key={stat.name} className="bg-white rounded-lg shadow p-6">
            <div className="flex items-center">
              <div className={`${stat.color} p-3 rounded-lg`}>
                <stat.icon className="h-6 w-6 text-white" />
              </div>
              <div className="ml-4">
                <p className="text-sm text-gray-500">{stat.name}</p>
                <p className="text-2xl font-semibold">{stat.value}</p>
              </div>
            </div>
          </div>
        ))}
      </div>

      {/* Engagement Rate */}
      <div className="bg-white rounded-lg shadow p-6">
        <div className="flex items-center justify-between mb-4">
          <h2 className="text-lg font-semibold">Engagement Rate</h2>
          <TrendingUp className="h-5 w-5 text-green-500" />
        </div>
        <div className="flex items-end gap-2">
          <span className="text-4xl font-bold">{metrics?.engagement_rate || 0}%</span>
          <span className="text-sm text-gray-500 mb-1">overall engagement</span>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Top Performing Accounts */}
        <div className="bg-white rounded-lg shadow p-6">
          <h2 className="text-lg font-semibold mb-4">Top Performing Accounts</h2>
          {metrics?.top_performing_accounts && metrics.top_performing_accounts.length > 0 ? (
            <ResponsiveContainer width="100%" height={200}>
              <BarChart data={metrics.top_performing_accounts}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="name" />
                <YAxis />
                <Tooltip />
                <Bar dataKey="message_count" fill="#3b82f6" />
              </BarChart>
            </ResponsiveContainer>
          ) : (
            <p className="text-gray-500 text-center py-8">No data available</p>
          )}
        </div>

        {/* Recent Activity */}
        <div className="bg-white rounded-lg shadow p-6">
          <h2 className="text-lg font-semibold mb-4">Recent Activity</h2>
          {metrics?.recent_activity && metrics.recent_activity.length > 0 ? (
            <div className="space-y-3">
              {metrics.recent_activity.slice(0, 5).map((activity) => (
                <div key={activity.id} className="flex items-center gap-3 p-2 hover:bg-gray-50 rounded">
                  <Activity className="h-4 w-4 text-gray-400" />
                  <div className="flex-1">
                    <p className="text-sm font-medium">{activity.type}</p>
                    <p className="text-xs text-gray-500">{activity.platform}</p>
                  </div>
                  <span className="text-xs text-gray-400">
                    {new Date(activity.created_at).toLocaleDateString()}
                  </span>
                </div>
              ))}
            </div>
          ) : (
            <p className="text-gray-500 text-center py-8">No recent activity</p>
          )}
        </div>
      </div>

      {/* Accounts List */}
      <div className="bg-white rounded-lg shadow p-6">
        <h2 className="text-lg font-semibold mb-4">Your Accounts</h2>
        {accounts && accounts.length > 0 ? (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
            {accounts.map((account) => (
              <div key={account.id} className="border rounded-lg p-4 hover:shadow-md transition-shadow">
                <div className="flex items-center gap-3">
                  <div className="h-10 w-10 bg-primary-100 rounded-lg flex items-center justify-center">
                    <Building2 className="h-5 w-5 text-primary-600" />
                  </div>
                  <div>
                    <h3 className="font-medium">{account.name}</h3>
                    <p className="text-sm text-gray-500">{account.industry || 'No industry'}</p>
                  </div>
                </div>
                <div className="mt-3 flex gap-2">
                  {account.connected_platforms.slice(0, 3).map((platform) => (
                    <span
                      key={platform.id}
                      className="text-xs bg-gray-100 px-2 py-1 rounded"
                    >
                      {platform.platform}
                    </span>
                  ))}
                </div>
              </div>
            ))}
          </div>
        ) : (
          <p className="text-gray-500 text-center py-8">No accounts yet</p>
        )}
      </div>
    </div>
  );
}

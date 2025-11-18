import { useState } from 'react';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { workflowsApi } from '../services/api';
import { GitBranch, Plus, Clock, CheckCircle, XCircle, AlertCircle, Trash2 } from 'lucide-react';
import { formatDistanceToNow } from 'date-fns';
import type { Workflow, ApprovalRequest } from '../types';

export default function Workflows() {
  const queryClient = useQueryClient();
  const [activeTab, setActiveTab] = useState<'workflows' | 'approvals'>('approvals');
  const [statusFilter, setStatusFilter] = useState<string | null>(null);

  const { data: workflows, isLoading: workflowsLoading } = useQuery({
    queryKey: ['workflows'],
    queryFn: () => workflowsApi.list(),
  });

  const { data: approvals, isLoading: approvalsLoading } = useQuery({
    queryKey: ['approvals', statusFilter],
    queryFn: () => workflowsApi.listApprovals(statusFilter || undefined),
  });

  const processApprovalMutation = useMutation({
    mutationFn: ({ id, action }: { id: number; action: string }) =>
      workflowsApi.processApproval(id, action),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['approvals'] });
      queryClient.invalidateQueries({ queryKey: ['pending-approvals-count'] });
    },
  });

  const deleteWorkflowMutation = useMutation({
    mutationFn: workflowsApi.delete,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['workflows'] });
    },
  });

  const getStatusIcon = (status: string) => {
    switch (status) {
      case 'pending':
        return <Clock className="h-5 w-5 text-yellow-500" />;
      case 'approved':
        return <CheckCircle className="h-5 w-5 text-green-500" />;
      case 'rejected':
        return <XCircle className="h-5 w-5 text-red-500" />;
      default:
        return <AlertCircle className="h-5 w-5 text-gray-500" />;
    }
  };

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'pending':
        return 'bg-yellow-100 text-yellow-800';
      case 'approved':
        return 'bg-green-100 text-green-800';
      case 'rejected':
        return 'bg-red-100 text-red-800';
      default:
        return 'bg-gray-100 text-gray-800';
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex justify-between items-center">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Approval Workflows</h1>
          <p className="text-gray-600">Manage approval processes for your accounts</p>
        </div>
        <button className="btn btn-primary flex items-center gap-2">
          <Plus className="h-4 w-4" />
          New Workflow
        </button>
      </div>

      {/* Tabs */}
      <div className="border-b">
        <div className="flex gap-4">
          <button
            onClick={() => setActiveTab('approvals')}
            className={`pb-3 px-1 border-b-2 font-medium ${
              activeTab === 'approvals'
                ? 'border-primary-500 text-primary-600'
                : 'border-transparent text-gray-500'
            }`}
          >
            Approval Requests
          </button>
          <button
            onClick={() => setActiveTab('workflows')}
            className={`pb-3 px-1 border-b-2 font-medium ${
              activeTab === 'workflows'
                ? 'border-primary-500 text-primary-600'
                : 'border-transparent text-gray-500'
            }`}
          >
            Workflows
          </button>
        </div>
      </div>

      {activeTab === 'approvals' ? (
        <>
          {/* Status Filter */}
          <div className="flex gap-2">
            <button
              onClick={() => setStatusFilter(null)}
              className={`btn ${!statusFilter ? 'btn-primary' : 'btn-secondary'}`}
            >
              All
            </button>
            <button
              onClick={() => setStatusFilter('pending')}
              className={`btn ${statusFilter === 'pending' ? 'btn-primary' : 'btn-secondary'}`}
            >
              Pending
            </button>
            <button
              onClick={() => setStatusFilter('approved')}
              className={`btn ${statusFilter === 'approved' ? 'btn-primary' : 'btn-secondary'}`}
            >
              Approved
            </button>
            <button
              onClick={() => setStatusFilter('rejected')}
              className={`btn ${statusFilter === 'rejected' ? 'btn-primary' : 'btn-secondary'}`}
            >
              Rejected
            </button>
          </div>

          {/* Approvals List */}
          {approvalsLoading ? (
            <div className="flex items-center justify-center h-64">
              <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-primary-600"></div>
            </div>
          ) : approvals && approvals.length > 0 ? (
            <div className="space-y-4">
              {approvals.map((approval) => (
                <div key={approval.id} className="bg-white rounded-lg shadow p-6">
                  <div className="flex items-start justify-between">
                    <div className="flex items-start gap-4">
                      {getStatusIcon(approval.status)}
                      <div>
                        <h3 className="font-semibold text-gray-900">{approval.title}</h3>
                        {approval.description && (
                          <p className="text-sm text-gray-600 mt-1">{approval.description}</p>
                        )}
                        <div className="flex items-center gap-3 mt-2">
                          <span className={`text-xs px-2 py-1 rounded ${getStatusColor(approval.status)}`}>
                            {approval.status}
                          </span>
                          <span className="text-xs text-gray-500">
                            {formatDistanceToNow(new Date(approval.created_at), { addSuffix: true })}
                          </span>
                          {approval.priority !== 'normal' && (
                            <span className={`text-xs px-2 py-1 rounded ${
                              approval.priority === 'high' || approval.priority === 'urgent'
                                ? 'bg-red-100 text-red-800'
                                : 'bg-gray-100 text-gray-800'
                            }`}>
                              {approval.priority}
                            </span>
                          )}
                        </div>
                      </div>
                    </div>

                    {approval.status === 'pending' && (
                      <div className="flex gap-2">
                        <button
                          onClick={() => processApprovalMutation.mutate({ id: approval.id, action: 'approve' })}
                          className="btn btn-primary text-sm"
                        >
                          Approve
                        </button>
                        <button
                          onClick={() => processApprovalMutation.mutate({ id: approval.id, action: 'reject' })}
                          className="btn btn-secondary text-sm text-red-600"
                        >
                          Reject
                        </button>
                      </div>
                    )}
                  </div>

                  {approval.due_date && (
                    <div className="mt-4 pt-4 border-t">
                      <p className="text-sm text-gray-500">
                        Due: {new Date(approval.due_date).toLocaleDateString()}
                      </p>
                    </div>
                  )}
                </div>
              ))}
            </div>
          ) : (
            <div className="text-center py-12 bg-white rounded-lg shadow">
              <Clock className="mx-auto h-12 w-12 text-gray-400" />
              <h3 className="mt-2 text-lg font-medium text-gray-900">No approval requests</h3>
              <p className="mt-1 text-gray-500">Approval requests will appear here.</p>
            </div>
          )}
        </>
      ) : (
        <>
          {/* Workflows List */}
          {workflowsLoading ? (
            <div className="flex items-center justify-center h-64">
              <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-primary-600"></div>
            </div>
          ) : workflows && workflows.length > 0 ? (
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
              {workflows.map((workflow) => (
                <div key={workflow.id} className="bg-white rounded-lg shadow p-6">
                  <div className="flex items-start justify-between">
                    <div className="flex items-center gap-3">
                      <div className="p-2 bg-primary-100 rounded-lg">
                        <GitBranch className="h-5 w-5 text-primary-600" />
                      </div>
                      <div>
                        <h3 className="font-semibold">{workflow.name}</h3>
                        <p className="text-sm text-gray-500">{workflow.steps.length} steps</p>
                      </div>
                    </div>
                    <button
                      onClick={() => deleteWorkflowMutation.mutate(workflow.id)}
                      className="text-gray-400 hover:text-red-600"
                    >
                      <Trash2 className="h-4 w-4" />
                    </button>
                  </div>

                  {workflow.description && (
                    <p className="mt-3 text-sm text-gray-600">{workflow.description}</p>
                  )}

                  <div className="mt-4 flex items-center justify-between">
                    <span className={`text-xs px-2 py-1 rounded ${
                      workflow.is_active ? 'bg-green-100 text-green-800' : 'bg-gray-100 text-gray-800'
                    }`}>
                      {workflow.is_active ? 'Active' : 'Inactive'}
                    </span>
                    {workflow.trigger_type && (
                      <span className="text-xs text-gray-500">
                        Trigger: {workflow.trigger_type}
                      </span>
                    )}
                  </div>
                </div>
              ))}
            </div>
          ) : (
            <div className="text-center py-12 bg-white rounded-lg shadow">
              <GitBranch className="mx-auto h-12 w-12 text-gray-400" />
              <h3 className="mt-2 text-lg font-medium text-gray-900">No workflows</h3>
              <p className="mt-1 text-gray-500">Create your first workflow to get started.</p>
            </div>
          )}
        </>
      )}
    </div>
  );
}

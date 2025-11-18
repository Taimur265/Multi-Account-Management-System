import { useState } from 'react';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { inboxApi } from '../services/api';
import { Mail, Star, Archive, Search, Filter, Check } from 'lucide-react';
import { formatDistanceToNow } from 'date-fns';
import type { Message } from '../types';

export default function Inbox() {
  const queryClient = useQueryClient();
  const [search, setSearch] = useState('');
  const [filter, setFilter] = useState<'all' | 'unread' | 'starred'>('all');
  const [selectedMessage, setSelectedMessage] = useState<Message | null>(null);

  const { data: messages, isLoading } = useQuery({
    queryKey: ['messages', filter, search],
    queryFn: () => inboxApi.listMessages({
      is_read: filter === 'unread' ? false : undefined,
      is_starred: filter === 'starred' ? true : undefined,
      search: search || undefined,
    }),
  });

  const { data: stats } = useQuery({
    queryKey: ['inbox-stats'],
    queryFn: inboxApi.getStats,
  });

  const markReadMutation = useMutation({
    mutationFn: inboxApi.markAsRead,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['messages'] });
      queryClient.invalidateQueries({ queryKey: ['inbox-stats'] });
    },
  });

  const toggleStarMutation = useMutation({
    mutationFn: inboxApi.toggleStar,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['messages'] });
    },
  });

  const archiveMutation = useMutation({
    mutationFn: inboxApi.archiveMessage,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['messages'] });
      setSelectedMessage(null);
    },
  });

  const handleSelectMessage = (message: Message) => {
    setSelectedMessage(message);
    if (!message.is_read) {
      markReadMutation.mutate(message.id);
    }
  };

  const getPlatformColor = (platform: string) => {
    const colors: Record<string, string> = {
      email: 'bg-blue-100 text-blue-700',
      facebook: 'bg-indigo-100 text-indigo-700',
      twitter: 'bg-sky-100 text-sky-700',
      instagram: 'bg-pink-100 text-pink-700',
      linkedin: 'bg-blue-100 text-blue-700',
    };
    return colors[platform] || 'bg-gray-100 text-gray-700';
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-gray-900">Unified Inbox</h1>
        <p className="text-gray-600">All messages from all your accounts in one place</p>
      </div>

      {/* Stats */}
      <div className="grid grid-cols-3 gap-4">
        <div className="bg-white rounded-lg shadow p-4">
          <p className="text-sm text-gray-500">Total</p>
          <p className="text-2xl font-semibold">{stats?.total || 0}</p>
        </div>
        <div className="bg-white rounded-lg shadow p-4">
          <p className="text-sm text-gray-500">Unread</p>
          <p className="text-2xl font-semibold text-blue-600">{stats?.unread || 0}</p>
        </div>
        <div className="bg-white rounded-lg shadow p-4">
          <p className="text-sm text-gray-500">Starred</p>
          <p className="text-2xl font-semibold text-yellow-600">{stats?.starred || 0}</p>
        </div>
      </div>

      {/* Search and Filter */}
      <div className="flex gap-4">
        <div className="flex-1 relative">
          <Search className="absolute left-3 top-1/2 -translate-y-1/2 h-4 w-4 text-gray-400" />
          <input
            type="text"
            placeholder="Search messages..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            className="input pl-10"
          />
        </div>
        <div className="flex gap-2">
          <button
            onClick={() => setFilter('all')}
            className={`btn ${filter === 'all' ? 'btn-primary' : 'btn-secondary'}`}
          >
            All
          </button>
          <button
            onClick={() => setFilter('unread')}
            className={`btn ${filter === 'unread' ? 'btn-primary' : 'btn-secondary'}`}
          >
            Unread
          </button>
          <button
            onClick={() => setFilter('starred')}
            className={`btn ${filter === 'starred' ? 'btn-primary' : 'btn-secondary'}`}
          >
            Starred
          </button>
        </div>
      </div>

      {/* Messages */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Message List */}
        <div className="bg-white rounded-lg shadow">
          {isLoading ? (
            <div className="flex items-center justify-center h-64">
              <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-primary-600"></div>
            </div>
          ) : messages && messages.length > 0 ? (
            <div className="divide-y">
              {messages.map((message) => (
                <div
                  key={message.id}
                  onClick={() => handleSelectMessage(message)}
                  className={`p-4 cursor-pointer hover:bg-gray-50 ${
                    selectedMessage?.id === message.id ? 'bg-primary-50' : ''
                  } ${!message.is_read ? 'bg-blue-50' : ''}`}
                >
                  <div className="flex items-start gap-3">
                    <div className="flex-shrink-0">
                      {message.sender_avatar ? (
                        <img
                          src={message.sender_avatar}
                          alt={message.sender_name || 'Sender'}
                          className="h-10 w-10 rounded-full"
                        />
                      ) : (
                        <div className="h-10 w-10 bg-gray-200 rounded-full flex items-center justify-center">
                          <Mail className="h-5 w-5 text-gray-500" />
                        </div>
                      )}
                    </div>
                    <div className="flex-1 min-w-0">
                      <div className="flex items-center justify-between">
                        <p className={`text-sm font-medium ${!message.is_read ? 'text-gray-900' : 'text-gray-600'}`}>
                          {message.sender_name || message.sender_email || 'Unknown'}
                        </p>
                        <span className="text-xs text-gray-500">
                          {message.sent_at ? formatDistanceToNow(new Date(message.sent_at), { addSuffix: true }) : ''}
                        </span>
                      </div>
                      {message.subject && (
                        <p className={`text-sm ${!message.is_read ? 'font-medium' : ''}`}>
                          {message.subject}
                        </p>
                      )}
                      <p className="text-sm text-gray-500 truncate">{message.content}</p>
                      <div className="mt-2 flex items-center gap-2">
                        <span className={`text-xs px-2 py-0.5 rounded ${getPlatformColor(message.platform)}`}>
                          {message.platform}
                        </span>
                        {message.is_starred && <Star className="h-3 w-3 text-yellow-500 fill-yellow-500" />}
                      </div>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          ) : (
            <div className="text-center py-12">
              <Mail className="mx-auto h-12 w-12 text-gray-400" />
              <p className="mt-2 text-gray-500">No messages found</p>
            </div>
          )}
        </div>

        {/* Message Detail */}
        <div className="bg-white rounded-lg shadow">
          {selectedMessage ? (
            <div className="p-6">
              <div className="flex items-center justify-between mb-4">
                <div className="flex items-center gap-3">
                  {selectedMessage.sender_avatar ? (
                    <img
                      src={selectedMessage.sender_avatar}
                      alt={selectedMessage.sender_name || 'Sender'}
                      className="h-12 w-12 rounded-full"
                    />
                  ) : (
                    <div className="h-12 w-12 bg-gray-200 rounded-full flex items-center justify-center">
                      <Mail className="h-6 w-6 text-gray-500" />
                    </div>
                  )}
                  <div>
                    <p className="font-medium">{selectedMessage.sender_name || 'Unknown'}</p>
                    <p className="text-sm text-gray-500">{selectedMessage.sender_email}</p>
                  </div>
                </div>
                <div className="flex gap-2">
                  <button
                    onClick={() => toggleStarMutation.mutate(selectedMessage.id)}
                    className="p-2 hover:bg-gray-100 rounded"
                  >
                    <Star
                      className={`h-5 w-5 ${
                        selectedMessage.is_starred ? 'text-yellow-500 fill-yellow-500' : 'text-gray-400'
                      }`}
                    />
                  </button>
                  <button
                    onClick={() => archiveMutation.mutate(selectedMessage.id)}
                    className="p-2 hover:bg-gray-100 rounded"
                  >
                    <Archive className="h-5 w-5 text-gray-400" />
                  </button>
                </div>
              </div>

              {selectedMessage.subject && (
                <h2 className="text-xl font-semibold mb-4">{selectedMessage.subject}</h2>
              )}

              <div className="prose max-w-none">
                {selectedMessage.html_content ? (
                  <div dangerouslySetInnerHTML={{ __html: selectedMessage.html_content }} />
                ) : (
                  <p className="whitespace-pre-wrap">{selectedMessage.content}</p>
                )}
              </div>

              {selectedMessage.attachments && selectedMessage.attachments.length > 0 && (
                <div className="mt-6 pt-4 border-t">
                  <p className="text-sm font-medium mb-2">Attachments</p>
                  <div className="flex flex-wrap gap-2">
                    {selectedMessage.attachments.map((attachment, index) => (
                      <span key={index} className="text-sm bg-gray-100 px-3 py-1 rounded">
                        {String(attachment)}
                      </span>
                    ))}
                  </div>
                </div>
              )}
            </div>
          ) : (
            <div className="flex items-center justify-center h-64 text-gray-500">
              Select a message to view
            </div>
          )}
        </div>
      </div>
    </div>
  );
}

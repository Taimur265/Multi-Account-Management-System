import { useState } from 'react';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { assetsApi } from '../services/api';
import { FolderOpen, Image, Video, FileText, Music, Search, Grid, List, Trash2, Download, Tag } from 'lucide-react';
import type { Asset } from '../types';

export default function Assets() {
  const queryClient = useQueryClient();
  const [search, setSearch] = useState('');
  const [fileTypeFilter, setFileTypeFilter] = useState<string | null>(null);
  const [viewMode, setViewMode] = useState<'grid' | 'list'>('grid');
  const [selectedAsset, setSelectedAsset] = useState<Asset | null>(null);

  const { data: assets, isLoading } = useQuery({
    queryKey: ['assets', search, fileTypeFilter],
    queryFn: () => assetsApi.list({
      search: search || undefined,
      file_types: fileTypeFilter ? [fileTypeFilter] : undefined,
    }),
  });

  const { data: tags } = useQuery({
    queryKey: ['asset-tags'],
    queryFn: assetsApi.listTags,
  });

  const deleteMutation = useMutation({
    mutationFn: assetsApi.delete,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['assets'] });
      setSelectedAsset(null);
    },
  });

  const getFileIcon = (fileType: string) => {
    switch (fileType) {
      case 'image':
        return Image;
      case 'video':
        return Video;
      case 'audio':
        return Music;
      default:
        return FileText;
    }
  };

  const formatFileSize = (bytes?: number) => {
    if (!bytes) return 'Unknown size';
    const units = ['B', 'KB', 'MB', 'GB'];
    let size = bytes;
    let unitIndex = 0;
    while (size >= 1024 && unitIndex < units.length - 1) {
      size /= 1024;
      unitIndex++;
    }
    return `${size.toFixed(1)} ${units[unitIndex]}`;
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-gray-900">Asset Library</h1>
        <p className="text-gray-600">Centralized storage for all your media and documents</p>
      </div>

      {/* Search and Filters */}
      <div className="flex flex-wrap gap-4">
        <div className="flex-1 min-w-[200px] relative">
          <Search className="absolute left-3 top-1/2 -translate-y-1/2 h-4 w-4 text-gray-400" />
          <input
            type="text"
            placeholder="Search assets..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            className="input pl-10"
          />
        </div>
        <div className="flex gap-2">
          <button
            onClick={() => setFileTypeFilter(null)}
            className={`btn ${!fileTypeFilter ? 'btn-primary' : 'btn-secondary'}`}
          >
            All
          </button>
          <button
            onClick={() => setFileTypeFilter('image')}
            className={`btn ${fileTypeFilter === 'image' ? 'btn-primary' : 'btn-secondary'}`}
          >
            Images
          </button>
          <button
            onClick={() => setFileTypeFilter('video')}
            className={`btn ${fileTypeFilter === 'video' ? 'btn-primary' : 'btn-secondary'}`}
          >
            Videos
          </button>
          <button
            onClick={() => setFileTypeFilter('document')}
            className={`btn ${fileTypeFilter === 'document' ? 'btn-primary' : 'btn-secondary'}`}
          >
            Documents
          </button>
        </div>
        <div className="flex gap-1 border rounded-lg p-1">
          <button
            onClick={() => setViewMode('grid')}
            className={`p-2 rounded ${viewMode === 'grid' ? 'bg-gray-200' : ''}`}
          >
            <Grid className="h-4 w-4" />
          </button>
          <button
            onClick={() => setViewMode('list')}
            className={`p-2 rounded ${viewMode === 'list' ? 'bg-gray-200' : ''}`}
          >
            <List className="h-4 w-4" />
          </button>
        </div>
      </div>

      {isLoading ? (
        <div className="flex items-center justify-center h-64">
          <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-primary-600"></div>
        </div>
      ) : assets && assets.length > 0 ? (
        viewMode === 'grid' ? (
          <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-4 xl:grid-cols-5 gap-4">
            {assets.map((asset) => {
              const Icon = getFileIcon(asset.file_type);
              return (
                <div
                  key={asset.id}
                  onClick={() => setSelectedAsset(asset)}
                  className={`bg-white rounded-lg shadow cursor-pointer hover:shadow-md transition-shadow ${
                    selectedAsset?.id === asset.id ? 'ring-2 ring-primary-500' : ''
                  }`}
                >
                  <div className="aspect-square bg-gray-100 rounded-t-lg flex items-center justify-center overflow-hidden">
                    {asset.thumbnail_url || (asset.file_type === 'image' && asset.file_url) ? (
                      <img
                        src={asset.thumbnail_url || asset.file_url}
                        alt={asset.name}
                        className="w-full h-full object-cover"
                      />
                    ) : (
                      <Icon className="h-12 w-12 text-gray-400" />
                    )}
                  </div>
                  <div className="p-3">
                    <p className="text-sm font-medium truncate">{asset.name}</p>
                    <p className="text-xs text-gray-500">{formatFileSize(asset.file_size)}</p>
                  </div>
                </div>
              );
            })}
          </div>
        ) : (
          <div className="bg-white rounded-lg shadow">
            <table className="w-full">
              <thead>
                <tr className="border-b">
                  <th className="text-left p-4 font-medium">Name</th>
                  <th className="text-left p-4 font-medium">Type</th>
                  <th className="text-left p-4 font-medium">Size</th>
                  <th className="text-left p-4 font-medium">Created</th>
                  <th className="text-left p-4 font-medium">Actions</th>
                </tr>
              </thead>
              <tbody>
                {assets.map((asset) => {
                  const Icon = getFileIcon(asset.file_type);
                  return (
                    <tr
                      key={asset.id}
                      onClick={() => setSelectedAsset(asset)}
                      className={`border-b cursor-pointer hover:bg-gray-50 ${
                        selectedAsset?.id === asset.id ? 'bg-primary-50' : ''
                      }`}
                    >
                      <td className="p-4">
                        <div className="flex items-center gap-3">
                          <Icon className="h-5 w-5 text-gray-400" />
                          <span className="font-medium">{asset.name}</span>
                        </div>
                      </td>
                      <td className="p-4 text-sm text-gray-500">{asset.file_type}</td>
                      <td className="p-4 text-sm text-gray-500">{formatFileSize(asset.file_size)}</td>
                      <td className="p-4 text-sm text-gray-500">
                        {new Date(asset.created_at).toLocaleDateString()}
                      </td>
                      <td className="p-4">
                        <div className="flex gap-2">
                          <a
                            href={asset.file_url}
                            target="_blank"
                            rel="noopener noreferrer"
                            className="p-1 hover:bg-gray-200 rounded"
                          >
                            <Download className="h-4 w-4" />
                          </a>
                          <button
                            onClick={(e) => {
                              e.stopPropagation();
                              deleteMutation.mutate(asset.id);
                            }}
                            className="p-1 hover:bg-gray-200 rounded text-red-500"
                          >
                            <Trash2 className="h-4 w-4" />
                          </button>
                        </div>
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        )
      ) : (
        <div className="text-center py-12 bg-white rounded-lg shadow">
          <FolderOpen className="mx-auto h-12 w-12 text-gray-400" />
          <h3 className="mt-2 text-lg font-medium text-gray-900">No assets</h3>
          <p className="mt-1 text-gray-500">Upload your first asset to get started.</p>
        </div>
      )}

      {/* Asset Detail Modal */}
      {selectedAsset && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black bg-opacity-50">
          <div className="bg-white rounded-lg shadow-xl w-full max-w-2xl p-6">
            <div className="flex justify-between items-start mb-4">
              <h2 className="text-xl font-semibold">{selectedAsset.name}</h2>
              <button
                onClick={() => setSelectedAsset(null)}
                className="text-gray-400 hover:text-gray-600"
              >
                &times;
              </button>
            </div>

            <div className="grid grid-cols-2 gap-6">
              <div className="aspect-video bg-gray-100 rounded-lg flex items-center justify-center overflow-hidden">
                {selectedAsset.thumbnail_url || (selectedAsset.file_type === 'image' && selectedAsset.file_url) ? (
                  <img
                    src={selectedAsset.thumbnail_url || selectedAsset.file_url}
                    alt={selectedAsset.name}
                    className="max-w-full max-h-full object-contain"
                  />
                ) : (
                  <FolderOpen className="h-16 w-16 text-gray-400" />
                )}
              </div>

              <div className="space-y-4">
                <div>
                  <p className="text-sm text-gray-500">File Type</p>
                  <p className="font-medium">{selectedAsset.file_type}</p>
                </div>
                <div>
                  <p className="text-sm text-gray-500">Size</p>
                  <p className="font-medium">{formatFileSize(selectedAsset.file_size)}</p>
                </div>
                {selectedAsset.dimensions && (
                  <div>
                    <p className="text-sm text-gray-500">Dimensions</p>
                    <p className="font-medium">
                      {selectedAsset.dimensions.width} x {selectedAsset.dimensions.height}
                    </p>
                  </div>
                )}
                <div>
                  <p className="text-sm text-gray-500">Created</p>
                  <p className="font-medium">
                    {new Date(selectedAsset.created_at).toLocaleString()}
                  </p>
                </div>
                {selectedAsset.tags.length > 0 && (
                  <div>
                    <p className="text-sm text-gray-500 mb-2">Tags</p>
                    <div className="flex flex-wrap gap-2">
                      {selectedAsset.tags.map((tag) => (
                        <span
                          key={tag.id}
                          className="text-xs px-2 py-1 rounded"
                          style={{ backgroundColor: tag.color || '#e5e7eb' }}
                        >
                          {tag.name}
                        </span>
                      ))}
                    </div>
                  </div>
                )}
              </div>
            </div>

            <div className="mt-6 flex justify-end gap-3">
              <button
                onClick={() => deleteMutation.mutate(selectedAsset.id)}
                className="btn btn-secondary text-red-600"
              >
                Delete
              </button>
              <a
                href={selectedAsset.file_url}
                target="_blank"
                rel="noopener noreferrer"
                className="btn btn-primary"
              >
                Download
              </a>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { api } from '../../../shared/api/client'
import { ENDPOINTS } from '../../../shared/api/endpoints'
import { QUERY_KEYS } from '../../../shared/api/query-keys'
import type { ActionTask, ActionStats, TaskStatus, TaskPriority } from '../../../shared/types/api'

const STATUS_DOT: Record<TaskStatus, string> = {
  pending: 'dot-pending',
  in_progress: 'dot-in_progress',
  completed: 'dot-completed',
  cancelled: 'dot-cancelled',
}

const PRIORITY_BADGE: Record<TaskPriority, string> = {
  low: 'badge-low',
  medium: 'badge-blue',
  high: 'badge-high',
  critical: 'badge-critical',
}

const STATUSES: Array<{ value: TaskStatus | ''; label: string }> = [
  { value: '', label: 'All' },
  { value: 'pending', label: 'Pending' },
  { value: 'in_progress', label: 'In Progress' },
  { value: 'completed', label: 'Completed' },
]

export default function ActionsPage() {
  const [statusFilter, setStatusFilter] = useState<TaskStatus | ''>('')
  const [showCreate, setShowCreate] = useState(false)
  const [newTitle, setNewTitle] = useState('')
  const [newDesc, setNewDesc] = useState('')
  const [newPriority, setNewPriority] = useState<TaskPriority>('medium')
  const qc = useQueryClient()

  const { data: tasks, isLoading } = useQuery({
    queryKey: QUERY_KEYS.actions(statusFilter || undefined),
    queryFn: () =>
      api
        .get<ActionTask[]>(ENDPOINTS.ACTIONS, {
          params: { status: statusFilter || undefined, limit: 50 },
        })
        .then(r => r.data),
  })

  const { data: stats } = useQuery({
    queryKey: QUERY_KEYS.actionStats,
    queryFn: () => api.get<ActionStats>(ENDPOINTS.ACTION_STATS).then(r => r.data),
  })

  const createMutation = useMutation({
    mutationFn: () =>
      api.post(ENDPOINTS.ACTIONS, {
        title: newTitle,
        description: newDesc,
        priority: newPriority,
      }),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ['actions'] })
      setShowCreate(false)
      setNewTitle('')
      setNewDesc('')
    },
  })

  const updateMutation = useMutation({
    mutationFn: ({ id, status }: { id: string; status: TaskStatus }) =>
      api.patch(ENDPOINTS.ACTION_DETAIL(id), { status }),
    onSuccess: () => qc.invalidateQueries({ queryKey: ['actions'] }),
  })

  return (
    <div>
      <div className="page-header flex-between">
        <div>
          <div className="eyebrow">Execution</div>
          <h1>Action Center</h1>
          <p>Track and manage actions generated from demand insights</p>
        </div>
        <button className="btn btn-primary" onClick={() => setShowCreate(true)}>
          + New Action
        </button>
      </div>

      {/* Stats */}
      <div className="kpi-grid mb-24">
        <div className="kpi-card">
          <div className="kpi-label">Total Tasks</div>
          <div className="kpi-value">{stats?.total ?? 0}</div>
        </div>
        <div className="kpi-card">
          <div className="kpi-label">Pending</div>
          <div className="kpi-value kpi-orange">{stats?.pending ?? 0}</div>
        </div>
        <div className="kpi-card">
          <div className="kpi-label">In Progress</div>
          <div className="kpi-value kpi-blue">{stats?.in_progress ?? 0}</div>
        </div>
        <div className="kpi-card">
          <div className="kpi-label">Completed</div>
          <div className="kpi-value kpi-green">{stats?.completed ?? 0}</div>
        </div>
        <div className="kpi-card">
          <div className="kpi-label">Overdue</div>
          <div className="kpi-value kpi-red">{stats?.overdue ?? 0}</div>
        </div>
      </div>

      {/* Create form */}
      {showCreate && (
        <div className="card mb-24">
          <div className="card-header">
            <div className="card-title">Create Action Task</div>
            <button className="btn btn-ghost btn-sm" onClick={() => setShowCreate(false)}>
              ✕
            </button>
          </div>
          <div className="form-group">
            <label className="form-label">Title *</label>
            <input
              className="form-input"
              value={newTitle}
              onChange={e => setNewTitle(e.target.value)}
              placeholder="e.g. Expand outlet coverage in Bengaluru East"
            />
          </div>
          <div className="form-group">
            <label className="form-label">Description</label>
            <textarea
              className="form-input"
              value={newDesc}
              onChange={e => setNewDesc(e.target.value)}
              rows={3}
              placeholder="Detailed steps and context…"
              style={{ resize: 'vertical' }}
            />
          </div>
          <div className="form-group">
            <label className="form-label">Priority</label>
            <select
              className="form-input form-select"
              value={newPriority}
              onChange={e => setNewPriority(e.target.value as TaskPriority)}
            >
              <option value="low">Low</option>
              <option value="medium">Medium</option>
              <option value="high">High</option>
              <option value="critical">Critical</option>
            </select>
          </div>
          <div className="flex gap-8">
            <button
              className="btn btn-primary"
              disabled={!newTitle || createMutation.isPending}
              onClick={() => createMutation.mutate()}
            >
              {createMutation.isPending ? 'Creating…' : 'Create Task'}
            </button>
            <button className="btn btn-secondary" onClick={() => setShowCreate(false)}>
              Cancel
            </button>
          </div>
        </div>
      )}

      {/* Filter Tabs */}
      <div className="tabs mb-16">
        {STATUSES.map(s => (
          <button
            key={s.value}
            className={`tab-btn${statusFilter === s.value ? ' active' : ''}`}
            onClick={() => setStatusFilter(s.value as TaskStatus | '')}
          >
            {s.label}
          </button>
        ))}
      </div>

      {/* Task List */}
      <div className="card">
        {isLoading && (
          <div className="loading-center">
            <div className="spinner" />
          </div>
        )}
        {(tasks ?? []).map(task => (
          <div key={task.id} className="task-item">
            <div className={`task-status-dot ${STATUS_DOT[task.status]}`} />
            <div style={{ flex: 1 }}>
              <div className="task-title">{task.title}</div>
              {task.description && (
                <div className="task-desc">
                  {task.description.length > 120
                    ? `${task.description.slice(0, 120)}…`
                    : task.description}
                </div>
              )}
              <div className="task-meta">
                <span className={`badge ${PRIORITY_BADGE[task.priority]}`}>{task.priority}</span>
                <span className="text-sm text-gray">{task.status.replace('_', ' ')}</span>
                {task.due_date && (
                  <span className="text-sm text-gray">Due {task.due_date}</span>
                )}
              </div>
            </div>
            <div className="flex gap-8">
              {task.status === 'pending' && (
                <button
                  className="btn btn-secondary btn-sm"
                  onClick={() => updateMutation.mutate({ id: task.id, status: 'in_progress' })}
                >
                  Start
                </button>
              )}
              {task.status === 'in_progress' && (
                <button
                  className="btn btn-primary btn-sm"
                  onClick={() => updateMutation.mutate({ id: task.id, status: 'completed' })}
                >
                  Complete
                </button>
              )}
            </div>
          </div>
        ))}
        {!isLoading && !tasks?.length && (
          <div className="empty-state">
            <h3>No tasks found</h3>
            <p>Create a new action task or generate tasks from insights</p>
          </div>
        )}
      </div>
    </div>
  )
}

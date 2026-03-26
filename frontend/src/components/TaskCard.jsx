import React from 'react';

const statusColors = { pending: '#f59e0b', 'in-progress': '#3b82f6', completed: '#10b981' };
const priorityColors = { low: '#6b7280', medium: '#f59e0b', high: '#ef4444' };

export default function TaskCard({ task, onEdit, onDelete }) {
  return (
    <div className="task-card">
      <div className="task-header">
        <h3>{task.title}</h3>
        <div className="task-badges">
          <span className="badge" style={{ backgroundColor: statusColors[task.status] }}>{task.status}</span>
          <span className="badge" style={{ backgroundColor: priorityColors[task.priority] }}>{task.priority}</span>
        </div>
      </div>
      {task.description && <p className="task-desc">{task.description}</p>}
      <div className="task-footer">
        <span className="task-date">{new Date(task.createdAt).toLocaleDateString()}</span>
        <div className="task-actions">
          <button className="btn btn-sm btn-primary" onClick={() => onEdit(task)}>Edit</button>
          <button className="btn btn-sm btn-danger" onClick={() => onDelete(task.id)}>Delete</button>
        </div>
      </div>
    </div>
  );
}

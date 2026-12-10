import React, { useState } from 'react';
import { Search, Plus } from 'lucide-react';

export const Roles = () => {
  const [roles, setRoles] = useState([
    { id: 1, name: 'Admin', description: 'Full platform access and management' },
    { id: 2, name: 'Campaign Manager', description: 'Team management and campaign approvals' },
    { id: 3, name: 'Campaign Member', description: 'Create and submit campaigns' },
  ]);

  const [editingRoleId, setEditingRoleId] = useState(null);
  const [editFormData, setEditFormData] = useState({ name: '', description: '' });

  const handleEditClick = (role) => {
    setEditingRoleId(role.id);
    setEditFormData({ name: role.name, description: role.description });
  };

  const handleSaveClick = (id) => {
    setRoles(roles.map(role => role.id === id ? { ...role, ...editFormData } : role));
    setEditingRoleId(null);
  };
  
  const handleCancelClick = () => {
    setEditingRoleId(null);
  };

  const handleDelete = (id) => {
    if (window.confirm("Are you sure you want to delete this role permanently?")) {
      setRoles(roles.filter(role => role.id !== id));
    }
  };

  return (
    <div className="space-y-6 max-w-6xl mx-auto pb-10">
      <div className="flex items-center justify-between">
        <h1 className="text-[28px] font-semibold text-slate-800">
          Role Management
        </h1>
        <button className="bg-[#0f4eb8] hover:bg-blue-800 text-white px-5 py-2.5 rounded text-sm font-medium flex items-center gap-2 transition-colors shadow-sm">
          <Plus className="w-4 h-4" />
          Add Role
        </button>
      </div>

      <div className="bg-white rounded shadow-[0_2px_10px_rgba(0,0,0,0.06)] border border-slate-200/60 overflow-hidden">
        {/* Table Header Area */}
        <div className="bg-[#1877f2] px-5 py-3.5 flex items-center justify-between">
          <h2 className="text-white font-bold text-[13px] tracking-wide uppercase">Available Roles</h2>
          <div className="relative">
            <input 
              type="text" 
              placeholder="Search Roles..." 
              className="pl-3 pr-10 py-1.5 rounded-sm text-sm w-72 focus:outline-none shadow-inner border-none"
            />
          </div>
        </div>

        {/* Table */}
        <div className="overflow-x-auto">
          <table className="w-full text-left border-collapse">
            <thead>
              <tr className="border-b border-slate-200">
                <th className="px-6 py-4 text-[13px] font-semibold text-slate-600 w-20">ID</th>
                <th className="px-6 py-4 text-[13px] font-semibold text-slate-600 w-1/4">Role Name</th>
                <th className="px-6 py-4 text-[13px] font-semibold text-slate-600">Description</th>
                <th className="px-6 py-4 text-[13px] font-semibold text-slate-600 text-right w-48">Actions</th>
              </tr>
            </thead>
            <tbody>
              {roles.map((role) => (
                <tr key={role.id} className="border-b border-slate-100 hover:bg-slate-50/50 transition-colors">
                  <td className="px-6 py-4 text-[14px] font-medium text-slate-700">{role.id}</td>
                  <td className="px-6 py-4 text-[14px] text-slate-800">
                    {editingRoleId === role.id ? (
                      <input 
                        type="text" 
                        value={editFormData.name} 
                        onChange={(e) => setEditFormData({...editFormData, name: e.target.value})}
                        className="border border-slate-300 rounded px-2 py-1 w-full text-[14px] focus:outline-none focus:border-blue-500"
                      />
                    ) : role.name}
                  </td>
                  <td className="px-6 py-4 text-[14px] text-slate-600">
                    {editingRoleId === role.id ? (
                      <input 
                        type="text" 
                        value={editFormData.description} 
                        onChange={(e) => setEditFormData({...editFormData, description: e.target.value})}
                        className="border border-slate-300 rounded px-2 py-1 w-full text-[14px] focus:outline-none focus:border-blue-500"
                      />
                    ) : role.description}
                  </td>
                  <td className="px-6 py-4 text-[14px] text-right space-x-2.5 whitespace-nowrap">
                    {editingRoleId === role.id ? (
                      <>
                        <button onClick={() => handleSaveClick(role.id)} className="bg-emerald-500 hover:bg-emerald-600 text-white px-5 py-1.5 rounded shadow-sm font-medium text-[13px] transition-colors">
                          Save
                        </button>
                        <button onClick={handleCancelClick} className="bg-slate-400 hover:bg-slate-500 text-white px-5 py-1.5 rounded shadow-sm font-medium text-[13px] transition-colors">
                          Cancel
                        </button>
                      </>
                    ) : (
                      <>
                        <button onClick={() => handleEditClick(role)} className="bg-[#ffc107] hover:bg-[#e0a800] text-slate-900 px-5 py-1.5 rounded shadow-sm font-medium text-[13px] transition-colors">
                          Edit
                        </button>
                        <button onClick={() => handleDelete(role.id)} className="bg-[#f65c5c] hover:bg-[#eb4d4d] text-white px-5 py-1.5 rounded shadow-sm font-medium text-[13px] transition-colors">
                          Delete
                        </button>
                      </>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>

        {/* Pagination Footer */}
        <div className="bg-white px-6 py-4 border-t border-slate-200 flex items-center justify-between">
          <div className="flex items-center gap-4 text-[13px] text-slate-500 font-medium">
            <span>Page 1 of 1</span>
            <span className="flex items-center gap-2">
              Show:
              <select className="border border-slate-200 rounded px-2 py-1 text-slate-700 focus:outline-none focus:border-blue-500 bg-slate-50">
                <option>5</option>
                <option>10</option>
                <option>20</option>
              </select>
            </span>
          </div>
          <div className="flex gap-2">
            <button className="px-4 py-1.5 border border-slate-200 text-slate-400 rounded text-[13px] font-medium cursor-not-allowed bg-slate-50/50">
              Previous
            </button>
            <button className="px-4 py-1.5 border border-slate-200 text-slate-400 rounded text-[13px] font-medium cursor-not-allowed bg-slate-50/50">
              Next
            </button>
          </div>
        </div>
      </div>
    </div>
  );
};

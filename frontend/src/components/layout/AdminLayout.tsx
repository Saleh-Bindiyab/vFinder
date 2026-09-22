import React from "react";
import { Outlet } from "react-router-dom";
import Sidebar from "./Sidebar";

const AdminLayout: React.FC = () => (
  <div className="flex min-h-screen bg-surface-900 text-white">
    <Sidebar />
    <main className="flex-1 overflow-y-auto p-8">
      <Outlet />
    </main>
  </div>
);

export default AdminLayout;

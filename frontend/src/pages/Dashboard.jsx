import { useState, useEffect } from 'react';
import axios from 'axios';

export default function Dashboard() {
  const [attendanceStats, setAttendanceStats] = useState({
    present: 0,
    late: 0,
    absent: 0
  });
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    const fetchAttendanceStats = async () => {
      try {
        const token = localStorage.getItem('token');
        const response = await axios.get('/api/v1/attendance/me', {
          headers: { Authorization: `Bearer ${token}` }
        });

        // Calculate stats from attendance data
        const stats = response.data.attendances.reduce((acc, attendance) => {
          acc[attendance.status] = (acc[attendance.status] || 0) + 1;
          return acc;
        }, { present: 0, late: 0, absent: 0 });

        setAttendanceStats(stats);
      } catch (err) {
        setError('Gagal memuat data presensi');
      } finally {
        setLoading(false);
      }
    };

    fetchAttendanceStats();
  }, []);

  if (loading) {
    return (
      <div className="flex justify-center items-center h-64">
        <div className="animate-spin rounded-full h-12 w-12 border-t-2 border-b-2 border-primary"></div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="bg-red-50 border border-red-400 text-red-700 px-4 py-3 rounded relative" role="alert">
        <span className="block sm:inline">{error}</span>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <h2 className="text-2xl font-bold text-gray-900">Dashboard</h2>
      
      <div className="grid grid-cols-1 gap-6 sm:grid-cols-3">
        <div className="bg-white overflow-hidden shadow rounded-lg">
          <div className="px-4 py-5 sm:p-6">
            <dt className="text-sm font-medium text-gray-500 truncate">Hadir Tepat Waktu</dt>
            <dd className="mt-1 text-3xl font-semibold text-green-600">{attendanceStats.present}</dd>
          </div>
        </div>

        <div className="bg-white overflow-hidden shadow rounded-lg">
          <div className="px-4 py-5 sm:p-6">
            <dt className="text-sm font-medium text-gray-500 truncate">Terlambat</dt>
            <dd className="mt-1 text-3xl font-semibold text-yellow-600">{attendanceStats.late}</dd>
          </div>
        </div>

        <div className="bg-white overflow-hidden shadow rounded-lg">
          <div className="px-4 py-5 sm:p-6">
            <dt className="text-sm font-medium text-gray-500 truncate">Tidak Hadir</dt>
            <dd className="mt-1 text-3xl font-semibold text-red-600">{attendanceStats.absent}</dd>
          </div>
        </div>
      </div>

      <div className="bg-white shadow rounded-lg">
        <div className="px-4 py-5 sm:p-6">
          <h3 className="text-lg font-medium leading-6 text-gray-900">Informasi Presensi</h3>
          <div className="mt-5">
            <div className="flex items-center justify-between py-3 border-b">
              <span className="text-sm text-gray-500">Jam Masuk Regular</span>
              <span className="text-sm font-medium text-gray-900">08:00 WIB</span>
            </div>
            <div className="flex items-center justify-between py-3 border-b">
              <span className="text-sm text-gray-500">Jam Pulang Regular</span>
              <span className="text-sm font-medium text-gray-900">16:00 WIB</span>
            </div>
            <div className="flex items-center justify-between py-3">
              <span className="text-sm text-gray-500">Durasi Shift Piket</span>
              <span className="text-sm font-medium text-gray-900">24 Jam</span>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
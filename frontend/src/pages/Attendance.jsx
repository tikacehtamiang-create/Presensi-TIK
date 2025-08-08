import { useState, useEffect } from 'react';
import axios from 'axios';

export default function Attendance() {
  const [attendanceStatus, setAttendanceStatus] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [notes, setNotes] = useState('');

  useEffect(() => {
    checkTodayAttendance();
  }, []);

  const checkTodayAttendance = async () => {
    try {
      const token = localStorage.getItem('token');
      const response = await axios.get('/api/v1/attendance/me', {
        headers: { Authorization: `Bearer ${token}` }
      });

      const today = new Date().toISOString().split('T')[0];
      const todayAttendance = response.data.attendances.find(attendance => 
        attendance.check_in.startsWith(today) && !attendance.check_out
      );

      setAttendanceStatus(todayAttendance);
    } catch (err) {
      setError('Gagal memuat data presensi');
    } finally {
      setLoading(false);
    }
  };

  const handleCheckIn = async () => {
    try {
      setLoading(true);
      const token = localStorage.getItem('token');
      const response = await axios.post('/api/v1/attendance/check-in', 
        { 
          type_id: 1, // Regular attendance type
          notes 
        },
        { headers: { Authorization: `Bearer ${token}` } }
      );

      setAttendanceStatus(response.data);
      setNotes('');
    } catch (err) {
      setError(err.response?.data?.detail || 'Gagal melakukan check-in');
    } finally {
      setLoading(false);
    }
  };

  const handleCheckOut = async () => {
    if (!attendanceStatus) return;

    try {
      setLoading(true);
      const token = localStorage.getItem('token');
      await axios.post(`/api/v1/attendance/${attendanceStatus.attendance_id}/check-out`,
        { notes },
        { headers: { Authorization: `Bearer ${token}` } }
      );

      setAttendanceStatus(null);
      setNotes('');
    } catch (err) {
      setError(err.response?.data?.detail || 'Gagal melakukan check-out');
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="flex justify-center items-center h-64">
        <div className="animate-spin rounded-full h-12 w-12 border-t-2 border-b-2 border-primary"></div>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <h2 className="text-2xl font-bold text-gray-900">Presensi</h2>

      {error && (
        <div className="bg-red-50 border border-red-400 text-red-700 px-4 py-3 rounded relative" role="alert">
          <span className="block sm:inline">{error}</span>
        </div>
      )}

      <div className="bg-white shadow rounded-lg p-6">
        <div className="space-y-4">
          <div>
            <label htmlFor="notes" className="block text-sm font-medium text-gray-700">
              Catatan
            </label>
            <textarea
              id="notes"
              name="notes"
              rows="3"
              className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-primary focus:ring-primary sm:text-sm"
              placeholder="Tambahkan catatan (opsional)"
              value={notes}
              onChange={(e) => setNotes(e.target.value)}
            />
          </div>

          <div className="flex justify-center">
            {!attendanceStatus ? (
              <button
                onClick={handleCheckIn}
                disabled={loading}
                className="inline-flex items-center px-4 py-2 border border-transparent text-sm font-medium rounded-md shadow-sm text-white bg-primary hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-primary"
              >
                Check In
              </button>
            ) : (
              <button
                onClick={handleCheckOut}
                disabled={loading}
                className="inline-flex items-center px-4 py-2 border border-transparent text-sm font-medium rounded-md shadow-sm text-white bg-red-600 hover:bg-red-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-red-500"
              >
                Check Out
              </button>
            )}
          </div>
        </div>
      </div>

      {attendanceStatus && (
        <div className="bg-white shadow rounded-lg p-6">
          <h3 className="text-lg font-medium text-gray-900 mb-4">Status Presensi Hari Ini</h3>
          <div className="space-y-3">
            <div className="flex justify-between">
              <span className="text-sm text-gray-500">Status</span>
              <span className={`text-sm font-medium ${attendanceStatus.status === 'present' ? 'text-green-600' : 'text-yellow-600'}`}>
                {attendanceStatus.status === 'present' ? 'Hadir Tepat Waktu' : 'Terlambat'}
              </span>
            </div>
            <div className="flex justify-between">
              <span className="text-sm text-gray-500">Waktu Check In</span>
              <span className="text-sm font-medium text-gray-900">
                {new Date(attendanceStatus.check_in).toLocaleTimeString('id-ID')}
              </span>
            </div>
            {attendanceStatus.notes && (
              <div className="pt-3 border-t">
                <span className="block text-sm text-gray-500">Catatan:</span>
                <p className="mt-1 text-sm text-gray-900">{attendanceStatus.notes}</p>
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
}
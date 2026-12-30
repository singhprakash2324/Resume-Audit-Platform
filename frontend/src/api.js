import axios from 'axios';

function resolveApiBaseUrl() {
  const raw = (import.meta.env.VITE_API_URL || '').trim().replace(/\/+$/, '');
  if (!raw) return '/api/v1';
  return raw.endsWith('/api/v1') ? raw : `${raw}/api/v1`;
}

const API_BASE_URL = resolveApiBaseUrl();

const apiClient = axios.create({
  baseURL: API_BASE_URL,
  timeout: 120000,
});

export async function uploadResumeFile(file) {
  const formData = new FormData();
  formData.append('file', file);
  const { data } = await apiClient.post('/resumes/upload', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  });
  return data;
}

export async function uploadJobDescriptionFile(file) {
  const formData = new FormData();
  formData.append('file', file);
  const { data } = await apiClient.post('/job-descriptions/', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  });
  return data;
}

export async function runFullAudit(payload) {
  const { data } = await apiClient.post('/audit/full', payload);
  return data;
}

export async function fetchAuditHistory(limit = 10) {
  const { data } = await apiClient.get('/audits/history', {
    params: { limit },
  });
  return data;
}

export async function fetchAuditById(auditId) {
  const { data } = await apiClient.get(`/audits/${auditId}`);
  return data;
}

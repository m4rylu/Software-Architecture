import http from 'k6/http';
import { check, sleep } from 'k6';

export const options = {
  // Simulates 50 users over a 5-minute duration
  vus: 50,
  duration: '5m',
};

// Replace these with your Grafana details
const BASE_URL = 'http://host.docker.internal:3000';
const API_KEY = 'glsa_EpsN9hL7d6DT8AQAIaEWLa3nrnFlWEcS_5d22acae'; // Recommended: Use a Service Account token

export default function () {
  const params = {
    headers: {
      'Authorization': `Bearer ${API_KEY}`,
      'Content-Type': 'application/json',
    },
  };

  // 1. Hit the Health check endpoint
  let health = http.get(`${BASE_URL}/api/health`, params);
  check(health, { 'status is 200': (r) => r.status === 200 });

  // 2. Simulate fetching a dashboard (Replace 'uid' with your dashboard UID)
  // You can find the UID in the dashboard URL
  let dash = http.get(`${BASE_URL}/api/dashboards/uid/ad4bhhn`, params);
  check(dash, { 'dashboard loaded': (r) => r.status === 200 });

  // 3. Think time: Wait 3 seconds before the next "refresh"
  sleep(3);
}
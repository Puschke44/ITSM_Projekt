import http from 'k6/http';
import { check } from 'k6';

export let options = {
  vus: 1,
  duration: '10s',
};

export default function () {
  const url = 'http://172.211.152.72/getAllIncidents'; //Kubernetes URL
  const res = http.get(url);

  // Überprüfen, ob der Statuscode 200 ist
  check(res, {
    'status is 200': (r) => r.status === 200,
  });
}


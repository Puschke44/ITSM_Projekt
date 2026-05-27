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

  // Überprüfen, ob bestimmte erwartete Felder im Antwortinhalt vorhanden sind
  check(res, {
    'body contains incidents list': (r) => r.body.includes('number') && r.body.includes('short_description'),
    'body contains a specific incident state': (r) => r.body.includes('New') || r.body.includes('Resolved'),
  });
}

import http from 'k6/http';
import { check, sleep } from 'k6';
import { Rate } from 'k6/metrics';


const BASE_URL = 'http://172.211.152.72/getAllIncidents';  //Kubernetes URL


export let errorRate = new Rate('errors');


export let options = {
  duration: '30s',  // Der Test läuft 30 Sekunden
  vus: 1,  // 1 virtuelle Benutzer
  thresholds: {
    http_req_duration: ['p(95)<5000'],  // 95% der Anfragen sollen unter 5000ms abgeschlossen werden
    errors: ['rate<0.01'],  // Fehlerquote unter 1%
  },
};

export default function () {
  // Senden Sie eine GET-Anfrage an den Endpunkt /getAllIncidents
  let res = http.get(BASE_URL);

  // Überprüfen Sie, ob der Statuscode 200 ist
  let success = check(res, {
    'status is 200': (r) => r.status === 200,
  });

  // Fehlerrate aktualisieren
  errorRate.add(!success);

  // Fügen Sie eine kurze Pause zwischen den Anfragen hinzu, um realistischere Lastbedingungen zu simulieren
  sleep(1);
}

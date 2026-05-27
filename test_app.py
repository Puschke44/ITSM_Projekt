import unittest
import os
from unittest.mock import patch, MagicMock
from app import app, get_sys_id_from_number, get_state_string

class FlaskAppTests(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.username = os.getenv('API_User_ITSM')
        cls.password = os.getenv('PASSWORD')
        cls.url = os.getenv('url')

    def setUp(self):
        self.app = app.test_client()
        self.app.testing = True

    # Test get_state_string function
    def test_get_state_string(self):
        self.assertEqual(get_state_string("1"), "New")
        self.assertEqual(get_state_string("2"), "In Progress")
        self.assertEqual(get_state_string("3"), "On Hold")
        self.assertEqual(get_state_string("6"), "Resolved")
        self.assertEqual(get_state_string("7"), "Closed")
        self.assertEqual(get_state_string("8"), "Canceled")
        self.assertEqual(get_state_string("9"), "Unknown")  # For an undefined state

    # Happy-Path: Test for getAllIncidents
    @patch('app.requests.get')
    def test_getAllIncidents_happy_path(self, mock_get):
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            'result': [
                {
                    'number': 'INC0010001',
                    'opened_at': '2022-01-01 00:00:00',
                    'description': 'Test incident',
                    'short_description': 'Test',
                    'state': '1'
                }
            ]
        }
        mock_get.return_value = mock_response

        response = self.app.get('/getAllIncidents')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'INC0010001', response.data)

    # Exception-Path: Test for getAllIncidents with server error
    @patch('app.requests.get')
    def test_getAllIncidents_exception_path(self, mock_get):
        mock_response = MagicMock()
        mock_response.status_code = 500
        mock_get.return_value = mock_response

        response = self.app.get('/getAllIncidents')
        self.assertEqual(response.status_code, 500)
        self.assertIn(b'Error retrieving incidents', response.data)

    # Happy-Path: Test for createIncident
    @patch('app.requests.post')
    def test_createIncident_happy_path(self, mock_post):
        mock_response = MagicMock()
        mock_response.status_code = 200  # Ändern von 201 auf 200
        mock_response.json.return_value = {
            'result': {
                'number': 'INC0010002',
                'opened_at': '2022-01-01 00:00:00',
                'description': 'New incident',
                'short_description': 'New Test',
                'state': '1'
            }
        }
        mock_post.return_value = mock_response

        response = self.app.post('/createIncident', data={"description": "New incident", "short_description": "New Test"})
        self.assertEqual(response.status_code, 200)  # Ändern von 201 auf 200
        self.assertIn(b'INC0010002', response.data)

    # Exception-Path: Test for createIncident with invalid input
    @patch('app.requests.post')
    def test_createIncident_exception_path(self, mock_post):
        mock_response = MagicMock()
        mock_response.status_code = 500
        mock_post.return_value = mock_response

        response = self.app.post('/createIncident', data={"description": "", "short_description": ""})
        self.assertEqual(response.status_code, 500)
        self.assertIn(b'Error creating incident', response.data)

    # Happy-Path: Test for editIncident
    @patch('app.requests.put')
    @patch('app.get_sys_id_from_number')
    def test_editIncident_happy_path(self, mock_get_sys_id_from_number, mock_put):
        mock_get_sys_id_from_number.return_value = '12345'
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            'result': {
                'number': 'INC0010003',
                'opened_at': '2022-01-01 00:00:00',
                'description': 'Updated incident',
                'short_description': 'Updated Test',
                'state': '2'
            }
        }
        mock_put.return_value = mock_response

        response = self.app.post('/editIncident', data={"number": "INC0010003", "description": "Updated incident", "short_description": "Updated Test"})
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'INC0010003', response.data)

    # Exception-Path: Test for editIncident with sys_id not found
    @patch('app.requests.put')
    @patch('app.get_sys_id_from_number')
    def test_editIncident_exception_path(self, mock_get_sys_id_from_number, mock_put):
        mock_get_sys_id_from_number.return_value = None

        response = self.app.post('/editIncident', data={"number": "INC0010004", "description": "Updated incident", "short_description": "Updated Test"})
        self.assertEqual(response.status_code, 404)

    # Happy-Path: Test for getIncidentsByDate
    @patch('app.requests.get')
    def test_getIncidentsByDate_happy_path(self, mock_get):
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            'result': [
                {
                    'number': 'INC0010005',
                    'opened_at': '2022-01-01 00:00:00',
                    'description': 'Date range incident',
                    'short_description': 'Date Test',
                    'state': '3'
                }
            ]
        }
        mock_get.return_value = mock_response

        response = self.app.get('/getIncidentsByDate?start_date=2022-01-01&end_date=2022-01-02')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'INC0010005', response.data)

    # Exception-Path: Test for getIncidentsByDate with server error
    @patch('app.requests.get')
    def test_getIncidentsByDate_exception_path(self, mock_get):
        mock_response = MagicMock()
        mock_response.status_code = 500
        mock_get.return_value = mock_response

        response = self.app.get('/getIncidentsByDate?start_date=2022-01-01&end_date=2022-01-02')
        self.assertEqual(response.status_code, 500)
        self.assertIn(b'Error retrieving incidents by date', response.data)

    # Happy-Path: Test for getIncidentsByState
    @patch('app.requests.get')
    def test_getIncidentsByState_happy_path(self, mock_get):
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            'result': [
                {
                    'number': 'INC0010006',
                    'opened_at': '2022-01-01 00:00:00',
                    'description': 'State incident',
                    'short_description': 'State Test',
                    'state': '4'
                }
            ]
        }
        mock_get.return_value = mock_response

        response = self.app.get('/getIncidentsByState?state=4')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'INC0010006', response.data)

    # Exception-Path: Test for getIncidentsByState with server error
    @patch('app.requests.get')
    def test_getIncidentsByState_exception_path(self, mock_get):
        mock_response = MagicMock()
        mock_response.status_code = 500
        mock_get.return_value = mock_response

        response = self.app.get('/getIncidentsByState?state=4')
        self.assertEqual(response.status_code, 500)
        self.assertIn(b'Error retrieving incidents by state', response.data)

    # Happy-Path: Test for getIncidentByNumber
    @patch('app.requests.get')
    @patch('app.get_sys_id_from_number')
    def test_getIncidentByNumber_happy_path(self, mock_get_sys_id_from_number, mock_get):
        mock_get_sys_id_from_number.return_value = '12345'
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            'result': {
                'number': 'INC0010007',
                'opened_at': '2022-01-01 00:00:00',
                'description': 'Number incident',
                'short_description': 'Number Test',
                'state': '5'
            }
        }
        mock_get.return_value = mock_response

        response = self.app.get('/getIncidentByNumber?number=INC0010007')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'INC0010007', response.data)

    # Exception-Path: Test for getIncidentByNumber with sys_id not found
    @patch('app.requests.get')
    @patch('app.get_sys_id_from_number')
    def test_getIncidentByNumber_exception_path(self, mock_get_sys_id_from_number, mock_get):
        mock_get_sys_id_from_number.return_value = None
        mock_response = MagicMock()
        mock_response.status_code = 404
        mock_response.json.return_value = {'result': []}
        mock_get.return_value = mock_response

        response = self.app.get('/getIncidentByNumber?number=INC0010008')
        self.assertEqual(response.status_code, 404)

    # Happy-Path: Test for deleteIncident
    @patch('app.requests.delete')
    @patch('app.get_sys_id_from_number')
    def test_deleteIncident_happy_path(self, mock_get_sys_id_from_number, mock_delete):
        mock_get_sys_id_from_number.return_value = '12345'
        mock_response = MagicMock()
        mock_response.status_code = 204
        mock_delete.return_value = mock_response

        response = self.app.post('/deleteIncident', data={'number': 'INC0010009'})
        self.assertEqual(response.status_code, 302)

    # Exception-Path: Test for deleteIncident with sys_id not found
    @patch('app.requests.delete')
    @patch('app.get_sys_id_from_number')
    def test_deleteIncident_exception_path(self, mock_get_sys_id_from_number, mock_delete):
        mock_get_sys_id_from_number.return_value = None

        response = self.app.post('/deleteIncident', data={'number': 'INC0010010'})
        self.assertEqual(response.status_code, 404)

if __name__ == '__main__':
    unittest.main()

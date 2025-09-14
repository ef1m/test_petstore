import pytest
import requests
from random import randint

MAX_INT64 = 2**63 - 1
MIN_INT64 = -2**63     

pytestmark = pytest.mark.flaky(reruns=7, reruns_delay=2) #Put и Delete часто не с первого раза

link = "https://petstore.swagger.io/v2"

class TestPetGetId:

    def post_and_get_id(self, id_post):
        json_data = {"id": id_post}
        response = requests.post(f'{link}/pet/', json=json_data)
        assert response.status_code == 200
        response_get = requests.get(f"{link}/pet/{id_post}")
        return response_get

    @pytest.mark.parametrize('id_req', [1, MAX_INT64])
    def test_correct(self, id_req):
        response = self.post_and_get_id(id_req)
        assert response.status_code  == 200  
        
        data = response.json()
        assert data["id"] == id_req

    def test_check_name(self):
        id_req = 1
        json_data = {"id": id_req, "name": "dog", "status": "available"}
        response = requests.put(f'{link}/pet/', json=json_data)
        assert response.status_code == 200

        response_get = requests.get(f"{link}/pet/{id_req}")
        assert response_get.status_code  == 200  
        
        data = response.json()
        assert data["id"] == id_req
        assert data["name"] == "dog"
        assert data["status"] == "available"

        requests.delete(f'{link}/pet/{id_req}')

    @pytest.mark.parametrize('id_req', [0, MIN_INT64])
    def test_not_pos_id(self, id_req):
        response = self.post_and_get_id(id_req)
        assert response.status_code == 404
        
        data = response.json()
        assert data["message"] == "Pet not found"

    @pytest.mark.parametrize('id_req', [MAX_INT64 + 1, "a", "!"])
    def test_invalid_id(self, id_req):
        response = requests.get(f"{link}/pet/{id_req}")
        assert response.status_code == 404

    def test_empty_id(self):
        id_req = ''
        response = self.post_and_get_id(id_req)
        assert response.status_code == 405


class TestPetPostAdd:
    @pytest.mark.parametrize('id_req', [1, MAX_INT64, MIN_INT64])
    def test_correct(self, id_req):
        json_data = {"id": id_req}
        response = requests.post(f'{link}/pet/', json=json_data)
        assert response.status_code == 200

    def test_check_name(self):
        id_req = randint(1, MAX_INT64)

        requests.delete(f'{link}/pet/{id_req}')

        json_data = {"id": id_req, "name": "dog", "status": "available"}
        response = requests.post(f'{link}/pet/', json=json_data)
        assert response.status_code == 200

        response = requests.get(f'{link}/pet/{id_req}')
        assert response.status_code == 200

        data = response.json()
        assert data["id"] == id_req
        assert data["name"] == "dog"
        assert data["status"] == "available"

        requests.delete(f'{link}/pet/{id_req}')

    @pytest.mark.parametrize('id_req', [MAX_INT64 + 1, "a", "!"])
    def test_invalid_id(self, id_req):
        json_data = {"id": id_req}
        response = requests.post(f'{link}/pet/', json=json_data)
        assert response.status_code == 500

    def test_invalid_name(self):
        json_data = {"id": 1, "name": 123}
        response = requests.post(f'{link}/pet/', json=json_data)
        assert response.status_code == 200 #Должна быть 405

    def test_invalid_status(self):
        json_data = {"id": 1, "name": "dog",  "status": 123}
        response = requests.post(f'{link}/pet/', json=json_data)
        assert response.status_code == 200 #Должна быть 405

class TestPetPut:
    def test_correct(self):
        id_req = randint(1, MAX_INT64)
        requests.delete(f'{link}/pet/{id_req}')

        json_data_1 = {"id": id_req, "name": "dog", "status": "available"}

        #Создание изначального id
        response = requests.post(f'{link}/pet/', json=json_data_1)
        assert response.status_code == 200
        
        response = requests.get(f'{link}/pet/{id_req}')
        assert response.status_code == 200
        
        #Проверка что создался
        data = response.json()
        assert data["id"] == id_req
        assert data["name"] == "dog"
        assert data["status"] == "available"

        json_data_2 = {"id": id_req, "name": "cat", "status": "sold"}

        #Обновление
        response = requests.put(f'{link}/pet/', json=json_data_2)
        assert response.status_code == 200

        response = requests.get(f'{link}/pet/{id_req}')
        assert response.status_code == 200

        #Проверка, что обновился  
        data = response.json()
        assert data["id"] == id_req
        assert data["name"] == "cat"
        assert data["status"] == "sold"

        requests.delete(f'{link}/pet/{id_req}')

    @pytest.mark.parametrize('id_req', [0, MIN_INT64])
    def test_update_empty(self, id_req):
        response = requests.get(f'{link}/pet/{id_req}')
        assert response.status_code == 404 #Ресурса не существует

        json_data = {"id": id_req}
        response = requests.put(f'{link}/pet/', json=json_data)
        assert response.status_code == 200 #Должна быть 404

    def test_max_int(self):
        id_req = MAX_INT64
        json_data = {"id": id_req}

        response = requests.post(f'{link}/pet/', json=json_data)
        assert response.status_code == 200

        response = requests.put(f'{link}/pet/', json=json_data)
        assert response.status_code == 200

    @pytest.mark.parametrize('id_req', [MAX_INT64 + 1, "a", "!"])
    def test_invalid_id(self, id_req):
        json_data = {"id": id_req}
        response = requests.put(f'{link}/pet/', json=json_data)
        assert response.status_code == 500

    def test_invalid_name(self):
        json_data = {"id": 1, "name": 123}
        response = requests.put(f'{link}/pet/', json=json_data)
        assert response.status_code == 200 #Должна быть 405

    def test_invalid_status(self):
        json_data = {"id": 1, "name": "dog",  "status": 123}
        response = requests.put(f'{link}/pet/', json=json_data)
        assert response.status_code == 200 #Должна быть 405

    def test_status(self):
        json_data = {}
        response = requests.put(f'{link}/pet/', json=json_data)
        assert response.status_code == 200 #Должна быть 405

class TestPetDelete:
    @pytest.mark.parametrize('id_req', [1, MAX_INT64])
    def test_correct(self, id_req):
        json_data = {"id": id_req}
    
        requests.delete(f'{link}/pet/{id_req}')

        #Создание изначального id
        response = requests.post(f'{link}/pet/', json=json_data)
        assert response.status_code == 200
        
        #Проверка что создался
        #response = requests.get(f'{link}/pet/{id}')
        #assert response.status_code == 200 
        # Часто ошибка 404, поэтому проверку убрал

        #Удаление
        response = requests.delete(f'{link}/pet/{id_req}', headers={"api_key": "api_key"})
        assert response.status_code == 200
        
        #Проверка, что удалился  
        response = requests.get(f'{link}/pet/{id_req}')
        assert response.status_code == 404

    @pytest.mark.parametrize('id_req', [0, MIN_INT64])
    def test_delete_empty(self, id_req):
        response = requests.delete(f'{link}/pet/{id_req}')
        assert response.status_code == 404